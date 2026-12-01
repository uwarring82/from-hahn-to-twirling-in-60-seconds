"""Forecast the injection-free wait scan on the local, linear Ramsey fringe.

The two methods use independent balanced shots. Returned uncertainties include
projection noise only. The model generates expectation values, not ion data.

SPDX-License-Identifier: MIT
"""
import argparse
from dataclasses import replace

import numpy as np

from echo_twirl import DEFAULT, add_history_arguments, conditional_y, history_arguments, predict


WAITS = np.array([100, 200, 400, 800]) * 1e-6
PHASE_STEPS = np.array([-50, -25, 0, 25, 50]) * 1e-3


def phase_estimates(wait, detuning, params):
    """Return phase and standard error (rad) for phase-cycled Ramsey and tagged I/X."""
    p = replace(params, T=wait)
    reference = replace(p, mirror_phase=0.0, analysis_phase=0.0, analysis_i_offset=0.0)
    # A signed detuning dither calibrates each method's gain at its actual wait.
    ramsey_slope = (predict(1, "I", reference)[1] - predict(-1, "I", reference)[1]) / 2
    tagged_slope = (conditional_y(1, reference)[0] - conditional_y(-1, reference)[0]) / 2
    gains = np.array([ramsey_slope, tagged_slope]) / (2 * np.pi * wait)

    ramsey = predict(detuning, "I", p)[1]
    n_plus = p.shots // 2
    ramsey_se = 0.5 * np.sqrt((1 - ramsey**2) * (1 / n_plus + 1 / (p.shots - n_plus)))
    tagged, tagged_se = conditional_y(detuning, p)
    return np.array([ramsey, tagged]) / gains, np.array([ramsey_se, tagged_se]) / abs(gains)


def fit_line(x, values, errors):
    """Fit intercept and slope with independent, known standard errors."""
    design = np.column_stack((np.ones(len(x)), x)) / errors[:, None]
    coefficients, _, rank, _ = np.linalg.lstsq(design, values / errors, rcond=None)
    if rank < 2:
        raise ValueError("the line fit requires at least two distinct settings")
    covariance = np.linalg.inv(design.T @ design)
    return coefficients, np.sqrt(np.diag(covariance))


def injection_scan(control, shots):
    """Five calibrated phase steps at 200 µs. Return apparent detunings and errors in Hz."""
    if control not in ("analysis_phase", "mirror_phase"):
        raise ValueError("choose a terminal phase or a mirror mismatch")
    values, errors = [], []
    for step in PHASE_STEPS:
        p = replace(DEFAULT, shots=shots, **{control: step})
        phase, se = phase_estimates(p.T, 0.0, p)
        values.append(phase / (2 * np.pi * p.T))
        errors.append(se / (2 * np.pi * p.T))
    return np.array(values), np.array(errors)


def write_calibration_figure(path, shots):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    settings = {"svg.hashsalt": "sensing-pilot", "svg.fonttype": "none", "font.family": "DejaVu Sans"}
    with plt.rc_context(settings):
        fig, axes = plt.subplots(1, 2, sharey=True, figsize=(7.8, 3.0), layout="constrained")
        for ax, control, title in zip(axes, ("analysis_phase", "mirror_phase"),
                                      ("Common terminal phase", "Closing mirror phase")):
            values, errors = injection_scan(control, shots)
            for i, method, colour, marker in [(0, "Phase-cycled Ramsey", "#007669", "o"),
                                               (1, "Tagged I/X", "#9c421c", "s")]:
                (offset, gain), (_, gain_se) = fit_line(PHASE_STEPS, values[:, i], errors[:, i])
                print(f"{title}, {method}: {gain:.2f} +/- {gain_se:.2f} Hz/rad")
                ax.plot(PHASE_STEPS * 1000, offset + gain * PHASE_STEPS, color=colour)
                ax.errorbar(PHASE_STEPS * 1000, values[:, i], yerr=errors[:, i], fmt=marker,
                            markersize=4, capsize=3, color=colour, label=method)
            ax.set(title=title, xlabel="Programmed phase (mrad)", xticks=PHASE_STEPS * 1000)
        axes[0].set_ylabel("Apparent detuning (Hz)")
        axes[0].legend(frameon=False, loc="upper left", fontsize=8)
        fig.savefig(path, format="svg", metadata={"Date": None, "Title": "Phase injection controls",
                    "Description": f"Finite-pulse model at 200 µs, {shots:,} shots per method and setting. Bars show one projection-noise standard error."})
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--shots-per-cell", type=int, default=125_000,
                        help="shots per method per wait, split across the two settings")
    parser.add_argument("--detuning", type=float, default=0.0, help="small common detuning in Hz")
    parser.add_argument("--analysis-phase", type=float, default=0.0, help="terminal phase in radians")
    parser.add_argument("--mirror-phase", type=float, default=0.0, help="mirror mismatch in radians")
    parser.add_argument("--calibration-figure", metavar="FILE.svg",
                        help="also save the five-point injection forecast as SVG")
    parser.add_argument("--calibration-shots-per-cell", type=int, default=100_000,
                        help="shots per method and phase setting for the injection figure")
    add_history_arguments(parser)
    args = parser.parse_args()
    if min(args.shots_per_cell, args.calibration_shots_per_cell) < 2:
        parser.error("each cell needs at least two shots")
    if not np.all(np.isfinite([args.detuning, args.analysis_phase, args.mirror_phase])):
        parser.error("detuning and phases must be finite")
    p = replace(DEFAULT, shots=args.shots_per_cell, analysis_phase=args.analysis_phase,
                mirror_phase=args.mirror_phase, **history_arguments(parser, args))
    scan = [phase_estimates(t, args.detuning, p) for t in WAITS]
    phases = np.array([phase for phase, _ in scan])
    errors = np.array([se for _, se in scan])
    print(f"{2 * len(WAITS) * p.shots:,} shots, excluding calibration and active servo time")
    print("wait/us  Ramsey phase/mrad (1 SE)    tagged phase/mrad (1 SE)")
    for t, phase, se in zip(WAITS, phases, errors):
        print(f"{t * 1e6:7.0f}  {phase[0] * 1000:10.3f} ({se[0] * 1000:.3f})"
              f"         {phase[1] * 1000:10.3f} ({se[1] * 1000:.3f})")
    series = [("Ramsey", phases[:, 0], errors[:, 0]), ("tagged", phases[:, 1], errors[:, 1]),
              ("tagged minus Ramsey", phases[:, 1] - phases[:, 0], np.hypot(errors[:, 0], errors[:, 1]))]
    for name, phase, se in series:
        (intercept, hz), (intercept_se, hz_se) = fit_line(2 * np.pi * WAITS, phase, se)
        print(f"{name}: intercept {1000 * intercept:.3f} +/- {1000 * intercept_se:.3f} mrad,"
              f" slope {hz:.3f} +/- {hz_se:.3f} Hz")

    if args.calibration_figure:
        write_calibration_figure(args.calibration_figure, args.calibration_shots_per_cell)


if __name__ == "__main__":
    main()
