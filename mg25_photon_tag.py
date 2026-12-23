"""Twelve-state, photon-resolved weak-probe tagging of 25Mg+.

Frequencies are ordinary MHz, field mT, exposure resonant-reference fluence.
Excited paths interfere; outgoing polarisations are traced out. Elastic
coherence survives, Raman-created coherence is discarded. Saturation, motion
and free ground precession are neglected. SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
import json

import numpy as np
from scipy.optimize import brentq
from scipy.sparse import bmat, csr_matrix, diags
from scipy.sparse.linalg import expm_multiply

from mg25_levels import D1_LINEWIDTH_MHZ, GAMMA_MHZ, wigner_3j
from mg25_scattering import GROUND, Q, excited_constants, manifold

B, R, A = (3, 3), (2, 2), (2, 0)
OUTCOMES = ('null', 'wrong_port', 'dark_twice')
CLASSES = ('none', 'one BDx', 'one red', 'two or more BDx', 'two or more red')
MAPPING = {'r': (), 'a': ((R, (3, 1)), ((3, 1), A))}
HIDE = {'r': (((3, 2), (2, 1)),),
        'a': (((3, 0), (2, -1)), ((2, 1), (3, 0)),
              ((3, 0), A), ((3, 2), (2, 1)))}


def _probability(value, name):
    if not np.isfinite(value) or not 0 <= value <= 1:
        raise ValueError(f'{name} must be a probability')


@dataclass(frozen=True)
class Assumptions:
    """Immutable inputs; probabilities dimensionless, hyperfine constants MHz.

    Defaults are ideal operations, not measured apparatus performance.
    Hyperfine override order is (A_D1, A_D2, B_D2).
    """
    field_mt: float = .58  # Assumed operating field from prototype.
    bdx_detuning_mhz: float = -20.9  # Assumed; relative to b -> |4',4'>.
    red_detuning_mhz: float = 0.  # Assumed; relative to r -> |3',3'>.
    fractions: tuple = (1., 0., 0.)  # Assumed incoherent sigma+, pi, sigma-.
    hyperfine: tuple | None = None  # Sourced defaults: mg25_scattering constants.
    missed_bright: float = 0.  # Assumed independent error per window.
    dark_depumping: float = 0.  # Assumed immediate dark -> detected bright/window.
    pi_failure: float = 0.  # Assumed identity failure probability per pi rotation.
    contrast: float = 1.  # Assumed global dephasing before closing pulse.

    def __post_init__(self):
        for name in ('missed_bright', 'dark_depumping', 'pi_failure', 'contrast'):
            _probability(getattr(self, name), name)
        if not np.isfinite([self.field_mt, self.bdx_detuning_mhz, self.red_detuning_mhz]).all():
            raise ValueError('field and detunings must be finite')
        if (len(self.fractions) != 3 or not np.isfinite(self.fractions).all()
                or min(self.fractions) < 0 or not np.isclose(sum(self.fractions), 1)):
            raise ValueError('polarisation fractions must sum to one')
        object.__setattr__(self, 'fractions', tuple(self.fractions))
        if self.hyperfine is not None:
            if len(self.hyperfine) != 3 or not np.isfinite(self.hyperfine).all():
                raise ValueError('hyperfine must contain three finite MHz values')
            object.__setattr__(self, 'hyperfine', tuple(self.hyperfine))


# Design example for the benchmarks. All assumed, none measured.
DESIGN_ERRORS = Assumptions(missed_bright=.01, dark_depumping=.05,
                            pi_failure=.005, contrast=.98, fractions=(.99, .008, .002))


def _partner(partner):
    if partner not in MAPPING:
        raise ValueError("partner must be 'r' or 'a'")
    return R if partner == 'r' else A


def _hyperfine(settings):
    return (None if settings.hyperfine is None else
            dict(zip(('A_D1', 'A_D2', 'B_D2'), settings.hyperfine)))


@lru_cache(maxsize=64)
def amplitudes(beam, settings=Assumptions()):
    """Labels, emission amplitudes and shifts per reference fluence.

    Virtual excited paths are summed before squaring. Real propagators give
    the light shift with the same reduced-dipole normalisation as emission.
    """
    constants = excited_constants(beam, _hyperfine(settings))
    linewidth, ref, eref, detuning = (
        (GAMMA_MHZ, B, (4, 4), settings.bdx_detuning_mhz) if beam == 'bdx'
        else (D1_LINEWIDTH_MHZ, R, (3, 3), settings.red_detuning_mhz))
    ground, labels, eg, vg = manifold(GROUND, settings.field_mt)
    excited, elabels, ee, ve = manifold(constants, settings.field_mt)
    dipoles = {}
    for q in Q:
        bare = np.zeros((len(excited), 12))
        for k, (mi, mj) in enumerate(ground):
            me = mj+q
            if (mi, me) in excited:
                bare[excited.index((mi, me)), k] = (
                    (-1)**int(constants[0]-me)*wigner_3j(constants[0], 1, .5, -me, q, mj))
        dipoles[q] = ve.T @ bare @ vg
    resonance = ee[elabels.index(eref)]-eg[labels.index(ref)]

    def driven(q, det):
        prop = 1/(resonance+det+eg[None, :]-ee[:, None]+.5j*linewidth)
        return ({o: dipoles[o].T @ (dipoles[q]*prop) for o in Q},
                (abs(dipoles[q])**2*prop.real).sum(axis=0))

    reference, _ = driven(1, 0)
    scale = sum((abs(a[:, labels.index(ref)])**2).sum() for a in reference.values())
    decay = sum((d*d).sum(axis=1) for d in dipoles.values()).mean()
    emission, shifts = {}, {}
    for q in Q:
        channel, shift = driven(q, detuning)
        emission[q] = {o: a/np.sqrt(scale) for o, a in channel.items()}
        shifts[q] = shift*decay/(linewidth*scale)
    return tuple(labels), emission, shifts


@lru_cache(maxsize=64)
def liouvillian(beam, settings=Assumptions()):
    """Labels, no-jump generator, jumps, total rates and shifts per fluence.

    Density vectorisation is row-major. Each Raman element is an independent
    jump; elastic elements share one diagonal jump per polarisation pair.
    """
    labels, emission, shifts = amplitudes(beam, settings)
    rates, shift = np.zeros(12), np.zeros(12)
    jumps = np.zeros((144, 144), complex)
    diagonal = np.arange(12)*13
    for q, weight in zip(Q, settings.fractions):
        shift += weight*shifts[q]
        for a in emission[q].values():
            rates += weight*(abs(a)**2).sum(axis=0)
            jumps[np.ix_(diagonal, diagonal)] += weight*abs(a)**2
            elastic = np.diag(a)
            coherence = weight*np.outer(elastic, elastic.conj())
            np.fill_diagonal(coherence, 0)
            jumps[np.diag_indices(144)] += coherence.ravel()
    h = -rates/2-1j*shift
    return labels, diags((h[:, None]+h.conj()[None, :]).ravel()), csr_matrix(jumps), rates, shift


def propagate(rho, exposure, beam, settings=Assumptions(), control='probe'):
    """Evolve count 0, 1, 2+ density matrices for reference fluence exposure.

    'shift' keeps only the Hamiltonian; 'off' is identity. Count 2+ is
    absorbing only in count space: subsequent scattering still changes state.
    """
    if not np.isfinite(exposure) or exposure < 0:
        raise ValueError('exposure must be finite and nonnegative')
    rho = np.asarray(rho, complex)
    if rho.shape != (3, 12, 12) or not np.isfinite(rho).all():
        raise ValueError('rho must be three finite 12 by 12 matrices')
    _, no_jump, jumps, _, shift = liouvillian(beam, settings)
    if control not in ('probe', 'off', 'shift'):
        raise ValueError('unknown control')
    if control == 'off' or exposure == 0:
        return rho.copy()
    if control == 'shift':
        phase = np.exp(-1j*shift*exposure)
        return rho*phase[None, :, None]*phase.conj()[None, None, :]
    generator = bmat([[no_jump, None, None], [jumps, no_jump, None],
                      [None, jumps, no_jump+jumps]], format='csr')
    return expm_multiply(generator*exposure, rho.ravel()).reshape(3, 12, 12)


def exposure_for(q, beam, partner='a', settings=Assumptions(), echo=False):
    """Match P(any photon)=q on the ideal mapped superposition.

    Echo exchanges arms halfway, equalising integrated hazards. Pulse and
    readout imperfections do not change this reference-fluence calibration.
    """
    _probability(q, 'q')
    state = _partner(partner)
    labels, _, _, rates, _ = liouvillian(beam, settings)
    arm_rates = rates[[labels.index(B), labels.index(state)]]
    limit = 1. if echo else np.count_nonzero(arm_rates > 1e-25)/2
    if q >= limit:
        raise ValueError('q is unreachable at finite exposure')
    if q == 0:
        return 0.
    if echo:
        return -np.log1p(-q)/arm_rates.mean()
    def residual(x):
        return -np.expm1(-arm_rates*x).mean()-q
    upper = 1.
    while residual(upper) < 0:
        upper *= 2
    return brentq(residual, 0, upper, xtol=1e-14)


def pulse(rho, labels, u, v, angle=np.pi, phase=0., failure=0.):
    """Resonant rotation in radians, identity failure scaled by angle/pi."""
    i, j = labels.index(u), labels.index(v)
    unitary = np.eye(12, dtype=complex)
    unitary[i, i] = unitary[j, j] = np.cos(angle/2)
    unitary[i, j] = -1j*np.exp(-1j*phase)*np.sin(angle/2)
    unitary[j, i] = -1j*np.exp(1j*phase)*np.sin(angle/2)
    error = failure*abs(angle)/np.pi
    return (1-error)*(unitary @ rho @ unitary.conj().T)+error*rho


def _mapping(rho, labels, partner, failure, inverse=False):
    sequence = MAPPING[partner][::-1] if inverse else MAPPING[partner]
    for u, v in sequence:
        rho = pulse(rho, labels, u, v, phase=np.pi if inverse else 0., failure=failure)
    return rho


def sequence(q, beam, partner='a', settings=Assumptions(), echo=False,
             xframe=False, analysis_phase=None, control='probe'):
    """Return photon-resolved density matrices before window 1 and exposure.

    The default analysis phase is pi without echo and zero with echo. It does
    not compensate the light shift: a blind run does not know the beam. For
    partner a, unmapping sends original r leakage to |3,1> and original |3,1>
    leakage to a. Hide leaves |3,1> bright and moves a to |3,0>, also bright.
    It moves |3,0> to |2,-1>, |2,1> to a and |3,2> to |2,1>, all dark.
    Returned a splits between ports; r and |3,1> Raman branches are null. Echo
    exchanges b/a mid-probe; the final hide permutation is unchanged.
    """
    exposure = exposure_for(q, beam, partner, settings, echo)
    labels = liouvillian(beam, settings)[0]
    rho = np.zeros((3, 12, 12), complex)
    rho[0, labels.index(B), labels.index(B)] = 1
    rho = pulse(rho, labels, B, R, np.pi/2, failure=settings.pi_failure)
    if xframe:
        rho = pulse(rho, labels, B, R, phase=np.pi/2, failure=settings.pi_failure)
    rho = _mapping(rho, labels, partner, settings.pi_failure)
    rho = propagate(rho, exposure/(2 if echo else 1), beam, settings, control)
    if echo:
        rho = _mapping(rho, labels, partner, settings.pi_failure, True)
        rho = pulse(rho, labels, B, R, failure=settings.pi_failure)
        rho = _mapping(rho, labels, partner, settings.pi_failure)
        rho = propagate(rho, exposure/2, beam, settings, control)
    rho = _mapping(rho, labels, partner, settings.pi_failure, True)
    if xframe:
        rho = pulse(rho, labels, B, R, phase=-np.pi/2, failure=settings.pi_failure)
    # Global dephasing remains completely positive with leakage coherences.
    populations = np.zeros_like(rho)
    indices = np.arange(12)
    populations[:, indices, indices] = rho[:, indices, indices]
    rho = settings.contrast*rho+(1-settings.contrast)*populations
    if analysis_phase is None:
        analysis_phase = 0. if echo else np.pi
    if not np.isfinite(analysis_phase):
        raise ValueError('analysis phase must be finite')
    rho = pulse(rho, labels, B, R, np.pi/2, analysis_phase, settings.pi_failure)
    for u, v in HIDE[partner]:
        rho = pulse(rho, labels, u, v, failure=settings.pi_failure)
    return rho, exposure


def readout(rho, labels, settings=Assumptions()):
    """Joint count/outcome probabilities, independent destructive windows.

    F=3 is bright. Missed bright remains in its state; depumping is immediately
    detected. Dark survivors undergo an imperfect b-r swap before window 2.
    """
    population = rho.diagonal(axis1=1, axis2=2).real
    detection = np.array([1-settings.missed_bright if f == 3 else
                          settings.dark_depumping for f, _ in labels])
    dark = population*(1-detection)
    swapped = dark.copy()
    i, j = labels.index(B), labels.index(R)
    swapped[:, [i, j]] = dark[:, [j, i]]
    second = settings.pi_failure*dark+(1-settings.pi_failure)*swapped
    return np.column_stack((population @ detection, second @ detection, second @ (1-detection)))


def joint(q, beam, partner='a', settings=Assumptions(), **options):
    """Joint probabilities: count rows 0, 1, 2+ and columns OUTCOMES."""
    rho, _ = sequence(q, beam, partner, settings, **options)
    return readout(rho, liouvillian(beam, settings)[0], settings)


def confusion(q=.05, partner='a', settings=Assumptions(), identical=False, **options):
    """Conditional outcome templates, including a no-photon row per beam.

    Zero-mass rows are zero; masses are reported explicitly. identical=True
    assigns the BDx physical channel to both illumination labels.
    """
    result = {'outcomes': OUTCOMES, 'rows': {}, 'masses': {}, 'joint': {}}
    for beam in ('bdx', 'red'):
        table = joint(q, 'bdx' if identical else beam, partner, settings, **options)
        mass = table.sum(axis=1)
        rows = np.divide(table, mass[:, None], out=np.zeros_like(table), where=mass[:, None] > 0)
        result['joint'][beam] = table
        source = 'BDx' if beam == 'bdx' else 'red'
        for k, name in enumerate((f'none {beam}', f'one {source}', f'two or more {source}')):
            result['rows'][name], result['masses'][name] = rows[k], mass[k]
    return result


def posterior(q=.05, beam_prior=.5, partner='a', settings=Assumptions(), **options):
    """Report class posteriors, tag yield and attribution under the fixed rule."""
    _probability(beam_prior, 'beam_prior')
    tables = confusion(q, partner, settings, **options)['joint']
    bdx, red = beam_prior*tables['bdx'], (1-beam_prior)*tables['red']
    events = np.array([bdx[0]+red[0], bdx[1], red[1], bdx[2], red[2]])
    outcomes = events.sum(axis=0)
    conditional = np.divide(events, outcomes, out=np.zeros_like(events), where=outcomes > 0)
    bdx_emission, red_emission = bdx[1:].sum(axis=0), red[1:].sum(axis=0)
    wrong_port, tag = outcomes[1:]
    red_given_tag = red_emission[2]/tag if tag else None
    return {'classes': CLASSES, 'outcomes': OUTCOMES, 'posterior': conditional,
            'outcome_probability': outcomes,
            'decision': ('undetermined', 'scattered, source open', 'red'),
            'forced_choice_success': np.maximum(bdx.sum(axis=0), red.sum(axis=0)).sum(),
            'tag_probability': tag,
            'yield': red_emission[2]/red_emission.sum() if red_emission.sum() else None,
            'red_given_dark_twice': red_given_tag,
            'false_attribution_probability': 1-red_given_tag if tag else None,
            'false_bdx_emission': bdx_emission[2]/tag if tag else None,
            'no_emission_attribution_probability': events[0, 2]/tag if tag else None,
            'wrong_port_emission': (bdx_emission[1]+red_emission[1])/wrong_port if wrong_port else None,
            'wrong_port_bdx': bdx_emission[1]/wrong_port if wrong_port else None,
            'wrong_port_red': red_emission[1]/wrong_port if wrong_port else None}


def _cramer_rao(bdx, red, fraction):
    mixture = fraction*bdx+(1-fraction)*red
    difference = bdx-red
    if np.any((mixture == 0) & (difference != 0)):
        return 0.
    information = np.sum(np.divide(difference**2, mixture, out=np.zeros_like(mixture), where=mixture > 0))
    return 1/np.sqrt(information) if information > 0 else float('inf')


def source_fraction_error(q=.05, f=.5, partner='a', settings=Assumptions(), **options):
    """CR standard error times sqrt(N), known templates and BDx fraction f.

    Prepared-r uses each beam's calibrated exposure without mapping/echo,
    followed by one F=3 detection window. Boundary fractions use limiting
    Fisher information, not a regular confidence interval.
    """
    _probability(f, 'f')
    templates = confusion(q, partner, settings, **options)['joint']
    full = [templates[beam].sum(axis=0) for beam in ('bdx', 'red')]
    binary = [np.array([p[0], p[1]+p[2]]) for p in full]
    prepared = []
    for beam in ('bdx', 'red'):
        physical = 'bdx' if options.get('identical', False) else beam
        labels = liouvillian(physical, settings)[0]
        exposure = exposure_for(q, physical, partner, settings, options.get('echo', False))
        rho = np.zeros((3, 12, 12), complex)
        rho[0, labels.index(R), labels.index(R)] = 1
        rho = propagate(rho, exposure, physical, settings, options.get('control', 'probe'))
        bright = readout(rho, labels, settings)[:, 0].sum()
        prepared.append(np.array([bright, 1-bright]))
    return dict(zip(('three_outcome', 'null_vs_not', 'prepared_r'),
                    (_cramer_rao(*pair, f) for pair in (full, binary, prepared))))


def window_depumping(settings=Assumptions()):
    """F=2 -> F=3 rate per resonant b cycling photon in window 1.

    Weak D2 readout at zero detuning and supplied polarisation fractions.
    These rate ratios are not whole-window depumping probabilities.
    """
    labels, _, jumps, rates, _ = liouvillian('bdx', replace(settings, bdx_detuning_mhz=0.))
    transitions = jumps.toarray()[np.ix_(np.arange(12)*13, np.arange(12)*13)].real
    bright = np.array([f == 3 for f, _ in labels])
    return {str(state): transitions[bright, i].sum()/rates[labels.index(B)]
            for i, state in enumerate(labels) if state[0] == 2}


def _json_value(value):
    if isinstance(value, np.ndarray):
        return _json_value(value.tolist())
    if isinstance(value, dict):
        return {key: _json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_value(item) for item in value]
    if isinstance(value, (float, np.floating)):
        return float(value) if np.isfinite(value) else None
    return value


def main(argv=None):
    """Print benchmarks and optionally write the full report as JSON."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', metavar='FILE')
    args = parser.parse_args(argv)
    assumptions = {'ideal': Assumptions(), 'design_errors': DESIGN_ERRORS}
    note = 'Model prediction, not a measurement.'
    summary = ('tag_probability', 'yield', 'red_given_dark_twice', 'false_attribution_probability',
               'false_bdx_emission', 'no_emission_attribution_probability',
               'wrong_port_emission', 'wrong_port_bdx', 'wrong_port_red')
    report = []
    print('These are model predictions, not measurements.')
    for q in (.05, .20):
        for partner in ('r', 'a'):
            for name, settings in assumptions.items():
                for echo in (False, True):
                    table = confusion(q, partner, settings, echo=echo)
                    post = posterior(q, partner=partner, settings=settings, echo=echo)
                    error = source_fraction_error(q, partner=partner, settings=settings, echo=echo)
                    print(f'q={q:.2f} partner={partner} errors={name} echo={echo}  '
                          f'row, mass, {", ".join(OUTCOMES)}')
                    for row, probabilities in table['rows'].items():
                        mass = table['masses'][row]
                        print(f'  {row:>15} {mass:.5f} ' + ' '.join(f'{v:.5f}' for v in probabilities))
                    values = (post[key] for key in summary)
                    print('  Posterior:', ' '.join(
                        f'{key}={value:.5f}' if value is not None else f'{key}=None'
                        for key, value in zip(summary, values)))
                    print('  Source-fraction errors:', ' '.join(f'{key}={v:.2f}' for key, v in error.items()))
                    report.append(dict(q=q, partner=partner, errors=name, echo=echo,
                                       posterior=post, fraction_error=error, confusion=table))
    controls = {}
    for partner in ('r', 'a'):
        for control in ('off', 'shift'):
            for echo in (False, True):
                controls[f'{partner} {control} echo={echo}'] = joint(
                    .2, 'bdx', partner, echo=echo, control=control).sum(axis=0)
        controls[f'{partner} identical success'] = posterior(
            .2, partner=partner, identical=True)['forced_choice_success']
        for frame in (False, True):
            controls[f'{partner} quadrature X={frame}'] = joint(
                .2, 'bdx', partner, control='shift', xframe=frame, analysis_phase=np.pi/2).sum(axis=0)
    depumping = window_depumping()
    print('Controls:', json.dumps(_json_value(controls)))
    print('Window depumping/cycling photon:', json.dumps(depumping))
    if args.json:
        payload = dict(note=note,
                       assumptions={name: asdict(settings) for name, settings in assumptions.items()},
                       benchmarks=report, controls=controls, window_depumping=depumping)
        with open(args.json, 'w', encoding='utf-8') as stream:
            json.dump(_json_value(payload), stream, indent=2, allow_nan=False)
    return report


if __name__ == '__main__':
    main()
