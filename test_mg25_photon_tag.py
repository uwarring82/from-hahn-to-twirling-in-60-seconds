import json
from dataclasses import asdict
from functools import lru_cache

import numpy as np
import pytest

from mg25_photon_tag import (
    A,
    B,
    CLASSES,
    DESIGN_ERRORS,
    OUTCOMES,
    Assumptions,
    confusion,
    exposure_for,
    joint,
    liouvillian,
    main,
    posterior,
    readout,
    sequence,
    source_fraction_error,
    window_depumping,
)
from mg25_scattering import component_weights, transition_rates


BEAMS = ('bdx', 'red')
IDEAL = Assumptions()


@lru_cache(maxsize=32)
def _templates(q, **options):
    return confusion(q, **options)


@lru_cache(maxsize=32)
def _blind_sequence(q, beam, **options):
    return sequence(q, beam, **options)


def test_design_errors():
    assert DESIGN_ERRORS == Assumptions(
        missed_bright=.01,
        dark_depumping=.05,
        pi_failure=.005,
        contrast=.98,
        fractions=(.99, .008, .002),
    )


@pytest.mark.parametrize('beam', BEAMS)
@pytest.mark.parametrize('echo', [False, True])
def test_sequence_density_matrices(beam, echo):
    rho, _ = sequence(.2, beam, settings=DESIGN_ERRORS, echo=echo)

    assert rho.shape == (3, 12, 12)
    assert np.isfinite(rho).all()
    np.testing.assert_allclose(np.trace(rho, axis1=1, axis2=2).sum(), 1., atol=1e-12, rtol=0)
    np.testing.assert_allclose(rho, rho.swapaxes(-1, -2).conj(), atol=1e-12, rtol=0)
    assert np.linalg.eigvalsh(rho).min() >= -1e-12


@pytest.mark.parametrize('beam', BEAMS)
def test_population_jump_rates_match_scattering(beam):
    settings = Assumptions(fractions=(.71, .19, .10))
    detuning = settings.bdx_detuning_mhz if beam == 'bdx' else settings.red_detuning_mhz
    reference_labels, weights = component_weights(beam, settings.field_mt, detuning)
    expected = transition_rates(reference_labels, weights, settings.fractions)

    labels, _, jumps, totals, _ = liouvillian(beam, settings)
    order = [reference_labels.index(state) for state in labels]
    expected = expected[np.ix_(order, order)]
    diagonal = np.arange(len(labels)) * (len(labels) + 1)
    actual = jumps.toarray()[np.ix_(diagonal, diagonal)]

    np.testing.assert_allclose(actual, expected, atol=1e-15, rtol=1e-12)
    np.testing.assert_allclose(totals, expected.sum(axis=0), atol=1e-15, rtol=1e-12)


@pytest.mark.parametrize(
    'partner, row, expected',
    [
        ('a', 'one BDx', (.4916, .5083, .0001)),
        ('a', 'one red', (.1756, .1057, .7187)),
        ('r', 'one red', (.4419, .4419, .1161)),
    ],
)
def test_ideal_one_photon_rows(partner, row, expected):
    result = _templates(.05, partner=partner, echo=False)
    assert tuple(result['outcomes']) == OUTCOMES
    assert result['masses'][row] > 0
    np.testing.assert_allclose(result['rows'][row], expected, atol=5e-4, rtol=0)


def test_weak_red_row_matches_branching():
    labels, weights = component_weights('red', IDEAL.field_mt, IDEAL.red_detuning_mhz)
    rates = transition_rates(labels, weights, IDEAL.fractions)[:, labels.index(A)]
    branching = rates / rates.sum()
    returned = branching[labels.index(A)]
    null = returned / 2 + branching[labels.index((2, 2))] + branching[labels.index((3, 1))]
    wrong = returned / 2

    result = _templates(1e-4, partner='a', echo=False)
    assert result['masses']['one red'] > 0
    np.testing.assert_allclose(
        result['rows']['one red'], (null, wrong, 1 - null - wrong), atol=2e-3, rtol=0,
    )


@pytest.mark.parametrize('beam', BEAMS)
@pytest.mark.parametrize('echo, phase', [(False, np.pi), (True, 0.)])
@pytest.mark.parametrize('control', ['probe', 'shift', 'off'])
def test_default_analysis_phase_is_blind(beam, echo, phase, control):
    options = dict(echo=echo, control=control)
    blind, blind_exposure = _blind_sequence(.2, beam, **options)
    explicit, explicit_exposure = sequence(.2, beam, analysis_phase=phase, **options)

    assert blind_exposure == explicit_exposure
    np.testing.assert_allclose(blind, explicit, atol=1e-12, rtol=0)


def test_no_photon_back_action_with_shift_compensated():
    q = .2
    _, exposure = _blind_sequence(q, 'bdx', echo=False, control='probe')
    labels, _, _, _, shift = liouvillian('bdx')
    delta = (shift[labels.index(B)] - shift[labels.index(A)]) * exposure

    wrong_ports = []
    for sign in (-1, 1):
        rho, _ = sequence(q, 'bdx', analysis_phase=np.pi + sign * delta)
        no_photon = readout(rho, labels)[0]
        assert no_photon.sum() == pytest.approx(1 - q, abs=1e-12, rel=0)
        wrong_ports.append(no_photon[OUTCOMES.index('wrong_port')] / no_photon.sum())

    wrong = min(wrong_ports)
    expected = (1 - np.sqrt(1 - 2 * q)) ** 2 / (4 * (1 - q))
    assert wrong == pytest.approx(expected, abs=3e-4, rel=0)
    assert wrong == pytest.approx(.0159, abs=3e-4, rel=0)


@pytest.mark.parametrize('beam', BEAMS)
@pytest.mark.parametrize('control', ['probe', 'shift'])
def test_echo_no_photon_row_is_null(beam, control):
    rho, _ = _blind_sequence(.2, beam, echo=True, control=control)
    no_photon = readout(rho, liouvillian(beam)[0])[0]
    assert no_photon.sum() > 0
    np.testing.assert_allclose(no_photon / no_photon.sum(), (1., 0., 0.), atol=1e-9, rtol=0)


def test_shift_only_quadrature_has_opposite_i_and_x_signals():
    labels = liouvillian('bdx')[0]
    rows = []
    for xframe in (False, True):
        rho, _ = _blind_sequence(
            .2, 'bdx', control='shift', analysis_phase=np.pi / 2, xframe=xframe,
        )
        rows.append(readout(rho, labels).sum(axis=0))

    rows = np.asarray(rows)
    i, x = rows[:, OUTCOMES.index('null')] - .5
    assert abs(i) > 1e-9
    assert abs(x) > 1e-9
    assert i == pytest.approx(-x, abs=1e-12, rel=0)
    np.testing.assert_allclose(rows[:, OUTCOMES.index('dark_twice')], 0., atol=1e-12, rtol=0)


@pytest.mark.parametrize('beam', BEAMS)
@pytest.mark.parametrize('echo', [False, True])
def test_probe_off_is_null(beam, echo):
    rho, _ = _blind_sequence(.2, beam, echo=echo, control='off')
    outcomes = readout(rho, liouvillian(beam)[0]).sum(axis=0)
    np.testing.assert_allclose(outcomes, (1., 0., 0.), atol=1e-12, rtol=0)


def test_identical_channels_give_chance_success():
    result = posterior(q=.2, beam_prior=.5, identical=True)
    assert result['forced_choice_success'] == pytest.approx(.5, abs=1e-12, rel=0)


def test_posterior_normalization_and_attribution():
    q, prior = .05, .37
    result = posterior(q, beam_prior=prior, settings=DESIGN_ERRORS)
    templates = _templates(q, settings=DESIGN_ERRORS)['joint']
    bdx, red = prior * templates['bdx'], (1 - prior) * templates['red']
    dark, wrong = (OUTCOMES.index(name) for name in ('dark_twice', 'wrong_port'))
    tag_mass = (bdx + red)[:, dark].sum()
    wrong_mass = (bdx + red)[:, wrong].sum()
    red_emission_mass = red[1:].sum()
    red_tag_mass = red[1:, dark].sum()

    assert tuple(result['classes']) == CLASSES
    assert tuple(result['outcomes']) == OUTCOMES
    assert np.asarray(result['posterior']).shape == (5, 3)
    np.testing.assert_allclose(np.sum(result['posterior'], axis=0), 1., atol=1e-12, rtol=0)
    np.testing.assert_allclose(
        result['outcome_probability'], (bdx + red).sum(axis=0), atol=1e-12, rtol=0,
    )

    expected = {
        'tag_probability': tag_mass,
        'yield': red_tag_mass / red_emission_mass,
        'red_given_dark_twice': red_tag_mass / tag_mass,
        'false_bdx_emission': bdx[1:, dark].sum() / tag_mass,
        'no_emission_attribution_probability': (bdx[0, dark] + red[0, dark]) / tag_mass,
        'wrong_port_emission': (bdx + red)[1:, wrong].sum() / wrong_mass,
        'wrong_port_bdx': bdx[1:, wrong].sum() / wrong_mass,
        'wrong_port_red': red[1:, wrong].sum() / wrong_mass,
    }
    for key, value in expected.items():
        assert result[key] == pytest.approx(value, abs=1e-12, rel=0), key

    false = result['false_attribution_probability']
    assert false == pytest.approx(1 - result['red_given_dark_twice'], abs=1e-12, rel=0)
    parts = result['false_bdx_emission'] + result['no_emission_attribution_probability']
    assert false == pytest.approx(parts, abs=1e-12, rel=0)
    assert 'false_attribution_per_trial' not in result


def test_posterior_uses_none_for_zero_denominators():
    result = posterior(q=0., settings=Assumptions(dark_depumping=1.))
    assert result['tag_probability'] == 0.
    for key in (
        'yield', 'red_given_dark_twice', 'false_attribution_probability', 'false_bdx_emission',
        'no_emission_attribution_probability', 'wrong_port_emission', 'wrong_port_bdx', 'wrong_port_red',
    ):
        assert result[key] is None, key


@pytest.mark.parametrize('fraction', [0., .37, 1.])
@pytest.mark.parametrize('echo', [False, True])
@pytest.mark.parametrize('partner', ['a', 'r'])
@pytest.mark.parametrize('settings', [IDEAL, DESIGN_ERRORS], ids=['ideal', 'design_errors'])
def test_three_outcomes_are_at_least_as_informative_as_merged(fraction, echo, partner, settings):
    errors = source_fraction_error(.05, f=fraction, partner=partner, settings=settings, echo=echo)
    assert 0 <= errors['three_outcome'] <= errors['null_vs_not']


def test_window_depumping_for_a():
    assert window_depumping()[str(A)] == pytest.approx(2.8e-5, abs=1e-6, rel=0)


@pytest.mark.parametrize(
    'options',
    [
        {'missed_bright': -.01},
        {'dark_depumping': 1.01},
        {'pi_failure': np.nan},
        {'contrast': np.inf},
        {'fractions': (.8, .1, 0.)},
        {'fractions': (1., .1, -.1)},
        {'fractions': (1., 0.)},
        {'fractions': (np.nan, 0., 0.)},
    ],
)
def test_invalid_assumptions_raise(options):
    with pytest.raises(ValueError):
        Assumptions(**options)


@pytest.mark.parametrize('q', [-.01, 1.01, np.nan])
def test_invalid_probe_probability_raises(q):
    with pytest.raises(ValueError):
        exposure_for(q, 'bdx')


def test_invalid_prior_fraction_and_partner_raise():
    with pytest.raises(ValueError):
        posterior(beam_prior=-.01)
    with pytest.raises(ValueError):
        source_fraction_error(f=1.01)
    with pytest.raises(ValueError):
        sequence(.05, 'red', partner='invalid')


@pytest.mark.parametrize('q, echo', [(.5, False), (1., True)])
def test_unreachable_probe_probability_raises(q, echo):
    with pytest.raises(ValueError):
        exposure_for(q, 'red', partner='a', echo=echo)


def _reject_json_constant(value):
    pytest.fail(f'Invalid JSON constant: {value}')


def test_cli_writes_valid_json(tmp_path):
    path = tmp_path / 'report.json'
    main(['--json', str(path)])
    report = json.loads(path.read_text(encoding='utf-8'), parse_constant=_reject_json_constant)

    assert {'note', 'assumptions', 'benchmarks', 'controls', 'window_depumping'} <= report.keys()
    note = report['note'].lower()
    assert 'model prediction' in note
    assert 'not a measurement' in note
    expected = {'ideal': asdict(IDEAL), 'design_errors': asdict(DESIGN_ERRORS)}
    assert report['assumptions'] == json.loads(json.dumps(expected))
    assert isinstance(report['benchmarks'], list)
    assert report['benchmarks']
    assert {entry['errors'] for entry in report['benchmarks']} == {'ideal', 'design_errors'}
    for entry in report['benchmarks']:
        assert {'q', 'partner', 'errors', 'echo', 'posterior', 'fraction_error', 'confusion'} <= entry.keys()
        assert {'tag_probability', 'yield', 'red_given_dark_twice'} <= entry['posterior'].keys()
        assert 'false_attribution_per_trial' not in entry['posterior']
    assert isinstance(report['controls'], dict)
    assert report['window_depumping'][str(A)] == pytest.approx(2.8e-5, abs=1e-6, rel=0)
