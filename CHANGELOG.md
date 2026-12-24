# Changelog

All notable changes to this repository are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [Semantic Versioning](https://semver.org/).

## Unreleased (0.3.0-dev.1)

- Added a [first experiment](simulator.html) with keyboard and touch inspection of the sweep. Readers can predict the two group signals, reveal them and compare sorting with a Hahn echo at 100 and 600 Hz jitter. [Review #25](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/25) prompted the jitter comparison, self-test and focus improvements. New sweeps open in contrast. Saved sweeps retain their recorded readout. The spin model and run format are unchanged.

- Linked the related project [Signals in Darkness](https://github.com/uwarring82/signals-in-darkness) from the README, the CodeMeta record and the two magnesium tests, and added a [review note on sequential hypothesis testing](reviews/2026-12-11-sequential-testing.md).

- Added a design study, [Which light did the ion scatter?](mg25-photon-tag.md), with `mg25_photon_tag.py` and `test_mg25_photon_tag.py`. A superposition of \|3,+3⟩ and \|2,0⟩, an echo and two readout windows record both the lost phase and the landing place of one ion. In the model, with assumed errors and photons in 5% of the shots, "dark twice" was a D1 photon in 63% of cases. A BDx photon cannot be certified in a single shot. These are predictions, not measurements.

- Escaped the vertical bars in the magnesium pages, the echo–twirl relation and the sensing note. The website had shown some of these paragraphs as tables.

- Stabilised long-fluence depumping scans and added the D2 π-to-cycling frequency interval to the per-session calibration record and workbench.

- Added twelve-state optical pumping, first-event probability matching, local field and detuning sensitivities, depumping calibration budgets and sequence-specific session audits to the [magnesium workbench](research/index.html).

- Added the [research workbench](research/index.html), finite-field weak-probe population model, independent fluorescence-template fit and [per-experiment calibration workflow](mg25-calibration.md).

- Added `mg25_levels.py` and `test_mg25_levels.py` (eight checks, pure Python). They give exact ²⁵Mg⁺ line strengths and decay branching and a first-order transfer estimate for the scattering benchmark. A [lab note](lab-notes/2026-12-02-mg25-red-transition.md) proposes σ⁺ D1 on F = 2 → F′ = 3 with r = \|2,+2⟩ and direct F = 3 readout.
- Added `arm_estimates` to `frame_schedule.py`. In a complete eight-shot Thue–Morse block the tagged difference cancels a common offset through quadratic order and retains the mean signed response. The pooled mean cancels the signed response through quadratic order and retains the mean offset. The [frame-schedule lab note](lab-notes/2026-12-02-frame-schedules.md#which-drift-each-arm-rejects-added-after-review-2-december-2026) and `TEAM.md` state this mirror symmetry.
- Added [lab notes](lab-notes/README.md): dated records of the discussion behind the echo–twirl relation, of a comparison between processing and sensing, and of the choice of frame schedule.
- Added `frame_schedule.py` and `test_frame_schedule.py` (sixteen checks). The generator writes Thue–Morse (Prouhet) frame schedules for two or more twirl types, with a random relabelling per block. The checks cover drift cancellation, balance, the timing leak from unequal cycle lengths, and the variance penalties of a fair coin.
- `TEAM.md` and the sensing note now recommend Thue–Morse blocks of 8 shots with equal cycle times. They state that a fair coin multiplies the variance of the raw pooled null by about 8.6 for pooled Y at φ = π/2 and V = 0.94 unless the pooling uses equal branch weights.
- Added a [derivation note](echo-twirl-relation.md) relating the Hahn echo and the channel twirl. Both are expansions of one group average: a Magnus series for the echo and a cumulant series for the twirl. They agree at first order. At second order the echo adds an order-dependent commutator and the twirl a dissipator. The note includes a literature map with a novelty assessment and a search record. `echo_twirl_relation.py` and `test_echo_twirl_relation.py` (ten checks, NumPy only) reproduce every number in it. The perspective gains one paragraph on the order-randomised control arm. The model, its default outputs and `echo_twirl.csv` are unchanged.

- Added scientific CI, built-site replay checks, a [versioned run schema and CSV guide](run-format.md), and an offline refit from exported counts. Shared histogram inputs record their detection window and reuse terms.

- Added seeded synthetic pilot acquisitions, measured fluorescence calibration, paired block drift and a repeated statistical decision with a zero-bias reference.
- Added branch-specific readout phase and RF recovery to the pilot and lab. The wait scan reports the signed intercept difference and its uncertainty. Archived runs retain their recorded model and predictions for comparison with recalculations.
- Added a browser simulation lab with detuning, wait and phase scans, downloadable results and a repository run collection.

- Added a [primary-literature review of twirling in sensing](twirling-in-sensing.md), with a reproducible ²⁵Mg⁺ sensitivity benchmark and an analytic transverse-drive example. The review also explains how to interpret a flip count in a dark-matter search.

- Modelled relative mirror azimuth and added a one-shift sensing plan with a four-wait phase fit, an autobalanced Ramsey comparator and explicit shot allocations.
- Added a terminal analysis-phase parameter and regression checks for signed detuning, phase bias, wait-specific backgrounds and weak-signal counting thresholds. The sensing note compares coherent demodulation with counting and gives the field conversion at the published bias.
- Added [Who finished at centre ice?](centre-ice.md), an introductory essay on Hahn refocusing and channel twirling. The rink analogy now connects gate errors in a processor with candidate counts in a dark-matter search.
- Linked the team’s theory questions to dedicated issues for the unitarity shot budget (#7) and auxiliary-record efficiency (#8). Issues #2–#4 now carry the time estimates and expected results from `TEAM.md`.
- The lead figure now shows signed Y and transverse contrast by frame and after pooling. Conditional Y is the primary statistic; the X comparison remains a refocusing control.
- Added experimental parameter flags, a scan that follows the selected interrogation time, and branch counts and Y uncertainty in the parameter record.
- Revised the project entry page (`TEAM.md`) with a prediction exercise, run budget and contribution guidance. Local `build/` outputs are ignored.
- Detuning labels in the CSV are rounded to 10⁻⁹ Hz, so scans at other T no longer print binary rounding residue. The default CSV is unchanged.
- The figure uses DejaVu Sans with fixed SVG identifiers and no timestamp. Byte reproducibility is verified for repeated runs in the same software and font environment.

## [0.2.0] – 2026-11-26

Review and FAIR pass. Details, evidence and open items are in [`REVIEW.md`](REVIEW.md); who did what is in [`CONTRIBUTORS.md`](CONTRIBUTORS.md).

### Added

- `echo_twirl.csv` and `echo_twirl.json`: the figure data (echo, pooled twirl and both twirl branches, all three Bloch components) with parameters, units, column definitions, derived numbers and software versions.
- `test_echo_twirl.py`: checks of the ideal limit, every number quoted in the text, the analytic jitter average, the branch-resolved fringes and the order-reversal scaling εδT²/4.
- `CITATION.cff`, `codemeta.json`, `references.bib`, `requirements.txt`, `LICENSE` (MIT, code), `LICENSE-CC-BY-4.0.txt` (text, figure, data), `CONTRIBUTORS.md`, `REVIEW.md`, `CHANGELOG.md`, `.gitignore`.
- README sections listing the files, how to cite, and the licences.

### Changed

- `echo_twirl.py`: parameters moved into an explicit `Params` record passed to every function (the ideal-limit check no longer rebinds module globals); outputs are written next to the script or to `--outdir`; the projection-noise estimate quoted in the perspective is now computed by the script (the shot number was defined but unused); a `closing` parameter selects whether the frame is closed with the same π pulse or a phase-reversed one. Default numerical results are unchanged.
- `echo_twirl.svg`: regenerated without a timestamp and with fixed element identifiers, so identical inputs give identical bytes; title, description, creator and licence are embedded.
- Links to arXiv PDFs and a publisher landing page replaced by arXiv abstract pages and DOIs; journal references added for the two 1996 Bennett et al. papers, Wang et al. and Yi et al.

### Fixed

- The text described the closing operation as the inverse of the opening one, while the model applies the same π pulse twice, so the two pulse-area errors add. The text now states the convention and gives the values for both.
- “Visibility” (0.25%) and the tabulated signed X quadrature (0.002) at the null referred to different quantities without saying so; both are now named.
- Verified Evert et al. against the arXiv v2 PDF and HTML. Figure 7(c) compares performance with randomised compiling. Figure 4 depicts a crosstalk graph. Verified Bennett v1 and the Freiburg parameter sources in the review record.
- Biercuk et al.: the system (⁹Be⁺ crystals in a Penning trap) is now stated, since the row sits beside single-ion work.

## [0.1.0] – 2026-11-26

Initial release (commit `3f2e268`): 60-second summary, perspective and experimental proposal, simulation script and figure.
