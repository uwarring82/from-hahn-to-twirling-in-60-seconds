import {
  DEFAULT,
  LIMITS,
  MODES,
  FORMAT,
  MODEL,
  MODEL_VERSION,
  SAMPLER_REVISION,
  readRecord,
  simulate,
  csv,
} from './model.js';
import { comparePredictions } from './replay.js';
import { SAMPLER } from './sampling-config.js';
import { readSampling, setSampling, samplingReport, syntheticCsv } from './sampling-ui.js';
import { paintChart } from './chart.js';
import { setupProbe, updateProbe, resetProbe, shotNoise } from './probe.js';

const $ = (id) => document.getElementById(id);
const REPO = 'https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds';
const starters = [
  'reference-sweep.json',
  'one-shift-budget.json',
  'mirror-mismatch.json',
  'rf-history-example.json',
  'synthetic-projection-budget.json',
  'synthetic-paired-drift.json',
];
const help = {
  sampled: 'Draw binary single-ion outcomes at four waits. Both methods share each block detuning.',
  sweep:
    'Detuning sets how far the drive is from resonance. The scan covers 101 offsets from zero to half a turn.',
  waits: 'Compare 100, 200, 400 and 800 µs waits near mid-fringe.',
  phases: 'Step the selected phase from −50 to +50 mrad around its setting.',
};
const titles = {
  sampled: 'Synthetic counts over the predicted fringe',
  sweep: 'Detuning response',
  waits: 'Phase across waiting times',
  phases: 'Phase injection response',
};
const question = $('question').textContent;
const skip = document.querySelector('.skip');
const alternateJitter = (hz) => (hz === 600 ? DEFAULT.jitter_hz : 600);
let probe;
const requestedRun = new URL(location.href).searchParams.get('run');
let openedSource = null;
let current,
  result,
  dirty = false,
  idSuffix = '',
  loadSequence = 0;
let activeWorker;
function cancelCalculation() {
  if (activeWorker) {
    const { worker, reject } = activeWorker;
    activeWorker = null;
    worker.terminate();
    reject(Error('Superseded run.'));
  }
}
function calculate(mode, settings, control, sampling) {
  if (mode !== 'sampled') return simulate(mode, settings, control);
  $('status').textContent = 'Drawing synthetic counts and fitting paired cycles…';
  return new Promise((resolve, reject) => {
    const worker = new Worker(new URL('./sampling-worker.js', import.meta.url), { type: 'module' });
    activeWorker = { worker, reject };
    worker.onmessage = ({ data }) => {
      worker.terminate();
      activeWorker = null;
      if (data.error) reject(Error(data.error));
      else resolve(data.result);
    };
    worker.onerror = (e) => {
      worker.terminate();
      activeWorker = null;
      reject(Error(e.message || 'Synthetic sampler could not start.'));
    };
    worker.postMessage({ settings, sampling });
  });
}
function runLocation(filename) {
  const url = new URL(location.href);
  if (filename) url.searchParams.set('run', filename);
  else url.searchParams.delete('run');
  history.replaceState(null, '', url);
}
function validFilename(name) {
  return (
    typeof name === 'string' &&
    /^[a-zA-Z0-9][a-zA-Z0-9._ -]*\.json$/.test(name) &&
    name !== 'catalog.json'
  );
}
const element = (tag, txt) => {
  const el = document.createElement(tag);
  el.textContent = txt;
  return el;
};
function message(id, text) {
  $(id).textContent = text;
  $(id).hidden = !text;
}
function suffix() {
  return crypto.randomUUID().slice(0, 8);
}
function setValues(p) {
  for (const k of Object.keys(DEFAULT)) $(k).value = p[k];
}
function formSettings() {
  const p = {};
  for (const k of Object.keys(DEFAULT)) {
    const input = $(k),
      value = input.value.trim() === '' ? NaN : Number(input.value);
    const bounds = LIMITS[k];
    const valid = Number.isFinite(value) && (!bounds || (value >= bounds[0] && value <= bounds[1]));
    p[k] = input.disabled && !valid ? DEFAULT[k] : value;
  }
  return p;
}
function configure(mode) {
  const sampled = mode === 'sampled';
  $('sample-controls').hidden = !sampled;
  $('sample-controls').disabled = !sampled;
  $('visibility-label').textContent = sampled ? 'Pre-detection visibility' : 'Visibility';
  const wait = mode === 'waits' || sampled,
    sweep = mode === 'sweep';
  $('wait-field').hidden = wait;
  $('wait_us').disabled = wait;
  $('detuning-field').hidden = sweep;
  $('detuning_hz').disabled = sweep;
  $('control-field').hidden = mode !== 'phases';
  $('mode-help').textContent = help[mode];
  $('shots-label').textContent = sweep ? 'Shots per comparison' : 'Shots per cell';
}
function metric(label, value, unit = '') {
  const card = element('div', ''),
    caption = element('small', label),
    number = element('strong', value);
  card.append(caption, number, element('span', unit));
  card.lastChild.className = 'unit';
  return card;
}
function format(v, d = 3) {
  return Number(v).toLocaleString('en-US', {
    maximumFractionDigits: d,
    minimumFractionDigits: d,
    useGrouping: false,
  });
}
function metrics() {
  const s = result.summary;
  if (current.mode === 'sampled')
    return [
      metric('Sampled Ramsey intercept', format(s.ramsey_mrad, 2), 'mrad'),
      metric('Sampled tagged intercept', format(s.tagged_mrad, 2), 'mrad'),
      metric('Paired intercept', format(s.difference_mrad, 2), 'mrad'),
    ];
  if (current.mode === 'sweep')
    return [
      metric('Nominal ¼ turn', Number(s.nominal_hz.toPrecision(6)), 'Hz'),
      metric(
        'Tagged Y at ¼ turn',
        format(s.tagged_difference, 4),
        '± ' + format(s.tagged_se, 4) + ' (1 SE)',
      ),
      metric('Echo X at ¼ turn', format(s.echo_x, 4)),
    ];
  if (current.mode === 'waits')
    return [
      metric('Ramsey intercept', format(s.ramsey.intercept * 1000, 2), 'mrad'),
      metric('Tagged intercept', format(s.tagged.intercept * 1000, 2), 'mrad'),
      metric(
        'Tagged − Ramsey',
        format(s.difference.intercept * 1000, 2),
        '± ' + format(s.difference.intercept_se * 1000, 2) + ' mrad (1 SE)',
      ),
    ];
  return [
    metric('Ramsey slope', format(s.ramsey.slope, 2), 'Hz/rad'),
    metric('Tagged slope', format(s.tagged.slope, 2), 'Hz/rad'),
    metric('Total shots', s.total_shots.toLocaleString('en-US')),
  ];
}
function chart() {
  if (!result) return;
  paintChart($('chart'), $('legend'), current, result, probe, (index) => {
    $('probe-index').value = index;
    inspectPoint();
  });
}

function inspectPoint() {
  if (!result || current.mode !== 'sweep') return;
  probe = updateProbe(result);
  chart();
}

function displayMode(mode) {
  const sweep = mode === 'sweep';
  for (const id of ['experiment', 'reading', 'chart-help']) $(id).hidden = !sweep;
  $('question').textContent = sweep ? question : MODES[mode];
  document.title = $('question').textContent + ' · Hahn & Twirl';
  skip.href = sweep && result ? '#probe-title' : '#plot-title';
  skip.textContent = sweep && result ? 'Skip to spin readout' : 'Skip to results';
  $('prompt').hidden = !sweep;
  $('other-prompt').hidden = sweep;
  $('other-prompt').textContent = help[mode];
  if (sweep && result) {
    probe = updateProbe(result);
    const hz = current.settings.jitter_hz;
    $('jitter-value').textContent = hz + ' Hz';
    $('toggle-jitter').textContent = 'Try ' + alternateJitter(hz) + ' Hz at ¼ turn';
    shotNoise(result, current.settings);
  }
}
function render() {
  displayMode(current.mode);
  const sampled = current.mode === 'sampled';
  $('plot-kind').textContent = sampled
    ? 'Synthetic model output · seed ' + current.sampling.seed
    : 'Model prediction';
  $('sample-report').hidden = !sampled;
  if (sampled) samplingReport(current.sampling, result);
  $('plot-title').textContent = titles[current.mode];
  $('view-field').hidden = current.mode !== 'sweep';
  $('view').value = current.view;
  const settings = current.settings;
  const fit = result.summary;
  message(
    'wait-slopes',
    current.mode === 'waits'
      ? 'Fitted detuning (1 SE): Ramsey ' +
          format(fit.ramsey.slope, 2) +
          ' ± ' +
          format(fit.ramsey.slope_se, 2) +
          ' Hz · Tagged ' +
          format(fit.tagged.slope, 2) +
          ' ± ' +
          format(fit.tagged.slope_se, 2) +
          ' Hz.'
      : '',
  );
  $('budget-caption').hidden = !(
    current.mode === 'waits' &&
    [
      settings.analysis_mrad,
      settings.analysis_i_mrad,
      settings.mirror_mrad,
      settings.history_mrad,
      settings.detuning_hz,
    ].every((v) => v === 0)
  );
  chart();
  $('metrics').replaceChildren(...metrics());
  $('row-count').textContent = result.rows.length + ' rows';
  const header = document.createElement('thead'),
    tr = document.createElement('tr');
  result.columns.forEach((c) => tr.append(element('th', c)));
  header.append(tr);
  const body = document.createElement('tbody');
  result.rows.forEach((row) => {
    const tr = document.createElement('tr');
    row.forEach((n) => tr.append(element('td', Number(n.toPrecision(7)).toString())));
    body.append(tr);
  });
  $('readings').replaceChildren(header, body);
  const p = current.settings,
    maxWait = current.mode === 'waits' || sampled ? 800 : p.wait_us;
  const highJitter =
    2 * Math.PI * p.jitter_hz * ((maxWait + 2 * p.gap_us) * 1e-6 + 1 / (p.rabi_khz * 1000)) > 4;
  $('status').textContent = highJitter
    ? 'High jitter × duration. Check quadrature convergence before using these predictions.'
    : 'Run complete · 24-node jitter average';
  message('probe-warning', highJitter && current.mode === 'sweep' ? $('status').textContent : '');
  if (sampled) $('status').textContent += ' · Synthetic counts';
  if (
    (current.mode === 'waits' || sampled) &&
    2 * Math.PI * (Math.abs(p.detuning_hz) + (sampled ? 3 * current.sampling.drift_hz : 0)) * 800e-6 >
      0.3
  )
    $('status').textContent += ' The local phase fit is outside the small-angle regime.';
}
function markDirty(value) {
  dirty = value;
  $('pending').hidden = !value || !result;
  for (const id of ['json', 'csv', 'repo-save', 'view', 'counts-csv', 'reps-csv', 'toggle-jitter'])
    $(id).disabled = value;
  if (value) {
    $('status').textContent = 'Settings changed. Run to update the results.';
    message('save-status', '');
  }
}
async function runFromForm() {
  const ticket = ++loadSequence;
  cancelCalculation();
  markDirty(true);
  if (!$('parameters').reportValidity()) return;
  try {
    const mode = $('mode').value,
      p = formSettings(),
      control = $('control').value;
    const sampling = mode === 'sampled' ? readSampling() : undefined;
    const next = sampling ? await calculate(mode, p, control, sampling) : simulate(mode, p, control);
    if (ticket !== loadSequence) return;
    const name =
      mode === current?.mode && $('run-name').value.trim() ? $('run-name').value.trim() : MODES[mode];
    current = {
      format: FORMAT,
      model_revision: MODEL,
      model_version: MODEL_VERSION,
      ...(sampling ? { sampling } : {}),
      mode,
      view: $('view').value,
      control,
      settings: p,
      name,
      saved_at: new Date().toISOString(),
    };
    result = next;
    openedSource = null;
    $('replay').hidden = true;
    idSuffix = suffix();
    $('run-name').value = name;
    markDirty(false);
    render();
    runLocation(null);
  } catch (e) {
    if (ticket === loadSequence) $('status').textContent = e.message;
  }
}
async function openRecord(data, filename = null) {
  const next = readRecord(data);
  const ticket = ++loadSequence;
  cancelCalculation();
  markDirty(true);
  setSampling(next.sampling);
  openedSource = data;
  // Keep the displayed sweep and its cursor paired while a worker finishes.
  idSuffix = suffix();
  setValues(next.settings);
  $('mode').value = next.mode;
  $('control').value = next.control;
  $('view').value = next.view;
  configure(next.mode);
  $('run-name').value = next.name;
  $('run-note').value = next.note;
  $('replay').hidden = false;
  $('replay').open = true;
  $('replay-models').textContent =
    'Saved ' +
    next.saved_at.slice(0, 10) +
    ' with model ' +
    next.model_version +
    ' (' +
    next.model_revision.slice(0, 7) +
    '). Current model ' +
    MODEL_VERSION +
    ' (' +
    MODEL.slice(0, 7) +
    ').';
  if (next.sampling)
    $('replay-models').textContent +=
      ' Synthetic sampler ' +
      next.sampler +
      ' (' +
      next.sampler_revision.slice(0, 7) +
      '), current ' +
      SAMPLER_REVISION.slice(0, 7) +
      '.';
  $('replay-drift').replaceChildren();
  message('file-error', '');
  message('save-status', '');
  runLocation(filename);
  let computed;
  try {
    computed = await calculate(next.mode, next.settings, next.control, next.sampling);
    if (ticket !== loadSequence) return;
  } catch (e) {
    if (ticket !== loadSequence) return;
    current = next;
    result = undefined;
    message('probe-warning', '');
    displayMode(next.mode);
    $('experiment').hidden = true;
    $('reading').hidden = true;
    $('chart-help').hidden = true;
    $('sample-report').hidden = true;
    markDirty(true);
    $('plot-title').textContent = titles[next.mode];
    for (const id of ['chart', 'legend', 'metrics', 'readings']) $(id).replaceChildren();
    $('budget-caption').hidden = true;
    message('wait-slopes', '');
    $('row-count').textContent = '';
    $('status').textContent = 'Opened ' + next.name + '. ' + e.message;
    $('replay-status').textContent =
      'Recomputation unavailable. The original predictions are available in the recorded JSON.';
    return;
  }
  current = next;
  result = computed;
  if (next.mode === 'sweep') resetProbe(true);
  markDirty(false);
  render();
  $('status').textContent += ' · Opened ' + next.name;
  const drift = comparePredictions(next, computed);
  $('replay-status').textContent =
    drift.compared +
    ' numerical values compared. ' +
    (drift.hasRows ? 'Includes archived rows. ' : 'This compact record contains a summary only. ') +
    (drift.unmatched ? drift.unmatched + ' values have no matching field or coordinate. ' : '') +
    (drift.maxima.some((m) => m.delta > 0)
      ? 'Largest absolute change in each unit:'
      : 'All matched values agree exactly.');
  const num = (x) => Number(x.toPrecision(9)).toString();
  for (const item of drift.maxima.filter((m) => m.delta > 0)) {
    $('replay-drift').append(
      element(
        'li',
        item.field +
          ' (' +
          item.unit +
          '): ' +
          num(item.stored) +
          ' → ' +
          num(item.current) +
          '; |Δ| = ' +
          num(item.delta),
      ),
    );
  }
}
function record(full) {
  if (dirty) throw Error('Run the changed settings before saving.');
  if (!$('run-name').value.trim()) throw Error('Enter a run name before saving.');
  const { mode, control, view, settings } = current;
  const saved = {
    format: FORMAT,
    model_version: MODEL_VERSION,
    model_revision: MODEL,
    mode,
    control,
    view,
    settings,
    name: $('run-name').value.trim(),
    note: $('run-note').value.trim(),
    saved_at: new Date().toISOString(),
    summary: result.summary,
  };
  if (mode === 'sampled') {
    Object.assign(saved, {
      data_kind: 'synthetic',
      sampler: SAMPLER,
      sampler_revision: SAMPLER_REVISION,
      sampling: current.sampling,
    });
    if (full)
      saved.synthetic_data = {
        count_columns: result.count_columns,
        counts: result.counts,
        repeat_columns: result.repeat_columns,
        reps: result.reps,
      };
  }
  if (full) saved.results = { columns: result.columns, rows: result.rows };
  return saved;
}

function filename(name) {
  const slug =
    name
      .toLowerCase()
      .normalize('NFKD')
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-|-$/g, '')
      .slice(0, 55) || 'run';
  return slug + '--' + idSuffix;
}
function download(content, type, file) {
  const url = URL.createObjectURL(new Blob([content], { type })),
    a = document.createElement('a');
  a.href = url;
  a.download = file;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function save(kind) {
  try {
    const data = record(kind === 'json'),
      slug = filename(data.name),
      file =
        data.data_kind === 'synthetic' && !slug.startsWith('synthetic-') ? 'synthetic-' + slug : slug;
    if (kind === 'repo') {
      const calibration = data.sampling?.calibration;
      if (calibration && (!calibration.window_us || !calibration.reuse_terms))
        throw Error(
          'Add the detection window and histogram reuse terms, then run again before sharing.',
        );
      const json = JSON.stringify(data, null, 2) + '\n',
        url = new URL(REPO + '/new/main/runs');
      url.searchParams.set('filename', file + '.json');
      if (encodeURIComponent(json).length < 6500) url.searchParams.set('value', json);
      $('editor').href = url.href;
      $('repo-name').value = 'runs/' + file + '.json';
      $('repo-json').value = json;
      $('copy-status').textContent = '';
      $('repository-dialog').showModal();
      return;
    }
    download(
      kind === 'json'
        ? JSON.stringify(data, null, 2) + '\n'
        : current.sampling
          ? syntheticCsv(result.columns, result.rows, current.sampling.seed)
          : csv(result),
      kind === 'json' ? 'application/json' : 'text/csv',
      file + '.' + kind,
    );
    message('save-status', 'Prepared ' + file + '.' + kind + ' for download.');
  } catch (e) {
    message('save-status', e.message);
  }
}

for (const [k, [lo, hi]] of Object.entries(LIMITS)) {
  $(k).min = lo;
  $(k).max = hi;
}
setupProbe(inspectPoint);
setValues(DEFAULT);
setSampling();
configure('sweep');
$('parameters').addEventListener('input', () => {
  ++loadSequence;
  cancelCalculation();
  markDirty(true);
});
$('parameters').addEventListener(
  'invalid',
  (e) => {
    if ($('detector').contains(e.target)) $('detector').open = true;
    if ($('pulse-controls').contains(e.target)) $('pulse-controls').open = true;
  },
  true,
);
$('toggle-jitter').addEventListener('click', async () => {
  if (dirty || current.mode !== 'sweep') return;
  $('jitter_hz').value = alternateJitter(current.settings.jitter_hz);
  resetProbe(true);
  await runFromForm();
  if (!dirty) {
    $('toggle-jitter').focus({ preventScroll: true });
    $('experiment').scrollIntoView({ block: 'nearest' });
  }
});
$('parameters').addEventListener('submit', async (e) => {
  e.preventDefault();
  await runFromForm();
  if (!dirty && matchMedia('(max-width:760px)').matches) {
    $(current.mode === 'sweep' ? 'probe-title' : 'plot-title').focus();
  }
});
$('mode').addEventListener('change', () => {
  if ($('mode').value === 'sampled' && Number($('shots').value) === DEFAULT.shots)
    $('shots').value = 125000;
  configure($('mode').value);
  runFromForm();
});
$('reset').addEventListener('click', () => {
  setValues(DEFAULT);
  setSampling();
  if ($('mode').value === 'sampled') $('shots').value = 125000;
  $('control').value = 'analysis_mrad';
  $('view').value = 'contrast';
  resetProbe();
  $('run-note').value = '';
  $('run-name').value = MODES[$('mode').value];
  runFromForm();
});
$('view').addEventListener('change', () => {
  if (current && !dirty) {
    current = { ...current, view: $('view').value };
    chart();
  }
});
$('open-run').addEventListener('click', () => $('file').click());
$('file').addEventListener('change', async () => {
  const file = $('file').files[0];
  if (!file) return;
  const request = ++loadSequence;
  try {
    if (file.size > 2e6) throw Error('Choose a run JSON smaller than 2 MB.');
    const json = JSON.parse(await file.text());
    if (request === loadSequence) await openRecord(json);
  } catch (e) {
    message('file-error', 'Could not open this run. ' + e.message);
  }
  $('file').value = '';
});
$('source-json').addEventListener('click', () => {
  if (openedSource)
    download(
      JSON.stringify(openedSource, null, 2) + '\n',
      'application/json',
      filename(openedSource.name) + '-original.json',
    );
});
for (const [button, columns, rows] of [
  ['counts-csv', 'count_columns', 'counts'],
  ['reps-csv', 'repeat_columns', 'reps'],
]) {
  $(button).addEventListener('click', () => {
    if (!dirty && current.sampling)
      download(
        syntheticCsv(result[columns], result[rows], current.sampling.seed),
        'text/csv',
        'synthetic-' + rows + '-seed-' + current.sampling.seed + '.csv',
      );
  });
}
for (const k of ['json', 'csv']) $(k).addEventListener('click', () => save(k));
$('repo-save').addEventListener('click', () => save('repo'));
$('close-dialog').addEventListener('click', () => $('repository-dialog').close());
$('copy').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText($('repo-json').value);
    $('copy-status').textContent = ' Copied.';
  } catch {
    $('repo-json').select();
    $('copy-status').textContent = ' Selected. Use your device’s Copy command.';
  }
});
new ResizeObserver(chart).observe($('chart').parentElement);
runFromForm();

async function openShared(filename) {
  if (!validFilename(filename)) throw Error('Invalid run filename.');
  const request = ++loadSequence;
  const response = await fetch('runs/' + encodeURIComponent(filename));
  if (!response.ok) throw Error('File unavailable.');
  const data = await response.json();
  if (request === loadSequence) await openRecord(data, filename);
}
async function library() {
  let files,
    fallback = false;
  try {
    const response = await fetch('runs/catalog.json', { cache: 'no-cache' });
    if (!response.ok) throw Error();
    files = await response.json();
    if (!Array.isArray(files)) throw Error();
  } catch {
    files = starters;
    fallback = true;
  }
  const list = $('archive-items');
  for (const filename of files) {
    if (!validFilename(filename)) continue;
    const label = filename
      .replace(/\.json$/, '')
      .replace(/--[a-f0-9]{8}$/, '')
      .replace(/[-_]/g, ' ');
    const btn = element('button', label.charAt(0).toUpperCase() + label.slice(1));
    btn.title = filename;
    btn.addEventListener('click', async () => {
      try {
        btn.disabled = true;
        await openShared(filename);
        $(current?.mode === 'sweep' && result ? 'probe-title' : 'plot-title').focus();
      } catch (e) {
        message('save-status', 'Could not open ' + filename + '. ' + e.message);
      } finally {
        btn.disabled = false;
      }
    });
    list.append(btn);
  }
  if (fallback)
    list.append(element('small', 'Showing the built-in collection while the catalogue is unavailable.'));
}
library();
if (requestedRun)
  openShared(requestedRun).catch((e) =>
    message('file-error', 'Could not open the shared run. ' + e.message),
  );
