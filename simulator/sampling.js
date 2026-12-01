// MIT. All reported counts are synthetic.
import { vectors, fitLine, validate } from './model.js';
import { calibrationRates, validateSampling } from './sampling-config.js';

const waits = [100, 200, 400, 800];
const xs = waits.map((t) => (2 * Math.PI * t) / 1000); // mrad per Hz

export function random(seed) {
  // Mulberry32. Open-interval uniforms also keep logarithms finite.
  return () => {
    seed = (seed + 0x6d2b79f5) >>> 0;
    let z = Math.imul(seed ^ (seed >>> 15), seed | 1);
    z ^= z + Math.imul(z ^ (z >>> 7), z | 61);
    return ((z ^ (z >>> 14)) >>> 0) / 4294967296 + 0.5 / 4294967296;
  };
}
const normal = (u) => Math.sqrt(-2 * Math.log(u())) * Math.cos(2 * Math.PI * u());
function gamma(shape, u) {
  const d = shape - 1 / 3,
    c = 1 / Math.sqrt(9 * d);
  for (;;) {
    const z = normal(u),
      t = 1 + c * z;
    if (t <= 0) continue;
    const v = t * t * t;
    if (Math.log(u()) < (z * z) / 2 + d * (1 - v + Math.log(v))) return d * v;
  }
}
export function binomial(n, p, u) {
  if (p <= 0 || !n) return 0;
  if (p >= 1) return n;
  if (p > 0.5) return n - binomial(n, 1 - p, u);
  if (n * p < 16) {
    // Geometric waiting times between successive successes.
    const logQ = Math.log1p(-p);
    let count = 0,
      position = 0;
    while ((position += 1 + Math.floor(Math.log(u()) / logQ)) <= n) count++;
    return count;
  }
  // Split n uniform order statistics at the kth one, distributed Beta(k,n+1-k).
  const k = Math.floor(n * p) + 1,
    a = gamma(k, u),
    b = gamma(n + 1 - k, u),
    split = a / (a + b);
  return split > p ? binomial(k - 1, p / split, u) : k + binomial(n - k, (p - split) / (1 - split), u);
}

function probabilities(p, f, rates) {
  const { i, x } = vectors(f, p);
  return [i[1], -i[1], i[1], x[1]].map((y, j) => {
    const [miss, falseBright] = rates[j === 3 ? 1 : 0];
    return Math.max(0, Math.min(1, falseBright + ((1 - miss - falseBright) * (1 + y)) / 2));
  });
}
function prepare(p, config) {
  const rates = calibrationRates(config.calibration);
  const ni = Math.floor(p.shots / 2),
    nx = p.shots - ni;
  // Each cycle has equal weight in the paired fit, including for indivisible budgets.
  function varianceWeight(total) {
    const b = config.cycles,
      base = Math.floor(total / b),
      extra = total % b;
    return ((b - extra) / base + extra / (base + 1)) / (b * b);
  }
  const wi = varianceWeight(ni),
    wx = varianceWeight(nx);
  return waits.map((wait_us, k) => {
    const q = { ...p, wait_us },
      ref = { ...q, analysis_mrad: 0, analysis_i_mrad: 0, mirror_mrad: 0 };
    const plus = probabilities(ref, 1, rates),
      minus = probabilities(ref, -1, rates);
    const probs = probabilities(q, q.detuning_hz, rates);
    const gain = [0, 2].map((j) => (plus[j] - plus[j + 1] - minus[j] + minus[j + 1]) / 2);
    if (gain.some((v) => Math.abs(v) < 1e-12))
      throw Error('The detector or fringe has zero calibrated gain.');
    const factors = gain.map((g) => xs[k] / g);
    const errors = [0, 2].map(
      (j, m) =>
        Math.abs(factors[m]) *
        Math.sqrt(probs[j] * (1 - probs[j]) * wi + probs[j + 1] * (1 - probs[j + 1]) * wx),
    );
    if (errors.some((v) => !(v > 0)))
      throw Error('A saturated cell has zero variance for the weighted pilot fit.');
    return { q, probs, rates, factors, errors };
  });
}

// Project the joint 95% region onto |Ramsey| - |tagged|, including crossings of Ramsey = 0.
export function lowerGain(r, t, vr, vt, cov, critical) {
  const a = critical * vr,
    b = critical * vt,
    c = critical * cov;
  const candidates = [Math.abs(r) - Math.abs(t)];
  for (const s of [-1, 1])
    for (const z of [-1, 1]) {
      const width = Math.sqrt(Math.max(0, a + b + 2 * s * z * c));
      if (!width) continue;
      const x = r - (s * a + z * c) / width,
        y = t - (s * c + z * b) / width;
      if (s * x >= -1e-12) candidates.push(Math.abs(x) - Math.abs(y));
    }
  if (a > 0 && r * r <= a) {
    const middle = t - (c * r) / a;
    const span = Math.sqrt(Math.max(0, (b - (c * c) / a) * (1 - (r * r) / a)));
    candidates.push(-Math.abs(middle) - span);
  } else if (a === 0) candidates.push(Math.abs(r) - Math.abs(t) - Math.sqrt(b));
  return Math.min(...candidates);
}

function fitPlan(errors) {
  // WLS coefficients are fixed by the nominal per-wait count variances and the calibrated gains.
  const basis = waits.map((_, j) =>
    fitLine(
      xs,
      waits.map((__, k) => Number(j === k)),
      errors,
    ),
  );
  return {
    intercept: basis.map((b) => b.intercept),
    slope: basis.map((b) => b.slope),
    se: basis[0].intercept_se,
  };
}
const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);
const average = (a) => a.reduce((s, v) => s + v, 0) / a.length;
const sd = (a) => {
  const m = average(a);
  return Math.sqrt(a.reduce((s, v) => s + (v - m) ** 2, 0) / (a.length - 1));
};

function design(p, s) {
  const cells = prepare(p, s);
  const er = cells.map((c) => c.errors[0]),
    et = cells.map((c) => c.errors[1]);
  return { cells, plans: [fitPlan(er), fitPlan(et), fitPlan(er.map((e, j) => Math.hypot(e, et[j])))] };
}
function experiment(p, s, { cells }, u) {
  const B = s.cycles,
    counts = [];
  const gainNoise = s.gain_se_pct / 100;
  const scale = [0, 1].map(() => (gainNoise ? Math.exp(gainNoise * normal(u) - gainNoise ** 2 / 2) : 1));
  for (let b = 0; b < B; b++) {
    const order = [0, 1, 2, 3];
    for (let j = 3; j > 0; j--) {
      const h = Math.floor(u() * (j + 1));
      [order[j], order[h]] = [order[h], order[j]];
    }
    let drift = s.drift_hz ? s.drift_hz * normal(u) : 0;
    for (const [slot, k] of order.entries()) {
      if (slot && s.drift_hz) drift = 0.8 * drift + 0.6 * s.drift_hz * normal(u);
      const cell = cells[k];
      const probs = drift ? probabilities(cell.q, p.detuning_hz + drift, cell.rates) : cell.probs;
      // Split each polarity's exact shot budget across cycles (including odd totals).
      const population = [Math.floor(p.shots / 2), Math.ceil(p.shots / 2)];
      const n = population.map((total) => Math.floor(total / B) + Number(b < total % B));
      const hits = probs.map((prob, j) => binomial(n[j % 2], prob, u));
      counts.push([
        b + 1,
        slot + 1,
        waits[k],
        drift,
        n[0],
        n[1],
        ...hits,
        cell.factors[0] * scale[0],
        cell.factors[1] * scale[1],
      ]);
    }
  }
  return analyseCounts(counts, gainNoise);
}

// Fit a complete four-wait acquisition using only counts, allocation and calibrated gains.
// The injected detuning column is deliberately unused by the estimator.
export function analyseCounts(counts, gainNoise = 0) {
  const B = counts.length / 4;
  if (!Number.isInteger(B) || B < 4 || !Number.isFinite(gainNoise) || gainNoise < 0)
    throw Error('A paired fit requires four waits per cycle and at least four complete cycles.');
  const groups = Array.from({ length: B }, () => ({ r: [], t: [] }));
  const totals = waits.map(() => [0, 0, 0, 0]);
  const allocations = waits.map(() => [0, 0]);
  const inverseNs = waits.map(() => [0, 0]);
  const factors = [];
  for (const [cycle, , wait, , na, nb, hp, hm, hi, hx, fr, ft] of counts) {
    const k = waits.indexOf(wait),
      g = groups[cycle - 1];
    if (
      !g ||
      k < 0 ||
      g.r[k] !== undefined ||
      ![na, nb].every((n) => Number.isSafeInteger(n) && n > 0) ||
      [hp, hm, hi, hx].some((h, j) => !Number.isSafeInteger(h) || h < 0 || h > (j % 2 ? nb : na)) ||
      ![fr, ft].every((v) => Number.isFinite(v) && v !== 0) ||
      (factors[k] && (factors[k][0] !== fr || factors[k][1] !== ft))
    )
      throw Error(
        'Invalid paired count table: check cycle, wait, allocation, bright counts and per-wait gains.',
      );
    g.r[k] = (hp / na - hm / nb) * fr;
    g.t[k] = (hi / na - hx / nb) * ft;
    factors[k] = [fr, ft];
    [hp, hm, hi, hx].forEach((v, j) => (totals[k][j] += v));
    [na, nb].forEach((v, j) => {
      allocations[k][j] += v;
      inverseNs[k][j] += 1 / v / (B * B);
    });
  }
  // Stabilise variance estimates only. Signed probabilities above use the actual fractions.
  const errors = waits.map((_, k) => {
    const variances = totals[k].map((hits, j) => {
      const q = (hits + 0.5) / (allocations[k][j % 2] + 1);
      return q * (1 - q) * inverseNs[k][j % 2];
    });
    return [0, 2].map((j, i) => Math.abs(factors[k][i]) * Math.sqrt(variances[j] + variances[j + 1]));
  });
  const plans = [
    fitPlan(errors.map((e) => e[0])),
    fitPlan(errors.map((e) => e[1])),
    fitPlan(errors.map(([a, b]) => Math.hypot(a, b))),
  ];
  const r = waits.map((_, k) => average(groups.map((g) => g.r[k])));
  const t = waits.map((_, k) => average(groups.map((g) => g.t[k])));
  const pairs = groups.map((g) => [dot(plans[0].intercept, g.r), dot(plans[1].intercept, g.t)]);
  const ar = dot(plans[0].intercept, r),
    at = dot(plans[1].intercept, t);
  let vr = 0,
    vt = 0,
    cov = 0;
  for (const [v, w] of pairs) {
    vr += (v - ar) ** 2;
    vt += (w - at) ** 2;
    cov += (v - ar) * (w - at);
  }
  const denom = B * (B - 1);
  const critical = (B - 1) * Math.expm1((-2 * Math.log(0.05)) / (B - 2));
  const lower = lowerGain(
    ar,
    at,
    vr / denom + (gainNoise * ar) ** 2,
    vt / denom + (gainNoise * at) ** 2,
    cov / denom,
    critical,
  );
  return {
    r,
    t,
    counts,
    ar,
    at,
    difference: dot(
      plans[2].intercept,
      t.map((v, k) => v - r[k]),
    ),
    slopes: [dot(plans[0].slope, r), dot(plans[1].slope, t)],
    lower,
  };
}

export function samplePilot(p, s) {
  validate(p);
  validateSampling(s, p.shots);
  const d = design(p, s),
    u = random(s.seed),
    reps = [];
  const first = experiment(p, s, d, u);
  let passes = 0,
    nullPasses = 0;
  // Independent reference stream with identical allocation; only projection noise and zero true bias.
  const nullSettings = {
    ...p,
    analysis_mrad: 0,
    analysis_i_mrad: 0,
    mirror_mrad: 0,
    history_mrad: 0,
    detuning_hz: 0,
  };
  const nullConfig = { ...s, drift_hz: 0, gain_se_pct: 0, calibration: null };
  const nullDesign = s.repeats > 1 ? design(nullSettings, nullConfig) : null;
  const nullRng = random((s.seed ^ 0xa511e9b3) >>> 0);
  for (let j = 0; j < s.repeats; j++) {
    const v = j ? experiment(p, s, d, u) : first;
    reps.push([v.ar, v.at, v.difference, v.lower]);
    if (v.lower > s.target_mrad) passes++;
    if (nullDesign && experiment(nullSettings, nullConfig, nullDesign, nullRng).lower > s.target_mrad)
      nullPasses++;
  }
  const summary = {
    ramsey_mrad: first.ar,
    tagged_mrad: first.at,
    difference_mrad: first.difference,
    ramsey_hz: first.slopes[0],
    tagged_hz: first.slopes[1],
    lower_gain_mrad: first.lower,
    projection_se_mrad: d.plans[2].se,
    passes,
    total_shots: 8 * p.shots,
  };
  if (s.repeats > 1)
    Object.assign(summary, {
      ramsey_sd_mrad: sd(reps.map((v) => v[0])),
      tagged_sd_mrad: sd(reps.map((v) => v[1])),
      paired_sd_mrad: sd(reps.map((v) => v[2])),
      null_passes: nullPasses,
    });
  const rows = d.cells.map((c, k) => [
    waits[k],
    (c.probs[0] - c.probs[1]) * c.factors[0],
    c.errors[0],
    (c.probs[2] - c.probs[3]) * c.factors[1],
    c.errors[1],
    first.r[k],
    first.t[k],
  ]);
  return {
    columns: [
      'wait_us',
      'ramsey_model_mrad',
      'ramsey_se_mrad',
      'tagged_model_mrad',
      'tagged_se_mrad',
      'synthetic_ramsey_mrad',
      'synthetic_tagged_mrad',
    ],
    rows,
    summary,
    count_columns: [
      'cycle',
      'slot',
      'wait_us',
      'injected_drift_hz',
      'n_plus_or_i',
      'n_minus_or_x',
      'ramsey_plus_bright',
      'ramsey_minus_bright',
      'tag_i_bright',
      'tag_x_bright',
      'ramsey_gain_mrad',
      'tagged_gain_mrad',
    ],
    counts: first.counts,
    repeat_columns: ['ramsey_mrad', 'tagged_mrad', 'paired_mrad', 'lower_gain_mrad'],
    reps,
  };
}
