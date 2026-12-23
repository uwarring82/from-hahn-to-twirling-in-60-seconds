// MIT. The diagram, table and cursor inspect the current finite-pulse sweep.
// Projection columns are the same ones used for the sweep chart and CSV.
const series = [
  { id: 'i', name: 'Branch I', col: 7, mark: '▲', colour: '#9de2b2', dash: '' },
  { id: 'x', name: 'Branch X', col: 10, mark: '■', colour: '#ffad7e', dash: '12 5' },
  { id: 'echo', name: 'Hahn echo', col: 1, mark: '◆', colour: '#a6cafe', dash: '6 4' },
  { id: 'pooled', name: 'Pooled twirl', col: 4, mark: '●', colour: '#ffda7a', dash: '2 4' },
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
  if (!sort.checked) {
    if (index === 100 && row[4] < -0.8 && row[1] > 0.8)
      return 'The average points left and the echo points right. Sort the shots to see which way I and X point.';
    return 'The twirl averages the two groups equally. The echo flips the spin halfway through each shot. Compare the arrow lengths.';
  }
  const [ix, iy, , xx, xy] = row.slice(7);
  if (index === 50 && iy > 0.8 && xy < -0.8)
    return 'Branch I points up and branch X points down. Their average lies midway between the tips. Try a half turn next.';
  if (index === 100 && Math.max(ix, xx) < -0.8 && row[1] > 0.8)
    return 'Both groups now point left. The pooled signal has returned, while the echo still points right.';
  if (
    index === 0 &&
    Math.min(ix, xx, row[1]) > 0.8 &&
    Math.max(Math.abs(iy), Math.abs(xy), Math.abs(row[2])) < 0.1
  )
    return 'The arrows point right. Move to a quarter turn to compare the two groups again.';
  return 'I waits freely. X uses a flip at each end of the wait. The pooled tip sits halfway between the two tips.';
}

export function updateProbe(result) {
  const index = slider.valueAsNumber;
  const row = result.rows[index];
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
