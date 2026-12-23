# Which red transition for the ²⁵Mg⁺ scattering benchmark?

**Lab note · 2 December 2026, 10:27–11:30 CET** · Participants: U.W., Claude · For: [mg25-scattering-benchmark.md](../mg25-scattering-benchmark.md), [issue #17](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/17) · Code: [`mg25_levels.py`](../mg25_levels.py) · Checks: [`test_mg25_levels.py`](../test_mg25_levels.py) · [Index](README.md)

## Question

The proposal's first review question asks which red transition and microwave mapping would give the clearest measurable difference in population transfer between BDx and red scattering. The beam names are ambiguous: Hasse and Palani assign RD and RP to opposite ground hyperfine levels. This note therefore identifies the transitions by their states, not by beam name.

## Proposal

**Use σ⁺ D1 light resonant with S₁/₂ F = 2 → P₁/₂ F′ = 3. Take r = \|2,+2⟩, the microwave partner of b = \|3,+3⟩. Use transfer into the F = 3 manifold as the population observable ℓ.** Direct fluorescence is the simplest candidate if both red decay products give a calibrated bright response in the chosen detection window.

## Angular factors

`mg25_levels.py` computes exact zero-field angular factors in the coupled \|F,m⟩ basis using 3j and 6j symbols. At the working bias, hyperfine mixing can modify rates and branching. I = 5/2 and the reduced dipole element is set to 1 per line. Two tests check sum rules: the total strength from every ground state is the same, and so is the total decay from every excited state.

| σ⁺ transition | Relative strength | Role |
|---|---:|---|
| D2 \|3,+3⟩ → \|4′,+4′⟩ | 1/4 | BDx cycling; decays only to b |
| D2 \|2,+2⟩ → \|3′,+3′⟩ | 1/9 | BDx acting on r, 1.79 GHz off resonance |
| D1 \|2,+2⟩ → \|3′,+3′⟩ | 5/18 | Proposed red transition |
| D1 \|3,+1⟩ → \|3′,+2′⟩ | 5/54 | Alternative red, addressing F = 3 |

| Excited state | Decay to ground states |
|---|---|
| P₁/₂ \|3′,+3′⟩ | \|3,+3⟩ 1/3 · \|3,+2⟩ 1/9 · \|2,+2⟩ 5/9 |
| P₁/₂ \|3′,+2′⟩ | five states, largest \|2,+1⟩ 10/27 |
| P₃/₂ \|3′,+3′⟩ | \|3,+3⟩ 5/12 · \|3,+2⟩ 5/36 · \|2,+2⟩ 4/9 |

**Why F = 2 rather than F = 3:**
- the squared dipole matrix element is three times larger for the two listed D1 transitions to F′ = 3;
- there are three decay outcomes instead of five;
- 4/9 of emissions move the ion from dark F = 2 into bright F = 3;
- r and b are the existing stretch-state microwave pair.

The F = 3 route makes r itself bright, so it needs extra mapping, and preparing \|3,+1⟩ needs further radio-frequency or microwave steps.

## First estimate

**Assumptions:**
- the D2 linewidth Γ/(2π) is 41.8(4) MHz. The illustrative weak probe is detuned by −20.9 MHz from the b cycling line. Clos et al. specify a half-linewidth red detuning for their cooling beam. Enter the actual weak BDx probe detuning with `--bdx-detuning`. [Clos et al. (2014)](https://doi.org/10.1103/PhysRevLett.112.113003)
- the zero-field ground splitting is 1788.763 MHz to the precision used here. In this estimate the detuning from the r transition equals the detuning from b plus the ground splitting. A calibrated forecast should use the measured optical line separation, including excited-state hyperfine and Zeeman shifts. [Brewer et al., PRA 100, 013409 (2019)](https://doi.org/10.1103/PhysRevA.100.013409)
- each beam gives 5% emission probability on the equal superposition;
- single scattering;
- 1% readout error in each direction.

| Prepared r = \|2,+2⟩ | Red | BDx |
|---|---:|---:|
| Emission probability | 0.10 (b is dark) | 1.2 × 10⁻⁵ (rate ratio 1.2 × 10⁻⁴) |
| Transfer into F = 3 | 0.044 | 7 × 10⁻⁶ |
| Measured bright fraction | 0.054 | 0.010 |

With independent binomial shots and known readout errors, about 800 shots per illumination give an expected difference of five standard errors. About 3,200 give a one-standard-error relative precision of 10%. With 0.3% readout error these become about 600 and 2,500. Multiply by the cycle time. `python mg25_levels.py --help` lists the parameters.

## Consequence for the benchmark

For prepared r, a single red emission gives transfer into F = 3 with probability 4/9. A BDx emission **conditional on having occurred from r** gives transfer with probability 5/9 in this model. BDx produces very little transfer per exposure because excitation from r is rare. Bright fluorescence after preparation in r therefore favours red illumination under the benchmark conditions. The source-assignment probability also depends on the priors and false-bright rate.

For prepared b in ideal σ⁺ light, zero emissions and one or more cycling BDx emissions all leave the same internal population. Population readout alone cannot tag such an event. An echo on a superposition can reveal scattering-induced loss of coherence over repeated shots. A unique event label would require a distinguishable record, for example a collected probe photon.

## Calibration quantities exposed

- **BDx polarisation impurity.** A π or σ⁻ component excites P₃/₂ F′ = 3 off resonance and depumps b into F = 2 (\|3′,+3′⟩ decays to \|2,+2⟩ with 4/9). This is a possible population signal from prepared b. Its size requires the polarization and level detunings. The ideal BDx column above describes prepared r.
- **Red polarisation impurity and the second decay product.** Mapping \|3,+2⟩ into F = 2 before readout separates the two red decay products, expected 3 : 1. This checks the branching and the red polarisation. It needs resolved microwave transitions at the operating bias. The 0.58 mT value is the field in Clos et al.
- **Ground-state readout.** Measure the bright-count distributions separately for \|2,+2⟩, \|3,+3⟩ and \|3,+2⟩ at the chosen fluorescence duration. The common F = 3 efficiency used above assumes both upper-manifold populations are read with the same fidelity. Dark-to-bright errors dominate the predicted BDx bright fraction for the illustrated settings.

## Open

- **Beam assignment.** Confirm on the apparatus which beam is σ⁺ D1 on F = 2 → F′ = 3, with its detuning, polarisation purity and intensity.
- **Repeated scattering.** Extend the estimate beyond single scattering. Red light that returns r to \|2,+2⟩ (5/9) can scatter again, and \|3,+2⟩ is off resonance for it.
- **Matched exposures.** Decide whether exposures should be matched on the superposition (as now) or on the prepared state that each beam actually addresses.
