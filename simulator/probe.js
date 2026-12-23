// MIT. The diagram, table and cursor inspect the current finite-pulse sweep.
// Projection columns are the same ones used for the sweep chart and CSV.
const series = [
  { id: 'i', name: 'Group I', col: 7, mark: '▲', colour: '#9de2b2', dash: '' },
  { id: 'x', name: 'Group X', col: 10, mark: '■', colour: '#ffad7e', dash: '12 5' },
  { id: 'echo', name: 'Hahn echo', col: 1, mark: '◆', colour: '#a6cafe', dash: '6 4' },
  { id: 'pooled', name: 'Average', col: 4, mark: '●', colour: '#ffda7a', dash: '2 4' },
];

const $ = (id) => document.getElementById(id);
const slider = $('probe-index');
const sort = $('sort-branches');
const number = (v) => Number(v.toPrecision(6));
const frequency = (hz) => (hz >= 1000 ? number(hz / 1000) + ' kHz' : number(hz) + ' Hz');
const signed = (v) => (Math.abs(v) < 0.00005 ? '' : v < 0 ? '−' : '+') + Math.abs(v).toFixed(4);

function shape(tag, attrs, text = '') {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  node.textContent = text;
  return node;
}

function arrow({ id, mark, colour, x, y }) {
  // Radii in SVG units. Keep the centre of each marker on the actual endpoint.
  const length = Math.hypot(x, y);
  const group = shape('g', { fill: colour });
  if (length > 9) {
    const shaft = shape('g', { transform: 'rotate(' + (Math.atan2(y, x) * 180) / Math.PI + ')' });
    shaft.append(shape('line', { x2: length, stroke: colour, 'stroke-width': 3 }));
    if (length > 28)
      shaft.append(
        shape('path', { d: 'M-6,-6 L5,0 -6,6 Z', transform: 'translate(' + length * 0.66 + ')' }),
      );
    group.append(shaft);
  }
  group.append(
    shape(
      'text',
      {
        x,
        y,
        'text-anchor': 'middle',
        'dominant-baseline': 'central',
        'font-size': id === 'pooled' ? 22 : 17,
        stroke: '#122c28',
        'stroke-width': 1,
      },
      mark,
    ),
  );
  return group;
}

function describe(index, row) {
  const size = (col) => Math.hypot(row[col], row[col + 1]);
  const average = size(4),
    echo = size(1);
  if (!sort.checked) {
    if (index === 50 && average < echo / 4)
      return 'Predict first. Are both groups weak, or do two strong arrows cancel? The Hahn echo runs separately with a flip halfway through.';
    return 'Predict before sorting. Which way will each group point? Compare the average with the separate Hahn echo.';
  }
  // Compare the projected lengths actually displayed, including pulse errors.
  const i = size(7),
    x = size(10);
  if (index === 50 && average < Math.min(i, x) / 4) {
    if (Math.max(i, x) < echo * 0.9)
      return 'Why is the echo longer? Sorting leaves each shot’s frequency offset unknown. The echo’s halfway flip largely cancels its effect.';
    if (row[8] > Math.abs(row[7]) && -row[11] > Math.abs(row[10]))
      return 'Group I points up and group X points down. Their average nearly vanishes. Try a half turn next.';
    return 'The two groups point in nearly opposite directions. The average lies halfway between their tips.';
  }
  if (index === 100 && row[7] < -i / 2 && row[10] < -x / 2 && row[1] > echo / 2)
    return 'Both groups point left and the echo points right. What if the frequency varies more between shots?';
  if (index === 0 && row[7] > i * 0.95 && row[10] > x * 0.95 && row[1] > echo * 0.95)
    return 'The arrows point right. Move to a quarter turn to compare the groups again.';
  return 'The average sits halfway between the tips of the two groups. The echo uses a separate flip halfway through its wait.';
}

function setupPredictions() {
  const table = $('recovery').querySelector('table');
  const controls = table.querySelectorAll('td[data-answer]');
  const check = $('check-prediction');
  function reveal(show) {
    const feedback = [];
    $('recovery-answer').hidden = !show;
    check.setAttribute('aria-expanded', show);
    check.textContent = show ? 'Hide answers' : 'Compare predictions';
    for (const cell of controls) {
      const expected = cell.dataset.answer;
      const choice = cell.querySelector('select').value;
      const message = choice === expected ? 'Correct' : 'Model says ' + expected.toLowerCase();
      cell.querySelector('span').textContent = show ? message : '';
      if (show) feedback.push(cell.querySelector('select').getAttribute('aria-label') + ', ' + message);
    }
    $('recovery-status').textContent = feedback.join('. ');
  }
  for (const cell of controls) {
    const select = document.createElement('select');
    const cause = cell.parentElement.cells[0].textContent;
    const method = table.tHead.rows[0].cells[cell.cellIndex].textContent;
    select.setAttribute('aria-label', method + ' · ' + cause);
    select.add(new Option('?', ''));
    for (const choice of ['Yes', 'No']) select.add(new Option(choice, choice));
    select.addEventListener('change', () => reveal(false));
    cell.append(select, document.createElement('span'));
  }
  check.addEventListener('click', () => reveal($('recovery-answer').hidden));
}

export function updateProbe(result) {
  const index = slider.valueAsNumber;
  const row = result.rows[index];
  $('jitter-step').hidden = !sort.checked;
  const visible = sort.checked ? series : series.slice(2);
  const values = visible.map((s) => ({ ...s, x: row[s.col] * 113, y: -row[s.col + 1] * 113 }));
  const vectors = $('vectors');
  vectors.replaceChildren();
  if (sort.checked) {
    const [i, x] = values;
    vectors.append(
      shape('line', {
        x1: i.x,
        y1: i.y,
        x2: x.x,
        y2: x.y,
        stroke: '#d8eee0',
        'stroke-dasharray': '2 4',
      }),
    );
  }
  vectors.append(...values.map(arrow));
  const freq = frequency(row[0]);
  const phase = number((180 * index) / slider.max) + '°';
  $('probe-frequency').textContent = freq;
  $('probe-phase').textContent = phase + ' during wait';
  slider.setAttribute('aria-valuetext', freq + ', ' + phase + ' during the free wait');
  for (const button of $('positions').children)
    button.setAttribute('aria-pressed', Number(button.dataset.index) === index);
  $('observation').textContent = describe(index, row);
  const text = [];
  for (const entry of series) {
    const { id, name, col } = entry;
    const tr = $('probe-' + id);
    tr.hidden = !visible.includes(entry);
    $('key-' + id).hidden = tr.hidden;
    if (tr.hidden) continue;
    const x = row[col],
      y = row[col + 1];
    const fields = [signed(x), signed(y), Math.hypot(x, y).toFixed(4)];
    fields.forEach((value, k) => (tr.cells[k + 1].textContent = value));
    text.push(name + ': X ' + fields[0] + ', Y ' + fields[1] + ', contrast ' + fields[2]);
  }
  const live = freq + '. ' + text.join('. ') + '.';
  if ($('probe-status').textContent !== live) $('probe-status').textContent = live;
  return { index, visible, freq };
}

export function setupProbe(update) {
  setupPredictions();
  for (let angle = 0; angle < 360; angle += 5)
    $('ticks').append(
      shape('line', {
        x1: angle % 30 ? 110 : 106,
        x2: 113,
        transform: 'rotate(' + angle + ')',
      }),
    );
  for (const { id, name, mark, colour } of series) {
    const tr = $('probe-values').tBodies[0].insertRow();
    tr.id = 'probe-' + id;
    const th = document.createElement('th');
    th.scope = 'row';
    const symbol = document.createElement('span');
    symbol.setAttribute('aria-hidden', 'true');
    symbol.textContent = mark + ' ';
    th.append(symbol, name);
    tr.append(th);
    for (let i = 0; i < 3; i++) tr.insertCell();
    const key = document.createElement('span');
    key.id = 'key-' + id;
    key.style.color = colour;
    key.textContent = mark + ' ' + name;
    $('spin-key').append(key);
  }
  slider.addEventListener('input', update);
  sort.addEventListener('change', update);
  for (const button of $('positions').children)
    button.addEventListener('click', () => {
      slider.value = button.dataset.index;
      update();
    });
}

export function resetProbe(sorted = false) {
  slider.value = 50;
  sort.checked = sorted;
}

export function shotNoise(result, settings) {
  const { summary: s, rows } = result;
  const n = Math.floor(settings.shots / 2);
  const nx = settings.shots - n;
  // For independent branch counts the sum and difference have the same variance.
  // Pooled X and pooled Y have different noise because the branch means differ.
  const row = rows[50];
  const seX = 0.5 * Math.sqrt(Math.max(0, 1 - row[7] ** 2) / n + Math.max(0, 1 - row[10] ** 2) / nx);
  $('component-noise').textContent =
    'With the same allocation for each axis and independent shots, the standard errors of the pooled ' +
    'components are ' +
    seX.toFixed(5) +
    ' for X and ' +
    s.tagged_se.toFixed(5) +
    ' for Y. Neither is an error bar on the contrast. Taking the length of two noisy components biases it upward near zero.';
  $('noise').textContent =
    'At the nominal quarter turn (' +
    frequency(s.nominal_hz) +
    '), the predicted difference ' +
    'P(+Y | I) − P(+Y | X), half the difference of the two Y components, is ' +
    signed(s.tagged_difference) +
    ' ± ' +
    s.tagged_se.toFixed(4) +
    ' for ' +
    n +
    ' I shots and ' +
    nx +
    ' X shots. This is one projection-noise standard error on the probability difference. ' +
    'The pooled contrast of ' +
    s.pooled_contrast.toFixed(5) +
    ' is a model prediction.';
}
