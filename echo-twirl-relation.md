# One average, two expansions

## How a Hahn echo and a channel twirl are related

**Derivation note · discussion draft · 1 December 2026** · Code: [`echo_twirl_relation.py`](echo_twirl_relation.py) · Checks: [`test_echo_twirl_relation.py`](test_echo_twirl_relation.py) · Discussion record: [lab note](lab-notes/2026-12-01-echo-twirl-relation.md), with follow-ups on [processing and sensing](lab-notes/2026-12-02-processing-and-sensing.md) and [frame schedules](lab-notes/2026-12-02-frame-schedules.md)

### Result in brief

A Hahn echo and a channel twirl average the same generator over the same control group. To first order in the free-evolution time T they give the same result: the part of the Hamiltonian that the group leaves invariant. They differ from second order onwards, and the difference is structural.

- The twirl is a **mixture** of conjugated evolutions. Its logarithm is a cumulant expansion. The second-order term is a covariance, which for Hamiltonian generators is a **Lindblad dissipator** whose jump operators are the projected-out parts of H.
- The echo is a **time-ordered product** of conjugated evolutions. Its logarithm is a Magnus expansion. The second-order term is a commutator, which is again a **Hamiltonian**. It vanishes when the toggled Hamiltonians commute.

So both protocols remove the non-invariant part of H at leading order. The echo leaves a coherent residue that depends on the order of the segments. The twirl turns the removed part into incoherent noise of strength ~(T‖Δ‖)² that has no ordering. Mixing the two echo orders applies the same mixture step one level up: it removes the commutator from the pooled data.

The first-order equivalence and the contrast between probabilistic and coherent error accumulation are established in the random-decoupling literature (see [What is already known](#what-is-already-known)). This note writes both second-order terms explicitly and side by side, adds the third-order term of the mixture, and draws two consequences for the proposed ²⁵Mg⁺ measurement.

### Notation

H is the free-evolution Hamiltonian (ℏ = 1, angular frequencies). For a finite control group G acting by conjugation, write H_g = g†Hg. Let L(A) = −i[A, ·] and, for Hermitian A, D[A] = A · A − ½{A², ·}. The invariant part is the group average

H̄ = \|G\|⁻¹ Σ_g H_g,

Zanardi’s projection of H onto the operators that commute with G. [Zanardi, 1999](https://doi.org/10.1016/S0375-9601%2899%2900365-5) The projected-out parts are Δ_g = H_g − H̄, and Σ_g Δ_g = 0.

The repository’s Ramsey example uses G = {I, X}, H = (εX + δZ)/2 with a transverse field ε and detuning δ, H̄ = εX/2 and Δ_{I,X} = ±δZ/2. For ε = 0 this is the sequence in the [perspective](echo_twirl_perspective.md).

### The two expansions

**Twirl.** One uniformly drawn frame g for the whole interval T, the frame undone before readout, outcomes pooled:

𝒯(T) = \|G\|⁻¹ Σ_g exp(T L(H_g)) = exp[T L(H̄) + T² ⟨D[Δ_g]⟩ + C₃ + O(T⁴)],

C₃ = (T³/6) ⟨L(Δ_g)³⟩ − (T³/12) ⟨[L(Δ_g), [L(Δ_g), L(H̄)]]⟩,

where ⟨·⟩ is the average over g. The second-order term follows from the identity L(Δ)² = 2D[Δ] for Hermitian Δ: the second cumulant of the generator, (T²/2)(⟨L_g²⟩ − L̄²), equals T²⟨D[Δ_g]⟩ exactly. For {I, X}, the two deviations are opposites, so the cubic moment vanishes. The double commutator can survive when H̄ and Δ_g do not commute. For pure detuning under {I, X}, the pooled channel is even in T. The full single-qubit Pauli orbit of a generic field has four axes related by two sign flips each. Its cubic Liouvillian moment still vanishes: on Bloch vectors each generator is a cross-product matrix with L³ = −\|ω\|²L, all four frequencies have the same magnitude, and the mean generator is zero.

**Echo.** Each frame once, for τ = T/n, in the order g₁, …, g_n:

ℰ(T) = exp(τ L(H_{g_n})) ⋯ exp(τ L(H_{g_1})) = exp[T L(H̄) + L(K₂) + O(T³)],

K₂ = −(iτ²/2) Σ_{i<j} [H_{g_j}, H_{g_i}].

K₂ is Hermitian, so the correction is a rotation. This is the first correction of average-Hamiltonian theory written for a group cycle. [Haeberlen and Waugh, 1968](https://doi.org/10.1103/PhysRev.175.453) · [Magnus, 1954](https://doi.org/10.1002/cpa.3160070404)

**Side by side.**

| | Twirl (mixture) | Echo (product) |
|---|---|---|
| Expansion | Cumulants of the random generator. [Kubo, 1962](https://doi.org/10.1143/JPSJ.17.1100) | Magnus series of the ordered product |
| Order T | T L(H̄) | T L(H̄) |
| Order T² | T² ⟨D[Δ_g]⟩: a dissipator, never zero unless H is invariant | L(K₂): a Hamiltonian, zero if the H_g commute |
| Depends on segment order? | No | Yes; reversing the order flips K₂ |
| Effect of the removed part | Converted into incoherent noise | Cancelled coherently up to commutators |

### What follows

1. **Static detuning.** With ε = 0 the toggled Hamiltonians ±δZ/2 commute. The echo is exactly the identity. The twirl keeps only the even cumulants of ±φ, with φ = δT. The exact branch average gives the dephasing channel that multiplies coherence by cos φ, with phase-flip probability sin²(φ/2). This is the README result reached from the expansion side.

2. **Transverse field.** For H = (εX + δZ)/2 the echo order I then X gives K₂ = −(εδT²/8) Y. That is a rotation by εδT²/4 that tips +X towards +Z; the reverse order tips it towards −Z. This is the order-sensitive signal already proposed in the perspective. The twirl shares the first-order rotation about X by εT, which leaves +X unchanged. Its second-order term is (δ/2)² D[Z], pure dephasing about Z, with no ordering and no rotation. Beyond the common first-order term, ε enters the twirl’s corrections first at third order, through C₃.

3. **Pooling removes odd powers of detuning; the frame bit keeps them.** For {I, X} the projected-out parts come in ± pairs. The pooled channel is therefore even in δ, while each branch is not. The conditional Y statistic of the proposed measurement recovers the linear response near zero detuning. Recording the frame bit turns the measurement from second-cumulant sensing (counting flips, ∝ (δT)²) back into first-order sensing (signed Y, ∝ δT).

4. **Mixing the echo order is a twirl over orderings.** An equal mixture of the two echo orders removes K₂ from the pooled channel. The remaining deviation from the first-order evolution is O(T³). This is the two-term case of randomised product formulas, where averaging the forward and reverse orderings cancels the second-order commutator term. [Zhang, 2012](https://doi.org/10.1007/978-3-642-27440-4_42) · [Childs, Ostrander and Su, 2019](https://doi.org/10.22331/q-2019-09-02-182) The commutator has not vanished. It has moved into a dissipator of order (εδT²)², as in step 1: the pooled Bloch vector shortens by θ²/2 with θ = εδT²/4. This is the loss already posed as a question in [TEAM.md](TEAM.md) (“Can we resolve a tilt after randomising its sign?”). The expansion identifies it as the second cumulant of the order-signed rotation.

5. **Between the two: random segments.** Draw an independent frame for each of n segments in one shot. The average channel is 𝒯(T/n)ⁿ = exp[T L(H̄) + (T²/n)⟨D[Δ_g]⟩ + …]. The dissipator shrinks as 1/n. For a pure detuning the pooled coherence is cos(φ/n)ⁿ → exp(−φ²/2n). That is a decay rate ∝ δ²τ for segment length τ = T/n, the fast-modulation form of motional narrowing. [Anderson, 1954](https://doi.org/10.1143/JPSJ.9.316) · [Kubo, 1954](https://www.jstage.jst.go.jp/article/jpsj1946/9/6/9_6_935/_article/-char/en) The case n = 1 is the twirl, and the family is the random decoupling of Viola and Knill. [Viola and Knill, 2005](https://doi.org/10.1103/PhysRevLett.94.060502) The echo is not the large-n limit of this family. It is the balanced version at n = \|G\|: each frame is used for exactly T/\|G\|, so the sum of the Δ_g contributions is zero in every shot rather than only on average. Only the ordering term survives.

A statistical reading, offered as an analogy rather than a theorem: the twirl samples group elements with replacement across shots, and the echo stratifies them within one shot, as antithetic sampling pairs +x with −x. Stratification removes the variance, and ordering is the price.

### Numerical checks

All values come from `python echo_twirl_relation.py`, with ideal instantaneous pulses, ε/2π = 300 Hz and δ/2π = 700 Hz. The exponent is the slope of log residual against log T for T = 5–40 µs.

| Comparison | Predicted order | Fitted exponent |
|---|---:|---:|
| Twirl − first-order evolution | T² | 2.00 |
| Twirl − exp(first + second order) | T³ | 2.99 |
| Twirl − exp(first + second + C₃) | T⁴ | 4.00 |
| Echo − first-order evolution | T² | 2.00 |
| Echo − exp(first order + L(K₂)) | T³ | 3.00 |
| Pure detuning, twirl − exp(up to second order) | T⁴ | 4.00 |
| Order-mixed echo − first-order evolution | T³ | 3.00 |

The test file also checks the following for a generic single-qubit H under the full Pauli group and under XY4:
- The first-order term vanishes.
- The twirl residual after the second-order term scales as T⁴.
- The XY4 residual after K₂ scales as T³.
- The second-order term of the twirl is Hermitian and negative semidefinite.

In the repository model’s ideal limit, the pooled twirl reproduces `echo_twirl.signals` to 10⁻⁷.

Bloch vectors from +X at T = 200 µs:

| Protocol | ⟨X⟩ | ⟨Y⟩ | ⟨Z⟩ |
|---|---:|---:|---:|
| Echo, order I then X | 0.9967 | −0.0148 | +0.0799 |
| Echo, order X then I | 0.9967 | +0.0148 | −0.0799 |
| Equal mixture of both orders | 0.9967 | 0 | 0 |
| {I, X} twirl | 0.6418 | 0 | 0 |

The leading angle εδT²/4 is 0.0829 rad, consistent with the ⟨Z⟩ entries. The ⟨Y⟩ entries are higher-order and also reverse sign with the order.

### What this adds to the proposed measurement

**A third arm that tests the origin of the order signal.** [TEAM.md](TEAM.md) already asks whether the tilt can be resolved after randomising its sign. The expansion adds a use for that arm as a control. Interleave the two echo orders at random and record the order bit. Conditioned on the bit, ⟨Z⟩ should show ±εδT²/4. Pooled, it should vanish while ⟨X⟩ stays at the echo value. This separates the commutator from pulse transients whose sign does not follow the order: such a transient survives pooling, and the commutator does not. A transient that does reverse with the order is not separated by this arm. For that case the discriminators remain the T² scaling and the sign change under reversal of ε or δ, as in the perspective. The finite-pulse model in `echo_twirl.py` has not yet been extended to the transverse field, so these are ideal-pulse predictions. The pulse-only controls listed in the perspective remain necessary.

**No order signal in the twirl.** With the transverse field on, both twirl branches give the same ⟨X⟩ = (ε² + δ² cos ΩT)/Ω², with Ω² = ε² + δ². Their Y and Z components are equal and opposite, so the pooled ⟨Y⟩ and ⟨Z⟩ vanish exactly. The pooled ⟨X⟩ is 1 − (δT)²/2 + δ²Ω²T⁴/24 + …, which is independent of ε up to (δT)². This is a clean null for the arm that carries no ordering. This short-time pooled measurement has no linear sensitivity to ε. At longer waits the exact X fringe depends on its magnitude.

### What is already known

| Source | Established | Relation to this note |
|---|---|---|
| [Zanardi, 1999](https://doi.org/10.1016/S0375-9601%2899%2900365-5) | Defines the group average H̄ as the invariant component. Gives a pulse-sequence and a measurement-based (Zeno) procedure that exponentiate it. States that averaging the unitary itself is not enough, because “the symmetrization has to be exponentiated”. | The shared first-order term. The note asks what averaging the exponentials does beyond first order. |
| [Viola, Knill and Lloyd, 1999](https://doi.org/10.1103/PhysRevLett.82.2417) | Fast open-loop control that filters out unknown system–environment couplings. | The echo side, for open systems. |
| [Viola and Knill, 2005](https://doi.org/10.1103/PhysRevLett.94.060502) | Random paths on the group. The ensemble average yields the same group symmetrisation that cyclic schemes reach by time-averaging. Random error amplitudes add probabilistically. The dominant deterministic error comes from non-commuting pairs within a cycle. | The structural contrast is present at the level of error bounds. The note makes the second-order terms explicit as a dissipator and a Hamiltonian. |
| [Santos and Viola, 2005](https://doi.org/10.1103/PhysRevA.72.062303) · [2006](https://doi.org/10.1103/PhysRevLett.97.150501) | Single-qubit comparison of deterministic, random and hybrid protocols. Symmetrisation by time average in cyclic schemes and by ensemble average in random ones. | Closest prior single-qubit analysis. Only the abstracts and a short excerpt were read for this note. |
| [Kern and Alber, 2005](https://doi.org/10.1103/PhysRevLett.95.250501) | Embedding a deterministic decoupling scheme in a stochastic one. | A hybrid between the echo and the random-segment family of step 5. |
| [Hastings, 2017](https://arxiv.org/abs/1612.01011) · [Campbell, 2017](https://doi.org/10.1103/PhysRevA.95.042306) | Mixing unitaries whose errors cancel on average makes errors add incoherently (Hastings) and reduces the channel error from ε to O(ε²) (Campbell). | The twirl’s second-order dissipator is this quadratic residue. |
| [Wallman and Emerson, 2016](https://doi.org/10.1103/PhysRevA.94.052325) | Randomised compiling tailors coherent errors into stochastic Pauli noise. | The processor-scale use of the twirl side. |
| [Zhang, 2012](https://doi.org/10.1007/978-3-642-27440-4_42) · [Childs, Ostrander and Su, 2019](https://doi.org/10.22331/q-2019-09-02-182) | Averaging forward and reverse product-formula orderings cancels the second-order term; the randomised first-order formula acts as a second-order one. | Step 4, the order-mixed echo. |
| [Campbell, 2019](https://doi.org/10.1103/PhysRevLett.123.070503) | qDRIFT: random products whose average channel approximates the evolution. | Same mixture-of-products structure as step 5. |
| [Anderson, 1954](https://doi.org/10.1143/JPSJ.9.316) · [Kubo, 1954](https://www.jstage.jst.go.jp/article/jpsj1946/9/6/9_6_935/_article/-char/en) · [Kubo, 1962](https://doi.org/10.1143/JPSJ.17.1100) | Motional narrowing for random frequency modulation; generalised (operator, ordered) cumulants. | The language of the twirl side and the narrowing form in step 5. |

**Assessment.** The relation is not new in substance. The first-order equivalence is stated explicitly by Viola and Knill. The difference between probabilistic and coherent accumulation is in their bounds and in the mixing lemma. The order-mixing cancellation is a known result for product formulas. What this note may add is presentation and application:
- the paired statement of both second-order terms, with the dissipator written in terms of the projected-out parts Δ_g;
- the third-order nested commutator C₃;
- the observation that pooling over a ± symmetric group keeps only even powers of the sign-reversed perturbation;
- reading the order-randomised echo of [TEAM.md](TEAM.md) as a twirl over orderings, and using it as a control that separates the commutator from order-independent transients.

These should be treated as unverified for priority. The full texts of Santos and Viola (2005, 2006), of their follow-up [arXiv:0804.0890](https://arxiv.org/abs/0804.0890) and of Kern and Alber were not read. Nor were the NMR literature on stochastic and coherent averaging or [Yi, Kim and Marvian (2026)](https://doi.org/10.1103/fk7j-y1vl). Any of them may contain the same expansion.

### Search record

Searched on 1 December 2026 by web search and by reading arXiv abstracts or full texts where stated. Queries covered:
- random versus deterministic dynamical decoupling;
- mixing unitaries and incoherent gate-synthesis errors;
- randomised product formulas and forward/reverse ordering;
- qDRIFT;
- randomised compiling;
- Pauli twirling together with dynamical decoupling;
- Kubo–Anderson motional narrowing;
- the Kubo generalised cumulant expansion;
- the Magnus expansion;
- Zanardi’s symmetrisation.

Full or partial texts were read for:
- Viola and Knill (2005), arXiv:quant-ph/0511120: ensemble average, error scaling, NMR self-averaging as inspiration.
- Childs, Ostrander and Su (2019), arXiv:1805.08385, Section 2.
- Zanardi (1999), arXiv:quant-ph/9809064.

Abstracts or bibliographic records only were checked for the remaining entries. Three recent preprints on deterministic twirling, single-realisation Pauli twirling and cumulant frameworks for coherent errors in codes were screened by abstract: [arXiv:2611.06291](https://arxiv.org/abs/2611.06291), [arXiv:2611.27703](https://arxiv.org/abs/2611.27703) and [arXiv:2607.22503](https://arxiv.org/abs/2607.22503). None of the three abstracts states the paired second-order relation; their full texts were not read.

### Reproduce

```
python echo_twirl_relation.py
python -m pytest test_echo_twirl_relation.py
```

NumPy only. The module defines the superoperators, both protocols, both expansions to the orders above, the random-segment family and the Bloch-vector helpers used here.
