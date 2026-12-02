# Processing and sensing: wrapping an algorithm

**Lab note · 1 December 2026, 22:08 and 2 December 2026, 07:32 CET** · Participants: U.W., Claude · Builds on: [echo–twirl relation](2026-12-01-echo-twirl-relation.md) · [Index](README.md)

## Starting point

U.W. proposed outlining the relation between quantum information processing and sensing as the next step. Claude agreed, provided the comparison stays anchored to the expansion of the previous entry. Without that anchor the theme is broad, and existing reviews cover it well. Decoupling as a frequency filter for AC sensing, for instance, is standard. [Degen, Reinhard and Cappellaro, Rev. Mod. Phys. 89, 035002 (2017)](https://doi.org/10.1103/RevModPhys.89.035002)

## The dictionary (22:08)

Both fields apply the same group projection and want different things from it.

1. **First order: what survives.** A processor wants noise projected out with the logical operation intact. A sensor wants noise projected out with the signal intact. The design rule is the same: choose a group that leaves the signal (or gate) invariant and does not leave the noise invariant. This is the control-only, single-qubit corner of the error-correction condition for metrology, which concerns the relation between the signal Hamiltonian and the noise operators. [Zhou et al., Nat. Commun. 9, 78 (2018)](https://doi.org/10.1038/s41467-017-02510-3) · [Demkowicz-Dobrzański et al., Phys. Rev. X 7, 041009 (2017)](https://doi.org/10.1103/PhysRevX.7.041009)
2. **Second order: what the residue costs.** The echo's commutator is a coherent error in a processor and a bias in a sensor. The twirl's dissipator is stochastic error in a processor and lost contrast in a sensor. Campbell's mixing result, coherent error ε becoming ~ε², reads for a sensor as “a systematic shift θ becomes a contrast loss θ²/2”. **Twirling a sensor trades bias for variance.**
3. **The frame record.** Randomised compiling never discards its frames; it compiles them into neighbouring gates. The sensing counterpart is keeping the frame bit. Pooling is the special case in which the record is thrown away.
4. **Figures of merit.** A processor scores error per gate times circuit depth. A sensor scores Fisher information per unit time together with bias.

**Caveat agreed in the discussion.** The coherent N² versus incoherent N advantage reaches a sensor only when errors repeat within one interrogation, as in long decoupling trains. For a single echo the claim is bias versus variance, not error accumulation.

## The algorithm framing (07:32)

U.W. introduced a common name: call any dedicated sensing or processing sequence an *algorithm*. In that language, dynamical decoupling stabilises the algorithm with pulses inside it, and twirling stabilises it with pulses around it.

Claude accepted the geometry and proposed three refinements.

**1. Both protocols wrap.** An echo wraps a piece of the algorithm, A(T/2) · X A(T/2) X; a twirl wraps the whole algorithm. The distinction that carries the physics is how the wrapped versions are combined:

| | Same wrap every run | Wrap drawn at random each run |
|---|---|---|
| **Pieces wrapped** | Dynamical decoupling | Random decoupling |
| **Whole algorithm wrapped** | One conjugated algorithm; equivalent under a consistent change of frame | Twirl |

**2. Decoupling stabilises; a twirl reshapes.** Decoupling cancels error amplitude within the run. A twirl leaves the average error unchanged and changes its form: a Pauli-twirled channel has the same average gate fidelity as the bare channel, and its diamond distance to the identity can decrease or stay equal. [Figueroa-Romero et al., Quantum Sci. Technol., App. A](https://doi.org/10.1088/2058-9565/ad3f44) · [Ware et al., Phys. Rev. A 103, 042604 (2021), App. C](https://doi.org/10.1103/PhysRevA.103.042604) “Tailoring” or “symmetrising” describes the twirl more accurately than “stabilising”.

**3. The undo pulse separates processing from sensing.** Wrapping an algorithm A in g … g† changes A unless A commutes with g. Randomised compiling applies, after the gate, the inverse of g conjugated by the ideal gate. The ideal algorithm stays invariant, and only its error is twirled. This works because a processor knows its ideal algorithm. A sensor does not, since the unknown part of A is the signal. A sensor therefore has two options:
- wrap with operations that commute with the signal (the first-order rule above); or
- keep the frame record and correct afterwards (the frame bit).

The pooled twirl in this repository does neither, and averages the first-order signal away.

**Working formulation agreed at the end of the exchange:**

> Dynamical decoupling wraps pieces of the algorithm and composes them within one run; it reduces the error. Twirling wraps the whole algorithm and averages over runs; it reshapes the error without reducing it. Processing can always undo the wrap because it knows its algorithm; sensing must either wrap with operations that commute with the signal, or keep the record of the wrap.

For an error channel defined relative to the intended gate, conjugation preserves average gate fidelity and convexity bounds the diamond distance of the mixture. Implementing the processor’s correction also requires an accessible conjugated gate. A sensor can retain second-order amplitude information after pooling, even when it loses the signed linear response.

## Checks

The fidelity-preservation statement in refinement 2 was checked against the two sources cited there before it was used. The other statements restate results from the previous entry or are definitions. No new code accompanies this entry.

## Decisions

- The undo-pulse asymmetry (refinement 3) is the backbone of any processing-versus-sensing section.
- No new note yet. Claude suggested a section in [twirling-in-sensing.md](../twirling-in-sensing.md), because that note already covers what pooling preserves. Placement is still open.

## Open

- Write the section, keeping the claims to the second-order dictionary, the undo-pulse asymmetry and the ion test.
- Identify a multi-pulse sensing sequence with repeated pulse errors where the processor-style accumulation argument applies. That would be the case where twirling helps a sensor by more than calibratability.
