// MIT. MODEL identifies the commit containing the reference physics and its tests.
import { validateSnapshot } from './replay.js';
import { SAMPLER, validateSampling } from './sampling-config.js';
export const SAMPLER_REVISION = 'ad1640a35f57932384bb524d15c035746c27d568';
export const MODEL = 'd5687bc696ece4427b8520e9df3637c62040f229';
export const MODEL_VERSION = '1.1.0';
export const FORMAT = 'hahn-twirl/run-v1';
export const MODES = {
  sweep: 'Detuning sweep',
  waits: 'Wait scan',
  phases: 'Phase controls',
  sampled: 'Synthetic pilot',
};
export const VIEWS = ['Y', 'X', 'contrast'];
const TAU = 2 * Math.PI;
export const DEFAULT = Object.freeze({
  wait_us: 200,
  rabi_khz: 50,
  area_error_pct: 1,
  jitter_hz: 100,
  contrast_pct: 95,
  shots: 2000,
  closing: 1,
  analysis_mrad: 0,
  mirror_mrad: 0,
  analysis_i_mrad: 0,
  history_mrad: 0,
  history_tau_us: 100,
  gap_us: 0,
  detuning_hz: 0,
});
// v1 records written before phase-history controls used these implicit values.
const HISTORY_DEFAULTS = {
  analysis_i_mrad: DEFAULT.analysis_i_mrad,
  history_mrad: DEFAULT.history_mrad,
  history_tau_us: DEFAULT.history_tau_us,
  gap_us: DEFAULT.gap_us,
};
export const LIMITS = {
  wait_us: [0.1, 1e6],
  rabi_khz: [0.001, 1e6],
  area_error_pct: [-100, 1000],
  jitter_hz: [0, 1e6],
  contrast_pct: [0, 100],
  shots: [2, 1e9],
  analysis_mrad: [-10000, 10000],
  mirror_mrad: [-10000, 10000],
  analysis_i_mrad: [-10000, 10000],
  history_mrad: [-10000, 10000],
  history_tau_us: [0.001, 1e6],
  gap_us: [0, 1e6],
  detuning_hz: [-1e6, 1e6],
};
// Positive abscissae and weights for N(0,1), from numpy.hermgauss(24).
const QUADRATURE = [
  [0.3173700966294523, 0.2408701155466404],
  [0.9534219229321093, 0.16145951286700005],
  [1.5934804298164202, 0.07206936401717834],
  [2.2404678516917524, 0.021126344408967542],
  [2.897728643223314, 0.00397660892918131],
  [3.569306764073561, 0.0004647187187793954],
  [4.260383605019905, 3.209500565274598e-5],
  [4.978041374639121, 1.2176597454425857e-6],
  [5.732747175251201, 2.2674616734806468e-8],
  [6.541675005098636, 1.7186649279648535e-10],
  [7.437890666021663, 3.7149741527623973e-13],
  [8.507803519195258, 9.390193689041912e-17],
];

export function validate(p) {
  for (const [k, [lo, hi]] of Object.entries(LIMITS)) {
    if (!Number.isFinite(p[k]) || p[k] < lo || p[k] > hi) throw Error(`Invalid setting: ${k}.`);
  }
  if (!Number.isInteger(p.shots) || ![1, -1].includes(p.closing))
    throw Error('Invalid shot count or closing pulse.');
}

function precess([x, y, z], angle) {
  const c = Math.cos(angle),
    s = Math.sin(angle);
  return [c * x - s * y, s * x + c * y, z];
}

function pulse(v, drive, offset, phase, duration) {
  const norm = Math.hypot(drive, offset);
  if (!norm) return v;
  const ax = (drive * Math.cos(phase)) / norm,
    ay = (drive * Math.sin(phase)) / norm,
    az = offset / norm;
  const angle = TAU * norm * duration,
    c = Math.cos(angle),
    s = Math.sin(angle);
  const [x, y, z] = v,
    along = (ax * x + ay * y + az * z) * (1 - c);
  return [
    x * c + (ay * z - az * y) * s + ax * along,
    y * c + (az * x - ax * z) * s + ay * along,
    z * c + (ax * y - ay * x) * s + az * along,
  ];
}

// Order agrees with the repository CSV. Vectors are visibility-scaled expectations.
export function vectors(f, p) {
  const t = p.wait_us * 1e-6,
    rabi = p.rabi_khz * 1000;
  const drive = rabi * (1 + p.area_error_pct / 100),
    duration = 0.5 / rabi;
  const mean = Array.from({ length: 3 }, () => [0, 0, 0]);
  // The settled preparation defines zero physical azimuth. A positive
  // analyser-axis error subtracts from the measured spin angle.
  const h = (offUs) => (p.history_mrad / 1000) * Math.exp(-offUs / p.history_tau_us);
  const gap = h(p.gap_us),
    half = h(p.wait_us / 2);
  const openEcho = h(p.gap_us + p.wait_us / 2),
    betweenX = h(p.wait_us);
  const mirror = p.mirror_mrad / 1000,
    analysis = p.analysis_mrad / 1000;
  const terminalI = analysis + p.analysis_i_mrad / 1000 - h(p.wait_us + 2 * p.gap_us);
  function sample(offset, weight) {
    const phi = TAU * offset * t,
      guard = TAU * offset * p.gap_us * 1e-6;
    const start = [1, 0, 0];
    const open = (v, phase) => pulse(v, drive, offset, phase, duration);
    const close = (v, phase) => pulse(v, p.closing * drive, offset, mirror + phase, duration);
    const i = precess(start, phi + 2 * guard);
    const x = precess(close(precess(open(precess(start, guard), gap), phi), betweenX), guard);
    const echo = precess(
      close(precess(open(precess(start, guard + phi / 2), openEcho), phi / 2), half),
      guard,
    );
    [echo, i, x].forEach((v, m) =>
      v.forEach((value, k) => {
        mean[m][k] += weight * value;
      }),
    );
  }
  if (p.jitter_hz === 0) sample(f, 1);
  else
    for (const [node, weight] of QUADRATURE) {
      sample(f - node * p.jitter_hz, weight);
      sample(f + node * p.jitter_hz, weight);
    }
  const [echo, i, x] = mean.map((v, index) =>
    precess(v, index === 1 ? terminalI : analysis - gap).map((a) => (a * p.contrast_pct) / 100),
  );
  return { echo, pooled: i.map((a, k) => (a + x[k]) / 2), i, x };
}

function signed(v, shots) {
  const ni = Math.floor(shots / 2),
    nx = shots - ni;
  const variance = (y) => Math.max(0, 1 - y * y) / 4;
  return {
    ramsey: v.i[1],
    tagged: (v.i[1] - v.x[1]) / 2,
    ramseySE: Math.sqrt(variance(v.i[1]) * (1 / ni + 1 / nx)),
    taggedSE: Math.sqrt(variance(v.i[1]) / ni + variance(v.x[1]) / nx),
  };
}

function slopes(p) {
  const ref = { ...p, analysis_mrad: 0, analysis_i_mrad: 0, mirror_mrad: 0 };
  const pos = signed(vectors(1, ref), p.shots),
    neg = signed(vectors(-1, ref), p.shots);
  const result = [(pos.ramsey - neg.ramsey) / 2, (pos.tagged - neg.tagged) / 2];
  if (result.some((s) => Math.abs(s) < 1e-12))
    throw Error(
      'The calibrated fringe slope is zero. Increase contrast or reduce jitter before estimating bias.',
    );
  return result;
}

export function fitLine(x, y, se) {
  const w = se.map((s) => 1 / s ** 2),
    sum = (a) => a.reduce((v, n) => v + n, 0);
  const total = sum(w),
    avg = (a) => sum(a.map((v, i) => v * w[i])) / total;
  const xm = avg(x),
    ym = avg(y);
  const spread = sum(x.map((v, i) => w[i] * (v - xm) ** 2));
  if (!(spread > 0) || !Number.isFinite(spread))
    throw Error('This fit needs finite, nonzero uncertainties at distinct settings.');
  const slope = sum(x.map((v, i) => w[i] * (v - xm) * (y[i] - ym))) / spread;
  return {
    intercept: ym - slope * xm,
    slope,
    intercept_se: Math.sqrt(1 / total + (xm * xm) / spread),
    slope_se: 1 / Math.sqrt(spread),
  };
}

export function simulate(mode, p, control = 'analysis_mrad') {
  validate(p);
  if (mode === 'sampled') throw Error('Use the seeded count sampler for synthetic pilots.');
  if (!Object.hasOwn(MODES, mode) || !['analysis_mrad', 'mirror_mrad'].includes(control))
    throw Error('Unknown experiment or phase control.');
  if (mode === 'sweep') {
    const nominal = 250000 / p.wait_us;
    const columns = [
      'detuning_hz',
      ...['echo', 'twirl', 'branch_i', 'branch_x'].flatMap((m) =>
        ['x', 'y', 'z'].map((k) => m + '_' + k),
      ),
    ];
    const rows = Array.from({ length: 101 }, (_, j) => {
      const f = (j * nominal) / 50,
        v = vectors(f, p);
      return [f, ...v.echo, ...v.pooled, ...v.i, ...v.x];
    });
    const v = vectors(nominal, p),
      d = signed(v, p.shots);
    return {
      columns,
      rows,
      summary: {
        nominal_hz: nominal,
        tagged_difference: d.tagged,
        tagged_se: d.taggedSE,
        echo_x: v.echo[0],
        pooled_contrast: Math.hypot(...v.pooled.slice(0, 2)),
      },
    };
  }
  const waits = mode === 'waits',
    steps = waits ? [100, 200, 400, 800] : [-50, -25, 0, 25, 50];
  const rows = steps.map((step) => {
    const q = waits ? { ...p, wait_us: step } : { ...p, [control]: p[control] + step };
    const [sr, st] = slopes(q),
      y = signed(vectors(q.detuning_hz, q), q.shots);
    const factor = waits ? TAU * q.wait_us * 1e-3 : 1; // Hz to mrad for the wait scan
    return [
      step,
      (y.ramsey / sr) * factor,
      (y.ramseySE / Math.abs(sr)) * factor,
      (y.tagged / st) * factor,
      (y.taggedSE / Math.abs(st)) * factor,
    ];
  });
  const units = waits ? 'mrad' : 'hz';
  const columns = [
    waits ? 'wait_us' : 'phase_step_mrad',
    'ramsey_' + units,
    'ramsey_se_' + units,
    'tagged_' + units,
    'tagged_se_' + units,
  ];
  // Fit phase in radians vs 2πT to give Hz; fit frequency vs radians to give Hz/rad.
  const x = steps.map((a) => (waits ? TAU * a * 1e-6 : a / 1000));
  const scale = waits ? 0.001 : 1;
  const fit = (y, se) =>
    fitLine(
      x,
      y.map((v) => v * scale),
      se.map((v) => v * scale),
    );
  const ramsey = fit(
    rows.map((r) => r[1]),
    rows.map((r) => r[2]),
  );
  const tagged = fit(
    rows.map((r) => r[3]),
    rows.map((r) => r[4]),
  );
  const difference = fit(
    rows.map((r) => r[3] - r[1]),
    rows.map((r) => Math.hypot(r[2], r[4])),
  );
  return {
    columns,
    rows,
    summary: { ramsey, tagged, difference, total_shots: 2 * steps.length * p.shots },
  };
}

export function readRecord(data) {
  if (!data || data.format !== FORMAT)
    throw Error('Unsupported run format. Choose a Hahn & Twirl v1 JSON.');
  if (typeof data.model_revision !== 'string' || !/^[a-f0-9]{40}$/i.test(data.model_revision))
    throw Error('The recorded model commit is invalid.');
  const version = data.model_version === undefined ? '1.0.0' : data.model_version;
  if (typeof version !== 'string' || !/^1\.\d+\.\d+$/.test(version))
    throw Error('The lab supports model versions in the 1.x family.');
  if (data.note !== undefined && (typeof data.note !== 'string' || data.note.length > 400))
    throw Error('A run note may contain up to 400 characters.');
  if (
    !Object.hasOwn(MODES, data.mode) ||
    !VIEWS.includes(data.view) ||
    !['analysis_mrad', 'mirror_mrad'].includes(data.control)
  )
    throw Error('Unknown run configuration.');
  if (typeof data.name !== 'string' || !data.name.trim() || data.name.length > 80)
    throw Error('A run name must contain 1–80 characters.');
  if (typeof data.saved_at !== 'string' || !Number.isFinite(Date.parse(data.saved_at)))
    throw Error('The run date is invalid.');
  if (!data.settings || Object.keys(data.settings).some((key) => !Object.hasOwn(DEFAULT, key)))
    throw Error('This run contains missing or unrecognised settings.');
  const inputs = { ...(version === '1.0.0' ? HISTORY_DEFAULTS : {}), ...data.settings };
  const settings = Object.fromEntries(Object.keys(DEFAULT).map((k) => [k, inputs[k]]));
  validate(settings);
  if (data.mode === 'sampled') {
    if (
      data.data_kind !== 'synthetic' ||
      data.sampler !== SAMPLER ||
      typeof data.sampler_revision !== 'string' ||
      !/^[a-f0-9]{40}$/.test(data.sampler_revision)
    )
      throw Error('A synthetic run needs an explicit synthetic label and a supported sampler.');
    validateSampling(data.sampling, settings.shots);
  } else if (
    data.sampling !== undefined ||
    data.synthetic_data !== undefined ||
    data.data_kind === 'synthetic'
  ) {
    throw Error('Synthetic counts require the synthetic pilot mode.');
  }
  validateSnapshot(data);
  return {
    format: FORMAT,
    ...(data.mode === 'sampled'
      ? {
          data_kind: data.data_kind,
          sampler: data.sampler,
          sampler_revision: data.sampler_revision,
          sampling: data.sampling,
          ...(data.synthetic_data ? { synthetic_data: data.synthetic_data } : {}),
        }
      : {}),
    model_revision: data.model_revision,
    model_version: version,
    note: data.note ?? '',
    summary: data.summary,
    ...(data.results === undefined ? {} : { results: data.results }),
    name: data.name.trim(),
    saved_at: data.saved_at,
    mode: data.mode,
    view: data.view,
    control: data.control,
    settings,
  };
}

export function csv(result) {
  return [result.columns.join(','), ...result.rows.map((row) => row.join(','))].join('\n') + '\n';
}
