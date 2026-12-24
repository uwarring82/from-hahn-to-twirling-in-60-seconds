# Which light did the ion scatter? Decoherence-assisted spectroscopy, reloaded

**Design study · 23 December 2026 · Model predictions, not measurements. AI-assisted, not yet reviewed by a person.** Ulrich Warring proposed a dedicated sequence that detects a scattered photon and may tell its source. Claude (Anthropic) designed the sequence, OpenAI Codex and a GPT model wrote the code and its tests. Code: [`mg25_photon_tag.py`](mg25_photon_tag.py) · Checks: [`test_mg25_photon_tag.py`](test_mg25_photon_tag.py) · Background: [scattering benchmark](mg25-scattering-benchmark.md)

## For a first reader

**In 2014, a missing signal was the signal.** Clos and colleagues put one magnesium ion into a superposition: two internal states at once, with a fixed phase between them. At the end we shine in a readout laser: in one family of states the ion glows ("bright"), in the other it does not ("dark"). A last microwave pulse can turn the phase into a sure answer, "dark" every time. If the ion scatters a single photon on the way, the light has found out which state the ion was in. The phase is gone, and the last pulse gives "bright" half of the time. We never catch the photon itself. We see that the ion has changed, in about half of the cases. [Clos et al., PRL 112, 113003 (2014)](https://doi.org/10.1103/PhysRevLett.112.113003)

**But which light was it?** Suppose one of two weak beams was on. A photon from either beam destroys the phase, so the bright signal looks the same. This page asks whether one ion can also remember *which* beam it was.

**The trick is where the ion lands.** After a photon from the first beam (BDx), the ion always falls back into the state it came from. After a photon from the second beam (D1), it can fall into several states. We choose the superposition so that most of these landing places lie outside the two states we started with. Then we ask the ion two yes/no questions in a row:

1. *Are you where an undisturbed ion would be?* Yes: we learn nothing more.
2. If no: *are you in the other of the two states?* Yes: the phase was lost. No: the ion has left the pair, which points to D1.

Try to predict before reading on: can this ever prove that a *BDx* photon was scattered?

## Names and states

\|F,m⟩ names a ground state of ²⁵Mg⁺: F is the total angular momentum (2 or 3), m its part along the magnetic field. A **π pulse** swaps two states. A **π/2 pulse** turns one state into an equal superposition of two. **σ⁺** light raises m by one when it is absorbed. **Γ** is the natural width of the optical line, here 41.8 MHz.

| Here | Transition | Role |
|---|---|---|
| **BDx** | σ⁺ D2, S₁/₂ \|3,+3⟩ → P₃/₂ \|4′,+4′⟩, detuned by −Γ/2 | cycles: the ion returns to \|3,+3⟩ |
| **D1** (a repumper) | σ⁺ D1, S₁/₂ F = 2 → P₁/₂ F′ = 3 | empties F = 2 |

The two Freiburg theses use the names RD and RP the opposite way round, so this page names the D1 beam by its transition ([comparison](lab-notes/2026-12-02-mg25-red-transition.md)). In the question that started this study, BD means BDx and RD means this D1 beam. Ground states: **b** = \|3,+3⟩, **r** = \|2,+2⟩, **a** = \|2,0⟩. F = 3 fluoresces ("bright"), F = 2 does not ("dark").

## Why the usual superposition cannot tell

Take (b + r)/√2 as in an ordinary echo. A BDx photon leaves the ion in b. A D1 photon leaves it in r (55%), b (33%) or \|3,+2⟩ (11%). Both b and r give the wrong output half of the time. Only the 11% differ.

Take (b + a)/√2 instead. The D1 beam excites a to m′ = +1, and from there the ion cannot reach b:

| After one D1 photon from a | a | \|2,+1⟩ | \|3,0⟩ | \|3,+2⟩ | \|2,+2⟩ | \|3,+1⟩ | b |
|---|---:|---:|---:|---:|---:|---:|---:|
| Probability | 0.213 | 0.301 | 0.217 | 0.197 | 0.040 | 0.032 | 0 |

So 79% of D1 photons move the ion out of the pair {b, a}. The sequence below can tag the 71.5% that land in \|2,+1⟩, \|3,0⟩ or \|3,+2⟩. With pure σ⁺ light BDx never does. BDx also excites a, but 1.79 GHz off resonance, at about 2 × 10⁻⁴ of the rate from b. (Dressed states at 0.58 mT from [`mg25_scattering.py`](mg25_scattering.py).)

## The sequence

| Step | Pulse | Purpose |
|---:|---|---|
| 1 | Prepare b. π/2 on b–r. | Superposition (b + r)/√2 |
| 2 | *Optional X frame:* π on b–r | Reverses the sign of a phase, not of a loss |
| 3 | π on r–\|3,+1⟩, π on \|3,+1⟩–a | Superposition (b + a)/√2 |
| 4 | **Weak probe:** BDx or D1 or nothing | At most one beam per shot |
| 5 | Undo step 3 (and step 2) | Back to b–r |
| 6 | π/2 on b–r with a fixed analysis phase, the same for every beam | No photon → b, the **null port**; r is the **wrong port** |
| 7 | π on \|3,0⟩–\|2,−1⟩, \|2,+1⟩–\|3,0⟩, \|3,0⟩–a, \|3,+2⟩–\|2,+1⟩ | **Hide** most ions that left the pair in dark F = 2 states |
| 8 | Fluorescence window 1 | Bright: null port. Stop. |
| 9 | If dark: π on b–r, fluorescence window 2 | Bright: wrong port. Dark again: **dark twice** |

**Why read the null port first?** Most shots contain no photon. If the undisturbed ion were dark, the readout light would slowly pump it to bright and fake a photon. Here the undisturbed ion is bright and stays in its cycling transition. Pumping during window 1 then hides some real events, but it does not invent any. With perfect earlier pulses, step 7 acts on states that are empty when nothing was scattered. Its errors then cost events and do not invent any. This assumes that the hiding pulses do not disturb b. Check that with the whole sequence and the probe off.

**Where the landing states go.** \|3,+2⟩ and \|3,0⟩ are hidden directly. \|2,+1⟩ passes through \|3,0⟩ and ends in a. All three are dark twice. An ion that landed in \|2,+2⟩ or \|3,+1⟩ (7% together) is moved by step 5 and ends in F = 3. It is bright in window 1 and is lost to the null port.

**Use the echo version.** Split the probe into two equal halves and swap b and a in between: undo step 3, π on b–r, repeat step 3. A steady light shift or magnetic offset then cancels, and the loss of coherence stays. This matters for a blind test. Without the echo the light shift depends on which beam was on, and that is what we want to find out. Even an ion that scattered nothing would then sometimes reach the wrong port. The echo costs five more pulses. The numbers below use it unless a line says otherwise.

## What each source leaves behind

| Record | BDx photon | D1 photon | Useful for the source? |
|---|---|---|---|
| Coherence | lost: ion projected onto b | lost: a is emptied or projected | No, same for both |
| Population | stays in b | 79% outside the pair | **Yes** |
| Phase | erased by the photon | erased by the photon | No. The *light shift* acts without a photon: about 0.5 rad per mean BDx photon at −Γ/2, 0 on resonance |
| Recoil | 280 nm, recoil frequency ≈ 100 kHz | 280 nm, same | Not used: nearly equal size. Differences in beam and emission direction are not modelled |

The light-shift value follows from a two-level line. The phase per scattered photon is Δ/Γ, here −20.9/41.8 = −0.5 rad. The recoil frequency is h/(2mλ²) for 25 u and 280 nm.

## Prediction for single shots

Each row starts from what happened in the shot and gives the probability of each readout. Each beam is set so that 5% of its shots contain at least one photon.

**Perfect pulses and readout**

| What happened | Null port | Wrong port | Dark twice |
|---|---:|---:|---:|
| No photon | 1.000 | 0.000 | 0.000 |
| One BDx photon | 0.492 | 0.508 | 0.000 |
| One D1 photon | 0.178 | 0.108 | 0.715 |

**With assumed errors** (listed under [Assumptions](#assumptions), none of them measured)

| What happened | Null port | Wrong port | Dark twice |
|---|---:|---:|---:|
| No photon | 0.965 | 0.025 | 0.009 |
| One BDx photon | 0.517 | 0.468 | 0.015 |
| One D1 photon | 0.241 | 0.136 | 0.623 |

With (b + r)/√2 instead, only 12% of the D1 photons would end dark twice, even with perfect pulses.

**Now read the table backwards.** In the experiment we see the readout and want to know what happened. Most shots contain no photon, so even a rare error can outnumber the real events. For equal use of both beams and the assumed errors:

| Shots with a photon | "Dark twice" really was a D1 photon | D1 events found this way | "Wrong port" was BDx / D1 / no photon |
|---:|---:|---:|---|
| 5% | 63% | 62% | 30% / 9% / 62% |
| 20% | 87% | 60% | 58% / 17% / 25% |

So the answer to the question above is **no**. *Dark twice* is good evidence for a D1 photon. *Wrong port* says at most that the phase was lost: BDx photons, some D1 photons and imperfect pulses all end there. A single shot cannot certify a BDx photon.

**For the mixture of the two beams, a simpler experiment is better.** Suppose we do not ask about single shots, but which fraction *f* of the shots used BDx. The table gives the smallest possible statistical error of *f* near *f* = 0.5, multiplied by √N for N shots (Cramér–Rao bound, assumed errors, outcome probabilities known exactly).

| Shots with a photon | This sequence | Prepare r, probe, read F = 3 once |
|---:|---:|---:|
| 5% | 4.7 | 2.7 |
| 20% | 2.0 | 1.1 |

An error of 0.1 at 5% takes at least about 2300 shots with this sequence and about 730 with the simple one. The new sequence gains something else: its two windows separate two signatures, a lost phase and a tell-tale landing place, shot by shot.

## Controls

Mix these with the real shots, in random order, and hide the setting from the person who analyses the data. The predictions are for perfect pulses. With the assumed errors, the null port of the first two rows drops to about 97%.

| Control | What the model predicts | What a deviation would mean |
|---|---|---|
| Probe off | Always the null port | Errors of pulses, field or readout, without saying which |
| Light shift without photons: far detuned, same shift | Null port with the echo | The shift changes between the two halves, or some photons are scattered. Compare with "probe off" |
| Same, without echo, analysis phase moved by π/2, with and without step 2 | Null-port probability 0.63 and 0.37 (shift of a 20% BDx probe). Opposite signs show a phase | The X frame does not reverse the phase, or contrast is lost as well: scan the analysis phase |
| Identical channel: the same beam under both names | Guessing the name succeeds half of the time | The analysis or the settings reveal the name |
| Prepare b or a alone, then probe | D1 from a: the landing places in the table above. BDx from b: the ion stays in b, so its scattering rate needs a separate measurement, such as the lost echo contrast | An assumed value is wrong, for example polarisation, detuning or probe strength |

One effect is not an error. An ion that scatters nothing also changes a little: "no photon" is weak evidence for the state that scatters less. Without the echo this alone sends 1.6% of the photon-free shots to the wrong port at 20% BDx probe strength, after the light shift is corrected. The echo treats both states equally and removes it.

## What limits it, and what to calibrate

The first column names the error that we switch off while the others stay. The probe gives 5% of the shots a photon.

| Error removed | "Dark twice" was a D1 photon | D1 events found | "Wrong port" without a photon |
|---|---:|---:|---:|
| None | 63% | 62% | 62% |
| Missed bright ion | 98% | 61% | 61% |
| Dark ion pumped to bright | 64% | 68% | 63% |
| Pulse failure | 63% | 63% | 38% |
| Lost contrast | 63% | 62% | 51% |
| Wrong polarisation | 63% | 62% | 62% |

- **Missed bright ions limit the tag.** An undisturbed ion that looks dark in both windows imitates a D1 photon. If this happens in 0.1% instead of 1% of the shots, 63% becomes 93%. Calibrate it with probe-off shots, on the same day.
- **Pulses and contrast limit the wrong port.** The echo version adds five pulses. Measure the outcome with the probe off, not only the error of a single pulse.
- **Polarisation matters less here than one might expect.** With 1% of wrong light the results hardly change. Larger errors need a new calculation, because π and σ⁻ light open further landing places.
- **Off-resonant scattering.** BDx also excites a, about 4600 times less often than b. This is included.
- **Readout light pumps dark ions.** Take one photon that a bright ion would scatter as the unit of readout light. Per unit, an ion in a would move to F = 3 with probability 2.8 × 10⁻⁵. Multiply by the number of photons a bright ion scatters in your window to compare with the assumed 5%.

Before a run, calibrate: probe strength for each beam (BDx from b, D1 from a), polarisation, detuning and magnetic field, each mapping pulse, the echo contrast with the probe off, and both readout windows with ions prepared bright and dark.

## Assumptions

**Set by us, not measured**

| Quantity | Value |
|---|---|
| Magnetic field | 0.58 mT |
| BDx detuning | −20.9 MHz (−Γ/2) |
| D1 detuning | 0 |
| Bright ion missed, per window | 1% |
| Dark ion pumped to bright, per window | 5% |
| Failure of each π pulse (half for π/2) | 0.5% |
| Contrast before the last π/2 pulse | 0.98 |
| Polarisation σ⁺ / π / σ⁻ | 99% / 0.8% / 0.2% |
| Use of the two beams | equal, at most one per shot |

**From the repository.** Hyperfine constants, linewidths and dipole strengths come from [`mg25_scattering.py`](mg25_scattering.py) and [`mg25_levels.py`](mg25_levels.py), which name their sources.

**Left out.** Ion motion and photon recoil, saturation of the transitions, field drift within a shot, and free evolution of the ground states during the probe. The model follows all twelve ground states and counts zero, one, or two and more photons. It keeps the coherence after elastic scattering but drops coherence created by a photon that changes the state. A failed pulse does nothing, and the two windows fail independently. Real errors can be correlated.

`python mg25_photon_tag.py` prints the single-shot tables, the backwards reading, the errors of *f* and the controls. The numbers in "What limits it" come from changing one value of `DESIGN_ERRORS` at a time.
