// MIT. Compare recorded predictions in their native units, on common coordinates.
function flatSummary(summary) {
  const values = new Map();
  function visit(value, path, depth) {
    if (path && Number.isFinite(value)) {
      values.set(path, value);
      return;
    }
    if (!value || typeof value !== 'object' || Array.isArray(value) || depth > 3)
      throw Error('The saved summary must contain finite numerical predictions.');
    for (const [key, child] of Object.entries(value)) {
      if (!/^[a-zA-Z][a-zA-Z0-9_]{0,63}$/.test(key)) throw Error('Invalid summary field.');
      visit(child, path ? path + '.' + key : key, depth + 1);
    }
  }
  visit(summary, '', 0);
  if (!values.size) throw Error('The saved summary is empty.');
  return values;
}

export function validateSnapshot(run) {
  flatSummary(run.summary);
  if (run.synthetic_data !== undefined) {
    for (const [keys, rows, limit] of [
      ['count_columns', 'counts', 160],
      ['repeat_columns', 'reps', 1000],
    ]) {
      const names = run.synthetic_data?.[keys],
        table = run.synthetic_data?.[rows];
      if (
        !Array.isArray(names) ||
        !names.length ||
        names.length > 32 ||
        names.some((n) => typeof n !== 'string' || !/^[a-z][a-z0-9_]{0,50}$/.test(n)) ||
        new Set(names).size !== names.length ||
        !Array.isArray(table) ||
        table.length > limit ||
        table.some(
          (row) => !Array.isArray(row) || row.length !== names.length || !row.every(Number.isFinite),
        )
      )
        throw Error('Invalid archived synthetic count or repeat table.');
    }
  }
  if (run.results === undefined) return;
  const { columns, rows } = run.results ?? {};
  if (
    !Array.isArray(columns) ||
    columns.length < 2 ||
    columns.length > 100 ||
    columns.some((c) => typeof c !== 'string' || !/^[a-zA-Z][a-zA-Z0-9_]{0,63}$/.test(c)) ||
    new Set(columns).size !== columns.length ||
    !Array.isArray(rows) ||
    rows.length > 10000 ||
    rows.some((r) => !Array.isArray(r) || r.length !== columns.length || !r.every(Number.isFinite)) ||
    new Set(rows.map((r) => r[0])).size !== rows.length
  )
    throw Error('The archived numerical table has invalid columns, coordinates or values.');
}

function summaryUnit(key, mode) {
  if (key === 'total_shots') return 'shots';
  if (mode === 'sampled') {
    if (key.endsWith('_mrad')) return 'mrad';
    if (key.endsWith('_hz')) return 'Hz';
    return 'experiments';
  }
  if (key === 'nominal_hz') return 'Hz';
  if (/\.intercept(_se)?$/.test(key)) return mode === 'waits' ? 'rad' : 'Hz';
  if (/\.slope(_se)?$/.test(key)) return mode === 'waits' ? 'Hz' : 'Hz/rad';
  return mode === 'sweep' ? 'dimensionless' : key;
}

export function comparePredictions(run, computed) {
  const maxima = new Map();
  let compared = 0,
    unmatched = 0;
  function compare(unit, field, stored, current) {
    const delta = Math.abs(current - stored);
    if (!maxima.has(unit) || maxima.get(unit).delta < delta)
      maxima.set(unit, { unit, field, stored, current, delta });
    compared++;
  }
  const old = flatSummary(run.summary),
    now = flatSummary(computed.summary);
  for (const key of new Set([...old.keys(), ...now.keys()])) {
    if (old.has(key) && now.has(key))
      compare(summaryUnit(key, run.mode), key, old.get(key), now.get(key));
    else unmatched++;
  }

  if (run.results) {
    const { columns, rows } = run.results;
    // The first column identifies the scan coordinate. Never match different grids by position.
    if (columns[0] !== computed.columns[0]) {
      unmatched +=
        rows.length * (columns.length - 1) + computed.rows.length * (computed.columns.length - 1);
    } else {
      const byStep = new Map(computed.rows.map((r) => [r[0], r]));
      let matchedCells = 0;
      const indices = columns.map((col) => computed.columns.indexOf(col));
      for (const row of rows) {
        const other = byStep.get(row[0]);
        if (!other) continue;
        for (let j = 1; j < columns.length; j++) {
          if (indices[j] < 1) continue;
          const unit = ['waits', 'sampled'].includes(run.mode)
            ? 'mrad'
            : run.mode === 'phases'
              ? 'Hz'
              : 'dimensionless';
          compare(unit, columns[j] + ' at ' + columns[0] + ' = ' + row[0], row[j], other[indices[j]]);
          matchedCells++;
        }
      }
      unmatched +=
        rows.length * (columns.length - 1) +
        computed.rows.length * (computed.columns.length - 1) -
        2 * matchedCells;
    }
  }
  if (run.synthetic_data) {
    for (const [columns, rows] of [
      ['count_columns', 'counts'],
      ['repeat_columns', 'reps'],
    ]) {
      const stored = run.synthetic_data[rows],
        current = computed[rows];
      const coords = run.synthetic_data[columns],
        indices = coords.map((k) => computed[columns].indexOf(k));
      let matched = 0;
      // Slot order and replicate order are part of the seeded acquisition record.
      for (let j = 0; j < Math.min(stored.length, current.length); j++)
        for (let k = 0; k < coords.length; k++) {
          if (indices[k] < 0) continue;
          const key = coords[k],
            unit = key.endsWith('_mrad')
              ? 'mrad'
              : key.endsWith('_hz')
                ? 'Hz'
                : key === 'wait_us'
                  ? 'µs'
                  : ['slot', 'cycle'].includes(key)
                    ? 'index'
                    : 'counts';
          compare(unit, rows + ' ' + (j + 1) + ' ' + key, stored[j][k], current[j][indices[k]]);
          matched++;
        }
      unmatched +=
        stored.length * coords.length + current.length * computed[columns].length - 2 * matched;
    }
  }
  return { compared, unmatched, maxima: [...maxima.values()], hasRows: run.results !== undefined };
}
