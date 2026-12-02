# Frame schedules: fair coin, balanced blocks, Thue–Morse

**Lab note · 2 December 2026, 07:41–08:30 CET** · Participants: U.W., Claude · Code: [`frame_schedule.py`](../frame_schedule.py) · Checks: [`test_frame_schedule.py`](../test_frame_schedule.py) · Builds on: [processing and sensing](2026-12-02-processing-and-sensing.md) · [Index](README.md)

## Question

The *coin twirl* is the {I, X} twirl of this repository: each run is either left as it is or wrapped by π pulses. [TEAM.md](../TEAM.md) said “randomise a balanced branch schedule or record the actual counts from a fair coin”. U.W. argued that, to identify a signal, a random choice is not ideal. Both options should get a similar chance to detect the signal. At least for small numbers of repetitions, this argues for a dedicated schedule of wrapped and unwrapped runs.

## Coin versus balanced schedule

Claude quantified the two cases at contrast V = 0.94, by exact sums and a seeded simulation.

**Frame bit kept: signed difference D of the branch means.** A coin only costs unequal branch sizes. The penalty fades with N, as U.W. expected.

| Shots N | Extra variance of D from a fair coin | Chance that one branch is empty |
|---:|---:|---:|
| 4 | +19% | 12.5% |
| 10 | +15% | 0.2% |
| 20 | +6% | ~10⁻⁶ |
| 100 | +1% | negligible |

**Frame bit discarded: the pooled null.** A coin adds noise at every N. With branch means ±V sin φ, a balanced schedule gives N·var(pooled Y) = 1 − V² sin²φ. A coin gives 1, because by the law of total variance it adds the spread between the branch means. At φ = π/2 that is 0.116 against 1.00, a factor of 8.6, unchanged at N = 10, 100 and 1,000. A balanced schedule realises the twirl exactly within each block, with no bit recorded.

**Remedy if a coin is used.** Record the bit and take the pooled value as the equal-weight mean of the two branch means, which is post-stratification. The data are then no longer frame-blind.

**Why not a fixed alternation.** Claude noted that I X I X … is the echo moved up from within a shot to across shots. Alternation balances a constant common offset, but a linear drift leaves a residual and a disturbance at the alternation period can line up with the label. The coin is the twirl at the same level: uncorrelated with such patterns in expectation, with finite-sample fluctuations. Claude's first proposal was randomised balanced blocks, either I X X I or X I I X per block, chosen by coin.

## Thue–Morse

U.W. proposed the Thue–Morse sequence instead, which also gives fair sampling if more than one twirl type is used.

Claude checked the properties numerically; all are now tests.

- **Drift cancellation.** Label shot n by the parity of its binary digit sum (ABBABAAB…). In every aligned block of 2^K shots the two labels have equal power sums Σ nʲ for j ≤ K − 1. The difference of branch means therefore cancels a shared additive drift in the shot index up to degree K − 1: linear in 4 shots, quadratic in 8, cubic in 16. This is Prouhet's 1851 solution of the Prouhet–Tarry–Escott problem. [Allouche and Shallit (1999)](https://doi.org/10.1007/978-1-4471-0551-0_1)
- **Balance.** Every aligned pair is AB or BA, so the schedule is balanced at every even shot count. The 8.6× gain for the pooled null holds throughout.
- **More twirl types.** Label shot n by the sum of its base-k digits, mod k. In blocks of k^m, each label occurs equally often and the labels share power sums up to degree m − 1. For the Pauli twirl (k = 4), 16 shots cancel linear drift and 64 also quadratic.
- **Relation to concatenated decoupling.** Concatenating a single-axis echo with itself gives toggling-frame signs + −, + − − +, + − − + − + + −: Thue–Morse. This is the single-axis case of concatenated decoupling. [Khodjasteh and Lidar (2005)](https://doi.org/10.1103/PhysRevLett.95.180501) A Thue–Morse frame schedule is concatenated decoupling applied across runs, and it inherits the echo side's trade-off.

**Caveats found in the checks:**

1. **A short-period peak.** For a 64-shot schedule the label spectrum is suppressed near zero frequency as ω¹², which is why drift cancels. It peaks near a period of three shots, at 12.4 times its average. Anything that repeats on that scale correlates with the label. A random complement per block (for k types, a random cyclic relabelling) keeps the cancellation within each block and removes only correlations longer than a block. So keep blocks as short as the drift order requires.
2. **Index, not time.** The cancellation holds in shot index. The sensing note's X branch adds 20 µs before padding. With a 2% longer cycle in one branch, a common additive readout offset linear in start time leaks 1% of its change per nominal cycle into the difference of branch means, and the cancellation falls back to degree 0. Pad both branches to equal cycle times and check when the offset is sampled. A detuning drift enters the arms with opposite signs and survives in the tagged estimate.
3. **Complete blocks only.** Analyse in whole blocks of 2^K (or k^m) shots.

### Which drift each arm rejects (added after review, 2 December 2026)

In review, U.W. made explicit that the Thue–Morse cancellation applies to a common additive readout offset. A drifting detuning enters the two branches with opposite signs and survives in the tagged estimate. Claude then noted the mirror image for the pooled arm. Write each shot as y_n = b_n + s_n r_n, where b_n is a common offset, r_n the branch-antisymmetric response and s_n = ±1 the frame sign. Over a complete block of 2^K shots:

| Drift, polynomial of degree ≤ K − 1 in shot index | Tagged difference D = (ȳ_I − ȳ_X)/2 | Pooled mean ȳ |
|---|---|---|
| Common offset b_n | Cancelled | Survives as its block mean |
| Antisymmetric response r_n to detuning | Survives as its plain block mean | Cancelled |

For an eight-shot block, a common offset through quadratic order cancels in D. The remaining estimate is the mean signed response. When this response varies linearly across the block, its mean equals its value at the block centre. Converting that value to detuning requires a calibrated fringe. In the pooled arm, a signed response through quadratic order cancels, leaving the mean readout offset.

For a fringe r_n = V sin(φ₀ + κn), let n = 0 label the first shot. The pooled contribution from the fringe scales as κ³ for small κ at a generic starting phase. When the **first shot** has φ₀ = π/2, the cubic Taylor coefficient vanishes and the leading term is quartic. When the phase reaches π/2 **at the block centre**, the ideal fringe contribution vanishes exactly for any linear phase ramp. The response is then equal on shots n and 7 − n, and those shots have opposite frame signs. A common offset still contributes in full. These results assume equally spaced sampling times. `arm_estimates` in `frame_schedule.py` computes both observables.

A comparable route in torsion-balance metrology alternates A and B and removes polynomial drift afterwards, with a stated statistical cost for small data sets. [Swanson and Schlamminger, Meas. Sci. Technol. 21, 115104 (2010)](https://doi.org/10.1088/0957-0233/21/11/115104) Thue–Morse achieves the same cancellation by ordering, with plain differences of means. Whether one or the other is preferable for ion data is not settled here. No search was made for earlier uses of Thue–Morse ordering in quantum sensing experiments.

## Decision

- **Two-element twirl.** Binary Thue–Morse in blocks of 8 shots (quadratic drift), random complement per block, equal cycle times, frame label logged, estimates per complete block.
- **Pauli twirl.** Base-4 blocks of 16 shots with a random cyclic relabelling per block.
- **TEAM.md and the sensing note** now give this as the default and state that a coin needs post-stratification for the pooled arm.

## Implementation

```
python frame_schedule.py --types 2 --block 8 --blocks 4 --seed 7
python frame_schedule.py --types 4 --block 16 --blocks 2 --csv schedule.csv
python -m pytest test_frame_schedule.py
```

The generator writes `shot,block,offset,label` rows for the control computer. The tests cover:
- the patterns and cancellation degrees, including after random relabelling;
- the timing leak;
- the coin penalties and the pooled-null variances, the latter checked by seeded simulation;
- the concatenated-echo identity;
- the spectrum figures above;
- the command line.

## Open

- **Synthetic sampler.** The browser sampler (`simulator/sampling.js`) uses fixed balanced allocations per wait and models drift as block offsets. It does not simulate shot order, so the drift cancellation of Thue–Morse is not yet visible there.
- **Block length.** Choose it from measured drift and from any process with a period of a few shots, such as RF heating history or mains-locked cycles.
- **Offset monitor for the pooled arm.** The pooled null is the arm exposed to readout-offset drift. Decide whether interleaved dark and bright reference shots, scheduled in the same blocks, should track it.
- **Analysis route.** Decide whether the Thue–Morse ordering or an ABAB acquisition with polynomial drift removal is the better fit for the one-shift bias measurement.
