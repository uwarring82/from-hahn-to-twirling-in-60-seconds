# What can a quantum twirl buy a sensor?

*A literature review and a proposed measurement with a single ²⁵Mg⁺ ion · 1 December 2026*

Two aluminium clocks can lose their individual Ramsey fringes and still measure a frequency difference. A magnesium ion can register how hard it was pushed even when the direction of the push in motional phase space is unknown. Both results invite a practical question for a sensor designer. If an operation makes two preparations or two outcomes indistinguishable, which physical quantity can the apparatus still measure? [Clements et al., Eqs. 2–3](https://doi.org/10.1103/PhysRevLett.125.243602) · [Wolf et al., Figs. 1–2](https://doi.org/10.1038/s41467-019-10576-4)

## What is averaged, and when?

| Operation | What the apparatus does | What the record can tell us |
|---|---|---|
| Channel twirl | For each run, conjugate the whole sensing process by a chosen group element and its inverse. Give the branches their prescribed weights. | The pooled channel retains symmetry-invariant responses. Any parameter dependence that changes sign between two otherwise identical branches disappears from their mean. |
| Tagged runs or phase cycling | Keep the control setting with each outcome. Combine the conditional means with a chosen sign or phase. | A difference selects a signal that changes sign and rejects an additive offset shared by both settings. A deterministic balanced cycle suffices. |
| Echo or randomised dynamical decoupling (DD) | Compose several control intervals during one interrogation. The order and timing act on the same spin. | A static Z shift refocuses in an ideal Hahn echo. A suitably timed AC field can still accumulate phase. Randomising pulse-block phases can suppress specific spectral artefacts. |
| Unresolved shared reference | Average over the same unknown phase acting on two probes, then read a joint observable. | A difference phase can survive in correlations after both single-probe fringes disappear. |

For a fixed experiment one can always ignore a stored label later. Discarding it cannot increase the maximum information available from those same data. The practical gains come from rejecting a systematic error, choosing a readout that works without a reference, or changing the control so that an unwanted interaction adds less coherently. A state twirl applied after encoding and a twirl of the encoding channel are different experiments. Šafránek, Ahmadi and Fuentes derive conditions under which losing a reference removes some, none or all of the encoded Fisher information. [Theory of imperfect reference frames](https://doi.org/10.1088/1367-2630/17/3/033012)

## Measurements that survive an unknown frame

**A common optical phase can disappear while two clocks keep time against each other.** Clements et al. interrogated two independent ²⁷Al⁺ clocks synchronously with a shared laser and measured the product of their binary outcomes. For ideal product-state probes the parity at a common phase θ is cos(φ₁ + θ) cos(φ₂ + θ). Averaging uniformly over θ leaves ½ cos(φ₁ − φ₂). Averaging the two individual fringes first would give zero for each and lose that information. The experiment observed inter-clock coherence for interrogations as long as 8 s after stabilising differential optical-path noise. The factor ½ is a contrast cost. Common laser phase wandering supplies the effective average here. No deliberate random pulse or entangling gate is required. [Clements et al., Eqs. 2–4 and experiment](https://doi.org/10.1103/PhysRevLett.125.243602)

**A number state can register a displacement of unknown phase.** Suppose a force displaces an oscillator by amplitude r at unknown phase θ. Uniformly averaging the displacement channels over θ is a phase twirl. For an initial number state n, the probability of finding n again is exp(−r²) [Lₙ(r²)]² for *every* θ, where Lₙ is a Laguerre polynomial. Wolf et al. drove a single ²⁵Mg⁺ ion and measured this return probability for n = 0, 1 and 2. At r = 0.59 their n = 1 measurement gave Fisher information 5.37 ± 0.63 per shot in their dimensionless amplitude convention. At the same displacement the measured n = 0 value was 2.36 ± 0.30. The ideal ground-state benchmark is 4. Their amplitude scan held the drive phase fixed. Phase independence follows from the symmetry of the preparation and measurement. The metrological gain comes from the Fock probe and its readout. Oh et al. separately treat displacement and squeezing with a phase-randomised process and number-resolved detection. [Wolf et al., Figs. 1–2 and Methods](https://doi.org/10.1038/s41467-019-10576-4) · [Oh et al., theory](https://doi.org/10.1088/1367-2630/abd0b8)

**An unknown rotation axis can leave its angle measurable.** Song et al. prepared a singlet of two superconducting qubits, rotated one qubit and measured whether the pair returned to the singlet. For rotation angle α about any axis, the ideal return probability is ∣Tr U/2∣² = cos²(α/2). Averaging over axes leaves the same probability. Their experiment compared sensing strategies with and without entanglement. The ideal singlet protocol has one unit of Fisher information per use about the angle in radians at regular operating points. It gives no axis direction and has an angle ambiguity outside a chosen interval. A related theoretical route by Imai, Gühne and Tóth uses several copies and randomised observables to access invariants in nonlinear metrology. The additional probe, copies or joint measurements belong in the resource budget. [Song et al., Fig. 3](https://doi.org/10.1103/PhysRevLett.132.260801) · [Imai et al., theory](https://doi.org/10.1103/988w-6tpf)

## What phase cycling and pulse randomisation have demonstrated

| Primary study | Operation and measured result | Implication for the ion |
|---|---|---|
| Bodenhausen, Kogler and Ernst (1984), NMR methods | Pulse and receiver phase cycles select coherence-transfer pathways. The signed or phase-weighted receiver sum distinguishes pathways with different phase dependence. [Original paper](https://doi.org/10.1016/0022-2364%2884%2990142-2) | The difference between our two tagged Y signals is a two-setting instance of this selection principle. Random ordering is optional and can help distribute drift. |
| Hart et al. (2021), diamond imaging | Four microwave phase settings isolated double-quantum magnetometry from residual single-quantum signal. Relative to their single-quantum Ramsey reference, the response to a common frequency shift fell by a factor of 96 for four settings and about seven for two. [Fig. 3 and accompanying text](https://doi.org/10.1103/PhysRevApplied.15.044020) | This is measured rejection of a specified nuisance. A hundredfold rejection factor does not imply a hundredfold improvement in field resolution. |
| Loretz et al. (2015) and Wang et al. (2019), single NV spins | Finite pulse widths can produce harmonic responses that confuse nuclear-species assignment. Wang et al. changed the common phase of each successive DD block. The intended AC response persisted while spurious peaks were suppressed. [Origin of the harmonics](https://doi.org/10.1103/PhysRevX.5.021009) · [Randomised-block experiment](https://doi.org/10.1103/PhysRevLett.122.200403) | A change of pulse phase inside an interrogation can test whether a peak follows the control. This is a different implementation from choosing one frame per complete Ramsey shot. |
| Kotler et al. (2011) and Sanner et al. (2018), trapped-ion spectroscopy | Kotler et al. mixed a time-dependent signal with synchronous spin control on Sr⁺. Sanner et al. used short and long Ramsey interrogations and feedback on ¹⁷¹Yb⁺ to remove probe-induced clock shifts. [Single-ion lock-in](https://doi.org/10.1038/nature10010) · [Autobalanced Ramsey](https://doi.org/10.1103/PhysRevLett.120.053602) | A tagged Y difference demodulates *across* shots. AC frequency filtering requires timing within a shot. Autobalancing uses a second dark time to separate clock detuning from pulse-related phase shifts. |
| Lancaster et al. (2026), DD sensing tests | Experiment and simulation showed that pulse errors can affect sensing response and measured coherence time differently. They also investigated off-resonant coupling out of the qubit. [Paper](https://doi.org/10.1103/lb3n-qply) | A longer echo decay alone is insufficient evidence of better sensitivity. Measure the slope for a calibrated target and check leakage. |

Random control can also change the quantity being estimated. Huang et al. design pulse correlations to measure linear functionals of a noise spectrum and reconstruct sparse spectra. The reported order-of-magnitude speedup was obtained in simulations of quantum dots. It assumes structure in the spectrum and supplies no measured sensitivity gain for a DC ion magnetometer. [Theory and simulation (2025)](https://doi.org/10.1103/PhysRevApplied.23.054090)

## Two tests for the magnesium ion

The proposed qubit uses the 3s ²S₁/₂ ground-state hyperfine clock pair of ²⁵Mg⁺, ∣F = 3, m_F = 0⟩ and ∣F = 2, m_F = 0⟩. The splitting is about 1.789 GHz. Its first derivative with respect to magnetic field vanishes at zero field. For these two m_F = 0 states, the low-field Breit–Rabi expansion gives ν(B) ≈ ν(0) + kB², where k = [(g_J − g_I)μ_B/h]²/[2ν(0)] ≈ 0.219 Hz/µT². Here both g factors use Bohr magnetons. At the 0.58 mT bias used by Clos et al., the local slope 2kB is about 254 Hz/µT. There a longitudinal field change of 39 nT gives 10 Hz, 74 nT gives 18.9 Hz and 4.9 µT gives about 1.25 kHz. These are local ordinary-field equivalents at that published bias. We choose the clock pair for coherence. At the same bias the ∣3,3⟩ ↔ ∣2,2⟩ hyperfine transition has a Breit–Rabi slope of about −23.3 kHz/µT for the positive transition frequency, roughly 90 times larger in magnitude. The model accepts detuning directly. A search for a particular dark-matter coupling needs its own matrix element and a calibration at the operating field. [Clos et al., Fig. 1 and clock states](https://doi.org/10.1103/PhysRevLett.112.113003) · [Brewer et al., ²⁵Mg⁺ constants](https://doi.org/10.1103/PhysRevA.100.013409)

### 1. Signed detuning with the frame bit retained

Prepare +X, allow a detuning f in Hz to act for time T, and measure Y. The free-evolution phase is φ = 2πfT. Suppose the analysis adds the same terminal phase φ₀ to either branch, after its last control operation. With ideal flips, contrast V and a common additive assignment offset b in probability units, the +Y probabilities are pᵢ = ½[1 + V sin(φ + φ₀)] + b and pₓ = ½[1 + V sin(−φ + φ₀)] + b. Sorting by the frame bit gives two observables.

| Observable | Mean | What it measures near zero detuning |
|---|---|---|
| Difference D = pᵢ − pₓ | V sin φ cos φ₀ | Signed detuning. The common phase changes the slope by cos φ₀ and gives zero intercept for ideal flips. |
| Half-sum (pᵢ + pₓ)/2 | ½ + b + ½V cos φ sin φ₀ | A monitor for common phase. Inferring φ₀ requires independent knowledge of b or another readout polarity. |

In ordinary phase-cycled Ramsey, alternating the final readout between +Y and −Y reverses the whole fringe. The probability difference rejects the same b and gives V sin(φ + φ₀), with an apparent detuning φ₀/(2πT) near zero. The tagged pair reverses the phase accumulated *between* its mirrors. Two ideal π pulses about the same equatorial axis conjugate a Z rotation to its inverse for any common pulse-axis azimuth. A mismatch between their axes or a branch-dependent transient can leak into D. A phase shift accumulated in the free interval follows the signal. Preparation and analysis pulses are ideal in this comparison.

Selecting an observable by its sign under a switch has precedents in NMR coherence-pathway selection and in the reversal channels of electron-EDM measurements. ACME explicitly tracked the relative preparation and readout angles. Sanner et al. separated pulse-related phase shifts from detuning using two Ramsey durations and feedback. The calculation here applies that symmetry reasoning to the two branches of this ion sequence. [Bodenhausen et al.](https://doi.org/10.1016/0022-2364%2884%2990142-2) · [ACME, experimental switches and phase systematics](https://doi.org/10.1088/1367-2630/aa708e) · [Autobalanced Ramsey](https://doi.org/10.1103/PhysRevLett.120.053602)

For independent binary shots with 0 < V < 1 and b = φ₀ = 0, the Fisher information per shot about φ is V² cos²φ / (1 − V² sin²φ) for tagged Y and V² sin²φ / (1 − V² cos²φ) for pooled X. Ordinary Ramsey in Y already attains the first expression. What distinguishes tagged Y here is its rejection at zero detuning of a terminal phase that is even under conjugation. Pooled X loses the sign near zero and reaches maximal slope at φ = π/2. That quarter turn is a good place to show the opposite Y branches. Zero detuning is a better place to measure a small signed shift.

The default finite-pulse model assumes T = 200 µs, 95% baseline contrast, a 50 kHz Rabi rate, a +1% pulse-area error and 100 Hz rms shot-static detuning jitter. The detuning stays on during the pulses. Both bracketing pulses use the same drive phase. The following are prospective calculations. The 100 Hz is an illustrative scatter in the relative microwave frequency, independent between shots. It is not a measured magnetic jitter or clock linewidth. Actual reference drift may be correlated. [Model and conventions](echo_twirl.py) · [Baseline parameter record](echo_twirl.json)

| Quantity | Default model | Experimental interpretation |
|---|---:|---|
| D at −10 Hz / +10 Hz | −0.011835 / +0.011835 | A signed change of about 1.18 percentage points from zero. |
| Local slope of D at zero | 0.0011835 per Hz | For 1,000 shots in each branch, the projection-noise standard error of D is 0.02236, equivalent to 18.9 Hz in this one block. |
| D at +1.25 kHz | +0.94094 | A large branch split at the nominal quarter turn. |
| Bias from a 0.01 difference between branch readout offsets | 8.45 Hz near zero | A one-percentage-point differential artefact is comparable to the proposed 10 Hz signal. |

At 200 µs, both signed estimators give approximately 8.45 Hz projection noise for 10,000 balanced shots. The numerical coincidence with the 8.45 Hz bias above occurs because the standard error of D at mid-fringe is 0.01 for that allocation. More shots reduce the uncertainty while a fixed differential offset persists. Each π pulse takes 10 µs, so the X branch adds 20 µs before padding. Use the measured cycle time and fringe slopes to compare precision. The experimental question is whether tagging reduces bias. Three calibration controls distinguish the origins of an apparent frequency shift.

| Perturbation | Expected diagnostic |
|---|---|
| Add a known common offset b to the two assignment probabilities in a synthetic readout control | Fixed Y is biased. Both differences cancel b. Moving a discriminator threshold on stored fluorescence changes contrast and offset together. It diagnoses readout sensitivity and does not inject a physical offset. |
| Step the microwave reference | Fixed Y, phase-cycled Ramsey and tagged I/X all follow the relative detuning. An independent reference is needed to distinguish source drift from an ion frequency shift. |
| Programme a common terminal analysis-phase offset with the same sign convention in both branches | Ordinary phase-cycled Ramsey shifts its zero. Tagged I/X retains its zero to the accuracy of the mirrors and changes its gain. Reverse the programmed phase and repeat at 0 and ±10 Hz to separate intercept and gain. |

The finite-pulse model implements the third injection as a Z rotation by +φ₀ on the final Bloch vector, equivalent to rotating the ideal analyser axes by −φ₀. The table divides each signed output by its own zero-offset slope. Use `--analysis-phase 0.020` to reproduce the first offset in radians.

| Added phase | Apparent Hz at 0 Hz, phase-cycled Ramsey | Apparent Hz at 0 Hz, tagged I/X | Apparent Hz at +10 Hz, tagged I/X |
|---:|---:|---:|---:|
| +20 mrad | +15.9 | −0.00013 | 10.00 |
| +50 mrad | +39.8 | −0.00032 | 9.99 |

The small residual comes from unequal final X components of the finite-pulse branches. The pulse axes impose a much tighter experimental constraint. Write Δθ for the closing π-pulse azimuth minus the opening one, after accounting for the intentional drive sign. An ideal equatorial π pulse at azimuth θ maps a spin angle α to 2θ − α. The flipped branch therefore finishes at −φ + 2Δθ. Including the terminal phase gives D = V cos(φ₀ + Δθ) sin(φ − Δθ). Near the origin the inferred phase is φ − Δθ. The factor of two from the second mirror is cancelled by the half-difference in D.

At 200 µs, a +20 mrad step on the closing mirror gives **−15.92 Hz** apparent detuning at true zero in the finite-pulse model. The same step on the analyser gives ordinary Ramsey +15.91 Hz. A 1 Hz bias budget allows only about **1.26 mrad** of systematic differential mirror phase. An amplifier or RF switch could deliver a different phase after a short gap following preparation and after a dark wait. The model accepts the delivered phase as a parameter. Its value and dependence on prior pulse timing must be measured. Use `--mirror-phase 0.020` with `--analysis-phase 0` to simulate the mirror step. The CSV scan and its nominal null use the matched-mirror detuning grid.

**The two branches reach the analyser with different RF histories.** On I the analysis π/2 follows the dark wait. On X it follows the closing π pulse after a short gap. Padding I with RF off equalises elapsed time but still leaves a long off-time before analysis. The common φ₀ used above is therefore an experimental assumption. Write aᵢ and aₓ for the phases added at readout and Δθ for the delivered mirror mismatch. For ideal flips with negligible guard gaps the two spin angles are φ + aᵢ and −φ + 2Δθ + aₓ. Near mid-fringe the inferred tagged phase is

**φ + (aᵢ − aₓ)/2 − Δθ.**

Ordinary Ramsey reads φ + aᵢ. If the transient appears only on I and the mirrors agree, tagging halves its bias. A mirror mismatch can reinforce or cancel the residual. With the default finite pulses, at zero detuning and T = 200 µs, the lab gives the following tagged readings. Set the common terminal phase to aₓ and the extra I terminal phase to aᵢ − aₓ.

| aᵢ (mrad) | aₓ (mrad) | Apparent tagged detuning (Hz) |
|---:|---:|---:|
| 20 | 20 | −0.00013 |
| 20 | 0 | +7.96 |
| 0 | 20 | −7.96 |
| 40 | 0 | +15.92 |

A 1 Hz bias allowance corresponds to 2.51 mrad of branch-differential terminal phase *if the mirrors agree*. When both errors are present, the allowance applies to their signed combination. A small tagged intercept by itself cannot bound either error.

**An off-time model for the wait scan.** Let the delivered RF azimuth relative to its settled value be h(t) = A exp(−t/τ) at the start of each pulse, where t is the interval since RF switch-off. The preparation follows a long idle and defines zero. A positive physical analyser azimuth subtracts from the observed spin angle. The model uses a free guard g at each end of the sequence, includes detuning during these guards and during the mirrors, and treats preparation and analysis as ideal rotations. The off-times below specify the illustrative timing without RF-off pulse-width padding.

| Sequence | Before opening mirror | Before closing mirror | Before analysis |
|---|---:|---:|---:|
| I / ordinary Ramsey | — | — | T + 2g |
| X | g | T | g |
| Echo | T/2 + g | T/2 | g |

For illustration, take A = +20 mrad, τ = 150 µs and g = 5 µs at zero true detuning. After per-wait gain calibration, a straight-line fit over 100–800 µs gives apparent slopes +1.86 Hz (Ramsey) and +3.12 Hz (tagged). The nonlinear pulse response projects partly onto the fitted slope. The gains use a ±1 Hz dither with the same RF history at each wait and the programmed phase offsets set to zero. Reproduce with `python sensing_pilot.py --history-amplitude 0.020 --history-tau 0.000150 --pulse-gap 0.000005`. The transient parameters are illustrative. [Open this RF-history run](simulator.html?run=rf-history-example.json) · [Open the zero-offset precision budget](simulator.html?run=one-shift-budget.json)

#### The one-shift bias measurement

**Measure the microwave phase before taking ion data.** On a phase-referenced pickup, replay the actual preparation, both mirror slots and the analysis pulse for each branch and wait, including padding. Measure phase during the driven portion of each pulse over the relevant off-times, with repeats to estimate uncertainty. Use the measured phases or a fitted recovery curve to predict aᵢ(T), aₓ(T) and Δθ(T), and check the prediction at a held-out gap. A single exponential is useful only over the range the pickup supports. Compare the predicted signed residual with the bias budget. A matched-history identity on I is another control if its own pulse-area and phase errors are characterised.

**First take ion data with programmed offsets at zero.** Interleave ordinary phase-cycled Ramsey (±Y) and tagged I/X at T = 100, 200, 400 and 800 µs. Balance method, wait and polarity or branch within each short time block. Within a block, order the I/X branches as a Thue–Morse sequence (blocks of 8, random complement per block) and pad both branches to the same cycle length. For a shared additive offset sampled at the shot start or a common offset from it, equally spaced cycles cancel polynomial drift through degree two in the tagged difference. A 2% longer X cycle leaks 1% of a linear offset change per nominal cycle. Check actual sample times if padding moves the readout. Detuning drift reverses sign between branches and survives tagging. [Frame-schedule lab note](lab-notes/2026-12-02-frame-schedules.md) · [`frame_schedule.py`](frame_schedule.py) Time-stamp shots and retain RF off-times, phase words, outcome and complete cycle length. Measure each method’s signed detuning slope and contrast at each wait with a small symmetric dither. Use this calibration for gain only, so the natural zero survives.

Near mid-fringe, fit phase = a + 2πfT for both methods and their paired difference, allowing common detuning drift per time block and a free differential slope. Plot residuals against T and repeat a fixed T with a different RF history. For stable pulse phases the tagged intercept measures (aᵢ − aₓ)/2 − Δθ. Any component linear in T is degenerate with detuning in a single fitted slope. Ramsey carries the full variation of aᵢ(T), while tagged I/X carries half the terminal difference and the full mirror term. Compare the raw fits with fits including the pickup-derived phases at the recorded off-times, propagating pickup uncertainty. If a slope changes with RF history or the pickup cannot resolve the budget, report the remaining ambiguity. For excursions beyond the local linear fringe, fit the binomial response with measured contrasts.

**Shot allocation.** A cell is one method at one wait and includes both polarities or frame branches. These forecasts use the default contrast, jitter and finite pulses. Each intercept and the method difference have their own freely fitted slope. Uncertainties are one projection-noise standard error. Measure the actual cycle time before choosing the budget.

| Shots per cell | Shots for both methods and four waits | SE of either intercept | SE of tagged minus Ramsey intercept | Acquisition at 5 ms/shot |
|---:|---:|---:|---:|---:|
| 125,000 | 1 million | 2.62 mrad | 3.70 mrad | 1 h 23 min |
| 1 million | 8 million | 0.93 mrad | 1.31 mrad | 11 h 7 min |

Both intercepts in the zero-offset run are zero by construction. The table forecasts statistical precision. The example times exclude calibration, injections, servo time and interruptions. Start with the one-million-shot scan and retain balanced blocks if time runs short. The larger allocation shows what milliradian precision costs. Run `python sensing_pilot.py` for the default forecast or `python sensing_pilot.py --shots-per-cell 1000000` for the second row. Both print the four phase uncertainties, the fitted intercepts and the slopes. [Forecast and weighted fit](sensing_pilot.py)

**Rehearse the fit with synthetic counts.** The browser sampler draws four independent integer bright counts per wait and cycle (Ramsey +Y and −Y, tagged I and X). It forms the two signed probability differences from the counts, applies the per-wait gains, and fits phase against 2πT with a free slope. A separate weighted fit to the four paired phase differences gives the signed intercept plotted in the lab. Its uncertainty can differ from that of a difference of two separately weighted intercepts. The displayed lines and error bars show the drift-free means and conditional binomial standard errors. The hollow markers show one synthetic acquisition. The 1,000-repeat option keeps the first run and displays the spread of all fitted intercepts. Every export carries the synthetic label and seed. [Open the seeded one-shift budget](simulator.html?run=synthetic-projection-budget.json)

Each independent cycle visits all four waits in shuffled order. Within a wait block, both methods and all four settings see the same detuning. The optional block offset is Gaussian with the entered rms width. Adjacent blocks in a cycle have correlation 0.8, and each cycle starts with a fresh stationary draw. Changing detuning between waits can leak into either fitted intercept. A constant detuning across the complete scan mainly changes the slope. Matched responses reject common drift in the paired difference to first order. Different RF histories, unequal readout gains and fringe curvature can leave a residual. The full JSON and block CSV retain the acquisition order, injected detuning, shot allocations, bright counts and per-wait conversion gains. The exported `analyseCounts` routine refits these rows without using the injected detunings. The fit uses the observed signed fractions. For weighting only, it estimates each binomial variance from the pooled count with a half-count regularisation. [Compare the saved 20 Hz rms drift run](simulator.html?run=synthetic-paired-drift.json)

**Calibrate the readout from fluorescence.** Supply the bright- and dark-prepared photon-count histograms, their calibration ID and the integer threshold for a bright assignment, including equality. A detector with false-dark probability b and false-bright probability d maps a true bright probability p to q = d + (1 − b − d)p. The sampler draws classified counts with probability q, which marginalises the photon measurement exactly for a fixed threshold. A shared detector attenuates a probability difference. A 1% common misassignment rate therefore does not imply the 8.45 Hz bias in the table above. That bias requires a 0.01 *differential probability offset*. Separate X histograms can test this case. Set visibility to the independently estimated **pre-detection** contrast. The gains use the same threshold calibration. The simulation conditions on the supplied histograms and excludes their finite calibration-sample uncertainty.

For the decision rehearsal, the sampler estimates the joint covariance of the two fitted intercepts across independent paired cycles. It projects a 95% Hotelling ellipse onto \|a_Ramsey\| − \|a_tagged\| and counts runs whose lower bound exceeds the chosen target. The construction is calibrated for independent, approximately Gaussian cycle estimates. The optional gain uncertainty draws one independent multiplicative scale per method per experiment (log-scale standard deviation entered as a percentage), shared across its waits, and adds its first-order variance to the ellipse. With this allowance the region is approximate. Cycles receive equal weight. For uneven divisions of the shot budget the fit weights account for the actual per-cycle allocation. The independent zero-bias reference uses the same shot budget, target and pulse lengths, ideal assignment, no programmed phase offset, no recovery transient, no extra gain noise and no slow drift. Its pass fraction estimates the false-declaration rate for that null. At a different physical null, use the configured pass fraction. The hardware phase, bandwidth and slope checks in the shift decision still require ion or pickup data. [Confidence regions for a multivariate mean](https://online.stat.psu.edu/stat505/Lesson07)

**Controls after the unperturbed scan.** At 200 µs take five phase settings (−50, −25, 0, +25, +50 mrad) in shuffled, balanced blocks. Scan the common terminal phase and the closing-mirror phase separately. Plot inferred Hz against the programmed phase and fit a slope with an interval. The local ideal slopes for (Ramsey, tagged) in Hz/rad are approximately (+796, 0) for the terminal phase and (0, −796) for the closing mirror. Allocate and report shots for each scan separately. For scale, in the earlier two-sign, two-method design, 40,000 total shots give a tagged +50 minus −50 mrad difference with a 1σ uncertainty of 11.9 Hz. One million give 2.39 Hz. These are uncertainties on a *difference of two settings*. The programmed slopes check the wiring and analysis. The unperturbed intercepts establish what bias is present.

![Predicted five-point calibration. A terminal phase shifts Ramsey, while a closing-mirror step shifts tagged I/X with the opposite sign.](sensing-phase-controls.svg)

The lines fit the finite-pulse model at the five settings. Error bars forecast one standard error for 100,000 shots per method and setting (one million per panel, separate from the primary scan). The responding slopes are +795.5 and −795.1 Hz/rad, each with a forecast standard error of about 34 Hz/rad. Regenerate with `python sensing_pilot.py --calibration-figure sensing-phase-controls.svg`. Set `--calibration-shots-per-cell` to the budget available after the unperturbed scan.

**Autobalanced Ramsey is the third comparator.** With the ordinary Ramsey data at 100 and 800 µs, compute the two-wait estimate (phase_long − phase_short)/[2π(T_long − T_short)]. It cancels a constant terminal phase. This retrospective estimate shares data with the ordinary fit. For an active comparison, interleave a phase-congruent short/long pair, servo the analysis phase on the short cycles and the frequency on the long cycles, and retain both correction records. Count both cycles in elapsed time and allow the servos to settle. Report separately whether an active servo ran. [Sanner et al.](https://doi.org/10.1103/PhysRevLett.120.053602)

**Decision after one shift.** Choose the tolerable bias at the required bandwidth before looking at the data. As a working criterion, an improvement of 5 Hz at 200 µs corresponds to 6.28 mrad. Estimate the reduction in absolute natural intercept, abs(a_Ramsey) − abs(a_tagged), using a joint 95% confidence region for the two intercepts from paired time blocks, including gain uncertainty. Project that region onto the reduction so the interval remains meaningful when either intercept is near zero. Reserve a second shift if the lower bound exceeds the agreed target, the slope and pulse-history checks support a constant offset, and the short-wait application justifies the extra control. Compare the inferred detuning against the two-wait estimate. If the Ramsey offset is already within tolerance, the result is an upper bound on the benefit. At 0.58 mT, 1 Hz is equivalent to about 3.9 nT. Common field fluctuations can dominate absolute frequency scatter, which makes the paired bias the relevant endpoint.

For a DC task the clock pair also permits testing a longer wait. A fixed 50 mrad offset costs 39.8 Hz at 200 µs and 0.40 Hz at 20 ms **if usable contrast persists**. Measure the clock Ramsey envelope first. For ordinary Ramsey with Gaussian shot-static jitter σ, the analytic envelope is V exp[−(2πσT)²/2]. The illustrative σ = 100 Hz would wash out a 20 ms fringe. The default 24-node numerical average is adequate across the pilot waits and under-resolves this long-wait limit. Short T matters for a kHz-bandwidth signal or a field-sensitive transition with short coherence. The Freiburg registry reports 114 µs for stretch-state microwave Ramsey without line triggering. Calibrate that transition separately before assigning it a sensitivity. [Freiburg parameter registry](https://single-25mg-plus-d679f9.pages.uni-freiburg.de/content/experiment/parameters.yaml)

**If we stopped early instead.** Test 1 is planned as an estimate from a fixed number of shots. A [review note](reviews/2026-12-11-sequential-testing.md) estimates, under simplifying assumptions, what a stopping rule would save on a yes/no version of it. The related project [Signals in Darkness](https://github.com/uwarring82/signals-in-darkness) calibrates stopping thresholds on binary records to a false-alarm rate ([policy code](https://github.com/uwarring82/signals-in-darkness/blob/c310f64/analysis/lib/sid_policies.py)).

### 2. Transverse pickup with the frame bit discarded

To sense a Z detuning δ in the presence of a weak coherent transverse drive εX, a different group, {I, Z}, is worth testing. Use angular-frequency units here. Physical conjugation gives two Hamiltonians ℏ(δZ ± εX)/2 for the same wait. Pooling cancels terms odd in ε and generally retains even-order errors. Merely renaming a software axis cannot reverse an independent laboratory field. Implement the conjugation physically, or reverse a calibrated injected drive and state which disturbance that test represents.

There is a trap in the obvious demonstration. For +X input let Ω = √(δ² + ε²). Direct Bloch rotation gives Y = (δ/Ω) sin(ΩT) in **both** branches. This Ramsey quadrature already rejects the linear transverse error before twirling. The out-of-plane component Z = ±εδ[1 − cos(ΩT)]/Ω², however, really does cancel on pooling. Use nonzero δ, scan both signs of ε, and measure Y and Z on separate shots. The Z measurement tests the symmetry. A separate comparison of detuning bias or uncertainty in Y tests any claimed sensing benefit. This is a proposed control and an analytic calculation for this repository. The [review note](reviews/2026-12-11-sequential-testing.md) also gives a rough shot count for this test with and without a stopping rule, and [Signals in Darkness](https://github.com/uwarring82/signals-in-darkness) studies sequential detection on single-shot records.

### Reproduce the numerical benchmark

Run from the repository root with its usual NumPy dependency. D is a probability difference. The model returns its projection-noise standard error for the specified branch allocation.

```python
from dataclasses import replace
from math import pi, sqrt
from echo_twirl import DEFAULT, conditional_y, predict, signals

def difference(f_hz):
    return conditional_y(f_hz)[0]

for f_hz in (-10, 0, 10, 1250):
    print(f_hz, difference(f_hz))

slope = (difference(1) - difference(-1)) / 2
_, standard_error = conditional_y(0)
print("slope per Hz", slope)
print("single-block uncertainty in Hz", standard_error / slope)
print("bias in Hz for a 0.01 differential offset", 0.01 / slope)

ramsey_slope = (predict(1, "I")[1] - predict(-1, "I")[1]) / 2
for phase in (0.020, 0.050):
    p = replace(DEFAULT, analysis_phase=phase)
    print("phase, Ramsey at 0, tagged at 0 and 10 (Hz)", phase,
          predict(0, "I", p)[1] / ramsey_slope,
          conditional_y(0, p)[0] / slope, conditional_y(10, p)[0] / slope)

p0 = (1 - signals(0)[1][0]) / 2
for n in (10_000, 1_000_000):
    excess = sqrt(p0 * (1 - p0) / n)
    phi_rms = sqrt(4 * excess / (1 - 2 * p0))
    print("shots, count and signed Y equivalent Hz", n,
          phi_rms / (2 * pi * DEFAULT.T), conditional_y(0, replace(DEFAULT, shots=n))[1] / slope)
```

## What would a flip count tell us about dark matter?

A −X count answers a question about phase. Prepare +X, allow a longitudinal frequency shift to accumulate phase φ, then measure along X. The two hyperfine populations can stay fixed throughout the wait. Either ideal branch gives P(−X) = sin²(φ/2), as does ordinary Ramsey. By contrast, a resonant excitation search prepares one energy level and reads out the other in Z. It needs a transverse coupling with spectral weight at the splitting. Sikivie proposed tuning atomic transitions into resonance to count such excitations. [Atomic-transition proposal](https://doi.org/10.1103/PhysRevLett.113.201301) · [Erratum](https://doi.org/10.1103/PhysRevLett.125.029901)

**The price of discarding the phase.** For a weak, symmetrically distributed phase, the ideal count fraction is approximately ⟨φ²⟩/4. With zero-signal probability p₀ and measured contrast C₀ = 1 − 2p₀, a small independent phase adds approximately C₀ ⟨φ²⟩/4 to the background fringe. The pooled-X Fisher information above vanishes at φ = 0 for V < 1. With N independent shots and a perfectly known, nonzero baseline, the one-standard-deviation fluctuation of the fraction is σₚ = √[p₀(1 − p₀)/N]. Equating the excess to σₚ gives φ_rms ≈ √(4σₚ/C₀). The detectable amplitude therefore scales as N⁻¹⁄⁴. In the ideal background-free limit, a fixed expected number of events instead requires amplitude of order N⁻¹⁄².

| Total signal shots | One σ in the −X fraction (percentage points) | Count threshold φ_rms (rad) | Count threshold as equivalent detuning | Signed Y uncertainty as equivalent detuning |
|---:|---:|---:|---:|---:|
| 10,000 | 0.167 | 0.0842 | 67.0 Hz | 8.45 Hz |
| 1,000,000 | 0.0167 | 0.0266 | 21.2 Hz | 0.845 Hz |

These are projection-noise estimates for T = 200 µs. The count column uses p₀ = 0.028732 and converts integrated rms phase to an equivalent constant frequency φ_rms/(2πT). The Y column uses the model slope of D for a phase-aligned signal and balanced branches. Neither column is a dark-matter exclusion limit. With M independent reference shots at the same wait, the variance of the excess under the null becomes p₀(1 − p₀)(1/N + 1/M). At zero imposed detuning the model gives 2.50% without jitter and 2.87% with 100 Hz rms jitter. The 0.37-percentage-point change exceeds twice the 10,000-shot statistical error. Uncertainty or drift in that background can set the practical floor. [Model data](echo_twirl.csv) · [Numerical checks](test_echo_twirl.py)

**When the shot clock can recover a signed signal.** For ideal pulses and a sinusoidal detuning of peak amplitude A in Hz and frequency ν, a rectangular Ramsey wait starting at t accumulates φ(t) = 2πAT sinc(πνT) cos[2πν(t + T/2) + θ], with sinc(x) = sin(x)/x. At 2.5 kHz a 200 µs wait spans half a period and retains 2/π of the DC phase response. A 400 µs wait spans a full period and has a zero there. This is a broad integration response. Frequency resolution comes from the time series. At 100, 200 and 400 µs the model’s zero-signal count fractions are already 2.59%, 2.87% and 3.98%. Interleave reference shots and compare excess above the baseline for each wait.

For a virialised ultralight halo field, a typical coherence time is of order 10⁶ oscillations, or minutes at 2.5 kHz. Use each free interval’s start time, allowing for the opening pulse in the X branch, and multiply the signed Y outcome by the branch sign. Within a coherent block, fit sine and cosine at each trial frequency against a stable clock. Trial frequencies spaced by at most about the inverse block duration resolve the coherent peak. Account for the wait response, sampling aliases and dead time. The fitted quadratures are first order in field amplitude even when their unweighted mean is zero. For uniform phase coverage, fitting both quadratures costs a factor of √2 in the uncertainty of each relative to sampling at a known phase maximum for the same number of shots. Across independent coherence blocks, their powers can be combined. Pooled counts offer a phase-insensitive alternative when the timing record cannot resolve the oscillation. The count table does not include a frequency search or coherence loss. [Schmitt et al., clock-referenced quantum spectroscopy](https://doi.org/10.1126/science.aam5532) · [Lisanti et al., halo coherence and stochastic inference](https://doi.org/10.1103/PhysRevD.104.055037)

**Attribution requires controls.** Keeping the frame bit lets us test whether an excess follows the extra pulses. A technical field with the same coupling and frequency passes the same filter as a candidate field, and coherent fields can interfere before the probability is formed. A single detector bit cannot identify its source. Calibrate with an injected modulation, measure ordinary magnetic pickup independently and fit the predicted frequency and orientation dependence across settings. Dixit et al. repeatedly interrogated a cavity with a superconducting qubit to identify genuine photons. Residual real background photons still limited their hidden-photon search. [Dixit et al.](https://doi.org/10.1103/PhysRevLett.126.141302)

Badurina et al. propose a spin–motion cat-state interferometer for dark-photon masses around 10⁻¹⁵–10⁻¹⁴ eV (about 0.24–2.4 Hz), a separate sensing mechanism and frequency range from this short-wait microwave pilot. [Badurina et al.](https://doi.org/10.1103/528c-xs6p)

**Scope.** This targeted review follows experimental and theoretical work on coherence-pathway selection, control-phase randomisation, correlation spectroscopy and sensing without a shared reference. It prioritises primary papers that identify the estimated quantity, the control or missing reference, and the measured observable. The Mg⁺ spin comparisons above are proposals. The published motional Mg⁺ data concern a different observable. Our existing [perspective](echo_twirl_perspective.md) treats the relation to photon scattering and why identical reduced spin channels require an additional record to distinguish their microscopic causes. [Bibliography](references.bib) · [60-second introduction](README.md)
