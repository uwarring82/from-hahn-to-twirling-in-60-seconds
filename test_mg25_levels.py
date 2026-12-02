"""Checks for mg25_levels.py.

SPDX-License-Identifier: MIT
"""
from fractions import Fraction as F

import mg25_levels as mg


def test_known_3j_and_6j_values():
    assert mg.wigner_3j_squared(1, 1, 0, 0, 0, 0) == F(1, 3)
    assert mg.wigner_3j_squared(F(1, 2), F(1, 2), 1, F(1, 2), F(-1, 2), 0) == F(1, 6)
    assert mg.wigner_6j_squared(F(1, 2), F(1, 2), 1, F(1, 2), F(1, 2), 0) == F(1, 4)
    assert mg.wigner_3j_squared(1, 1, 1, 1, 1, 1) == 0
    assert mg.wigner_3j_squared(1, 1, 1, F(1, 2), -F(1, 2), 0) == 0


def test_sum_rules():
    # Every ground state has the same total strength to each line; every excited state the same total decay.
    for j_e in (mg.J_D1, mg.J_D2):
        totals = set()
        for f, m in mg.ground_states():
            totals.add(sum(mg.line_strength(f, m, j_e, fe, me)
                           for fe in mg.hyperfine_levels(j_e) for me in [fe - k for k in range(int(2 * fe) + 1)]))
        assert len(totals) == 1
        decays = set()
        for fe in mg.hyperfine_levels(j_e):
            for me in [fe - k for k in range(int(2 * fe) + 1)]:
                decays.add(sum(mg.line_strength(f, m, j_e, fe, me) for f, m in mg.ground_states()))
        assert len(decays) == 1


def test_bdx_cycles_and_b_is_dark_to_sigma_plus_d1():
    assert mg.decay_branching(mg.J_D2, 4, 4) == {(3, 3): 1}
    assert all(mg.line_strength(3, 3, mg.J_D1, fe, 4) == 0 for fe in mg.hyperfine_levels(mg.J_D1))
    assert mg.line_strength(2, 2, mg.J_D1, 2, 3) == 0          # F'=2 has no m'=+3


def test_branching_and_strengths_used_in_the_note():
    assert mg.decay_branching(mg.J_D1, 3, 3) == {(3, 3): F(1, 3), (3, 2): F(1, 9), (2, 2): F(5, 9)}
    assert mg.decay_branching(mg.J_D2, 3, 3) == {(3, 3): F(5, 12), (3, 2): F(5, 36), (2, 2): F(4, 9)}
    assert len(mg.decay_branching(mg.J_D1, 3, 2)) == 5
    assert mg.sigma_plus_strength(2, 2, mg.J_D1, 3) == F(5, 18)
    assert mg.sigma_plus_strength(3, 1, mg.J_D1, 3) == F(5, 54)
    assert mg.sigma_plus_strength(2, 2, mg.J_D2, 3) / mg.sigma_plus_strength(3, 3, mg.J_D2, 4) == F(4, 9)


def test_transfer_estimate():
    est = mg.transfer_estimate()
    assert abs(est["transfer into F=3, red"] - 0.1 * 4 / 9) < 1e-12
    assert 1.0e-4 < est["BDx off-resonant rate ratio r/b"] < 1.4e-4
    assert est["transfer into F=3, BDx"] < 1e-5
    assert 700 < est["shots per illumination for 5 sigma"] < 900
    better = mg.transfer_estimate(dark_to_bright=0.003, bright_to_dark=0.003)
    assert better["shots per illumination for 5 sigma"] < est["shots per illumination for 5 sigma"]


def test_command_line(capsys):
    mg.main(["--emission", "0.05"])
    out = capsys.readouterr().out
    assert "P1/2 |3',+3'>: |3,+3> 1/3, |3,+2> 1/9, |2,+2> 5/9" in out


def test_detuning_and_equal_superposition_exposure():
    # Halfway between the two transitions the line shapes agree.
    halfway = mg.transfer_estimate(bdx_detuning_mhz=-mg.GROUND_HFS_MHZ / 2)
    assert abs(halfway["BDx off-resonant rate ratio r/b"] - 4 / 9) < 1e-14
    for detuning in (0, -mg.GROUND_HFS_MHZ / 2, -mg.GROUND_HFS_MHZ):
        est = mg.transfer_estimate(emission_superposition=0.03, bdx_detuning_mhz=detuning)
        assert abs((est["BDx emission probability from b"] + est["BDx emission probability from r"]) / 2 - 0.03) < 1e-14
    assert mg.transfer_estimate(bdx_detuning_mhz=-mg.GROUND_HFS_MHZ)["BDx off-resonant rate ratio r/b"] > 1


def test_uninformative_exposures_and_readout():
    for params in ({"emission_superposition": 0}, {"dark_to_bright": 0.5, "bright_to_dark": 0.5}):
        assert mg.transfer_estimate(**params)["shots per illumination for 5 sigma"] == float("inf")
