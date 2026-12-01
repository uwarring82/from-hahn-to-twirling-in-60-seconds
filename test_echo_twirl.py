"""Checks for echo_twirl.py.  Run ``python -m pytest`` or ``python test_echo_twirl.py``.

SPDX-License-Identifier: MIT
"""
import json
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import echo_twirl as et
import sensing_pilot as pilot

P = et.DEFAULT
F0 = et.null_detuning(P)  # 1250 Hz for T = 200 us


def test_null_location():
    assert np.isclose(F0, 1250.0)


def test_ideal_limit():
    et.check_ideal_limit(P)


def test_values_quoted_in_text():
    """Numbers quoted in README.md and echo_twirl_perspective.md."""
    quoted = {0.0: (0.950, 0.943), 1250.0: (0.949, 0.002), 2500.0: (0.941, -0.933)}
    for f, (echo_x, twirl_x) in quoted.items():
        echo, twirl = et.signals(f, P)
        assert abs(echo[0] - echo_x) < 5e-4, (f, echo[0])
        assert abs(twirl[0] - twirl_x) < 5e-4, (f, twirl[0])
    echo, twirl = et.signals(F0, P)
    assert abs(et.transverse(echo) - 0.949) < 5e-4
    assert abs(et.transverse(twirl) - 0.0025) < 5e-5


def test_shot_noise_quoted_in_text():
    diff, se = et.shot_noise(F0, P)
    assert abs(diff - 0.474) < 5e-4
    assert abs(se - 0.012) < 5e-4


def test_branches_have_opposite_y_at_null():
    """Keeping the frame bit recovers full, opposite fringes at the pooled zero."""
    branch_i, branch_x = et.branches(F0, P)
    assert branch_i[1] > 0.93 and branch_x[1] < -0.93
    assert abs(et.signals(F0, P)[1][0]) < 5e-3


def test_conditional_probability_signal_and_precision():
    difference, se = et.conditional_y(F0, P)
    assert round(difference, 3) == 0.941 and round(se, 3) == 0.008
    assert np.isclose(et.conditional_y(F0, replace(P, shots=8000))[1], se / 2)
    assert np.isclose(et.conditional_y(F0, replace(P, vis=0, shots=5))[1],
                      np.sqrt(0.25 / 2 + 0.25 / 3))


def test_sensing_note_detuning_benchmark():
    detunings = [-10, 0, 10, 1250]
    differences = [et.conditional_y(f)[0] for f in detunings]
    np.testing.assert_allclose(differences, [-0.011835, 0, 0.011835, 0.940940],
                               atol=5e-7, rtol=0)
    slope = (et.conditional_y(1)[0] - et.conditional_y(-1)[0]) / 2
    se = et.conditional_y(0)[1]
    assert abs(slope - 0.00118352) < 5e-9
    assert abs(se - 0.022361) < 5e-7
    assert abs(se / slope - 18.9) < 0.05
    assert abs(0.01 / slope - 8.45) < 0.005


def test_analysis_phase_is_added_after_both_branches():
    phase = 0.47
    params = replace(et.IDEAL, analysis_phase=phase)
    f = 333
    phi = 2 * np.pi * f * params.T
    i, x = et.branches(f, params)
    for vector, angle in [(i, phase + phi), (x, phase - phi)]:
        np.testing.assert_allclose(vector, [np.cos(angle), np.sin(angle), 0], atol=1e-8)
    assert np.isclose(et.conditional_y(f, params)[0], np.sin(phi) * np.cos(phase))
    assert np.isclose((i[1] + x[1]) / 2, np.cos(phi) * np.sin(phase))


def test_sensing_note_phase_bias_with_finite_pulses():
    ramsey_slope = (et.predict(1, "I")[1] - et.predict(-1, "I")[1]) / 2
    tagged_slope = (et.conditional_y(1)[0] - et.conditional_y(-1)[0]) / 2
    for phase, ramsey_hz, tagged_zero, tagged_hz in [
        (0.020, 15.9, -0.00013, 10.00),
        (0.050, 39.8, -0.00032, 9.99),
    ]:
        params = replace(P, analysis_phase=phase)
        assert abs(et.predict(0, "I", params)[1] / ramsey_slope - ramsey_hz) < 0.05
        assert abs(et.conditional_y(0, params)[0] / tagged_slope - tagged_zero) < 5e-6
        assert abs(et.conditional_y(10, params)[0] / tagged_slope - tagged_hz) < 0.005


def test_sensing_note_wait_baselines_and_counting_thresholds():
    for wait_us, baseline_percent in [(100, 2.593), (200, 2.873), (400, 3.976)]:
        _, pooled = et.signals(0, replace(P, T=wait_us * 1e-6))
        assert abs(50 * (1 - pooled[0]) - baseline_percent) < 0.0005
    p0 = (1 - et.signals(0)[1][0]) / 2
    p0_no_jitter = (1 - et.signals(0, replace(P, jitter=0))[1][0]) / 2
    assert abs(100 * (p0 - p0_no_jitter) - 0.373) < 0.0005
    slope = (et.conditional_y(1)[0] - et.conditional_y(-1)[0]) / 2
    for shots, count_hz, signed_hz in [(10_000, 67.0, 8.45), (1_000_000, 21.2, 0.845)]:
        excess = np.sqrt(p0 * (1 - p0) / shots)
        phase = np.sqrt(4 * excess / (1 - 2 * p0))
        assert abs(phase / (2 * np.pi * P.T) - count_hz) < 0.05
        sigma_y = et.conditional_y(0, replace(P, shots=shots))[1]
        assert abs(sigma_y / slope - signed_hz) < 0.001


def test_relative_mirror_azimuth_and_common_readout_phase():
    f = 230
    for sign in (-1, 1):
        p = replace(et.IDEAL, closing=sign, mirror_phase=-0.13, analysis_phase=0.07)
        phi = 2 * np.pi * f * p.T
        i, x = et.branches(f, p)
        for v, angle in [(i, phi + p.analysis_phase), (x, -phi + 2 * p.mirror_phase + p.analysis_phase)]:
            np.testing.assert_allclose(v, [np.cos(angle), np.sin(angle), 0], atol=1e-8)
        et.check_ideal_limit(p)  # includes the closing pulse in the echo
    slope = (et.conditional_y(1)[0] - et.conditional_y(-1)[0]) / 2
    for sign in (-1, 1):
        q = replace(P, mirror_phase=sign * 0.020)
        assert abs(et.conditional_y(0, q)[0] / slope + sign * 15.92) < 0.005


def test_pilot_five_point_phase_slopes():
    for control, expected in [("analysis_phase", [795.5, 0.0]), ("mirror_phase", [0.0, -795.1])]:
        hz, se = pilot.injection_scan(control, 100_000)
        for method, expected_gain in enumerate(expected):
            (intercept, gain), (_, gain_se) = pilot.fit_line(pilot.PHASE_STEPS, hz[:, method], se[:, method])
            assert abs(intercept) < 1e-8
            assert abs(gain - expected_gain) < 0.05
            assert abs(gain_se - 33.75) < 0.05


def test_wait_scan_fits_input_detuning_and_natural_phase_intercepts():
    p = replace(P, analysis_phase=0.020, mirror_phase=0.020)
    sample = [pilot.phase_estimates(t, detuning=2.0, params=p) for t in pilot.WAITS]
    for method, expected_intercept in [(0, 0.020), (1, -0.020)]:
        phases = np.array([phase[method] for phase, _ in sample])
        errors = np.array([se[method] for _, se in sample])
        (intercept, detuning), _ = pilot.fit_line(2 * np.pi * pilot.WAITS, phases, errors)
        assert abs(intercept - expected_intercept) < 5e-6
        assert abs(detuning - 2.0) < 0.003
    # A two-wait estimate cancels a common terminal phase on phase-cycled Ramsey.
    phase_short = sample[0][0][0]
    phase_long = sample[-1][0][0]
    two_wait_hz = (phase_long - phase_short) / (2 * np.pi * (pilot.WAITS[-1] - pilot.WAITS[0]))
    assert abs(two_wait_hz - 2.0) < 0.003


def test_wait_scan_shot_allocations():
    for n, single_mrad, paired_mrad in [(125_000, 2.62, 3.70), (1_000_000, 0.93, 1.31)]:
        se = np.array([pilot.phase_estimates(t, 0.0, replace(P, shots=n))[1] for t in pilot.WAITS])
        for errors, expected in [(se[:, 0], single_mrad), (se[:, 1], single_mrad),
                                 (np.hypot(se[:, 0], se[:, 1]), paired_mrad)]:
            _, fitted_se = pilot.fit_line(2 * np.pi * pilot.WAITS, np.zeros(len(pilot.WAITS)), errors)
            assert abs(1000 * fitted_se[0] - expected) < 0.005


def test_cli_scan_and_shot_allocation():
    with TemporaryDirectory() as temp, redirect_stdout(StringIO()):
        et.main(["--T", "0.083", "--rabi", "60000", "--area", "1.02",
                 "--jitter", "0", "--vis", "0.85", "--shots", "1001",
                 "--closing", "-1", "--analysis-phase", "0.12", "--mirror-phase", "-0.03",
                 "--no-figure", "--outdir", temp])
        out = Path(temp)
        meta = json.loads((out / "echo_twirl.json").read_text())
        params = {k: v["value"] for k, v in meta["parameters"].items()}
        assert params == dict(T=0.083, rabi=60000, area=1.02, jitter=0,
                              vis=0.85, shots=1001, closing=-1, gh_nodes=24, analysis_phase=0.12,
                              mirror_phase=-0.03, analysis_i_offset=0.0, history_amplitude=0.0,
                              history_tau=100e-6, pulse_gap=0.0)
        assert meta["parameters"]["analysis_phase"]["unit"] == "rad"
        assert meta["parameters"]["mirror_phase"]["unit"] == "rad"
        assert meta["derived"]["conditional_y_branch_shots"] == {"I": 500, "X": 501}
        assert meta["figure_file"] is None
        data = np.loadtxt(out / "echo_twirl.csv", delimiter=",", skiprows=1)
        assert data.shape == (101, 13)
        np.testing.assert_allclose(data[0, 7:10], [0.85 * np.cos(0.12), 0.85 * np.sin(0.12), 0],
                                   atol=5e-7, rtol=0)
        np.testing.assert_allclose(data[0, 10:13], et.predict(0, "X", et.Params(**params)),
                                   atol=5e-7, rtol=0)
        assert np.allclose(data[:, 0], np.linspace(0, 1 / (2 * params["T"]), 101))


def test_csv_detuning_labels_are_clean():
    """Scans at other T must not leak binary rounding (124.99999999999999)."""
    with TemporaryDirectory() as temp, redirect_stdout(StringIO()):
        et.main(["--T", "40e-6", "--no-figure", "--outdir", temp])
        rows = (Path(temp) / "echo_twirl.csv").read_text().splitlines()[1:]
    labels = [row.split(",")[0] for row in rows]
    assert labels[:3] == ["0.0", "125.0", "250.0"] and labels[-1] == "12500.0"


def test_closing_pulse_convention_matters():
    """A phase-reversed closing pulse cancels the pulse-area error to first
    order, so the residual at the null is smaller than with X.X."""
    same = et.transverse(et.signals(F0, P)[1])
    inverse = et.transverse(et.signals(F0, replace(P, closing=-1))[1])
    assert inverse < same / 3


def test_jitter_average_matches_analytic_ramsey():
    """Branch I at zero mean detuning: vis * exp(-(2 pi sigma T)^2 / 2)."""
    expected = P.vis * np.exp(-(2 * np.pi * P.jitter * P.T) ** 2 / 2)
    assert np.isclose(et.predict(0.0, "I", P)[0], expected, atol=1e-9)


def test_order_reversal_signal_scales_as_eps_delta_T2():
    """Follow-up proposal: with a transverse field eps the half-interval order
    matters.  Leading order: Z = +/- (2 pi)^2 eps delta T^2 / 4 for +X input."""
    v = np.array([1.0, 0.0, 0.0])
    for eps, delta in [(50.0, 50.0), (100.0, 50.0), (100.0, 100.0)]:
        plus_first = et.evolve(et.evolve(v, eps, +delta, P.T / 2), eps, -delta, P.T / 2)
        minus_first = et.evolve(et.evolve(v, eps, -delta, P.T / 2), eps, +delta, P.T / 2)
        leading = (2 * np.pi) ** 2 * eps * delta * P.T ** 2 / 4
        assert np.isclose(plus_first[2], -minus_first[2])
        assert np.isclose(plus_first[2], leading, rtol=5e-3)


if __name__ == "__main__":
    tests = [value for name, value in sorted(globals().items())
             if name.startswith("test_") and callable(value)]
    for test in tests:
        test()
        print("ok ", test.__name__)
    print(f"{len(tests)} checks passed")


def test_terminal_phase_difference_has_half_weight_and_reverses_sign():
    for i, x, tagged_hz in [(20, 20, -0.00013), (20, 0, 7.96325),
                            (0, 20, -7.96338), (40, 0, 15.92332)]:
        p = replace(P, analysis_phase=x / 1000, analysis_i_offset=(i - x) / 1000)
        phases, _ = pilot.phase_estimates(p.T, 0, p)
        assert abs(phases[1] / (2 * np.pi * p.T) - tagged_hz) < 1e-5


def test_pulse_history_matches_independent_ideal_angles():
    p = replace(et.IDEAL, T=200e-6, pulse_gap=5e-6, history_amplitude=0.020,
                history_tau=150e-6, analysis_i_offset=0.012, mirror_phase=-0.006)
    t, g = p.T, p.pulse_gap
    h = lambda off: p.history_amplitude * np.exp(-off / p.history_tau)
    w = 2 * np.pi * 327
    angles = {
        "I": w * (t + 2*g) + 0.012 - h(t + 2*g),
        "X": w * (2*g - t) + 2 * (h(t) - 0.006 - h(g)) - h(g),
        "echo": 2*g*w + 2 * (h(t/2) - 0.006 - h(t/2 + g)) - h(g),
    }
    for mode, angle in angles.items():
        np.testing.assert_allclose(et.predict(327, mode, p), [np.cos(angle), np.sin(angle), 0], atol=1e-8)


def test_pulse_history_biases_wait_scan_even_at_zero_detuning():
    p = replace(P, shots=125_000, history_amplitude=0.020, history_tau=150e-6, pulse_gap=5e-6)
    scan = [pilot.phase_estimates(wait, 0, p) for wait in pilot.WAITS]
    phases, errors = map(np.array, zip(*scan))
    for j, intercept, slope in [(0, -8.088, 1.860), (1, 15.533, 3.115)]:
        fit, _ = pilot.fit_line(2*np.pi*pilot.WAITS, phases[:, j], errors[:, j])
        np.testing.assert_allclose(fit * [1000, 1], [intercept, slope], atol=0.0006)
