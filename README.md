# From Hahn to Twirling in 60 Seconds

**[Try the one-minute experiment](https://uwarring82.github.io/from-hahn-to-twirling-in-60-seconds/simulator.html)** · At a quarter turn the average spin signal nearly disappears. Are the two groups both weak, or strong and opposite? Predict first, then select **Show both groups**. Try **½ turn**. Finally, press **Try 600 Hz at ¼ turn**, the button that appears after selecting **Show both groups**. Which arrows get shorter?

**AI-assisted work: model predictions, not measurements, not yet reviewed by a person.**

[Research settings](https://uwarring82.github.io/from-hahn-to-twirling-in-60-seconds/simulator.html#mode) · Reverse the closing pulse, change the shot budget or run the sensing pilot. [Model and counting check](lab-notes/2026-12-23-first-experiment.md)

[Research workbench · theory, experiment and numerics](https://uwarring82.github.io/from-hahn-to-twirling-in-60-seconds/research/) — explore polarisation-resolved ²⁵Mg⁺ scattering, calibrate a session and refit fluorescence counts. [Calibration guide](mg25-calibration.md)

[Start here · predict the outcome, reproduce the baseline and explore open work](TEAM.md)

[Read the essay · Who finished at centre ice?](centre-ice.md)

[What can a quantum twirl buy a sensor?](twirling-in-sensing.md) follows the evidence from NV magnetometry, ion motion and optical clocks to two tests with ²⁵Mg⁺.

Both projects start from experiments of the same trapped-ion group, and both ask what a fading spin signal means. In 2014, a scattered photon destroyed the spin's coherence, and this loss was the signal. In 2016, the spin shared its state with the ions' vibrations, and time averages of the spin approached a thermal value although the whole system stayed isolated. A signal can also fade for a simpler reason: we average over opposite results. A fading signal alone does not tell you which of these happened. [Thermalization lab](https://uwarring82.github.io/clos-2016-lab/) · [Clos et al., Phys. Rev. Lett. 112, 113003 (2014)](https://doi.org/10.1103/PhysRevLett.112.113003) · [Clos et al., Phys. Rev. Lett. 117, 170401 (2016)](https://doi.org/10.1103/PhysRevLett.117.170401).

**A spin echo cancels phase within one shot.** Imagine a steady field that makes a spin turn a little faster than expected. A halfway pulse flips the spin. The phase it gains before the pulse is unwound afterward, so the spin refocuses. If the field itself reverses at the halfway point, the two phase contributions add. This lets an echo sense an alternating field against a steady background.

**Our quantum twirl combines two versions of the whole shot.** In one version we leave the spin alone (I). In the other we flip it before the sensing interval and flip it back afterward (X). The same field then produces opposite phases, +φ and −φ. Giving the two branches equal weight produces the twirl. For a spin starting along +X, the ideal average points along X with component cos φ. At φ = π/2 it vanishes even though each spin points along +Y or −Y. At φ = π both branches point along −X.

**A sensor can use both.** Put an echo inside each branch and time its halfway pulse to the field reversal. Then keep the branch label with each Y measurement. The alternating field gives opposite signals in I and X, so subtracting the two branch means reveals the signal and cancels an additive readout offset shared by both. The same records can also be averaged with equal weights to obtain the pooled twirl.

![Predicted transverse contrast and Y quadrature for the echo, individual branches and pooled record](echo_twirl.svg)

## What the ion would measure

For T = 200 µs the nominal null is at 1.25 kHz. The predicted branch-resolved signal is **P(+Y &#124; I) − P(+Y &#124; X) = 0.941 ± 0.008** (1,000 shots per branch, one projection-noise standard error). The branch Y quadratures are +0.943 and −0.939. Each branch retains about 94% transverse contrast, yet their equal-weight mixture has contrast 0.0025. In an ideal detuning experiment the branches have identical X, so an X zero crossing alone also occurs in ordinary Ramsey. The echo retains contrast 0.9493. These are model predictions. The 50 kHz microwave Rabi frequency, +1% pulse amplitude error, 100 Hz rms shot-static jitter and 95% base visibility are illustrative. The model closes each frame with the same π pulse, so pulse-area errors add; reversing the closing pulse phase reverses its drive error, leaves its detuning term unchanged and lowers the pooled residual to 0.04%. The Freiburg registry assigns the 114 µs Ramsey time to the stretch-state microwave transition. The spectroscopy laser is off in the proposed comparison. In the published experiment it was the loss of coherence through scattering that supplied the optical signal. [Freiburg parameters](https://single-25mg-plus-d679f9.pages.uni-freiburg.de/content/experiment/parameters.yaml) · [Clos et al., PRL 112, 113003 (2014), Fig. 2](https://doi.org/10.1103/PhysRevLett.112.113003).

## Three meanings of averaging

| Object | Physical implementation | What survives |
|---|---|---|
| Hamiltonian | Evolve successively in two toggling frames | At leading order, terms invariant under X conjugation. Refocusing of static Z detuning is exact. |
| Channel | Apply a randomly conjugated process and pool the outputs | The group-invariant part of the process. For ideal pulses this is a dephasing channel with phase-flip probability sin²(φ/2). Finite pulses add a small Z component. |
| State | Apply a random group element to the prepared state and average | The invariant components of the state. A bilateral rotation preserves singlet weight. |

An ensemble can implement a state twirl by spatial averaging in one acquisition. The distinction is between composing evolutions and averaging outcomes over an unresolved label. [Anwar et al., PRA 71, 032327 (2005)](https://doi.org/10.1103/PhysRevA.71.032327).

## Where the word came from

Hahn demonstrated spin echoes in 1950. Haeberlen and Waugh described cyclic control with average-Hamiltonian theory in 1968. In November 1995 Bennett and colleagues described random bilateral rotations for entanglement purification. The earliest explicit use of the technical noun **twirl** verified in this review is the first version of Bennett, DiVincenzo, Smolin and Wootters, dated **23 April 1996**. Oral coinage and the first appearance of the exact phrase “quantum twirl” remain undetermined. [Hahn](https://doi.org/10.1103/PhysRev.80.580) · [Haeberlen and Waugh](https://doi.org/10.1103/PhysRev.175.453) · [November 1995 preprint](https://arxiv.org/abs/quant-ph/9511027), published as [PRL 76, 722 (1996)](https://doi.org/10.1103/PhysRevLett.76.722) · [April 1996 preprint, v1](https://arxiv.org/pdf/quant-ph/9604024v1#page=22), published as [PRA 54, 3824 (1996)](https://doi.org/10.1103/PhysRevA.54.3824).

## What others have demonstrated

Single-NV sensing showed that randomising decoupling-block phases suppresses spurious spectral lines. Superconducting transmons have combined dynamical decoupling and randomised compiling in one circuit. A single-ion photon-scattering experiment showed that recovering information from the photon can enable conditional spin correction. [Wang et al., PRL 122, 200403 (2019)](https://doi.org/10.1103/PhysRevLett.122.200403) · [Evert et al., arXiv:2403.07836v2, Fig. 7](https://arxiv.org/html/2403.07836v2) · [Akerman et al. (2012)](https://doi.org/10.1103/PhysRevLett.109.103601).

## Run or extend the study

With Python 3.9 or later, NumPy and Matplotlib installed (`pip install -r requirements.txt`), run `python echo_twirl.py`. It prints five detuning points, checks the ideal limit, and regenerates the figure together with its data (`echo_twirl.csv`) and a metadata record (`echo_twirl.json`). `python -m pytest` checks every number quoted here against the model. The [perspective and experimental proposal](echo_twirl_perspective.md) gives the source-by-source platform comparison, readout statistics, and a follow-up test: add a transverse field and reverse the order of the two noncommuting evolutions. The order-sensitive signal is a prediction for a future experiment.

**How are the two related?** To first order in T both keep only the group average of the Hamiltonian. At second order the twirl adds a dissipator and the echo adds an order-dependent commutator. The [derivation note](echo-twirl-relation.md) works this out with `python echo_twirl_relation.py`. The [lab notes](lab-notes/README.md) record the discussion behind it, the comparison of processing and sensing, and the choice of a Thue–Morse frame schedule (`python frame_schedule.py`).

To reproduce the sensing note’s terminal-phase injection, run `python echo_twirl.py --analysis-phase 0.020 --no-figure --outdir build/phase20`. The argument is an additive phase in radians. To step the closing π-pulse axis, use `--mirror-phase 0.020` instead. Run `python sensing_pilot.py` for the [injection-free wait scan and shot budget](twirling-in-sensing.md#the-one-shift-bias-measurement). The [sensing note](twirling-in-sensing.md) gives the comparison with ordinary phase-cycled Ramsey and the counting thresholds.

[White-paper proposal · Can one ²⁵Mg⁺ ion tell which probe scattered?](mg25-scattering-benchmark.md) suggests a blind comparison of BDx and D1 repumper scattering with echo and population readout. [Comment on the proposal](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/17).

## Save and share a simulation

The [simulation lab](simulator.html) runs locally in the browser. Download JSON for settings, model revision, fitted summaries and every predicted point, or CSV for numerical analysis. **Open run file** retains the recorded predictions and recomputes them. The comparison identifies the two model versions and source commits, reports the largest absolute change in each unit and flags unmatched fields or scan coordinates. Original v1 runs use the zero-transient defaults. You can download the original record or save a fresh calculation with the current model revision. An optional run note records the question or hardware assumptions. The wait and phase scans show one-standard-error projection-noise forecasts for the specified shot allocation. The protocol and units follow [the Python model](echo_twirl.py) and [the sensing pilot](sensing_pilot.py).

**Save to repository** prepares a uniquely named JSON record in `runs/`. Confirm the file on GitHub with your usual commit or pull-request workflow. The compact record contains all inputs and the numerical summary. To archive every row as well, upload the downloaded JSON to the same folder. Pages builds `runs/catalog.json` with Jekyll to list merged files. Adding `.nojekyll` disables that catalogue and leaves only the built-in collection in the lab. Compare the [zero-offset precision budget](simulator.html?run=one-shift-budget.json) with an [illustrative RF recovery transient](simulator.html?run=rf-history-example.json). Open the [synthetic pilot](simulator.html?run=synthetic-projection-budget.json) to draw bright counts, vary RF history or drift, and repeat the decision 1,000 times. Download the first acquisition’s block counts or all repeat fits as CSV. JSON includes the seed, sampler revision, optional calibration and the model settings. Full JSON also keeps the count and fit tables. For measured readout, import `photons,bright,dark` (or add `x_bright,x_dark`) with one integer photon bin and prepared-state shot frequencies per row. Enter the calibration ID and minimum bright count; the calibration travels with any shared run. The [run format and CSV guide](run-format.md) includes the JSON Schema, calibration provenance and an offline refit command. Browser-model and sampling regression checks run with `node --test test_*.mjs`.

## Files

| File | Content |
|---|---|
| `README.md` | The 60-second summary |
| [TEAM.md](TEAM.md) | Prediction exercise, reproducible commands and experimental tasks |
| [Maintainer handoff](HANDOFF.md) | CI checks for the physics and Pages, followed by FAIR run metadata and release archiving |
| `echo_twirl_perspective.md` | Perspective and experimental proposal (discussion draft) |
| [echo-twirl-relation.md](echo-twirl-relation.md) | Derivation note: echo and twirl as Magnus and cumulant expansions of one group average, with a literature map |
| `echo_twirl_relation.py`, `test_echo_twirl_relation.py` | Superoperator checks of the derivation note (NumPy only) |
| `frame_schedule.py`, `test_frame_schedule.py` | Thue–Morse (Prouhet) frame schedules for two or more twirl types, with drift-cancellation and variance checks |
| [lab-notes/](lab-notes/README.md) | Dated discussion records: who proposed what, what was checked or corrected, what remains open |
| [reviews/](reviews/2026-12-11-sequential-testing.md) | Review note on sequential hypothesis testing: possible savings for the magnesium tests and overlap with Signals in Darkness (AI-written, not yet checked by a person) |
| `echo_twirl.py` | Finite-pulse Bloch model; regenerates the three files below |
| [sensing_pilot.py](sensing_pilot.py) | Forecast phase intercepts and slope uncertainties for the four-wait bias scan |
| `echo_twirl.csv` | Predicted Bloch vectors versus detuning: echo, pooled twirl and both twirl branches |
| `echo_twirl.json` | Parameters with units, column definitions, derived numbers and software versions for the CSV |
| `echo_twirl.svg` | Figure drawn from the CSV; title, creator and licence are embedded |
| `test_echo_twirl.py` | Checks of the ideal limit, the quoted numbers and the order-reversal scaling |
| `references.bib` | All cited sources with DOIs or arXiv identifiers |
| `CITATION.cff`, `codemeta.json` | Citation and software metadata |
| `CHANGELOG.md`, `CONTRIBUTORS.md`, `REVIEW.md` | Version history, contributions including AI assistance, and the review record with the source-verification table |

All numbers are model predictions with illustrative parameters. The repository contains no measured data.

## Related project

[Signals in Darkness](https://github.com/uwarring82/signals-in-darkness) asks how quickly a stream of single-shot quantum-clock readouts reveals that the noise has changed, and which operating point (where on the fringe to measure) detects it sooner. It shares this project's binary records, stopping rules, error rates and concern about drift. A [review note on sequential hypothesis testing](reviews/2026-12-11-sequential-testing.md) works out what that could mean for the two magnesium-ion tests here.

## Cite and reuse

Cite this work using [`CITATION.cff`](CITATION.cff) (GitHub: “Cite this repository”). No DOI has been minted yet; until an archived release exists, cite the repository URL with the version and commit.

Python and JavaScript code, tests, workflows, the HTML/CSS interface and the run schema use the [MIT License](LICENSE). Project-authored scientific prose, figures, bibliographic and citation metadata, reference predictions and synthetic count data use [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Imported detector histograms retain their source attribution and reuse terms in `sampling.calibration`. Contributions and the use of AI assistance are recorded in [`CONTRIBUTORS.md`](CONTRIBUTORS.md).
