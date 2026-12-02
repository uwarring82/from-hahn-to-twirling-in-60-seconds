# Echo and twirl as two expansions of one group average

**Lab note · 1 December 2026, 18:13–19:30 CET** · Participants: U.W., Claude · Result: [echo-twirl-relation.md](../echo-twirl-relation.md) · [Index](README.md)

## Question

U.W. asked for the fundamental relation between Hahn echoes and quantum twirls, expecting it “not to be too far off”. At that point the repository separated the two by what they average: the echo composes evolutions within a shot, and the twirl averages outcomes across shots. It also contained the order-reversal prediction εδT²/4. A formal link between the two was missing.

## What was found

Both protocols average the same generator over the same control group G.
- **Twirl.** A mixture of conjugated evolutions. Its logarithm is a cumulant series.
- **Echo.** A time-ordered product of conjugated evolutions. Its logarithm is a Magnus series.

The two series share the first term, the group average H̄ of the Hamiltonian. At second order:

| | Twirl | Echo |
|---|---|---|
| Second-order term | T² ⟨D[Δ_g]⟩, a Lindblad dissipator with jump operators Δ_g = H_g − H̄ | L(K₂), a Hamiltonian built from commutators of the toggled H_g |
| Depends on order | No | Yes; reversing the order flips K₂ |
| Vanishes when | H is already invariant | the toggled Hamiltonians commute |

Three consequences were drawn and checked:
1. **Pooling over {I, X} keeps only even powers of δ.** The frame bit restores the odd ones. The conditional Y statistic recovers the first-order detuning signal near zero.
2. **Mixing the two echo orders removes the commutator from pooled data.** It reappears as a contrast loss θ²/2 with θ = εδT²/4. [TEAM.md](../TEAM.md) already posed this loss as a question. The derivation identifies it as the second cumulant of the order-signed rotation.
3. **Random segments interpolate between the twirl and decoupling.** Drawing an independent frame for each of n segments shrinks the dissipator as 1/n. For a pure detuning the pooled coherence is cos(φ/n)ⁿ. The echo is not the large-n limit of this family; it is the balanced member.

## How it was checked

`echo_twirl_relation.py` builds both protocols and both expansions from superoperators, using NumPy only. `test_echo_twirl_relation.py` checks:
- the scaling exponents of every residual, each within 0.05 of the predicted integer;
- that the twirl's second-order term is Hermitian and negative semidefinite;
- that the echo's second-order term equals −(εδT²/8)Y;
- the order-mixed and random-segment results;
- agreement with `echo_twirl.signals` in its ideal limit, to 10⁻⁷.

Examples used ε/2π = 300 Hz and δ/2π = 700 Hz with ideal pulses.

## Correction made during the session

In the first reply Claude stated that the twirl's leftover error after the second-order term grows as T⁴. That was a crossover misread from three time points. For the {I, X} example the residual grows as T³, from the nested commutator C₃ = −(T³/12)⟨[L(Δ_g), [L(Δ_g), L(H̄)]]⟩. It drops to T⁴ only when H̄ commutes with every Δ_g, as for a pure detuning. The derivation note, the code and the tests use the corrected statement.

## Literature

The relation is not new in substance.
- **Viola and Knill (2005)** state that the ensemble average over random control paths produces the same group symmetrisation that cyclic schemes reach by time-averaging. Their error bounds contrast probabilistic with coherent accumulation.
- **Hastings (2017) and Campbell (2017)** give the mixing results.
- **Zhang (2012) and Childs, Ostrander and Su (2019)** show that averaging forward and reverse orderings cancels the second-order term.

The derivation note claims only:
- the paired statement of both second-order terms;
- C₃;
- evenness of the pooled channel in the sign-reversed perturbation;
- the use of the order-randomised echo as a control arm.

All of these are marked unverified for priority, because several full texts were not read. The derivation note's search record lists what was and was not read.

## Decisions

- The derivation lives in a stand-alone note, with one paragraph and a link from the perspective.
- The order-randomised echo from TEAM.md becomes a proposed control arm. Conditioned on the order bit, Z should read ±εδT²/4; pooled, Z should vanish.

## Open

- Extend the finite-pulse model in `echo_twirl.py` to the transverse field. All order-arm predictions so far assume ideal pulses.
- Read the full texts of Santos and Viola (2005, 2006), their 2008 follow-up and Kern and Alber (2005) before any priority statement.
