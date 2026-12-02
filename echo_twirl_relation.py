"""Echo versus twirl as two expansions of one group average.

For a control group G acting by conjugation on a Hamiltonian H, write
H_g = g^dagger H g, L_g = -i[H_g, .] and H_bar = |G|^-1 sum_g H_g.

    twirl (one frame per shot, outcomes pooled):
        |G|^-1 sum_g exp(T L_g)
          = exp[T L(H_bar) + T^2 mean_g D[Delta_g] + C_3 + O(T^4)] (cumulants)
        C_3 = -(T^3/12) mean_g [L(Delta_g), [L(Delta_g), L(H_bar)]] when the
        Delta_g come in +/- pairs (true for {I, X} and the Pauli group)
    echo (every frame visited within one shot, time-ordered):
        prod_k exp(tau L_{g_k}),  tau = T / n
          = exp[T L(H_bar) + L(K_2) + O(T^3)]                     (Magnus)

with Delta_g = H_g - H_bar, D[A]rho = A rho A - {A^2, rho}/2 and
K_2 = -(i tau^2 / 2) sum_{j>i} [H_{g_j}, H_{g_i}] (later segment left).
Both share the first term, the projection of H onto the G-invariant
operators.  The second-order term of the mixture is a dissipator built from
the projected-out part; that of the product is a Hamiltonian built from the
commutators of the toggled Hamiltonians.

Run ``python echo_twirl_relation.py`` to print the checks used in
``echo-twirl-relation.md``.  NumPy only.  Units: angular frequency in rad/s,
time in s.  Superoperators act on column-stacked density matrices.

SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import itertools

import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.array([[1, 0], [0, -1]], dtype=complex)
PAULIS = {"I": I2, "X": X, "Y": Y, "Z": Z}

GROUP_IX = (I2, X)
GROUP_PAULI = (I2, X, Y, Z)
# Toggling frames of XY4 (pulses X, Y, X, Y after each free interval): I, X, XY ~ Z, XYX ~ Y.
XY4_FRAMES = (I2, X, Z, Y)


# --- superoperator algebra -------------------------------------------------

def liouvillian(h):
    """Superoperator of rho -> -i[h, rho] on column-stacked rho."""
    d = h.shape[0]
    eye = np.eye(d)
    return -1j * (np.kron(eye, h) - np.kron(h.T, eye))


def dissipator(a):
    """Superoperator of rho -> a rho a^dagger - {a^dagger a, rho}/2."""
    d = a.shape[0]
    eye = np.eye(d)
    ada = a.conj().T @ a
    return np.kron(a.conj(), a) - 0.5 * (np.kron(eye, ada) + np.kron(ada.T, eye))


def expm(m, terms=24):
    """Matrix exponential by scaling and squaring a Taylor series."""
    norm = np.linalg.norm(m, 1)
    s = max(0, int(np.ceil(np.log2(norm))) + 1) if norm > 0 else 0
    a = m / 2**s
    out = np.eye(m.shape[0], dtype=complex)
    term = np.eye(m.shape[0], dtype=complex)
    for k in range(1, terms):
        term = term @ a / k
        out = out + term
    for _ in range(s):
        out = out @ out
    return out


def toggled(h, g):
    return g.conj().T @ h @ g


def group_average(h, group):
    """Zanardi's projection of h onto the operators that commute with the group."""
    return sum(toggled(h, g) for g in group) / len(group)


# --- the two protocols -----------------------------------------------------

def twirl_channel(h, group, T):
    """Pooled channel: one uniformly drawn frame for the whole interval T."""
    return sum(expm(T * liouvillian(toggled(h, g))) for g in group) / len(group)


def echo_channel(h, frames, T):
    """Coherent sequence: equal time T/n in each frame, frames[0] first in time."""
    tau = T / len(frames)
    out = np.eye(4, dtype=complex)
    for g in frames:
        out = expm(tau * liouvillian(toggled(h, g))) @ out
    return out


def random_segment_channel(h, group, T, n):
    """n segments, each in an independently drawn frame (random decoupling)."""
    return np.linalg.matrix_power(twirl_channel(h, group, T / n), n)


# --- the two expansions ----------------------------------------------------

def first_order_generator(h, group, T):
    return T * liouvillian(group_average(h, group))


def twirl_second_order(h, group, T):
    """T^2 mean_g D[Delta_g]; equals (T^2/2) Var_g(L_g) exactly."""
    hbar = group_average(h, group)
    return T**2 * sum(dissipator(toggled(h, g) - hbar) for g in group) / len(group)


def twirl_third_order(h, group, T):
    """-(T^3/12) mean_g [L(Delta_g), [L(Delta_g), L(H_bar)]].

    Third-order term of the logarithm of the pooled channel when the odd
    moments of Delta_g vanish.  Zero when H_bar commutes with every Delta_g,
    e.g. for a pure detuning (H_bar = 0).
    """
    hbar = group_average(h, group)
    lbar = liouvillian(hbar)
    total = np.zeros((4, 4), dtype=complex)
    for g in group:
        ld = liouvillian(toggled(h, g) - hbar)
        inner = ld @ lbar - lbar @ ld
        total = total + ld @ inner - inner @ ld
    return -(T**3 / 12) * total / len(group)


def twirl_variance(h, group, T):
    """(T^2/2)(mean_g L_g^2 - L_bar^2), the second cumulant of the generator."""
    ls = [liouvillian(toggled(h, g)) for g in group]
    lbar = sum(ls) / len(ls)
    return 0.5 * T**2 * (sum(l @ l for l in ls) / len(ls) - lbar @ lbar)


def echo_second_order_hamiltonian(h, frames, T):
    """K_2 with exp[T L(H_bar) + L(K_2) + ...]; K_2 is Hermitian."""
    tau = T / len(frames)
    hs = [toggled(h, g) for g in frames]
    k2 = np.zeros_like(h)
    for i, j in itertools.combinations(range(len(hs)), 2):  # j later than i
        k2 = k2 + hs[j] @ hs[i] - hs[i] @ hs[j]
    return -0.5j * tau**2 * k2


def twirl_cumulant2(h, group, T):
    return expm(first_order_generator(h, group, T) + twirl_second_order(h, group, T))


def twirl_cumulant3(h, group, T):
    return expm(first_order_generator(h, group, T) + twirl_second_order(h, group, T)
                + twirl_third_order(h, group, T))


def echo_magnus2(h, frames, T):
    return expm(first_order_generator(h, frames, T)
                + liouvillian(echo_second_order_hamiltonian(h, frames, T)))


def residual(a, b):
    return float(np.abs(a - b).max())


def scaling_exponent(fn, times):
    """Least-squares slope of log residual against log T."""
    values = [fn(t) for t in times]
    return float(np.polyfit(np.log(times), np.log(values), 1)[0])


# --- Bloch-vector helpers for the Ramsey examples --------------------------

def bloch_to_rho(v):
    return 0.5 * (I2 + v[0] * X + v[1] * Y + v[2] * Z)


def apply(channel, v):
    rho = channel @ bloch_to_rho(v).reshape(-1, order="F")
    rho = rho.reshape(2, 2, order="F")
    return np.real([np.trace(rho @ p) for p in (X, Y, Z)])


def ramsey_hamiltonian(eps, delta):
    """H = (eps X + delta Z)/2; X conjugation gives (eps X - delta Z)/2."""
    return 0.5 * (eps * X + delta * Z)


def order_mixed_echo(h, T):
    """Equal mixture of the two half-interval orders of the {I, X} echo."""
    return 0.5 * (echo_channel(h, (I2, X), T) + echo_channel(h, (X, I2), T))


def main():
    eps, delta = 2 * np.pi * 300.0, 2 * np.pi * 700.0
    h = ramsey_hamiltonian(eps, delta)
    times = np.array([5e-6, 10e-6, 20e-6, 40e-6])
    print("Example: H = (eps X + delta Z)/2, eps/2pi = 300 Hz, delta/2pi = 700 Hz, G = {I, X}")
    rows = [
        ("twirl vs first order", lambda t: residual(twirl_channel(h, GROUP_IX, t),
                                                    expm(first_order_generator(h, GROUP_IX, t)))),
        ("twirl vs cumulant 2", lambda t: residual(twirl_channel(h, GROUP_IX, t),
                                                   twirl_cumulant2(h, GROUP_IX, t))),
        ("twirl vs cumulant 3", lambda t: residual(twirl_channel(h, GROUP_IX, t),
                                                   twirl_cumulant3(h, GROUP_IX, t))),
        ("echo vs first order", lambda t: residual(echo_channel(h, GROUP_IX, t),
                                                   expm(first_order_generator(h, GROUP_IX, t)))),
        ("echo vs Magnus 2", lambda t: residual(echo_channel(h, GROUP_IX, t),
                                                echo_magnus2(h, GROUP_IX, t))),
    ]
    for label, fn in rows:
        print(f"  {label:22s} exponent {scaling_exponent(fn, times):.2f}")
    T = 200e-6
    plus_x = np.array([1.0, 0.0, 0.0])
    print(f"Bloch vectors from +X at T = {T * 1e6:.0f} us:")
    for label, ch in [
        ("echo I then X", echo_channel(h, (I2, X), T)),
        ("echo X then I", echo_channel(h, (X, I2), T)),
        ("order-mixed echo", order_mixed_echo(h, T)),
        ("{I, X} twirl", twirl_channel(h, GROUP_IX, T)),
    ]:
        print(f"  {label:18s}", np.round(apply(ch, plus_x), 4))
    print(f"  leading angle eps*delta*T^2/4 = {eps * delta * T**2 / 4:.4f} rad")
    phi = np.pi / 2
    print("Random segments, pure detuning, phi = pi/2: pooled X coherence")
    hz = 0.5 * (phi / T) * Z
    for n in (1, 2, 4, 16, 64):
        x = apply(random_segment_channel(hz, GROUP_IX, T, n), plus_x)[0]
        print(f"  n = {n:2d}  {x:.4f}   cos(phi/n)^n = {np.cos(phi / n) ** n:.4f}"
              f"   exp(-phi^2/2n) = {np.exp(-phi**2 / (2 * n)):.4f}")


if __name__ == "__main__":
    main()
