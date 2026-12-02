"""Weak-probe population scattering for 25Mg+, with finite-field hyperfine mixing.

All Hamiltonians and detunings use ordinary MHz. Constants and approximations
are documented in mg25-calibration.md. SPDX-License-Identifier: MIT
"""
from math import ceil, ldexp, log2, sqrt

import numpy as np
from scipy.linalg import expm

from mg25_levels import D1_LINEWIDTH_MHZ, GAMMA_MHZ, I_NUC, wigner_3j

# (J, magnetic dipole A/MHz, quadrupole B/MHz, electronic Zeeman g)
GROUND = (0.5, -1788.76275285 / 3, 0., 2.0023)
# Legacy design constants: Hemmerling (2011), Fig. 2.2. For the Hao et al. measurement
# (doi:10.1103/PhysRevA.107.L020803) and profile overrides, see mg25-calibration.md.
D1 = (0.5, -103.4, 0., 2/3)
D2 = (1.5, -19.29, 22., 4/3)
MU_B_MHZ_MT = 13.996245
NUCLEAR_G = 0.0001862  # coefficient of +I_z in Bohr magnetons
B_STATE, R_STATE = (3, 3), (2, 2)
Q = (1, 0, -1)  # sigma+, pi, sigma-


def manifold(constants, field_mt):
    """Return |mI,mJ> basis, adiabatic (F,m) labels, energies and eigenvectors."""
    j, a, quadrupole, g = constants
    i = float(I_NUC)
    basis = [(mi, mj) for mi in np.arange(-i, i+1) for mj in np.arange(-j, j+1)]
    mi, mj = np.array(basis).T
    # X = I.J, including the two ladder-operator terms.
    x = np.diag(mi * mj)
    for k, (u, v) in enumerate(basis):
        adjacent = (u + 1, v - 1)
        if adjacent in basis:
            h = basis.index(adjacent)
            x[h, k] = x[k, h] = sqrt((i-u)*(i+u+1)*(j+v)*(j-v+1)) / 2
    identity = np.eye(len(basis))
    h0 = a * x
    if quadrupole:
        h0 += quadrupole * (3*x@x + 1.5*x - i*(i+1)*j*(j+1)*identity) / (2*i*(2*i-1)*j*(2*j-1))
    h_field = h0 + np.diag(MU_B_MHZ_MT * field_mt * (NUCLEAR_G * mi + g * mj))
    labels, energies, vectors = [], [], np.zeros_like(h0)
    for m in sorted(set(mi + mj)):
        indices = np.flatnonzero(mi + mj == m)
        block = np.ix_(indices, indices)
        _, v0 = np.linalg.eigh(h0[block])
        # Label the energy-ordered branches at B=0 by F(F+1).
        f2 = i*(i+1) + j*(j+1) + 2*np.diag(v0.T @ x[block] @ v0)
        fs = np.rint((np.sqrt(1 + 4*f2) - 1)/2).astype(int)
        e, v = np.linalg.eigh(h_field[block])
        cols = np.arange(len(labels), len(labels) + len(indices))
        vectors[np.ix_(indices, cols)] = v
        energies.extend(e)
        labels.extend((int(f), int(m)) for f in fs)
    return basis, labels, np.array(energies), vectors


def excited_constants(beam, hyperfine):
    if beam == 'bdx':
        j, a, b, g = D2
        if hyperfine is not None:
            a, b = hyperfine['A_D2'], hyperfine['B_D2']
    elif beam == 'red':
        j, a, b, g = D1
        if hyperfine is not None:
            a = hyperfine['A_D1']
    else:
        raise ValueError(f'unknown probe {beam}')
    return j, a, b, g


def d2_pi_interval(field_mt, hyperfine=None):
    """Signed MHz from b→|4,+4> (sigma+) to b→|3,+3> (pi) on D2."""
    _, labels, energies, _ = manifold(excited_constants('bdx', hyperfine), field_mt)
    return float(energies[labels.index((3, 3))] - energies[labels.index((4, 4))])


def component_weights(beam, field_mt, detuning_mhz, hyperfine=None):
    """Per-polarisation emission weights for all twelve initial ground states at fixed fluence.

    Each entry is a vector over final ground states. A unit weight is the
    total emission on the resonant reference line in pure sigma+.
    """
    constants = excited_constants(beam, hyperfine)
    if beam == 'bdx':
        linewidth, ref, excited_ref = GAMMA_MHZ, B_STATE, (4, 4)
    else:
        linewidth, ref, excited_ref = D1_LINEWIDTH_MHZ, R_STATE, (3, 3)
    ground, labels, eg, vg = manifold(GROUND, field_mt)
    excited, elabels, ee, ve = manifold(constants, field_mt)
    je = constants[0]
    dipoles = {}
    for q in Q:
        bare = np.zeros((len(excited), len(ground)))
        for k, (mi, mj) in enumerate(ground):
            me = mj + q
            if (mi, me) in excited:
                bare[excited.index((mi, me)), k] = (-1)**int(je-me) * wigner_3j(je, 1, 0.5, -me, q, mj)
        dipoles[q] = ve.T @ bare @ vg
    resonance = ee[elabels.index(excited_ref)] - eg[labels.index(ref)]

    def emission(initial, q, detuning):
        k = labels.index(initial)
        propagator = 1 / (resonance + detuning + eg[k] - ee + 0.5j * linewidth)
        driven = dipoles[q][:, k] * propagator
        # Sum intermediate amplitudes before squaring. Trace over outgoing polarisations.
        return sum(abs(d.T @ driven)**2 for d in dipoles.values())

    scale = emission(ref, 1, 0).sum()
    weights = {s: np.array([emission(s, q, detuning_mhz) / scale for q in Q])
               for s in labels}
    return labels, weights


def transition_rates(labels, channels, fractions):
    """Rates per reference fluence, indexed by final state then initial state."""
    return np.column_stack([np.asarray(fractions) @ channels[state] for state in labels])


def propagate(rates, dose, solver='rate'):
    """Return final populations (columns), mean photon counts and first-event probabilities.

    A photon that returns to the same state contributes to the count but leaves
    the population unchanged. Before its first photon the ion stays in its
    prepared basis state, so the first-event hazard is constant.
    """
    if not np.isfinite(dose) or dose < 0 or not np.isfinite(rates).all() or np.any(rates < 0):
        raise ValueError('fluence and transition rates must be finite and nonnegative')
    totals = rates.sum(axis=0)
    count_if_unchanged = dose * totals
    if not np.isfinite(count_if_unchanged).all():
        raise ValueError('fluence exceeds numerical range for photon counts')
    p_any = -np.expm1(-count_if_unchanged)
    generator = rates.copy()
    np.fill_diagonal(generator, 0)
    np.fill_diagonal(generator, -generator.sum(axis=0))
    n = len(totals)
    if solver == 'linear':
        return np.eye(n) + dose * generator, count_if_unchanged, p_any
    if solver != 'rate':
        raise ValueError(f'unknown population solver {solver}')
    # Integrate dN/dx = totals @ p along with dp/dx = generator @ p.
    augmented = np.zeros((n + 1, n + 1))
    augmented[:n, :n] = generator
    augmented[n, :n] = totals
    # Keep the count accumulator small in the base exponential. Its norm can
    # grow with fluence even when the populations have reached steady state.
    doublings = ceil(log2(max(1., count_if_unchanged.max() / 32.)))
    evolution = expm(ldexp(dose, -doublings) * augmented)
    population, mean = evolution[:n, :n], evolution[n, :n]
    for step in range(doublings + 1):
        mass = population.sum(axis=0)
        if (not np.allclose(mass, 1, atol=1e-10, rtol=0) or population.min() < -1e-12
                or not np.all(np.isfinite(mean))):
            raise ValueError('fluence exceeds numerical range for population propagation')
        if step == doublings:
            break
        # Compose two equal exposures. Remove checked round-off before it is
        # squared; the second half starts in the first half's final state.
        population = population / mass
        mean = mean + mean @ population
        population = population @ population
    return population, mean, p_any
