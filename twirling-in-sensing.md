# What can a quantum twirl buy a sensor?

*A literature review and a proposed measurement with a single ²⁵Mg⁺ ion · 1 December 2026*

Two aluminum clocks can lose their individual Ramsey fringes and still measure a frequency difference. A magnesium ion can register how hard it was pushed even when the direction of the push in motional phase space is unknown. Both results invite a practical question for a sensor designer. If an operation makes two preparations or two outcomes indistinguishable, which physical quantity can the apparatus still measure? [Clements et al., Eqs. 2–3](https://doi.org/10.1103/PhysRevLett.125.243602) · [Wolf et al., Figs. 1–2](https://doi.org/10.1038/s41467-019-10576-4)

## What is averaged, and when?

| Operation | What the apparatus does | What the record can tell us |
|---|---|---|
| Channel twirl | For each run, conjugate the whole sensing process by a chosen group element and its inverse. Give the branches their prescribed weights. | The pooled channel retains symmetry-invariant responses. Any parameter dependence that changes sign between two otherwise identical branches disappears from their mean. |
| Tagged runs or phase cycling | Keep the control setting with each outcome. Combine the conditional means with a chosen sign or phase. | A difference selects a signal that changes sign and rejects an additive offset shared by both settings. A deterministic balanced cycle suffices. |
| Echo or randomized dynamical decoupling (DD) | Compose several control intervals during one interrogation. The order and timing act on the same spin. | A static Z shift refocuses in an ideal Hahn echo. A suitably timed AC field can still accumulate phase. Randomizing pulse-block phases can suppress specific spectral artifacts. |
| Unresolved shared reference | Average over the same unknown phase acting on two probes, then read a joint observable. | A difference phase can survive in correlations after both single-probe fringes disappear. |

For a fixed experiment one can always ignore a stored label later. Discarding it cannot increase the maximum information available from those same data. The practical gains come from rejecting a systematic error, choosing a readout that works without a reference, or changing the control so that an unwanted interaction adds less coherently. A state twirl applied after encoding and a twirl of the encoding channel are different experiments. Šafránek, Ahmadi and Fuentes derive conditions under which losing a reference removes some, none or all of the encoded Fisher information. [Theory of imperfect reference frames](https://doi.org/10.1088/1367-2630/17/3/033012)

## Measurements that survive an unknown frame

**A common optical phase can disappear while two clocks keep time against each other.** Clements et al. interrogated two independent ²⁷Al⁺ clocks synchronously with a shared laser and measured the product of their binary outcomes. For ideal product-state probes the parity at a common phase θ is cos(φ₁ + θ) cos(φ₂ + θ). Averaging uniformly over θ leaves ½ cos(φ₁ − φ₂). Averaging the two individual fringes first would give zero for each and lose that information. The experiment observed inter-clock coherence for interrogations as long as 8 s after stabilizing differential optical-path noise. The factor ½ is a contrast cost. Common laser phase wandering supplies the effective average here. No deliberate random pulse or entangling gate is required. [Clements et al., Eqs. 2–4 and experiment](https://doi.org/10.1103/PhysRevLett.125.243602)

**Motion provides a direct ²⁵Mg⁺ example.** Suppose a force displaces an oscillator by amplitude r at unknown phase θ. Uniformly averaging the displacement channels over θ is a phase twirl. For an initial number state n, the probability of finding n again is exp(−r²) [Lₙ(r²)]² for *every* θ, where Lₙ is a Laguerre polynomial. Wolf et al. drove the ion and measured this return probability for n = 0, 1 and 2. At r = 0.59 their n = 1 measurement gave Fisher information 5.37 ± 0.63 per shot in their dimensionless amplitude convention, compared with the ideal ground-state benchmark of 4. Their amplitude scan held the drive phase fixed. Phase independence follows from the symmetry of the preparation and measurement. The metrological gain comes from the Fock probe and its readout. Oh et al. separately treat displacement and squeezing with a phase-randomized process and number-resolved detection. [Wolf et al., Figs. 1–2 and Methods](https://doi.org/10.1038/s41467-019-10576-4) · [Oh et al., theory](https://doi.org/10.1088/1367-2630/abd0b8)

**An unknown rotation axis can leave its angle measurable.** Song et al. prepared a singlet of two superconducting qubits, rotated one qubit and measured whether the pair returned to the singlet. For rotation angle α about any axis, the ideal return probability is |Tr U/2|² = cos²(α/2). Averaging over axes leaves the same probability. Their experiment compared sensing strategies with and without entanglement. The ideal singlet protocol has one unit of Fisher information per use about the angle in radians at regular operating points. It gives no axis direction and has an angle ambiguity outside a chosen interval. A related theoretical route by Imai, Gühne and Tóth uses several copies and randomized observables to access invariants in nonlinear metrology. The additional probe, copies or joint measurements belong in the resource budget. [Song et al., Fig. 3](https://doi.org/10.1103/PhysRevLett.132.260801) · [Imai et al., theory](https://doi.org/10.1103/988w-6tpf)

## What phase cycling and pulse randomization have demonstrated

| Primary study | Operation and measured result | Implication for the ion |
|---|---|---|
| Bodenhausen, Kogler and Ernst (1984), NMR methods | Pulse and receiver phase cycles select coherence-transfer pathways. The signed or phase-weighted receiver sum distinguishes pathways with different phase dependence. [Original paper](https://doi.org/10.1016/0022-2364%2884%2990142-2) | The difference between our two tagged Y signals is a two-setting instance of this selection principle. Random ordering is optional and can help distribute drift. |
| Hart et al. (2021), diamond imaging | Four microwave phase settings isolated double-quantum magnetometry from residual single-quantum signal. Relative to their single-quantum Ramsey reference, the response to a common frequency shift fell by about 100-fold, compared with sevenfold for their two-setting double-quantum protocol. [Fig. 3](https://doi.org/10.1103/PhysRevApplied.15.044020) | This is measured rejection of a specified nuisance. A hundredfold rejection factor does not imply a hundredfold improvement in field resolution. |
| Loretz et al. (2015) and Wang et al. (2019), single NV spins | Finite pulse widths can produce harmonic responses that confuse nuclear-species assignment. Wang et al. changed the common phase of each successive DD block. The intended AC response persisted while spurious peaks were suppressed. [Origin of the harmonics](https://doi.org/10.1103/PhysRevX.5.021009) · [Randomized-block experiment](https://doi.org/10.1103/PhysRevLett.122.200403) | A change of pulse phase inside an interrogation can test whether a peak follows the control. This is a different implementation from choosing one frame per complete Ramsey shot. |
| Kotler et al. (2011) and Sanner et al. (2018), trapped-ion spectroscopy | Kotler et al. mixed a time-dependent signal with synchronous spin control on Sr⁺. Sanner et al. used short and long Ramsey interrogations and feedback on ¹⁷¹Yb⁺ to remove probe-induced clock shifts. [Single-ion lock-in](https://doi.org/10.1038/nature10010) · [Autobalanced Ramsey](https://doi.org/10.1103/PhysRevLett.120.053602) | A tagged Y difference demodulates *across* shots. AC frequency filtering requires timing within a shot. An interrogation-induced phase can require a second dark time or another independent control. |
| Lancaster et al. (2026), DD sensing tests | Experiment and simulation showed that pulse errors can affect sensing response and measured coherence time differently. They also investigated off-resonant coupling out of the qubit. [Paper](https://doi.org/10.1103/lb3n-qply) | A longer echo decay alone is insufficient evidence of better sensitivity. Measure the slope for a calibrated target and check leakage. |

Random control can also change the quantity being estimated. Huang et al. design pulse correlations to measure linear functionals of a noise spectrum and reconstruct sparse spectra. The reported order-of-magnitude speedup was obtained in simulations of quantum dots. It assumes structure in the spectrum and supplies no measured sensitivity gain for a DC ion magnetometer. [Theory and simulation (2025)](https://doi.org/10.1103/PhysRevApplied.23.054090)

## Two tests for the magnesium ion

### 1. Signed detuning with the frame bit retained

Prepare +X, let a frequency offset f in Hz act over a free evolution time T, and measure Y. Write φ = 2πfT and let pᵢ and pₓ be the +Y probabilities conditional on the I and X branches. With ideal pulses, contrast V and a shared additive offset b in probability units,

- pᵢ = ½[1 + V sin φ] + b and pₓ = ½[1 − V sin φ] + b.
- D = pᵢ − pₓ = V sin φ estimates signed detuning near zero. The half-sum estimates ½ + b.
- The pooled X expectation is V cos φ. It loses the sign near zero, but has maximal local slope near φ = π/2 if the bias detuning and fringe side are known. At that same point D is at an extremum. The best proof of opposite branches and the best small-signal Y operating point occur at different detunings.

For independent binary readouts with fixed visibility 0 < V < 1 and zero offset, the classical Fisher information per shot about φ is V² cos²φ / (1 − V² sin²φ) for tagged Y. For pooled X it is V² sin²φ / (1 − V² cos²φ). Ordinary Ramsey measured in Y already attains the first expression. The frame bit earns its keep when the shared offset is unknown.

The default finite-pulse model assumes T = 200 µs, 95% baseline contrast, a 50 kHz Rabi rate, a +1% pulse-area error and 100 Hz rms shot-static detuning jitter. The detuning stays on during the pulses. Both bracketing pulses use the same drive phase. The following are prospective calculations. In particular, the modeled jitter is independent between shots, while actual reference drift may be correlated. [Model and conventions](echo_twirl.py) · [Baseline parameter record](echo_twirl.json)

| Quantity | Default model | Experimental interpretation |
|---|---:|---|
| D at −10 Hz / +10 Hz | −0.011835 / +0.011835 | A signed change of about 1.18 percentage points from zero. |
| Local slope of D at zero | 0.0011835 per Hz | For 1,000 shots in each branch, the projection-noise standard error of D is 0.02236, equivalent to 18.9 Hz in this one block. |
| D at +1.25 kHz | +0.94094 | A large branch split at the nominal quarter turn. |
| Bias from a 0.01 difference between branch readout offsets | 8.45 Hz near zero | A one-percentage-point differential artifact is comparable to the proposed 10 Hz signal. |

Compare three interleaved settings at equal **elapsed time**. Use ordinary Ramsey with a fixed Y readout, ordinary Ramsey with the final analysis pulse phase alternated by π and a signed estimator, and the tagged I/X sequence. Each flip takes 10 µs at the assumed drive strength. The X branch therefore costs 20 µs more than the I branch before any padding. All three estimators should see an injected ±10 Hz step. Add a calibrated common readout offset, for example by reprocessing the same fluorescence records at different discriminator thresholds and measuring the resulting offset and contrast separately. Also inject a microwave-reference step. The tagged difference should reject an equal additive readout offset and follow the reference step, since a reference shift and a transition shift enter the same detuning. The phase-cycled Ramsey control can already reject that offset with fewer pulses. To claim an advantage for the extra pair, compare recovered frequency bias, local slope and Allan deviation at equal averaging times, with enough blocks to estimate uncertainty. Record frame, analysis phase, shot time, branch counts and cycle duration.

### 2. Transverse pickup with the frame bit discarded

To sense a Z detuning δ in the presence of a weak coherent transverse drive εX, a different group, {I, Z}, is worth testing. Use angular-frequency units here. Physical conjugation gives two Hamiltonians ℏ(δZ ± εX)/2 for the same wait. Pooling cancels terms odd in ε and generally retains even-order errors. Merely renaming a software axis cannot reverse an independent laboratory field. Implement the conjugation physically, or reverse a calibrated injected drive and state which disturbance that test represents.

There is a trap in the obvious demonstration. For +X input let Ω = √(δ² + ε²). Direct Bloch rotation gives Y = (δ/Ω) sin(ΩT) in **both** branches. This Ramsey quadrature already rejects the linear transverse error before twirling. The out-of-plane component Z = ±εδ[1 − cos(ΩT)]/Ω², however, really does cancel on pooling. Use nonzero δ, scan both signs of ε, and measure Y and Z on separate shots. The Z measurement tests the symmetry. A separate comparison of detuning bias or uncertainty in Y tests any claimed sensing benefit. This is a proposed control and an analytic calculation for this repository.

### Reproduce the numerical benchmark

Run from the repository root with its usual NumPy dependency. D is a probability difference. The model returns its projection-noise standard error for the specified branch allocation.

```python
from echo_twirl import conditional_y

def difference(f_hz):
    return conditional_y(f_hz)[0]

for f_hz in (-10, 0, 10, 1250):
    print(f_hz, difference(f_hz))

slope = (difference(1) - difference(-1)) / 2
_, standard_error = conditional_y(0)
print("slope per Hz", slope)
print("single-block uncertainty in Hz", standard_error / slope)
print("bias in Hz for a 0.01 differential offset", 0.01 / slope)
```

## What would a flip count tell us about dark matter?

Prepare the ion along +X and count −X outcomes. In the ideal {I, X} protocol, either sign of the accumulated phase φ gives the same probability, P(−X) = (1 − cos φ)/2 = sin²(φ/2). A weak oscillating field with a phase that varies symmetrically between interrogations can therefore give zero mean Y in each branch and still produce a flip fraction of approximately ⟨φ²⟩/4. What survives is the mean-square phase **within the bandwidth of the interrogation**. For a longitudinal frequency shift, ordinary Ramsey integrates that shift over the wait, so a field that oscillates through complete cycles can leave zero phase. Ordinary Ramsey also gives the same ideal X counts. The frame bit is useful if comparing branches exposes a control-dependent background.

The word *flip* needs a readout basis. A longitudinal perturbation can produce a −X result while leaving the two Zeeman populations unchanged. To count a transition from the lower to the upper Zeeman state, prepare and read out in Z and specify a transverse coupling with spectral weight at the level splitting. Sikivie proposed searching for axions by tuning an atomic transition into resonance and counting excitations. [Atomic-transition proposal](https://doi.org/10.1103/PhysRevLett.113.201301) · [Erratum](https://doi.org/10.1103/PhysRevLett.125.029901)

**A count is a candidate event.** Even at φ = 0, the assumed visibility V = 0.95 alone gives (1 − V)/2 = 2.5% −X readouts. At zero *imposed* detuning, the full illustrative model gives 2.87% after pooling, including jitter and finite pulses. A technical field with the same coupling passes the same filter as a putative dark-matter field. If both are coherent during a run, their amplitudes can interfere before the probability is formed. A single bit cannot identify its source. [Zero-detuning model data](echo_twirl.csv)

For an ion search, calibrate the response with an injected field, interleave signal-sensitive and detuned reference settings, and measure ordinary magnetic pickup independently. Compare the observed excess across settings with the frequency and orientation dependence predicted for a specified coupling. Those data can support a signal-plus-background fit or an upper limit. Dixit et al. illustrate the distinction experimentally. Repeated quantum nondemolition measurements identified cavity photons and suppressed qubit readout errors, yet a residual population of real photons still limited their hidden-photon search. [Superconducting-qubit experiment](https://doi.org/10.1103/PhysRevLett.126.141302)

**Scope.** This targeted review follows experimental and theoretical work on coherence-pathway selection, control-phase randomization, correlation spectroscopy and sensing without a shared reference. It prioritizes primary papers that identify the estimated quantity, the control or missing reference, and the measured observable. The Mg⁺ spin comparisons above are proposals. The published motional Mg⁺ data concern a different observable. Our existing [perspective](echo_twirl_perspective.md) treats the relation to photon scattering and why identical reduced spin channels require an additional record to distinguish their microscopic causes. [Bibliography](references.bib) · [60-second introduction](README.md)
