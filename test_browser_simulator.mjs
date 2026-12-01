// MIT. Run with node --test test_browser_simulator.mjs (Node 22.7+).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { DEFAULT, simulate, vectors, readRecord, csv } from './simulator/model.js';

function close(value, expected, tolerance = 1e-10) {
  assert.ok(Math.abs(value - expected) <= tolerance, `${value} differs from ${expected}`);
}
const file = (path) => readFileSync(new URL(path, import.meta.url), 'utf8');

test('all 101 detunings and 12 spin components match the published Python CSV', () => {
  const result = simulate('sweep', DEFAULT);
  const [header, ...reference] = file('./echo_twirl.csv').trim().split('\n');
  assert.equal(result.columns.join(','), header);
  assert.equal(result.rows.length, reference.length);
  reference.forEach((line, i) =>
    line.split(',').forEach((value, k) => close(result.rows[i][k], Number(value), 5.01e-7)),
  );
  close(result.summary.tagged_difference, 0.940940431611873);
  close(result.summary.tagged_se, 0.00757062024431654);
  assert.equal(csv(result).trim().split('\n').length, 102);
});

test('both drive signs, finite pulses, asymmetric shots and nonzero phases follow Python', () => {
  const p = {
    ...DEFAULT,
    wait_us: 320,
    rabi_khz: 71,
    area_error_pct: -3,
    jitter_hz: 47,
    shots: 1001,
    contrast_pct: 87,
    analysis_mrad: 31,
    mirror_mrad: -17,
    closing: -1,
    detuning_hz: 9,
  };
  const v = vectors(637.25, p);
  const expected = [
    0.8663949098145602, 0.00202350108724086, -0.07894929527739747, 0.23215899703028825,
    0.00592299044190303, -0.04928282452671564, 0.2214323173427015, 0.8373402180267546, 0,
    0.242885676717875, -0.8254942371429486, -0.09856564905343128,
  ];
  [...v.echo, ...v.pooled, ...v.i, ...v.x].forEach((n, i) => close(n, expected[i]));
  const row = simulate('waits', p).rows[2];
  [400, 53.59383, 36.54502, 39.61474, 36.66169].forEach((n, i) => close(row[i], n, 0.00001));
});

test('wait fits recover the shared detuning and opposite intercepts', () => {
  const res = simulate('waits', {
    ...DEFAULT,
    shots: 125000,
    analysis_mrad: 20,
    mirror_mrad: 20,
    detuning_hz: 2,
  });
  close(res.summary.ramsey.intercept, 0.02, 5e-6);
  close(res.summary.tagged.intercept, -0.02, 5e-6);
  close(res.summary.tagged.slope, 2, 0.003);
  close(res.summary.difference.intercept_se, 0.0037, 5e-6);
  assert.equal(res.summary.total_shots, 1e6);
});

test('five-point terminal and mirror calibrations reproduce both fitted gains', () => {
  const p = { ...DEFAULT, shots: 100000 };
  for (const [control, expected] of [
    ['analysis_mrad', [795.49, -0.01]],
    ['mirror_mrad', [0, -795.06]],
  ]) {
    const res = simulate('phases', p, control);
    close(res.summary.ramsey.slope, expected[0], 0.01);
    close(res.summary.tagged.slope, expected[1], 0.01);
    close(res.summary.tagged.slope_se, 33.75, 0.05);
    assert.deepEqual(
      res.rows.map((r) => r[0]),
      [-50, -25, 0, 25, 50],
    );
  }
});

test('compact archive and personal snapshots reproduce identical rows after reopening', () => {
  const dir = new URL('./runs/', import.meta.url);
  for (const filename of readdirSync(dir).filter((n) => n.endsWith('.json') && n !== 'catalog.json')) {
    const stored = JSON.parse(file('./runs/' + filename)),
      run = readRecord(stored);
    const result = simulate(run.mode, run.settings, run.control);
    // Compare with a tolerance so runs from other JS engines can join the collection.
    function sameNumbers(a, b) {
      if (typeof b === 'number') return close(a, b, 1e-8 * Math.max(1, Math.abs(b)));
      for (const key of Object.keys(b)) sameNumbers(a[key], b[key]);
    }
    sameNumbers(stored.summary, result.summary);
    const full = JSON.parse(JSON.stringify({ ...run, summary: result.summary, results: result }));
    const restored = readRecord(full);
    assert.deepEqual(simulate(restored.mode, restored.settings, restored.control).rows, result.rows);
  }
});
test('invalid input, incompatible records and unobservable calibrations fail explicitly', () => {
  const run = JSON.parse(file('./runs/reference-sweep.json'));
  for (const bad of [
    { format: 'other' },
    { model_revision: 'other' },
    { name: '' },
    { settings: { ...DEFAULT, shots: 1.5 } },
  ])
    assert.throws(() => readRecord({ ...run, ...bad }));
  assert.throws(() => simulate('sweep', { ...DEFAULT, jitter_hz: -1 }));
  assert.throws(() => simulate('waits', { ...DEFAULT, contrast_pct: 0 }), /zero/);
  const zero = simulate('sweep', { ...DEFAULT, jitter_hz: 0, area_error_pct: -100, contrast_pct: 0 });
  assert.equal(zero.summary.tagged_difference, 0);
});

test('independent terminals and RF recovery follow the Python pilot', () => {
  for (const [i, x, hz] of [
    [20, 20, -0.00013],
    [20, 0, 7.96325],
    [0, 20, -7.96338],
    [40, 0, 15.92332],
  ]) {
    const p = { ...DEFAULT, analysis_mrad: x, analysis_i_mrad: i - x };
    close(simulate('phases', p).rows[2][3], hz, 1e-5);
  }
  const p = { ...DEFAULT, shots: 125000, history_mrad: 20, history_tau_us: 150, gap_us: 5 };
  const { summary, rows } = simulate('waits', p);
  close(rows[0][1], -8.733, 0.001);
  close(rows[3][3], 28.961, 0.001);
  close(summary.ramsey.slope, 1.86, 0.001);
  close(summary.tagged.slope, 3.115, 0.001);
  close(summary.difference.intercept * 1000, 23.397, 0.001);
});
