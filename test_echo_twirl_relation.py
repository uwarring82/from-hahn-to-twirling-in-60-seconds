"""Checks for echo_twirl_relation.py and the claims in echo-twirl-relation.md.

SPDX-License-Identifier: MIT
"""
import numpy as np

import echo_twirl as et
import echo_twirl_relation as rel

EPS, DELTA = 2 * np.pi * 300.0, 2 * np.pi * 700.0
H = rel.ramsey_hamiltonian(EPS, DELTA)
H_PAULI = 0.5 * 2 * np.pi * (300.0 * rel.X + 500.0 * rel.Y + 700.0 * rel.Z)
TIMES = np.array([5e-6, 10e-6, 20e-6, 40e-6])
PLUS_X = np.array([1.0, 0.0, 0.0])


def exponent(fn):
    return rel.scaling_exponent(fn, TIMES)


def test_echo_and_twirl_share_the_first_order_generator():
    for h, group, frames in [(H, rel.GROUP_IX, rel.GROUP_IX),
                             (H_PAULI, rel.GROUP_PAULI, rel.XY4_FRAMES)]:
        first = lambda t: rel.expm(rel.first_order_generator(h, group, t))
        twirl = exponent(lambda t: rel.residual(rel.twirl_channel(h, group, t), first(t)))
        echo = exponent(lambda t: rel.residual(rel.echo_channel(h, frames, t), first(t)))
        assert abs(twirl - 2) < 0.02 and abs(echo - 2) < 0.02, (twirl, echo)
    # The Pauli group projects any traceless single-qubit Hamiltonian to zero.
    assert np.abs(rel.group_average(H_PAULI, rel.GROUP_PAULI)).max() < 1e-12


def test_twirl_second_order_is_a_dissipator():
    for h, group in [(H, rel.GROUP_IX), (H_PAULI, rel.GROUP_PAULI)]:
        second = rel.twirl_second_order(h, group, 1.0)
        np.testing.assert_allclose(rel.twirl_variance(h, group, 1.0), second, atol=1e-6 * np.abs(second).max())
        # Hermitian and negative semidefinite: it can only shrink the Bloch vector.
        np.testing.assert_allclose(second, second.conj().T, atol=1e-9 * np.abs(second).max())
        assert np.linalg.eigvalsh(second).max() < 1e-9 * np.abs(second).max()
    # For {I, X} the jump operators are +/- delta Z / 2: pure dephasing about Z.
    expected = (DELTA / 2) ** 2 * rel.dissipator(rel.Z)
    np.testing.assert_allclose(rel.twirl_second_order(H, rel.GROUP_IX, 1.0), expected, rtol=1e-12, atol=1e-6)


def test_echo_second_order_is_a_hamiltonian_rotation():
    T = 200e-6
    k2 = rel.echo_second_order_hamiltonian(H, rel.GROUP_IX, T)
    np.testing.assert_allclose(k2, k2.conj().T, atol=1e-15)
    # Order I then X: K2 = -(angle/2) Y with angle = eps delta T^2 / 4, i.e. a
    # rotation about -Y that tips +X towards +Z (see the Bloch-vector check below).
    np.testing.assert_allclose(k2, -(EPS * DELTA * T**2 / 8) * rel.Y, atol=1e-15)
    k2_rev = rel.echo_second_order_hamiltonian(H, (rel.X, rel.I2), T)
    np.testing.assert_allclose(k2_rev, -k2, atol=1e-15)


def test_residual_orders():
    G = rel.GROUP_IX
    hz = 0.5 * DELTA * rel.Z
    cases = {
        "twirl after cumulant 2": (lambda t: rel.residual(rel.twirl_channel(H, G, t),
                                                          rel.twirl_cumulant2(H, G, t)), 3),
        "twirl after cumulant 3": (lambda t: rel.residual(rel.twirl_channel(H, G, t),
                                                          rel.twirl_cumulant3(H, G, t)), 4),
        "pure detuning after cumulant 2": (lambda t: rel.residual(rel.twirl_channel(hz, G, t),
                                                                  rel.twirl_cumulant2(hz, G, t)), 4),
        "echo after Magnus 2": (lambda t: rel.residual(rel.echo_channel(H, G, t),
                                                       rel.echo_magnus2(H, G, t)), 3),
        "XY4 after Magnus 2": (lambda t: rel.residual(rel.echo_channel(H_PAULI, rel.XY4_FRAMES, t),
                                                      rel.echo_magnus2(H_PAULI, rel.XY4_FRAMES, t)), 3),
        "Pauli twirl after cumulant 2": (lambda t: rel.residual(rel.twirl_channel(H_PAULI, rel.GROUP_PAULI, t),
                                                                rel.twirl_cumulant2(H_PAULI, rel.GROUP_PAULI, t)), 4),
    }
    for label, (fn, order) in cases.items():
        assert abs(exponent(fn) - order) < 0.05, (label, exponent(fn))
    assert np.abs(rel.twirl_third_order(hz, G, 1.0)).max() == 0


def test_commuting_toggles_refocus_exactly_and_twirl_gives_cos_phi():
    T, f = 200e-6, 1250.0
    hz = 0.5 * 2 * np.pi * f * rel.Z
    np.testing.assert_allclose(rel.echo_channel(hz, rel.GROUP_IX, T), np.eye(4), atol=1e-12)
    pooled = rel.apply(rel.twirl_channel(hz, rel.GROUP_IX, T), PLUS_X)
    # Cross-check against the repository model in its ideal limit.
    _, model = et.signals(f, et.IDEAL)
    np.testing.assert_allclose(pooled, model, atol=1e-7)
    np.testing.assert_allclose(pooled, [np.cos(2 * np.pi * f * T), 0, 0], atol=1e-12)


def test_pooling_removes_odd_orders_the_frame_bit_keeps_them():
    T = 200e-6
    flipped = rel.ramsey_hamiltonian(EPS, -DELTA)
    np.testing.assert_allclose(rel.twirl_channel(H, rel.GROUP_IX, T),
                               rel.twirl_channel(flipped, rel.GROUP_IX, T), atol=1e-12)
    branch = lambda h: rel.apply(rel.expm(T * rel.liouvillian(h)), PLUS_X)
    assert not np.allclose(branch(H), branch(flipped), atol=1e-3)


def test_mixing_the_echo_order_cancels_the_commutator():
    T = 200e-6
    fwd = rel.apply(rel.echo_channel(H, (rel.I2, rel.X), T), PLUS_X)
    rev = rel.apply(rel.echo_channel(H, (rel.X, rel.I2), T), PLUS_X)
    mixed = rel.apply(rel.order_mixed_echo(H, T), PLUS_X)
    angle = EPS * DELTA * T**2 / 4
    assert abs(fwd[2] - angle) < 0.05 * angle and abs(rev[2] + angle) < 0.05 * angle
    np.testing.assert_allclose(mixed[1:], [0, 0], atol=1e-12)
    first = lambda t: rel.expm(rel.first_order_generator(H, rel.GROUP_IX, t))
    order = exponent(lambda t: rel.residual(rel.order_mixed_echo(H, t), first(t)))
    assert abs(order - 3) < 0.05, order


def test_twirl_with_transverse_field_has_no_order_signal():
    """Pooled <X> = (eps^2 + delta^2 cos(Omega T)) / Omega^2; pooled Y and Z vanish."""
    for eps in (0.0, EPS, 2 * np.pi * 1000.0):
        h = rel.ramsey_hamiltonian(eps, DELTA)
        omega = np.hypot(eps, DELTA)
        for T in (50e-6, 200e-6):
            pooled = rel.apply(rel.twirl_channel(h, rel.GROUP_IX, T), PLUS_X)
            expected = (eps**2 + DELTA**2 * np.cos(omega * T)) / omega**2
            np.testing.assert_allclose(pooled, [expected, 0, 0], atol=1e-12)


def test_random_segments_interpolate_and_narrow():
    T, phi = 200e-6, np.pi / 2
    hz = 0.5 * (phi / T) * rel.Z
    for n in (1, 2, 4, 16, 64):
        x = rel.apply(rel.random_segment_channel(hz, rel.GROUP_IX, T, n), PLUS_X)[0]
        assert abs(x - np.cos(phi / n) ** n) < 1e-12
    assert abs(np.cos(phi / 64) ** 64 - np.exp(-phi**2 / 128)) < 1e-4
    # Noncommuting case: the dissipator shrinks as 1/n; what remains after it as 1/n^2.
    first = rel.expm(rel.first_order_generator(H, rel.GROUP_IX, T))
    r1, r2 = [], []
    for n in (16, 64):
        exact = rel.random_segment_channel(H, rel.GROUP_IX, T, n)
        r1.append(rel.residual(exact, first))
        approx = rel.expm(rel.first_order_generator(H, rel.GROUP_IX, T)
                          + rel.twirl_second_order(H, rel.GROUP_IX, T) / n)
        r2.append(rel.residual(exact, approx))
    assert 3.6 < r1[0] / r1[1] < 4.4
    assert 12 < r2[0] / r2[1] < 20


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)


def test_cubic_moment_for_an_unpaired_orbit():
    # A cyclic qutrit group has commuting toggles but nonzero third moment.
    shift = np.roll(np.eye(3), 1, axis=0)
    group = (np.eye(3), shift, shift @ shift)
    h = np.diag([0., 1., 3.])
    generators = [rel.liouvillian(rel.toggled(h, g)) for g in group]
    cubic = sum(np.linalg.matrix_power(l, 3) for l in generators) / 18
    assert np.linalg.norm(cubic) > 0.1
    np.testing.assert_allclose(rel.twirl_third_order(h, group, 1.), cubic, atol=1e-14)
