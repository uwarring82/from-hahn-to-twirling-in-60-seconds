"""²⁵Mg⁺ line strengths, decay branching and a first transfer estimate.

Supports the first review question of mg25-scattering-benchmark.md: which red
(D1) transition and which ground states give the clearest difference in
population transfer between BDx and red scattering?

Angular factors are exact rationals from the Racah formulas for the 3j and 6j
symbols (nuclear spin I = 5/2, ground J = 1/2, D1 J' = 1/2, D2 J' = 3/2), with
the reduced electric-dipole element set to 1 within each line.  The transfer
estimate is first order in the probe: single scattering, Lorentzian
off-resonant rates, no Zeeman or excited-state hyperfine shifts in the
off-resonant detuning, symmetric or asymmetric readout errors.

    python mg25_levels.py
    python mg25_levels.py --emission 0.05 --readout-dark-to-bright 0.003

Pure Python.  SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from math import factorial, inf, isfinite, sqrt

I_NUC = Fraction(5, 2)
J_S = Fraction(1, 2)
J_D1 = Fraction(1, 2)
J_D2 = Fraction(3, 2)

# Constants used for the off-resonant estimate (MHz).
D1_LINEWIDTH_MHZ = 41.3  # Natural FWHM; Hemmerling (2011), Fig. 8.2, repump linewidth.
GAMMA_MHZ = 41.8      # D2 natural linewidth / 2 pi, as quoted by Clos et al., PRL 112, 113003 (2014)
GROUND_HFS_MHZ = 1788.763  # |Delta W| / h, Brewer et al., Phys. Rev. A 100, 013409 (2019)


def _fact(x):
    if x.denominator != 1 or x < 0:
        raise ValueError(f"factorial of {x}")
    return factorial(int(x))


def _triangle(a, b, c):
    return (a + b - c >= 0 and a - b + c >= 0 and -a + b + c >= 0
            and (a + b + c).denominator == 1)


def _delta(a, b, c):
    return Fraction(_fact(a + b - c) * _fact(a - b + c) * _fact(-a + b + c), _fact(a + b + c + 1))


def _three_j_terms(j1, j2, j3, m1, m2, m3):
    """Exact prefactor and signed Racah sum, including the 3j phase."""
    j1, j2, j3, m1, m2, m3 = map(Fraction, (j1, j2, j3, m1, m2, m3))
    if m1 + m2 + m3 != 0 or not _triangle(j1, j2, j3):
        return Fraction(0), Fraction(0)
    if any(abs(m) > j or (j - m).denominator != 1
           for j, m in ((j1, m1), (j2, m2), (j3, m3))):
        return Fraction(0), Fraction(0)
    pre = _delta(j1, j2, j3) * _fact(j1 + m1) * _fact(j1 - m1) * _fact(j2 + m2) * _fact(j2 - m2) \
        * _fact(j3 + m3) * _fact(j3 - m3)
    total = Fraction(0)
    k = 0
    while True:
        args = [Fraction(k), j3 - j2 + k + m1, j3 - j1 + k - m2, j1 + j2 - j3 - k, j1 - k - m1, j2 - k + m2]
        if args[3] < 0 or args[4] < 0 or args[5] < 0:
            break
        if all(a >= 0 for a in args):
            den = 1
            for a in args:
                den *= _fact(a)
            total += Fraction((-1) ** k, den)
        k += 1
    return pre, (-total if int(j1 - j2 - m3) % 2 else total)


def wigner_3j_squared(j1, j2, j3, m1, m2, m3):
    """Square of the 3j symbol, as an exact Fraction."""
    pre, total = _three_j_terms(j1, j2, j3, m1, m2, m3)
    return pre * total * total


def wigner_3j(j1, j2, j3, m1, m2, m3):
    """Signed 3j symbol for coherent sums of dipole amplitudes."""
    pre, total = _three_j_terms(j1, j2, j3, m1, m2, m3)
    return sqrt(pre) * float(total)


def wigner_6j_squared(j1, j2, j3, j4, j5, j6):
    """Square of the 6j symbol {j1 j2 j3; j4 j5 j6}, as an exact Fraction."""
    j1, j2, j3, j4, j5, j6 = map(Fraction, (j1, j2, j3, j4, j5, j6))
    triads = [(j1, j2, j3), (j1, j5, j6), (j4, j2, j6), (j4, j5, j3)]
    if not all(_triangle(*t) for t in triads):
        return Fraction(0)
    pre = Fraction(1)
    for t in triads:
        pre *= _delta(*t)
    a = [sum(t) for t in triads]
    b = [j1 + j2 + j4 + j5, j2 + j3 + j5 + j6, j3 + j1 + j6 + j4]
    total = Fraction(0)
    t = max(a)
    while t <= min(b):
        den = 1
        for x in a:
            den *= _fact(t - x)
        for x in b:
            den *= _fact(x - t)
        total += Fraction((-1) ** int(t) * _fact(t + 1), den)
        t += 1
    return pre * total * total


def line_strength(f_g, m_g, j_e, f_e, m_e):
    """|<F_e m_e| d_q |F_g m_g>|^2 with q = m_e - m_g, reduced <J_e||d||J_g> = 1."""
    q = Fraction(m_e) - Fraction(m_g)
    if abs(q) > 1:
        return Fraction(0)
    return wigner_3j_squared(f_e, 1, f_g, -Fraction(m_e), q, Fraction(m_g)) \
        * (2 * Fraction(f_e) + 1) * (2 * Fraction(f_g) + 1) \
        * wigner_6j_squared(j_e, f_e, I_NUC, f_g, J_S, 1)


def hyperfine_levels(j):
    lo, hi = abs(I_NUC - j), I_NUC + j
    return [hi - k for k in range(int(hi - lo) + 1)]


def ground_states():
    return [(f, f - k) for f in hyperfine_levels(J_S) for k in range(int(2 * f) + 1)]


def decay_branching(j_e, f_e, m_e):
    """Probabilities of decay from |J_e F_e m_e> to each ground |F m> (exact)."""
    raw = {(int(f), int(m)): line_strength(f, m, j_e, f_e, m_e) for f, m in ground_states()}
    raw = {k: v for k, v in raw.items() if v}
    total = sum(raw.values())
    return {k: v / total for k, v in raw.items()}


def sigma_plus_strength(f_g, m_g, j_e, f_e):
    return line_strength(f_g, m_g, j_e, f_e, Fraction(m_g) + 1)


def transfer_estimate(emission_superposition=0.05, gamma_mhz=GAMMA_MHZ, bdx_detuning_mhz=None,
                      hfs_mhz=GROUND_HFS_MHZ, dark_to_bright=0.01, bright_to_dark=0.01,
                      z=5.0, relative=0.1):
    """First-order transfer into F = 3 for r = |2,+2> under each probe.

    Exposure matched so that the equal superposition of b = |3,+3> and r gives
    emission_superposition for each beam.  Red: sigma+ D1 resonant with
    |2,+2> -> P1/2 |3',+3'>; b is dark to it.  BDx: sigma+ D2 detuned by
    bdx_detuning_mhz from |3,+3> -> P3/2 |4',+4'>; from r it is off resonance
    by the ground hyperfine splitting.
    """
    if bdx_detuning_mhz is None:
        bdx_detuning_mhz = -gamma_mhz / 2
    if not 0 <= emission_superposition <= 0.5:
        raise ValueError("the matched exposure must give a probability between 0 and 1 on r")
    if not (0 <= dark_to_bright <= 1 and 0 <= bright_to_dark <= 1):
        raise ValueError("readout error probabilities must lie between 0 and 1")
    if not all(map(isfinite, (gamma_mhz, bdx_detuning_mhz, hfs_mhz, z, relative))):
        raise ValueError("linewidth, detunings and precision targets must be finite")
    if min(gamma_mhz, hfs_mhz, z, relative) <= 0:
        raise ValueError("linewidth, hyperfine splitting and precision targets must be positive")
    q_red_r = 2 * emission_superposition
    leave_red = 1 - float(decay_branching(J_D1, 3, 3)[(2, 2)])
    leave_bdx = 1 - float(decay_branching(J_D2, 3, 3)[(2, 2)])
    strength = float(sigma_plus_strength(2, 2, J_D2, 3) / sigma_plus_strength(3, 3, J_D2, 4))
    # F=2 is above F=3 in the ground manifold. Ignoring excited-state and Zeeman
    # shifts, the optical transition from r is lower in frequency by hfs_mhz.
    detuning_r = bdx_detuning_mhz + hfs_mhz
    halfwidth_sq = (gamma_mhz / 2) ** 2
    rate_ratio = strength * (halfwidth_sq + bdx_detuning_mhz**2) / (halfwidth_sq + detuning_r**2)
    q_bdx_b = 2 * emission_superposition / (1 + rate_ratio)
    q_bdx_r = q_bdx_b * rate_ratio
    p_red, p_bdx = q_red_r * leave_red, q_bdx_r * leave_bdx

    def measured(p):
        return p * (1 - bright_to_dark) + (1 - p) * dark_to_bright

    m_red, m_bdx = measured(p_red), measured(p_bdx)
    spread = sqrt(m_red * (1 - m_red) + m_bdx * (1 - m_bdx))
    diff = (1 - (bright_to_dark + dark_to_bright)) * (p_red - p_bdx)
    shots_for_unit_snr = (spread / diff) ** 2 if diff else inf
    return {
        "red emission probability from r": q_red_r,
        "BDx emission probability from b": q_bdx_b,
        "BDx emission probability from r": q_bdx_r,
        "BDx off-resonant rate ratio r/b": rate_ratio,
        "transfer into F=3, red": p_red,
        "transfer into F=3, BDx": p_bdx,
        "bright fraction, red": m_red,
        "bright fraction, BDx": m_bdx,
        f"shots per illumination for {z:g} sigma": z**2 * shots_for_unit_snr,
        f"shots per illumination for {relative:.0%} on the difference": shots_for_unit_snr / relative**2,
    }


def _fmt(d):
    return ", ".join(f"|{f},{m:+d}> {str(p)}" for (f, m), p in sorted(d.items(), key=lambda kv: (-kv[0][0], -kv[0][1])))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--emission", type=float, default=0.05, help="matched emission probability on the equal superposition")
    p.add_argument("--gamma", type=float, default=GAMMA_MHZ, help="natural linewidth / 2 pi in MHz")
    p.add_argument("--bdx-detuning", type=float, default=None, help="BDx detuning in MHz (default -gamma/2)")
    p.add_argument("--readout-dark-to-bright", type=float, default=0.01)
    p.add_argument("--readout-bright-to-dark", type=float, default=0.01)
    a = p.parse_args(argv)
    print("sigma+ line strengths (reduced element 1 per line):")
    for label, args in [("D2 |3,+3> -> |4',+4'> (BDx cycling)", (3, 3, J_D2, 4)),
                        ("D2 |2,+2> -> |3',+3'> (BDx on r)", (2, 2, J_D2, 3)),
                        ("D1 |2,+2> -> |3',+3'> (red on F=2)", (2, 2, J_D1, 3)),
                        ("D1 |3,+1> -> |3',+2'> (red on F=3)", (3, 1, J_D1, 3)),
                        ("D1 |3,+1> -> |2',+2'> (red on F=3)", (3, 1, J_D1, 2))]:
        print(f"  {label:38s} {str(sigma_plus_strength(*args)):>6s}")
    print("decay branching:")
    for label, args in [("P3/2 |4',+4'>", (J_D2, 4, 4)), ("P3/2 |3',+3'>", (J_D2, 3, 3)),
                        ("P1/2 |3',+3'>", (J_D1, 3, 3)), ("P1/2 |3',+2'>", (J_D1, 3, 2)),
                        ("P1/2 |2',+2'>", (J_D1, 2, 2))]:
        print(f"  {label}: {_fmt(decay_branching(*args))}")
    print("first-order transfer estimate, r = |2,+2>:")
    for k, v in transfer_estimate(a.emission, a.gamma, a.bdx_detuning, GROUND_HFS_MHZ,
                                  a.readout_dark_to_bright, a.readout_bright_to_dark).items():
        print(f"  {k:52s} {v:.3g}")


if __name__ == "__main__":
    main()
