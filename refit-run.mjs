// MIT. Refit the first acquisition from a full synthetic lab download.
import { readFileSync } from 'node:fs';
import { readRecord, SAMPLER_REVISION } from './simulator/model.js';
import { analyseCounts, COUNT_COLUMNS } from './simulator/sampling.js';

try {
  if (process.argv.length !== 3) throw Error('Usage: node refit-run.mjs full-run.json');
  const run = readRecord(JSON.parse(readFileSync(process.argv[2], 'utf8')));
  if (!run.synthetic_data) throw Error('Use Download JSON in the synthetic pilot to include counts.');
  const { count_columns, counts } = run.synthetic_data;
  const indices = COUNT_COLUMNS.map((name) => {
    const index = count_columns.indexOf(name);
    if (index < 0) throw Error('Missing count column: ' + name);
    return index;
  });
  const ordered = counts.map((row) => indices.map((index) => row[index]));
  const fit = analyseCounts(ordered, run.sampling.gain_se_pct / 100);
  console.log(JSON.stringify({
    seed: run.sampling.seed,
    model_revision: run.model_revision,
    sampler_revision: run.sampler_revision,
    refit_revision: SAMPLER_REVISION,
    difference_mrad: fit.difference,
    stored_difference_mrad: run.summary.difference_mrad,
    lower_gain_mrad: fit.lower,
  }, null, 2));
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
