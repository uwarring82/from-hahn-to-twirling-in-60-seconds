# Which red transition for the ²⁵Mg⁺ scattering benchmark?

**Lab note · 2 December 2026, 10:27–11:30 CET** · Participants: U.W., Claude · For: [mg25-scattering-benchmark.md](../mg25-scattering-benchmark.md), [issue #17](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/17) · Code: [`mg25_levels.py`](../mg25_levels.py) · Checks: [`test_mg25_levels.py`](../test_mg25_levels.py) · [Index](README.md)

## Question

The proposal's first review question asks which red transition and microwave mapping would give the clearest measurable difference in population transfer between BDx and red scattering. The beam names are ambiguous: Hasse and Palani assign RD and RP to opposite ground hyperfine levels. This note therefore identifies the transitions by their states, not by beam name.

## Proposal

**Use σ⁺ D1 light resonant with S₁/₂ F = 2 → P₁/₂ F′ = 3. Take r = |2,+2⟩, the microwave partner of b = |3,+3⟩. Read out the F = 3 manifold directly as ℓ.** The leading signal needs no extra microwave mapping.

## Angular factors

`mg25_levels.py` computes these exactly from the 3j and 6j symbols. I = 5/2 and the reduced dipole element is set to 1 per line. Two tests check sum rules: the total strength from every ground state is the same, and so is the total decay from every excited state.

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
- the coupling is three times stronger;
- there are three decay outcomes instead of five;
- 4/9 of emissions move the ion from dark F = 2 into bright F = 3;
- r and b are the existing stretch-state microwave pair.

The F = 3 route makes r itself bright, so it needs extra mapping, and preparing |3,+1⟩ needs further radio-frequency or microwave steps.

## First estimate

**Assumptions:**
- the D2 linewidth is 41.8 MHz, as quoted by [Clos et al. (2014)](https://doi.org/10.1103/PhysRevLett.112.113003), where BDx is σ⁺ and detuned by −Γ/2;
- the ground splitting is 1788.76 MHz ([Brewer et al., arXiv:1903.04661](https://arxiv.org/abs/1903.04661));
- each beam gives 5% emission probability on the equal superposition;
- single scattering;
- 1% readout error in each direction.

| Prepared r = \|2,+2⟩ | Red | BDx |
|---|---:|---:|
| Emission probability | 0.10 (b is dark) | 1.2 × 10⁻⁵ (rate ratio 1.2 × 10⁻⁴) |
| Transfer into F = 3 | 0.044 | 7 × 10⁻⁶ |
| Measured bright fraction | 0.054 | 0.010 |

About 800 shots per illumination separate the two at 5σ. About 3,200 measure the difference to 10%. With 0.3% readout error these become about 600 and 2,500. Multiply by the cycle time. `python mg25_levels.py --help` lists the parameters.

## Consequence for the benchmark

With this choice the sources are not distinguished by different transfer into ℓ. One leaves a population record and the other does not:
- a red emission from r moves the ion into F = 3 with probability 4/9;
- a BDx emission from b returns the ion to b, through the closed |4′,+4′⟩ cycle.

So I expect the single-shot confusion table to place single BDx emissions in *undetermined* for the population readout essentially always. Only the echo arm can witness them. The proposal should state this as the expected outcome, because it fixes what the echo arm has to deliver.

## Calibration quantities exposed

- **BDx polarisation impurity.** A π or σ⁻ component excites P₃/₂ F′ = 3 off resonance and depumps b into F = 2 (|3′,+3′⟩ decays to |2,+2⟩ with 4/9). This is the leading BDx population signature and sets the BDx floor.
- **Red polarisation impurity and the second decay product.** Mapping |3,+2⟩ into F = 2 before readout separates the two red decay products, expected 3 : 1. This checks the branching and the red polarisation. It needs Zeeman-resolved microwave transitions at the 0.58 mT bias field.
- **Ground-state readout.** The dark-to-bright error from depumping F = 2 during detection sets the false-transfer floor. It dominates the BDx column above.

## Open

- **Beam assignment.** Confirm on the apparatus which beam is σ⁺ D1 on F = 2 → F′ = 3, with its detuning, polarisation purity and intensity.
- **Repeated scattering.** Extend the estimate beyond single scattering. Red light that returns r to |2,+2⟩ (5/9) can scatter again, and |3,+2⟩ is off resonance for it.
- **Matched exposures.** Decide whether exposures should be matched on the superposition (as now) or on the prepared state that each beam actually addresses.
