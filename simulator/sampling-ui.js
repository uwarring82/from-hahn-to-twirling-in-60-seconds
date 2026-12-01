import { SAMPLE_DEFAULT, calibrationRates, parseHistogram } from './sampling-config.js';
const $ = (id) => document.getElementById(id);
const fmt = (n) => n.toFixed(2);
export function detectorUI() {
  const active = $('detector-mode').value === 'measured';
  $('hist-inputs').disabled = !active;
  $('hist-inputs').hidden = !active;
  if (!active) return;
  try {
    const rates = calibrationRates(readCalibration());
    $('cal-rates').textContent = rates
      .map(
        ([a, b], j) =>
          (j ? 'X' : 'Ramsey / I') +
          ' · false dark ' +
          fmt(100 * a) +
          '%, false bright ' +
          fmt(100 * b) +
          '%',
      )
      .join(' | ');
  } catch (e) {
    $('cal-rates').textContent = e.message;
  }
}
function readCalibration() {
  return {
    source: $('cal-source').value.trim(),
    threshold: $('cal-threshold').valueAsNumber,
    ...($('cal-window').value ? { window_us: $('cal-window').valueAsNumber } : {}),
    ...($('cal-terms').value.trim() ? { reuse_terms: $('cal-terms').value.trim() } : {}),
    bins: parseHistogram($('cal-bins').value),
  };
}
export function readSampling() {
  return {
    ...Object.fromEntries(
      Object.keys(SAMPLE_DEFAULT)
        .filter((k) => k !== 'calibration')
        .map((k) => [k, Number($('s-' + k).value)]),
    ),
    calibration: $('detector-mode').value === 'measured' ? readCalibration() : null,
  };
}
export function setSampling(s = SAMPLE_DEFAULT) {
  for (const k of Object.keys(SAMPLE_DEFAULT)) if (k !== 'calibration') $('s-' + k).value = s[k];
  const c = s.calibration;
  $('detector-mode').value = c ? 'measured' : 'ideal';
  $('cal-source').value = c?.source ?? '';
  $('cal-threshold').value = c?.threshold ?? '';
  $('cal-window').value = c?.window_us ?? '';
  $('cal-terms').value = c?.reuse_terms ?? '';
  $('cal-bins').value = c
    ? [
        'photons,bright,dark' + (c.bins[0].length === 5 ? ',x_bright,x_dark' : ''),
        ...c.bins.map((r) => r.join(',')),
      ].join('\n')
    : '';
  $('cal-file').value = '';
  detectorUI();
}
$('hist-inputs').addEventListener('input', detectorUI);
$('detector-mode').addEventListener('change', detectorUI);
$('cal-file').addEventListener('change', async () => {
  const file = $('cal-file').files[0];
  if (!file) return;
  if (file.size > 250000) {
    $('cal-rates').textContent = 'Use a histogram CSV under 250 kB.';
    return;
  }
  const contents = await file.text();
  if ($('cal-file').files[0] !== file) return;
  $('cal-bins').value = contents;
  $('cal-bins').dispatchEvent(new Event('input', { bubbles: true }));
});

export function samplingReport(s, result) {
  const m = result.summary;
  $('sample-decision').textContent =
    'Seed ' +
    s.seed +
    ' · Lower 95% bound on |Ramsey| − |tagged|: ' +
    fmt(m.lower_gain_mrad) +
    ' mrad. This experiment ' +
    (m.lower_gain_mrad > s.target_mrad ? 'passes' : 'falls below or on') +
    ' the ' +
    fmt(s.target_mrad) +
    ' mrad statistical threshold.';
  const batch = s.repeats > 1;
  $('ensemble').hidden = !batch;
  $('reps-csv').hidden = !batch;
  if (!batch) return;
  const colours = ['#007669', '#ae5128', '#53568e'],
    names = ['Ramsey', 'Tagged', 'Tagged − Ramsey'];
  const values = result.reps.flatMap((r) => r.slice(0, 3)),
    lo = Math.min(...values),
    hi = Math.max(...values);
  const bins = Array.from({ length: 3 }, () => Array(26).fill(0));
  for (const rep of result.reps)
    for (let j = 0; j < 3; j++)
      bins[j][Math.min(25, Math.floor(((rep[j] - lo) / (hi - lo || 1)) * 26))]++;
  const peak = Math.max(1, ...bins.flat());
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 540 122');
  const tag = (type, attrs, text) => {
    const el = document.createElementNS(svg.namespaceURI, type);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
    if (text !== undefined) el.textContent = text;
    svg.append(el);
  };
  tag('text', { x: 8, y: 13, 'font-size': 11 }, peak + ' runs / bin');
  for (let j = 0; j < 3; j++) {
    let path = 'M8 96';
    bins[j].forEach((v, k) => {
      path += ' V' + (96 - (v / peak) * 67) + ' H' + (8 + (k + 1) * 20);
    });
    tag('path', {
      d: path + ' V96',
      fill: 'none',
      stroke: colours[j],
      'stroke-width': 2,
      'stroke-dasharray': ['', '6 2', '2 2'][j],
    });
    tag('text', { x: 190 + j * 110, y: 14, 'font-size': 12, fill: colours[j] }, names[j]);
  }
  tag('text', { x: 8, y: 115, 'font-size': 11 }, fmt(lo) + ' mrad');
  tag('text', { x: 528, y: 115, 'text-anchor': 'end', 'font-size': 11 }, fmt(hi) + ' mrad');
  $('histogram').replaceChildren(svg);
  $('histogram').setAttribute(
    'aria-label',
    'Synthetic fitted intercepts in milliradians. Standard deviations below.',
  );
  $('spread').textContent =
    'Empirical SD · Ramsey ' +
    fmt(m.ramsey_sd_mrad) +
    ' mrad · tagged ' +
    fmt(m.tagged_sd_mrad) +
    ' mrad · paired difference ' +
    fmt(m.paired_sd_mrad) +
    ' mrad. Projection-only forecast for the difference: ' +
    fmt(m.projection_se_mrad) +
    ' mrad.';
  const n = s.repeats,
    f = m.null_passes / n,
    z = 1.959964,
    den = 1 + (z * z) / n;
  const middle = (f + (z * z) / (2 * n)) / den,
    radius = (z / den) * Math.sqrt((f * (1 - f)) / n + (z * z) / (4 * n * n));
  $('decision-frequency').textContent =
    'Statistical threshold passed in ' +
    m.passes +
    '/' +
    n +
    ' configured experiments. Independent projection-only, zero-bias reference: ' +
    m.null_passes +
    '/' +
    n +
    ' false declarations (95% Monte Carlo interval ' +
    fmt(100 * Math.max(0, middle - radius)) +
    '–' +
    fmt(100 * Math.min(1, middle + radius)) +
    '%).';
}
export function syntheticCsv(columns, rows, seed) {
  return (
    [
      ['data_kind', 'seed', ...columns].join(','),
      ...rows.map((r) => ['synthetic', seed, ...r].join(',')),
    ].join('\n') + '\n'
  );
}
