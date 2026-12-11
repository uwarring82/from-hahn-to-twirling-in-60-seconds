# Sequential hypothesis testing: what it means for Hahn-to-twirling

*Review note · 11 December 2026 · for the seminar "How fast can we learn from a quantum system?" · written by Claude Sonnet 5.5 (session science-seqtest-1211), not yet checked by a person*

**Bottom line.** Deciding when to stop from the data could roughly halve the shots for a yes/no version of our first ²⁵Mg⁺ test at 5 % error rates. The advertised factor of 4 is a small-error limit, and drift and systematics are the harder problem. [`signals-in-darkness`](https://github.com/uwarring82/signals-in-darkness) already works in this territory.

## Three questions to bring

1. **What speed-up did the vapour-cell data deliver at 1–5 % error, and do the error rates hold under drift?** [2] quotes about 4 asymptotically and reports run-to-run parameter changes (App. E). *Matters because* at 5 % even an ideal Gaussian test gains only about 2.
2. **How would you test with unknown nuisance parameters (gain, offset, drift) when stopping is allowed only after complete balanced blocks?** [2] names composite hypotheses as open (Sec. V B, VII). *Matters because* this decides whether our Mg⁺ pilot can use a stopping rule at all.
3. **In change detection with correlated noise, when should adapting the measurement setting shorten the delay?** *Matters because* [`signals-in-darkness`](https://github.com/uwarring82/signals-in-darkness) found no consistent advantage ([ledger C30–C32](https://github.com/uwarring82/signals-in-darkness/blob/c310f64/ledgers/status.yaml)); a theory would say whether we looked in the wrong regime.

## What the papers do

A sequential probability ratio test accumulates the log-likelihood ratio of two models and stops when it leaves an interval set by the tolerated error rates. The duration is random; its mean is shorter than the fixed duration needed for the same errors.

- **[1] Theory and simulation.** Continuously monitored Gaussian (optomechanical) systems, two fully specified hypotheses; the likelihood follows from Kalman-type filtering (Eqs. 28–36). Mean time saving: 4 in the limit of small error (Eq. 22; force example, Sec. 4.2 and Fig. 9), about 3 in the damping example; 3–4 overall (Sec. 5). Stopping times have long tails (Fig. 7), and a Gaussian approximation of the likelihood ratio fails badly for the damping case (Sec. 4.2).
- **[2] Experiment.** ⁸⁷Rb vapour, two Larmor frequencies about 437 Hz apart. The sequential test reaches the target error sooner than the fixed-time one (Fig. 5); the factor 4.14 comes from asymptotic slopes in simulation (Fig. 9), and I found no measured factor. About 0.5 % of traces had not stopped when the 40 ms records ended and were left out of the averages. Data and model diverge at long times, attributed to drift or unmodelled dynamics (Sec. V B). Change detection (CUSUM) was also run: 4 false alarms in 200 runs.

## Where it touches the twirling project

Everything in this section is *inferred*; the experimental design is from [`twirling-in-sensing.md`](../twirling-in-sensing.md).

- **"Echo or twirl" is not a hypothesis test**: it is a choice of control. Causes that give identical spin channels cannot be separated by any stopping rule.
- **Test 1 (bias intercept)** is planned as estimation with a 95 % region. Recast as "reduction 0" against "reduction 6.28 mrad", 5 % error each, using the forecast 3.70 mrad standard error at 10⁶ shots: fixed size ≈ 3.8×10⁶ shots (5.2 h at 5 ms), sequential mean ≈ 1.8×10⁶ (2.6 h). If the truth lies halfway, the mean is ≈ 3.0×10⁶. This assumes independent Gaussian blocks, known gain and known intercept signs; it is not a forecast for the planned analysis.
- **Test 2 (transverse pickup)**: for a pooled Z bias *r* against zero, same errors, ≈ 10.8/r² shots fixed and ≈ 5.3/r² mean sequential (r small).
- **Flip-count search**: stopping early does not change the N^(−1/4) amplitude scaling or remove the baseline-drift floor.
- **What carries over** from continuous monitoring: likelihood accumulation, thresholds, mean-time accounting. **What does not**: filtering a trajectory with back-action; our record is one bit per shot plus labels and times.
- **Practical rule if tried**: look only at complete balanced blocks, keep pulse-history controls on a fixed schedule, calibrate the whole stopping procedure (drift included) with the existing synthetic sampler, and do not quote ordinary confidence intervals after stopping.

## Overlap with signals-in-darkness

Sequential detection is its core: Kullback–Leibler rates and a mixture likelihood-ratio CUSUM on binary parity records, calibrated to false-alarm run length ([`README.md`](https://github.com/uwarring82/signals-in-darkness/blob/c310f64/README.md), [`cards/v2.0-frozen.md`](https://github.com/uwarring82/signals-in-darkness/blob/c310f64/cards/v2.0-frozen.md), [`analysis/lib/sid_policies.py`](https://github.com/uwarring82/signals-in-darkness/blob/c310f64/analysis/lib/sid_policies.py)). Both papers are already in [`references/bibliography.bib`](https://github.com/uwarring82/signals-in-darkness/blob/c310f64/references/bibliography.bib); [`references/verification.md`](https://github.com/uwarring82/signals-in-darkness/blob/c310f64/references/verification.md) records [1] as checked to identifier and abstract, [2] to identifier. Worth taking (*inferred*): the stopping-time distribution of [1] as a check on simulated delays; its warning about Gaussian likelihood approximations; [2] as an experimental CUSUM comparison. In return, the project has an unknown change time, a bank over unknown correlation times, and a choice of operating point.

## Sources and limits

[1] Gasbarri et al., *Quantum* **8**, 1289 (2024), read as [arXiv:2307.14954v3](https://arxiv.org/abs/2307.14954v3). [2] Roda-Salichs et al., *Phys. Rev. Research* **8**, 033038 (2026), read as [arXiv:2509.16177v1](https://arxiv.org/abs/2509.16177v1); the journal version was not compared. Both were read through a Claude fetch helper; only the speed-up passages of [1] were checked against its PDF text, and section numbers for [2] are the helper's. Three models (GPT 6.2 Sol, 6.1 Sol, 6.1 Terra) answered questions 1–4 without access to the papers; they agree with the Test 1 estimate, which I recomputed.

*Corrected 11 December 2026 after a Codex review against the arXiv texts (session science-crosslink-1211): the factor-4 example is force, not frequency, discrimination; undecided traces were cut off at 40 ms; section label V B.*
