import test from 'node:test';
import assert from 'node:assert/strict';
import { DEFAULT, simulate } from './simulator/model.js';
import {
  SAMPLE_DEFAULT,
  calibrationRates,
  parseHistogram,
  validateSampling,
} from './simulator/sampling-config.js';
import { analyseCounts, binomial, lowerGain, random, samplePilot } from './simulator/sampling.js';

const p = { ...DEFAULT, shots: 125000 };
const run = (cfg = {}, params = {}) => samplePilot({ ...p, ...params }, { ...SAMPLE_DEFAULT, ...cfg });
const near = (x, y, tol) => assert.ok(Math.abs(x - y) < tol, x + ' vs ' + y);

test('seeded integer draws preserve both binomial moments and the limiting outcomes', () => {
  const u = random(138);
  for (const [n, pr] of [
    [3, 0.3],
    [6001, 0.88],
    [1000000000, 1e-8],
    [125000, 0.5],
  ]) {
    let a = 0,
      b = 0;
    const trials = 12000,
      variance = n * pr * (1 - pr);
    for (let i = 0; i < trials; i++) {
      const k = binomial(n, pr, u);
      assert.ok(Number.isInteger(k) && k >= 0 && k <= n);
      a += k - n * pr;
      b += (k - n * pr) ** 2;
    }
    near(a / trials, 0, 4 * Math.sqrt(variance / trials));
    near(b / trials, variance, 0.05 * variance);
  }
  assert.equal(binomial(19, 0, u), 0);
  assert.equal(binomial(19, 1, u), 19);
});

test('one shot record conserves all counts; replay and the first repeated experiment agree', () => {
  const first = run({}, { shots: 101 }),
    batch = run({ repeats: 1000 }, { shots: 101 });
  assert.deepEqual(first, run({}, { shots: 101 }));
  assert.deepEqual(first.counts, batch.counts);
  assert.notDeepEqual(first.counts, run({ seed: 82 }, { shots: 101 }).counts);
  for (const wait of [100, 200, 400, 800]) {
    const rows = first.counts.filter((r) => r[2] === wait);
    assert.equal(
      rows.reduce((n, r) => n + r[4] + r[5], 0),
      101,
    );
    for (const row of rows)
      row.slice(6, 10).forEach((n, j) => assert.ok(n >= 0 && n <= row[4 + (j % 2)]));
  }
});

test('nominal means and projection errors reproduce the existing pilot including RF history', () => {
  for (const settings of [p, { ...p, history_mrad: 20, history_tau_us: 150, gap_us: 5 }]) {
    const forecast = simulate('waits', settings),
      sampled = run({}, settings);
    sampled.rows.forEach((r, j) => r.slice(0, 5).forEach((v, k) => near(v, forecast.rows[j][k], 1e-9)));
    near(sampled.summary.projection_se_mrad, 1000 * forecast.summary.difference.intercept_se, 1e-9);
  }
});

test('empirical threshold tails, shared contrast loss and branch-dependent bias', () => {
  // Artificial histogram solely for testing the threshold convention and exact bias.
  const bins = parseHistogram('photons,bright,dark,x_bright,x_dark\n0,2,98,2,100\n1,98,2,98,0');
  const calibration = { threshold: 1, source: 'artificial unit test', bins };
  assert.deepEqual(calibrationRates(calibration), [
    [0.02, 0.02],
    [0.02, 0],
  ]);
  const row = run({ calibration }).rows[1],
    ideal = run().rows[1];
  near(row[1], 0, 1e-10);
  near(row[3] / (2 * Math.PI * 0.2), 8.45 / 0.97, 0.01);
  const shared = run({ calibration: { ...calibration, bins: bins.map((r) => r.slice(0, 3)) } }).rows[1];
  near(shared[3], 0, 1e-10);
  assert.ok(shared[4] > ideal[4]);
  assert.throws(() =>
    validateSampling({ ...SAMPLE_DEFAULT, calibration: { ...calibration, bins: [[0, 0, 1]] } }, 2000),
  );
});

test('confidence-region projection includes the absolute-value cusp and correlation', () => {
  for (const [x, y, a, b, c] of [
    [0, 0, 4, 9, 4],
    [12, -1, 7, 3, -2],
    [-2, 5, 4, 5, 0],
    [1, 1, 1, 1, 1],
  ]) {
    const boundary = Array.from({ length: 30000 }, (_, i) => {
      const phi = (i / 30000) * 2 * Math.PI;
      return (
        Math.abs(x + Math.sqrt(a) * Math.cos(phi)) -
        Math.abs(y + (c / Math.sqrt(a)) * Math.cos(phi) + Math.sqrt(b - (c * c) / a) * Math.sin(phi))
      );
    });
    near(lowerGain(x, y, a, b, c, 1), Math.min(...boundary), 0.001);
  }
});

test('ensemble spread follows the forecast, paired drift is suppressed, and a real bias can pass', () => {
  const opts = { repeats: 1000, seed: 38291 };
  const clean = run(opts),
    noisy = run({ ...opts, drift_hz: 20 });
  near(clean.summary.paired_sd_mrad, 3.7022, 0.35);
  assert.ok(noisy.summary.ramsey_sd_mrad > 2 * clean.summary.ramsey_sd_mrad);
  assert.ok(noisy.summary.tagged_sd_mrad > 2 * clean.summary.tagged_sd_mrad);
  near(noisy.summary.paired_sd_mrad, 3.7022, 0.4);
  assert.ok(clean.summary.null_passes < 50);
  assert.ok(run(opts, { analysis_mrad: 55 }).summary.passes > 950);
});

test('exported counts and conversion gains refit without knowledge of the injected offsets', () => {
  const output = run({ drift_hz: 25, gain_se_pct: 1 }, { history_mrad: 12, gap_us: 4 });
  const counts = structuredClone(output.counts);
  for (const row of counts) row[3] = 12345;
  const fit = analyseCounts(counts, 0.01);
  assert.equal(fit.difference, output.summary.difference_mrad);
  assert.equal(fit.lower, output.summary.lower_gain_mrad);
});
