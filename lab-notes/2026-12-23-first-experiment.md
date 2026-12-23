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

1. **Predict, then select Show both groups.** At a quarter turn the average nearly vanishes. Are the two groups both weak, or strong and opposite? Group I waits freely and gives Y = +0.9425. Group X has a π pulse at each end of the wait and gives Y = −0.9394. The tip of the average lies halfway between their tips.
2. **Choose ½ turn.** The average X component is −0.9333 and echo X is +0.9414. Compare signed X with contrast. Which one can tell the two directions apart?
3. **Try 600 Hz jitter.** The cursor returns to the quarter turn. The only model input that changes is the spread of the frequency offsets. Which arrows shorten? Switch back to 100 Hz to check.

## What can recover the signal?

Claude’s [review of 81122bd](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/issues/25) pointed out that at 100 Hz the group arrows and the echo look almost equally long. A reader might conclude that sorting always restores the signal. Increasing the jitter makes the difference visible.

The table gives predicted transverse contrasts at 1.25 kHz with 200 µs free wait and all other settings at their defaults.

| RMS frequency jitter | Group I | Group X | Average | Hahn echo |
|---|---:|---:|---:|---:|
| 100 Hz | 0.9425 | 0.9394 | 0.0025 | 0.9493 |
| 600 Hz | 0.7150 | 0.7121 | 0.0030 | 0.9486 |

Sorting reveals the two signals that cancel in the average. The I/X label carries no information about the random frequency offset within each group. A separate Hahn echo flips the spin halfway through the wait and restores the frame at the end. It largely cancels the phase from an offset that stays constant during the shot. Neither operation changes the assumed 95% visibility.

The diagram omits the Z component. At 100 Hz jitter and a quarter turn, Group X has Z = −0.0778 and the average has Z = −0.0389. The model omits faster fluctuations and entanglement with an environment. This example cannot establish that irreversible decoherence has occurred.

## Research check

For a Gaussian frequency offset of standard deviation σ, averaging the free Ramsey phase gives Group I contrast C = V exp[−(2πσT)²/2]. At V = 0.95 and T = 200 µs this gives 0.942529 and 0.714953. Both [Python](../echo_twirl.py) and [JavaScript](../simulator/model.js) reproduce the table. To check the second row, run `python echo_twirl.py --jitter 600 --no-figure --outdir build/jitter600`. In the CSV row at 1250 Hz, compute √(X² + Y²) for each pair of projections. Take the equal-weight vector average before computing its length.

Return to **100 Hz jitter**. At 1.25 kHz the tagged probability difference is (Y<sub>I</sub> − Y<sub>X</sub>)/2 = 0.94094 ± 0.00757 for 1,000 independent shots per group. With the same allocation for X, the pooled X standard error is 0.02236. For a component with group means a and b and counts n and m, the variance of either the half-sum or the half-difference is [(1 − a²)/n + (1 − b²)/m]/4. Contrast is a nonlinear statistic.

Reverse only the closing drive and rerun. The predicted pooled contrast at the nominal quarter turn falls from 0.002513 to 0.000397. A teaching run with these counts cannot resolve that change. Compare the model with the [reference sweep](../echo_twirl.csv) and [pulse conventions](../echo_twirl_perspective.md). The readout, settings and full sweep are exportable. Sorting and cursor position are local display choices. Opening an archived sweep reveals both groups and honours its saved readout.

## What to check with readers

Ask a first-time student to complete **What can recover the signal?** before revealing the answers. Can they explain why the I/X label resolves cancellation but leaves the frequency spread within each group? Ask a researcher to change only the closing drive, export the run, reopen it and identify which statistic carries the quoted uncertainty. Observe where they hesitate before offering instructions. The [browser checks](../_ci/pages_smoke.py) cover keyboard input, narrow layouts, enlarged text, jitter, the pulse comparison and saved views. They cannot establish learning outcomes or screen-reader usability.
