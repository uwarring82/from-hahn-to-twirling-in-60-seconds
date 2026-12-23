# Contributors and AI assistance

## Author

**Ulrich Warring**, Physikalisches Institut, Albert-Ludwigs-Universität Freiburg. Author of the initial release (commit `3f2e268`, version 0.1.0): scientific question, experimental context and direction. The author is responsible for all content of this repository, including the parts changed with AI assistance described below.

OpenAI Codex assisted the initial release by drafting the summary and perspective, preparing and running the numerical model, generating the figure, and locating primary references. For the follow-up on PR #1, Codex checked the versioned Bennett and Evert texts, the Freiburg registry and the Clos paper, reran the eight numerical checks, and edited the documentation. The study reports simulations.

The follow-up review in [issue #5](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/5) identified conditional Y as the experimentally discriminating statistic and proposed the new figure. OpenAI Codex implemented the branch-resolved plot, parameter flags and regression checks, and drafted the corresponding changes to the team page and perspective. After the branch review, Codex updated the development version, regenerated the default outputs, and aligned the team page with the contribution issues.

## AI assistance

For the [sensing review](twirling-in-sensing.md), Ulrich Warring posed the question. OpenAI Codex researched the cited work, drafted the analysis and checked the numerical examples against the repository model. Claude (Anthropic), at Warring’s request, reviewed commit `22ff29b`, derived the terminal-phase comparison and estimated the counting thresholds. Codex reproduced those calculations, checked the literature and added the phase parameter and regression tests. [Sensing review, issue #10](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/10)

Ulrich Warring suggested introducing the two protocols through everyday experience. OpenAI Codex drafted the [skating-rink essay](centre-ice.md) and checked its readout probabilities against the model. Claude (Anthropic) reviewed the essay at Warring’s request. Codex revised the pulse description, the visibility assumption, the discussion of repeated errors and the closing analogy in response. At Warring’s request, Codex later connected the microwave demonstration to the blinded two-probe proposal and refitted the synthetic example quoted in the essay.

| | |
|---|---|
| Tool | Claude (Anthropic), model Claude Fable 5.2, identifier `claude-fable-5-2` |
| Date | 26 November 2026 |
| Mode | Agentic session on a separate branch, at the author's request to review the repository, fix the issues found, document the AI contribution and make the repository FAIR |
| Result | Version 0.2.0, delivered as a pull request for the author's review; see [`CHANGELOG.md`](CHANGELOG.md) |

Claude is a tool and not an author. It cannot take responsibility for the work, and it is therefore not listed in `CITATION.cff` or `codemeta.json`. Commits made in the session are authored as `Claude <noreply@anthropic.com>` and carry a `Co-Authored-By` trailer, so the provenance is visible in the history.

OpenAI Codex implemented the CI and run-reuse handoff, exercised the sign and catalogue regressions, and tested the offline refit from an exported synthetic acquisition.

### What Claude did

- **Review.** Read all four files of version 0.1.0, ran the simulation, and recomputed every number quoted in the README and the perspective. Checked the algebra of the channel twirl (phase-flip probability sin²(φ/2)), the null position, the projection-noise estimate and the order-reversal scaling εδT²/4, the last one numerically with the model propagator.
- **Source verification.** Checked the cited sources by web search against arXiv listings, publisher pages and institutional records. The outcome for each source, including what could not be checked, is tabulated in [`REVIEW.md`](REVIEW.md).
- **Code.** Restructured `echo_twirl.py` (explicit parameter record, data and metadata export, reproducible figure, shot-noise estimate, closing-pulse option) without changing the default numerical results, and wrote `test_echo_twirl.py`.
- **Text.** Made the corrections listed under “Fixed” and “Changed” in the changelog. The argument, structure and wording of the summary and the perspective are otherwise the author's and were left as they were.
- **Metadata and documentation.** Wrote `CITATION.cff`, `codemeta.json`, `references.bib`, `requirements.txt`, `CHANGELOG.md`, `REVIEW.md`, this file and the new README sections, and added the licence files.

### What Claude did not do

- It did not open the Freiburg parameter registry or the first arXiv version of Bennett, DiVincenzo, Smolin and Wootters; statements resting on these two sources are the author's and were not re-verified.
- It did not read the full text of the cited papers. Claims were checked against abstracts, listings and the excerpts returned by web search.
- It did not choose the licences with any authority. MIT and CC BY 4.0 are a proposal that the author confirms or replaces by merging or editing.
- It produced no measured data, and the repository contains none.

### Follow-up after 0.2.0

- **Review of the entry page and issues #2–#4** ([issue #5](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/5)). Found that both branches share the same X quadrature, so the X comparison quoted in 0.2.0 is a refocusing control, and that conditional Y carries the claim. The 0.2.0 review had confirmed the X numbers without noticing this. Proposed the branch-resolved figure, the run budget, the parameter flags and the three questions on the entry page, and checked the randomised-order contrast loss θ²/2 numerically.
- **Edits to pull request #6.** Reviewed the implementation by OpenAI Codex, ran it in a fresh environment, fixed the detuning labels of scans at other T, added a check for them, and added the finite-pulse numbers for the 40 µs example.
- **An error.** In 0.2.0 Claude changed the Evert et al. figure reference from Fig. 7 to Fig. 4 on the basis of an excerpt from an unversioned copy. The author restored Fig. 7 after checking the versioned full text.

### Echo–twirl relation (1 December 2026)

At Ulrich Warring's request, Claude (Anthropic, model Claude Opus 5.5, identifier `claude-opus-5-5`) derived the relation between the echo and the twirl. It wrote [echo-twirl-relation.md](echo-twirl-relation.md), `echo_twirl_relation.py` and `test_echo_twirl_relation.py`, the perspective paragraph, the README links and the bibliography entries.

- **Literature.** Claude searched the literature on random versus deterministic decoupling, mixing unitaries, randomised product formulas and motional narrowing. It read parts of the full texts of Viola and Knill (2005), Childs, Ostrander and Su (2019) and Zanardi (1999). Other sources were checked against abstracts and bibliographic records only. The note's search record lists what was and was not read. The subsequent PR review verified Anderson’s DOI and the journal record for Figueroa-Romero et al.
- **A correction.** In conversation, before the note was written, Claude stated that the twirl's residual after the second-order term scales as T⁴. That holds only when the invariant part commutes with the projected-out part. In general the residual is T³, from the nested commutator C₃ now given in the note. The fitted exponents in the note and tests reflect the corrected statement.
- **Not done.** The finite-pulse model was not extended to the transverse field. The predictions for the order-randomised arm are for ideal pulses.

### Lab notes and frame schedules (2 December 2026)

Ulrich Warring proposed three things: the comparison between processing and sensing; the framing of decoupling and twirling as pulses inside and around an algorithm; and balanced, then Thue–Morse, frame schedules in place of a fair coin. Claude (Claude Opus 5.5) did the following:
- refined the framing, adding the wrap-combination table, fidelity preservation under twirling and the undo-pulse asymmetry;
- computed the coin penalties and the pooled-null variance;
- checked the Thue–Morse properties;
- wrote `frame_schedule.py`, `test_frame_schedule.py` and the three [lab notes](lab-notes/README.md);
- linked the notes into the README, `TEAM.md`, the sensing note and the derivation note.

Before citing them, Claude checked the new sources against arXiv listings or publisher records: Allouche and Shallit; Khodjasteh and Lidar; Swanson and Schlamminger; Zhou et al.; Demkowicz-Dobrzański et al.; Degen et al.; Figueroa-Romero et al.; Ware et al. Their full texts were not read. The browser sampler was not changed and does not model shot order.

After review of pull request #15, Ulrich Warring delimited the schedule's drift rejection to a common additive offset. Claude then derived and tested the mirror case for the pooled arm (`arm_estimates`, three checks, lab-note section).

During integration of pull request #16, OpenAI Codex corrected the estimator for unsigned frame labels and checked how the pooled residual depends on the position of the fringe extremum within an eight-shot block.

For the ²⁵Mg⁺ scattering benchmark, Claude (Claude Opus 5.5) proposed the red transition and readout in the [red-transition lab note](lab-notes/2026-12-02-mg25-red-transition.md). It wrote `mg25_levels.py` and its tests and checked the linewidth and hyperfine constants against Clos et al. (2014) and Brewer et al. (arXiv:1903.04661). OpenAI Codex verified the journal reference during integration, corrected the detuning and exposure normalization, and clarified the readout assumptions.

At U.W.’s request, OpenAI Codex built the research workbench, finite-field scattering calculation, calibration workflow and tests. The published example is illustrative. The review in [#20](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/20), drafted by Claude at U.W.’s request, supplied independent checks and a rate-equation calculation. OpenAI Codex implemented the depumping and first-event predictions, calibration budgets and audits, and reproduced the short- and long-pulse checks.

The follow-up review in #20 identified the long-fluence conservation failure and proposed a D2 interval measurement. OpenAI Codex reproduced the failure, checked the revised solver against independent rate-equation integration and calculated the optical offsets at the session field.

Ulrich Warring proposed comparing the entry to the simulator with the Clos 2016 lab. OpenAI Codex drafted the [design comparison](lab-notes/2026-12-23-first-experiment.md), implemented the interactive spin diagram and sweep cursor, and added browser checks. In [issue #25](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/25), Claude (Anthropic) reviewed the first experiment and proposed a 600 Hz jitter comparison and a prediction exercise. Codex checked the predictions against both implementations of the model and the Gaussian Ramsey envelope, then revised the interface, tests and guidance. The teaching sequence awaits feedback from students and researchers.

### Suggested disclosure

If material from this repository enters a manuscript, a statement along these lines covers the assistance recorded here:

> OpenAI Codex assisted with drafting, simulation, figure generation and source verification. Claude (Anthropic) assisted with code review, tests, numerical checks and software metadata.
