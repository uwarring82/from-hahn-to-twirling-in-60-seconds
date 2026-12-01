// MIT
export const SAMPLER = 'paired-counts/1.0.0';
export const SAMPLE_DEFAULT = {
  seed: 20261201,
  repeats: 1,
  cycles: 10,
  drift_hz: 0,
  target_mrad: 2 * Math.PI,
  gain_se_pct: 0,
  calibration: null,
};

export function calibrationRates(cal) {
  if (!cal)
    return [
      [0, 0],
      [0, 0],
    ]; // false dark, false bright
  const { source, threshold, bins } = cal;
  if (
    typeof source !== 'string' ||
    !source.trim() ||
    source.length > 200 ||
    !Number.isSafeInteger(threshold) ||
    threshold < 0 ||
    !Array.isArray(bins) ||
    !bins.length ||
    bins.length > 2000
  )
    throw Error('Provide a calibration ID, integer threshold and photon histograms.');
  if (cal.window_us !== undefined && !(Number.isFinite(cal.window_us) && cal.window_us > 0))
    throw Error('The detection window must be positive in microseconds.');
  if (cal.reuse_terms !== undefined &&
      (typeof cal.reuse_terms !== 'string' || !cal.reuse_terms.trim() || cal.reuse_terms.length > 400))
    throw Error('Provide histogram reuse terms in 1–400 characters.');
  const width = bins[0]?.length;
  if (
    ![3, 5].includes(width) ||
    bins.some(
      (row) =>
        !Array.isArray(row) ||
        row.length !== width ||
        row.some((n) => !Number.isSafeInteger(n) || n < 0 || n > 1e9),
    ) ||
    new Set(bins.map((r) => r[0])).size !== bins.length
  )
    throw Error('Histogram bins must have distinct photon counts and nonnegative integer frequencies.');
  const rates = (j) => {
    let bright = 0,
      dark = 0,
      miss = 0,
      falseBright = 0;
    for (const r of bins) {
      bright += r[j];
      dark += r[j + 1];
      if (r[0] < threshold) miss += r[j];
      else falseBright += r[j + 1];
    }
    if (!bright || !dark) throw Error('Each prepared state needs calibration shots.');
    return [miss / bright, falseBright / dark];
  };
  return [rates(1), rates(width === 5 ? 3 : 1)];
}

export function parseHistogram(text) {
  const [header, ...lines] = text.trim().split(/\r?\n/);
  const fields = header
    .toLowerCase()
    .split(',')
    .map((v) => v.trim())
    .join(',');
  if (!['photons,bright,dark', 'photons,bright,dark,x_bright,x_dark'].includes(fields))
    throw Error('CSV header must be photons,bright,dark with optional x_bright,x_dark.');
  return lines.map((line) =>
    line.split(',').map((word) => (/^\d+$/.test(word.trim()) ? Number(word) : NaN)),
  );
}

export function validateSampling(s, shots) {
  if (
    !s ||
    !Number.isInteger(s.seed) ||
    s.seed < 0 ||
    s.seed > 4294967295 ||
    ![1, 1000].includes(s.repeats) ||
    !Number.isInteger(s.cycles) ||
    s.cycles < 4 ||
    s.cycles > 40 ||
    s.cycles * 2 > shots
  )
    throw Error(
      'Use an unsigned 32-bit seed, 1 or 1,000 repeats and 4–40 cycles with at least two shots per cycle per cell.',
    );
  for (const [k, hi] of [
    ['drift_hz', 1e4],
    ['target_mrad', 1000],
    ['gain_se_pct', 10],
  ]) {
    if (!Number.isFinite(s[k]) || s[k] < 0 || s[k] > hi) throw Error('Invalid sampling setting: ' + k);
  }
  if (s.calibration !== null && (typeof s.calibration !== 'object' || Array.isArray(s.calibration)))
    throw Error('Invalid detector calibration.');
  calibrationRates(s.calibration);
}
