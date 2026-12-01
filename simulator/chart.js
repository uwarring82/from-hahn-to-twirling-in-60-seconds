const NS = 'http://www.w3.org/2000/svg';
const COLOURS = ['#9de2b2', '#ffad7e', '#a6cafe', '#e2d982'];

function svg(tag, attrs, content) {
  const node = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (content !== undefined) node.textContent = content;
  return node;
}
function tick(n) {
  if (Math.abs(n) < 1e-10) return '0';
  if (Math.abs(n) >= 10000 || Math.abs(n) < 0.001) return n.toExponential(1);
  return String(Number(n.toPrecision(3)));
}

export function paintChart(chart, legend, run, result) {
  const { mode, view } = run,
    { rows } = result,
    sweep = mode === 'sweep',
    sampled = mode === 'sampled',
    waits = mode === 'waits' || sampled;
  const w = Math.max(300, Math.round(chart.getBoundingClientRect().width)),
    h = w < 450 ? 225 : 255;
  const left = w < 450 ? 45 : 59,
    right = w - 16,
    top = 24,
    bottom = h - 39;
  chart.setAttribute('viewBox', `0 0 ${w} ${h}`);
  const traces = sweep
    ? [
        ['Branch I', 7],
        ['Branch X', 10],
        ['Hahn echo', 1],
        ['Pooled twirl', 4],
      ]
    : [
        ['Phase-cycled Ramsey', 1],
        ['Tagged I/X', 3],
      ];
  const scale = sweep && rows.at(-1)[0] >= 1000 ? 1000 : 1;
  const xx = rows.map((r) => r[0] / scale);
  const values = traces.map(([, i]) =>
    rows.map((r) =>
      sweep && view === 'contrast' ? Math.hypot(r[i], r[i + 1]) : r[i + (sweep && view === 'Y' ? 1 : 0)],
    ),
  );
  let lo = view === 'contrast' && sweep ? 0 : -1,
    hi = 1;
  if (!sweep) {
    const lows = [],
      highs = [];
    traces.forEach(([, col], j) =>
      rows.forEach((r, i) => {
        lows.push(values[j][i] - r[col + 1]);
        highs.push(values[j][i] + r[col + 1]);
      }),
    );
    if (sampled)
      rows.forEach((r) => {
        lows.push(r[5], r[6]);
        highs.push(r[5], r[6]);
      });
    const extent = Math.max(1e-4, ...highs, ...lows.map((v) => -v));
    const decade = 10 ** Math.floor(Math.log10(extent));
    hi = (Math.ceil((extent / decade) * 1.04 * 2) * decade) / 2;
    lo = -hi;
  }
  const pad = sweep ? 0 : (xx.at(-1) - xx[0]) * 0.035;
  const x = (v) => left + ((right - left) * (v - xx[0] + pad)) / (xx.at(-1) - xx[0] + 2 * pad);
  const y = (v) => bottom - ((bottom - top) * (v - lo)) / (hi - lo);
  const axisTitle = sweep
    ? view === 'contrast'
      ? 'Transverse contrast'
      : `Signed ${view} expectation`
    : waits
      ? 'Inferred phase (mrad)'
      : 'Apparent detuning (Hz)';
  const xTitle = sweep
    ? `Detuning (${scale === 1000 ? 'kHz' : 'Hz'})`
    : waits
      ? 'Free wait (µs)'
      : 'Added phase (mrad)';
  const nodes = [
    svg(
      'title',
      { id: 'chart-description' },
      (sampled ? 'Synthetic counts, seed ' + run.sampling.seed + '. ' : '') +
        axisTitle +
        ' versus ' +
        xTitle +
        '. See Numerical results for the complete data.',
    ),
  ];
  const line = (x1, y1, x2, y2, stroke, more = {}) =>
    nodes.push(svg('line', { x1, y1, x2, y2, stroke, ...more }));
  const label = (px, py, str, extra = {}) =>
    nodes.push(
      svg(
        'text',
        {
          x: px,
          y: py,
          fill: '#b7ccbf',
          'font-family': 'ui-monospace, monospace',
          'font-size': 11,
          ...extra,
        },
        str,
      ),
    );
  const ticks = sweep ? Array.from({ length: 5 }, (_, i) => xx[0] + ((xx.at(-1) - xx[0]) * i) / 4) : xx;
  ticks.forEach((v) => {
    line(x(v), top, x(v), bottom, '#304d44');
    label(x(v), bottom + 16, tick(v), { 'text-anchor': 'middle' });
  });
  for (let i = 0; i < 5; i++) {
    const v = lo + ((hi - lo) * i) / 4;
    line(left, y(v), right, y(v), Math.abs(v) < 1e-10 ? '#789587' : '#304d44');
    label(left - 7, y(v) + 3.5, tick(v), { 'text-anchor': 'end' });
  }
  label(
    left,
    top - 10,
    sampled ? 'Synthetic · seed ' + run.sampling.seed + ' · ' + axisTitle : axisTitle,
    { 'font-size': 11, fill: '#d7e8d9' },
  );
  label((left + right) / 2, h - 3, xTitle, { 'text-anchor': 'middle', fill: '#d7e8d9' });
  if (sweep) line(x(xx[50]), top, x(xx[50]), bottom, '#91a89b', { 'stroke-dasharray': '3 5' });
  traces.forEach(([, col], j) => {
    const colour = COLOURS[j];
    const d = xx
      .map((v, i) => (i ? 'L' : 'M') + x(v).toFixed(2) + ' ' + y(values[j][i]).toFixed(2))
      .join(' ');
    nodes.push(
      svg('path', {
        d,
        fill: 'none',
        stroke: colour,
        'stroke-width': j > 1 ? 1.8 : 2.5,
        'stroke-dasharray': sweep && j === 2 ? '7 4' : sweep && j === 3 ? '2 4' : 'none',
        'stroke-linejoin': 'round',
      }),
    );
    if (!sweep)
      rows.forEach((r, i) => {
        const px = x(xx[i]),
          v = values[j][i],
          err = r[col + 1];
        line(px, y(v - err), px, y(v + err), colour);
        for (const end of [v - err, v + err]) line(px - 3, y(end), px + 3, y(end), colour);
        if (sampled) {
          const obs = y(r[5 + j]),
            off = j ? 3 : -3;
          nodes.push(
            svg('circle', {
              cx: px + off,
              cy: obs,
              r: 4.5,
              stroke: colour,
              'stroke-width': 2,
              fill: '#193a34',
            }),
          );
          return;
        }
        nodes.push(
          svg(
            j ? 'rect' : 'circle',
            j
              ? { x: px - 3, y: y(v) - 3, width: 6, height: 6, fill: colour }
              : { cx: px, cy: y(v), r: 3, fill: colour },
          ),
        );
      });
  });
  chart.replaceChildren(...nodes);
  legend.replaceChildren(
    ...traces.map(([name], j) => {
      const item = document.createElement('span'),
        swatch = document.createElement('i');
      swatch.style.borderColor = COLOURS[j];
      if (sweep && j >= 2) swatch.style.borderTopStyle = j === 2 ? 'dashed' : 'dotted';
      item.append(swatch, name);
      return item;
    }),
  );
  if (sampled) {
    const item = document.createElement('span');
    item.textContent = '○ Synthetic counts · lines and bars show the drift-free prediction ±1 SE';
    legend.append(item);
  }
}
