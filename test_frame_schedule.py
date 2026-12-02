"""Checks for frame_schedule.py and lab-notes/2026-12-02-frame-schedules.md.

SPDX-License-Identifier: MIT
"""
import numpy as np

import frame_schedule as fs


def test_binary_thue_morse_blocks():
    labels, _ = fs.schedule(1, 8, 2, relabel=False)
    assert "".join(fs.LETTERS[c] for c in labels) == "ABBABAAB"
    for K in range(2, 7):
        labels, _ = fs.schedule(1, 2**K, 2, relabel=False)
        assert fs.cancellation_degree(labels, 2) == K - 1


def test_every_aligned_pair_is_balanced():
    labels, _ = fs.schedule(6, 8, 2, seed=11)
    assert all(labels[i] != labels[i + 1] for i in range(0, labels.size, 2))


def test_prouhet_blocks_for_four_types():
    for m in (1, 2, 3):
        labels, _ = fs.schedule(1, 4**m, 4, relabel=False)
        counts = np.bincount(labels, minlength=4)
        assert np.all(counts == 4 ** (m - 1))
        assert fs.cancellation_degree(labels, 4) == m - 1


def test_random_relabelling_keeps_block_and_sequence_properties():
    for k, block, degree in [(2, 8, 2), (2, 16, 3), (4, 16, 1), (4, 64, 2)]:
        labels, offsets = fs.schedule(5, block, k, seed=2026)
        assert offsets.size == 5
        for b in range(5):
            assert fs.cancellation_degree(labels[b * block:(b + 1) * block], k) >= degree
        # Global shot index = block start + local index, so the whole sequence also cancels.
        assert fs.cancellation_degree(labels, k) >= degree


def test_unequal_cycle_times_leak_linear_drift():
    labels, _ = fs.schedule(1, 16, 2, relabel=False)
    assert fs.linear_drift_leak(labels, [1.0, 1.0]) == 0
    assert abs(fs.linear_drift_leak(labels, [1.0, 1.02]) - 0.01) < 1e-12
    times = fs.start_times(labels, [1.0, 1.02])
    assert fs.cancellation_degree(labels, 2, times=times) == 0


def test_coin_allocation_penalty_values():
    expected = {4: (1.1905, 0.125), 10: (1.1462, 0.001953), 20: (1.0599, 1.9e-6), 100: (1.0103, 0.0)}
    for n, (penalty, p_empty) in expected.items():
        got_penalty, got_empty = fs.coin_allocation_penalty(n)
        assert abs(got_penalty - penalty) < 1e-4
        assert abs(got_empty - p_empty) < 1e-6


def test_pooled_null_variance_balanced_versus_coin():
    v, phi, n, reps = 0.94, np.pi / 2, 100, 20000
    balanced = fs.pooled_null_variance_per_shot(v, phi, "balanced")
    assert abs(balanced - 0.1164) < 1e-12
    assert abs(1 / balanced - 8.59) < 0.01
    rng = np.random.default_rng(5)
    mean_y = np.array([v * np.sin(phi), -v * np.sin(phi)])

    def pooled_var(branches):
        p_up = 0.5 * (1 + mean_y[branches])
        y = np.where(rng.random(branches.shape) < p_up, 1, -1)
        return n * y.mean(axis=1).var()

    coin = rng.integers(0, 2, (reps, n))
    tm = np.tile(fs.schedule(n // 4, 4, 2, relabel=False)[0], (reps, 1))
    assert abs(pooled_var(coin) - 1.0) < 0.04
    assert abs(pooled_var(tm) - balanced) < 0.01


def test_concatenated_echo_signs_are_thue_morse():
    for levels in range(1, 7):
        labels, _ = fs.schedule(1, 2**levels, 2, relabel=False)
        np.testing.assert_array_equal(fs.concatenated_echo_signs(levels), 1 - 2 * labels)


def test_thue_morse_spectrum():
    labels, _ = fs.schedule(1, 64, 2, relabel=False)
    assert abs(fs.low_frequency_exponent(labels) - 12) < 0.05
    where, height = fs.spectral_peak(labels)
    assert abs(where - 0.662) < 0.005 and abs(height - 12.4) < 0.1


def test_command_line(tmp_path):
    out = tmp_path / "schedule.csv"
    fs.main(["--types", "4", "--block", "16", "--blocks", "2", "--seed", "3", "--csv", str(out)])
    rows = out.read_text().strip().splitlines()
    assert rows[0] == "shot,block,offset,label" and len(rows) == 33


def test_invalid_base_and_pilot_sized_allocation():
    with np.testing.assert_raises(ValueError):
        fs.schedule(1, 8, k=1)
    with np.testing.assert_raises(ValueError):
        fs.prouhet_label(-1)
    penalty, empty = fs.coin_allocation_penalty(125_000)
    assert 1 < penalty < 1.00001 and empty == 0


def test_each_arm_rejects_the_drift_the_other_measures():
    """Tagged D rejects a common offset drift; the pooled mean rejects a detuning drift."""
    t = np.arange(8.0)
    offset = 0.01 + 0.003 * t + 0.0004 * t**2
    response = 0.2 + 0.03 * t + 0.004 * t**2
    for relabel, seed in [(False, None), (True, 4), (True, 9)]:
        labels, _ = fs.schedule(1, 8, 2, relabel=relabel, seed=seed)
        d, pooled = fs.arm_estimates(labels, offset, 0 * t)
        assert abs(d) < 1e-15 and abs(pooled - offset.mean()) < 1e-15
        d, pooled = fs.arm_estimates(labels, 0 * t, response)
        assert abs(d - response.mean()) < 1e-15 and abs(pooled) < 1e-15
    # A cubic term is beyond the reach of an 8-shot block.
    labels, _ = fs.schedule(1, 8, 2, relabel=False)
    assert abs(fs.arm_estimates(labels, t**3, 0 * t)[0]) > 1
    assert abs(fs.arm_estimates(labels, 0 * t, t**3)[1]) > 1


def test_linear_response_is_reported_at_the_block_centre():
    labels, _ = fs.schedule(3, 8, 2, seed=1)
    t = np.arange(labels.size, dtype=float)
    response = 0.1 + 0.02 * t
    d, _ = fs.arm_estimates(labels, 0 * t, response)
    assert abs(d - (0.1 + 0.02 * t.mean())) < 1e-14


def test_nonlinear_fringe_drift_leak_into_the_pooled_null():
    """Smooth response V sin(phi0 + rate t): the 8-shot pooled residual scales as rate^3,
    or as rate^4 when the first shot has phi0 = pi/2, where the cubic Taylor term of the fringe vanishes."""
    labels, _ = fs.schedule(1, 8, 2, relabel=False)
    t = np.arange(8.0)
    rates = np.array([1e-3, 2e-3, 4e-3])
    for phi0, order in [(0.3, 3), (np.pi / 2, 4)]:
        leak = [abs(fs.arm_estimates(labels, 0 * t, 0.94 * np.sin(phi0 + r * t))[1]) for r in rates]
        slope = np.polyfit(np.log(rates), np.log(leak), 1)[0]
        assert abs(slope - order) < 0.05, (phi0, slope)

    # With the phase at pi/2 midway through the block, mirrored shots cancel exactly.
    for rate in [0.01, 0.1, 0.6]:
        response = 0.94 * np.sin(np.pi / 2 + rate * (t - t.mean()))
        assert abs(fs.arm_estimates(labels, 0, response)[1]) < 1e-14


def test_binary_label_storage_preserves_the_sign():
    labels, _ = fs.schedule(1, 8, relabel=False)
    for dtype in [bool, np.uint8, np.uint64, int]:
        assert fs.arm_estimates(labels.astype(dtype), 0.25, 0.5) == (0.5, 0.25)


def test_arm_estimates_require_two_branches_and_one_record_per_shot():
    for labels in [[], [0, 0], [1, 1], [0, 1, 2], [[0], [1]]]:
        with np.testing.assert_raises(ValueError):
            fs.arm_estimates(labels, 0, 1)
    with np.testing.assert_raises(ValueError):
        fs.arm_estimates([0, 1], np.zeros((2, 1)), 1)
