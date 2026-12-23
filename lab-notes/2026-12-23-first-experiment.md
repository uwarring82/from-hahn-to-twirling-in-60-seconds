# Where did the spin signal go?

23 December 2026 · Design comparison and proposed first experiment

Ulrich Warring asked how the [Clos 2016 lab](https://uwarring82.github.io/clos-2016-lab/) could guide a first visit to [Hahn & Twirl](../simulator.html). OpenAI Codex compared the deployed source revisions, built the new interaction and checked its numerical readouts. This is a design hypothesis. We have no observations of students using it yet.

## What changes in the first minute?

| Decision | [Clos v0.3.0](https://github.com/uwarring82/clos-2016-lab/blob/3346c2eec3a9427beb2f3638e5641ec064792f83/page/index.html) | [Hahn before this change](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/blob/80ad399fcbcb635cd6c1c0fcd80455345f647fb3/simulator.html) | Proposed Hahn interaction |
|---|---|---|---|
| First question | Can a spin settle down in an isolated system? | The question about recovering a fringe is in [TEAM](../TEAM.md), away from the plot. | Show the pooled spin and the echo. Ask what sorting the shots will reveal. |
| First intervention | Change a detuning and rerun. | The entire form comes first on a phone. A reader must know which parameter and observable to change. | Reveal the two conditional averages at fixed settings. This changes only which information is visible. |
| What the figure explains | The ion diagram shows a mode. A slider reads the time trace. | The signed Y plot shows the two branches immediately. Both the echo and the average stay close to Y = 0. | Show the tips of the mean spin vectors and their midpoint, with X, Y and length in a table. Probe the same row of the sweep by touch or keyboard. |
| Path to research | Model, checks, spectra, longer chains and downloads are reachable from the example. | Parameter control, run provenance, replay and export are already strong. | Keep these paths. Connect the quarter-turn result to shot noise, pulse reversal and the derivation. |

Clos asks for a new calculation. The first Hahn intervention can hold the entire calculation fixed. That makes a specific point about what information survives averaging. The sweep shows expectations. Only the synthetic pilot samples counts.

## Try it

1. **Predict.** At the nominal quarter turn and a free wait of 200 µs, the pooled contrast is 0.0025. Could both groups still give strong signals? Decide which component would tell you.
2. **Sort by sequence.** The model gives Y = +0.9425 without flips and −0.9394 with the wait bracketed by π pulses. Their equal-weight vector average is short. Averaging the two lengths would miss the cancellation. The Hahn echo, a separate sequence with a midpoint flip and a closing pulse, retains 0.9493 transverse contrast.
3. **Choose ½ turn.** The pooled X component is −0.9333 and echo X is +0.9414. Compare the signed X and contrast plots. Which one can tell the two directions apart?

A small pooled transverse component alone cannot identify a microscopic loss mechanism. Even at the quarter turn this finite-pulse model leaves a longitudinal component. The diagram shows only the X–Y projection.

## Research check

At 1.25 kHz the tagged probability difference is (Y<sub>I</sub> − Y<sub>X</sub>)/2 = 0.94094 ± 0.00757 for 1,000 independent shots per group. With the same allocation for X, the pooled X standard error is 0.02236. For a component with group means a and b and counts n and m, the variance of either the half-sum or the half-difference is [(1 − a²)/n + (1 − b²)/m]/4. Contrast is a nonlinear statistic.

Reverse only the closing drive and rerun. The predicted pooled contrast at the nominal quarter turn falls from 0.002513 to 0.000397. A teaching run with these counts cannot resolve that change. Compare the model with the [reference sweep](../echo_twirl.csv) and [pulse conventions](../echo_twirl_perspective.md). The readout, settings and full sweep are exportable. Sorting and cursor position are local display choices. Opening an archived sweep reveals both groups and honours its saved readout.

## What to check with readers

Ask a first-time student to predict the two Y signs before sorting and explain why contrast returns at a half turn. Ask a researcher to change only the closing drive, export the run, reopen it and identify which statistic carries the quoted uncertainty. Observe where they hesitate before offering instructions. The browser checks in [_ci/pages_smoke.py](../_ci/pages_smoke.py) cover keyboard input, narrow layouts, enlarged text, the pulse comparison and saved views. They cannot establish learning outcomes or screen-reader usability.
