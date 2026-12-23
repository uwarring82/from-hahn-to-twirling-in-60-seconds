// MIT. Run with node --test test_browser_simulator.mjs (Node 22.7+).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { comparePredictions } from './simulator/replay.js';
import { MODEL, MODEL_VERSION, DEFAULT, simulate, vectors, readRecord, csv } from './simulator/model.js';

import { samplePilot } from './simulator/sampling.js';
function replay(run) {
  return run.mode === 'sampled'
    ? samplePilot(run.settings, run.sampling)
    : simulate(run.mode, run.settings, run.control);
}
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

test('Group I follows the Gaussian Ramsey envelope at both teaching settings', () => {
  for (const jitter_hz of [100, 600]) {
    const p = { ...DEFAULT, jitter_hz };
    const sigma = 2 * Math.PI * jitter_hz * p.wait_us * 1e-6;
    const envelope = (p.contrast_pct / 100) * Math.exp(-0.5 * sigma ** 2);
    const { rows } = simulate('sweep', p);
    for (const row of rows) close(Math.hypot(row[7], row[8]), envelope, 1e-12);
  }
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

test('archives retain provenance and report numerical drift on replay', (t) => {
  const dir = new URL('./runs/', import.meta.url);
  for (const filename of readdirSync(dir).filter((n) => n.endsWith('.json') && n !== 'catalog.json')) {
    const stored = JSON.parse(file('./runs/' + filename)),
      run = readRecord(stored);
    const result = replay(run);
    assert.equal(run.model_revision, stored.model_revision);
    assert.deepEqual(run.summary, stored.summary);
    const drift = comparePredictions(run, result);
    assert.ok(drift.compared > 0);
    t.diagnostic(filename + ' ' + JSON.stringify(drift.maxima.map(({ unit, delta }) => [unit, delta])));
    const full = {
      ...run,
      model_version: MODEL_VERSION,
      model_revision: MODEL,
      summary: result.summary,
      results: { columns: result.columns, rows: result.rows },
    };
    const restored = readRecord(full);
    assert.deepEqual(replay(restored).rows, result.rows);
  }
});
test('legacy inputs migrate without mutating the source; differences include archived rows', () => {
  const saved = JSON.parse(file('./runs/reference-sweep.json'));
  saved.model_revision = 'f'.repeat(40);
  const old = structuredClone(saved);
  const run = readRecord(saved);
  assert.equal(run.model_version, '1.0.0');
  assert.equal(run.settings.history_mrad, 0);
  assert.deepEqual(saved, old);
  const result = simulate(run.mode, run.settings, run.control);
  const testRun = {
    ...saved,
    note: 'test at τ = 150 µs',
    summary: { ...saved.summary, echo_x: 0.2, retired: 1 },
    results: {
      columns: ['detuning_hz', 'branch_i_y'],
      rows: [
        [result.rows[50][0], 5],
        [-123, 19],
      ],
    },
  };
  const migrated = readRecord(testRun);
  assert.equal(migrated.note, testRun.note);
  const diff = comparePredictions(migrated, result);
  const largest = diff.maxima.find((m) => m.unit === 'dimensionless');
  close(largest.delta, 5 - result.rows[50][8]);
  assert.equal(largest.stored, 5);
  assert.match(largest.field, /branch_i_y at detuning_hz = 1250/);
  assert.equal(diff.unmatched, 1 + 1 + 101 * 12 - 1);
  assert.equal(comparePredictions(run, result).hasRows, false);
  assert.equal(migrated.model_revision, 'f'.repeat(40));
});

test('invalid input, incompatible records and unobservable calibrations fail explicitly', () => {
  const run = JSON.parse(file('./runs/reference-sweep.json'));
  for (const bad of [
    { format: 'other' },
    { model_revision: 'other' },
    { name: '' },
    { note: 'x'.repeat(401) },
    { model_version: '2.0.0' },
    { model_version: '1.1.0' }, // new model records must supply their history settings
    { summary: { echo_x: null } },
    { results: { columns: ['wait_us', 'y'], rows: [[2, 'x']] } },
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

test('finite RF pulses and nonzero guard times match Python on all three sequences', () => {
  const v = vectors(637.25, {
    ...DEFAULT,
    wait_us: 320,
    history_mrad: 20,
    history_tau_us: 150,
    gap_us: 5,
    mirror_mrad: 13,
    analysis_mrad: -8,
    analysis_i_mrad: 26,
    closing: -1,
  });
  const expected = [
    0.9489299846544812, 0.036775719907245985, -0.025229761506489746, 0.2153260546387695,
    0.9045201151265313, 0, 0.27033100758414597, -0.8920938184220338, -0.0015763484410756846,
  ];
  [...v.echo, ...v.i, ...v.x].forEach((value, i) => close(value, expected[i]));
});

test('synthetic archives require an explicit origin and seed and compare stored count tables', () => {
  const data = JSON.parse(file('./runs/synthetic-projection-budget.json'));
  for (const change of [
    { data_kind: 'ion data' },
    { sampling: { ...data.sampling, seed: null } },
    { mode: 'waits' },
    { sampler: 'unknown' },
  ])
    assert.throws(() => readRecord({ ...data, ...change }));
  const single = { ...data, sampling: { ...data.sampling, repeats: 1 } };
  const out = replay(single);
  single.summary = out.summary;
  single.synthetic_data = {
    counts: structuredClone(out.counts),
    reps: out.reps,
    count_columns: out.count_columns,
    repeat_columns: out.repeat_columns,
  };
  single.synthetic_data.counts[0][6] += 10;
  const drift = comparePredictions(readRecord(single), out);
  assert.equal(drift.maxima.find((m) => m.unit === 'counts').delta, 10);
});
