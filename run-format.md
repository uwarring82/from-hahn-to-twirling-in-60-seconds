---
title: Reusing a simulation run
---

# Reusing a simulation run

Open the [reference sweep](simulator.html?run=reference-sweep.json) for a legacy prediction or the [projection-noise pilot](simulator.html?run=synthetic-projection-budget.json) for a seeded acquisition. **Download original record** preserves exactly the saved numerical content and provenance. **Download JSON** exports the current calculation with full tables. **Save to repository** produces a compact record with inputs and summary.

## Identify the calculation

| Field | What it identifies |
|---|---|
| `version` in CITATION.cff or CodeMeta | Software release or development version for citing the project |
| `format` | Archive structure, currently `hahn-twirl/run-v1`. The [JSON Schema](schemas/run-v1.json) uses Draft 2020-12. |
| `model_version`, `model_revision` | Spin-model version and Git commit containing the reference physics. Legacy files without a version use 1.0.0, zero extra I phase, RF transient and guard gap, and a 100 µs recovery constant. |
| `sampler`, `sampler_revision`, `sampling.seed` | Count algorithm, reference source commit and unsigned 32-bit seed. Sampled records carry `data_kind: synthetic`. |
| `saved_at` | Time when the run record was written. It is independent of experimental timing. |

Cite the project version and the full Git commit of the file you used. On GitHub press **y** on the run file to get its immutable permalink. For example, the [original synthetic projection budget](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/blob/08235945a423e21900475e86680a931c3b53bb5d/runs/synthetic-projection-budget.json) records the model revision and sampler revision separately. Its numerical summary travels with the record. The maintainer will choose the archival release and confirm attribution before depositing the tagged source and reference runs and adding its version DOI to the citation files.

## Refit the first acquisition offline

Open the synthetic pilot above, choose **Download JSON**, then run from the checked-out repository with Node 22.7 or later. Give the downloaded file its actual local path.

```sh
node refit-run.mjs full-run.json
```

The command reads the bright counts, shot allocations, recorded conversion gains and fractional gain uncertainty. It prints the seed, reference revisions, and the refitted and stored paired intercepts in mrad. It uses no random draws or injected drift. The reference seed 20261201 gives a first paired intercept of approximately **+0.29724 mrad**. The forecast **3.70221 mrad** is a standard error for this design. The paired intercept fits tagged-minus-Ramsey phase per wait with its own weights, so it can differ from subtracting the two separately weighted intercepts. Full downloads include counts for the first acquisition and fitted summaries for all repeats.

## Read the CSV tables

Synthetic CSVs repeat `data_kind` and `seed` on every row. JSON tables give the column names once. Each row follows the order of its accompanying header.

| Table or columns | Units and meaning |
|---|---|
| Detuning sweep | `detuning_hz` is cycles/s. `echo_*`, `twirl_*`, `branch_i_*` and `branch_x_*` are dimensionless Bloch components along x, y and z. Positive detuning rotates +X toward +Y in I. X conjugation reverses the ideal free-precession sign. The pooled vector is the equal-weight mean. |
| Wait and phase scans | `wait_us` is the free wait in µs. Wait-scan phase columns are mrad. In the phase scan, `phase_step_mrad` increments the selected setting and the response is in Hz. Columns containing `_se_` give one standard error. Wait-fit summary intercepts are rad and slopes are Hz. Phase-fit summary intercepts are Hz and slopes are Hz/rad. |
| Analysis and mirror settings | `analysis_mrad` adds a common terminal readout phase. `analysis_i_mrad` adds a phase on Ramsey/I only. `mirror_mrad` steps the closing X pulse axis. `closing` = +1 uses the same drive phase and −1 reverses it. |
| Sampled phase table | Model and synthetic first-acquisition phases are in mrad at each wait. The SE columns are model forecasts. |
| `cycle`, `slot`, `wait_us`, `injected_drift_hz` | Paired cycle and acquisition slot are one-based. Each cycle visits all four waits. Drift in Hz is simulation truth used during generation. |
| `n_plus_or_i`, `n_minus_or_x` | Shots per polarity for each method. The former denominates Ramsey + and tagged I. The latter denominates Ramsey − and tagged X. |
| `ramsey_plus_bright`, `ramsey_minus_bright`, `tag_i_bright`, `tag_x_bright` | Integer bright counts. For each method subtract the second bright fraction from the first. Tagged thus measures P(+Y given I) minus P(+Y given X). |
| `ramsey_gain_mrad`, `tagged_gain_mrad` | Per-wait conversion factors in mrad per unit bright-fraction difference. Multiply each observed difference by its factor before fitting. |
| Repeat fits | `ramsey_mrad`, `tagged_mrad`, `paired_mrad` and `lower_gain_mrad` give two intercepts, the directly fitted paired intercept, and the lower joint 95% bound on the improvement in absolute bias. |

## Identify detector inputs

A null `sampling.calibration` selects ideal assignment. When a measured histogram is imported, the input bins can come from hardware and the run's generated acquisitions remain synthetic. Record a traceable source ID or link, the detection window in µs, the integer threshold and the histogram's reuse terms. Source attribution and permissions apply to the embedded bins. Legacy calibrations can lack the window or terms. Treat omissions as unknown.

The histogram header is `photons,bright,dark`. Each row gives the integer photon count and the numbers of calibration shots in that bin for prepared bright and prepared dark. Optional `x_bright,x_dark` columns specify separate X-branch frequencies. A measured count **at or above** the threshold is assigned bright. Counts below threshold from prepared bright contribute to false dark. Counts at or above threshold from prepared dark contribute to false bright. Without the X-specific pair, both branches use the first pair.

## Validate a file

From the repository root, install `jsonschema[format]>=4.18,<5` with pip and run the validator on a compact archive or a full download. Omitting the path checks all shared runs. The validator also checks row widths, unique coordinates and count/repeat allocation across fields.

```sh
python _ci/validate_runs.py runs/reference-sweep.json full-run.json
```
