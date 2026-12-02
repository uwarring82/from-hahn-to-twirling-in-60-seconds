"""Finite-field spectroscopy, calibration handling and reproducible population fits."""
import copy
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

import mg25_benchmark as benchmark
import mg25_levels as levels
import mg25_scattering as scattering

ROOT = Path(__file__).resolve().parent
RESEARCH = ROOT / 'research'


@pytest.fixture
def profile():
    return json.loads((RESEARCH / 'example-profile.json').read_text())


def test_zero_field_dipoles_and_branching():
    labels, w = scattering.component_weights('red', 0., 0.)
    assert np.allclose(w[scattering.B_STATE][0], 0., atol=1e-14)
    v = w[scattering.R_STATE][0]
    for i, label in enumerate(labels):
        expected = levels.decay_branching(levels.J_D1, 3, 3).get(label, 0)
        assert v[i] == pytest.approx(float(expected), abs=1e-14)
    labels, w = scattering.component_weights('bdx', 0., 0.)
    v = w[scattering.B_STATE][0]
    assert v.sum() == pytest.approx(1)
    assert v[labels.index(scattering.B_STATE)] == pytest.approx(1)


def test_coherent_intermediate_paths():
    # D2, b absorbing sigma-, final |2,+2>, pi emission. Compare against
    # zero-field signed 3j/6j amplitudes evaluated in the coupled basis.
    from math import sqrt
    labels, w = scattering.component_weights('bdx', 0., 0.)
    _, a, b, _ = scattering.D2
    gamma = levels.GAMMA_MHZ / 2
    # Products of signed absorption/emission amplitudes for F'=2 and 3.
    # Common F'=4 reference, with zero-field dipole and quadrupole intervals.
    terms = [(-sqrt(15)/54)/(7*a + .35*b + 1j*gamma),
             (-sqrt(15)/108)/(4*a + .8*b + 1j*gamma)]
    norm = (0.25/gamma)**2
    got = w[scattering.B_STATE][2, labels.index((2, 2))]
    assert got == pytest.approx(abs(sum(terms))**2/norm)
    assert not np.isclose(got, sum(abs(x)**2 for x in terms)/norm)


def test_finite_field_cycling_and_probability_conservation(profile):
    result = benchmark.run(profile)
    for beam in benchmark.BEAMS:
        for case in result['beams'][beam].values():
            for row in case.values():
                assert 0 <= row['to_other_F'] <= row['leave_initial'] + 1e-14
                assert row['leave_initial'] <= row['mean_photons'] + 1e-14
                assert sum(row['final_population'].values()) == pytest.approx(1.)
    b = result['beams']['bdx']
    assert b['pure']['b']['leave_initial'] == pytest.approx(0, abs=1e-14)
    assert b['pi_1pct']['b']['leave_initial'] > b['pi_1pct']['b']['to_other_F'] > 0
    assert result['beams']['red']['profile']['b']['mean_photons'] > 0
    assert b['pure']['b']['mean_photons'] == pytest.approx(.1)


def test_equal_exposure_and_fixed_pulse_controls(profile):
    profile['inputs']['red_reference_probability'] = benchmark.template('t')['inputs']['red_reference_probability']
    matched = benchmark.run(profile, .05)
    for beam, cases in matched['beams'].items():
        assert sum(row['mean_photons'] for row in cases['profile'].values())/2 == pytest.approx(.05)
        assert cases['pure']['b']['mean_photons'] != cases['profile']['b']['mean_photons']


def test_readout_bounds_and_sparse_experiments(profile):
    readout = profile['inputs']['bright_counts']['value']
    del readout['3,2']
    profile['inputs']['red_cycle_ms'].update(status='missing', value=None)
    out = benchmark.run(profile)
    row = out['beams']['red']['profile']['r']
    assert row['missing_readout'] == ['3,2']
    assert row['bright_bounds'][1]-row['bright_bounds'][0] == pytest.approx(row['final_population']['3,2'])
    assert out['five_se_forecast_prepared_r']['shots_per_beam'] is None
    readout['3,2'] = [990, 1000]
    forecast = benchmark.run(profile)['five_se_forecast_prepared_r']
    assert forecast['shots_per_beam'] > 0 and forecast['total_seconds'] is None


def test_audit_and_ensemble_ranges(profile):
    blank = benchmark.template('lab A')
    assert set(benchmark.audit(blank).values()) == {'missing'}
    with pytest.raises(ValueError, match='missing physics inputs'):
        benchmark.run(blank)
    variant = copy.deepcopy(profile)
    polar = variant['inputs']['bdx_polarisation']
    polar.update(value=[1., 0., 0.], status='measured', source='', uncertainty='')
    with pytest.raises(ValueError, match='uncertainty'):
        benchmark.audit(variant)
    polar.update(source='scan-7', uncertainty='joint fit, see scan-7')
    lo, hi = benchmark.scenario_ranges(benchmark.run(profile), [benchmark.run(variant)])['bdx']['b']['leave_initial']
    assert lo == 0 and hi > 0
    polar['value'] = [1., .01, 0.]
    with pytest.raises(ValueError, match='bdx_polarisation'):
        benchmark.run(variant)


def test_counts_recovery_and_identical_templates(tmp_path):
    path = RESEARCH / 'example-counts.csv'
    out = benchmark.fit_counts(path)['prepared-r']
    assert out['bdx_fraction'] == pytest.approx(.4)
    assert out['fraction_se'] > .10
    null = tmp_path / 'null.csv'
    null.write_text(path.read_text().replace('red,106', 'red,21'))
    assert benchmark.fit_counts(null)['prepared-r']['bdx_fraction'] is None


def test_cli_and_published_result(tmp_path):
    output = tmp_path / 'result.json'
    subprocess.run([sys.executable, str(ROOT/'mg25_benchmark.py'), str(RESEARCH/'example-profile.json'),
                    '--counts', str(RESEARCH/'example-counts.csv'), '--out', str(output)], check=True)
    actual = json.loads(output.read_text())
    published = json.loads((RESEARCH/'example-result.json').read_text())

    def compare(a, b):
        if isinstance(b, dict):
            assert set(a) == set(b)
            for k in b:
                compare(a[k], b[k])
        elif isinstance(b, list):
            assert len(a) == len(b)
            for x, y in zip(a, b):
                compare(x, y)
        elif isinstance(b, float):
            assert a == pytest.approx(b, rel=1e-8, abs=1e-14)
        else:
            assert a == b
    compare(actual, published)


def test_rate_photon_statistics_and_semigroup():
    # State 0 emits a photon at rate 2 and always decays to the dark state 1.
    rates = np.array([[0., 0.], [2., 0.]])
    pop, mean, any_event = scattering.propagate(rates, .7)
    np.testing.assert_allclose(pop[:, 0], [np.exp(-1.4), -np.expm1(-1.4)])
    assert mean[0] == pytest.approx(any_event[0])
    assert any_event[0] != pytest.approx(-np.expm1(-mean[0]))
    half, half_mean, _ = scattering.propagate(rates, .35)
    np.testing.assert_allclose(half @ half, pop)
    np.testing.assert_allclose(half_mean + half_mean @ half, mean)
    cycle = scattering.propagate(np.diag([2., 1.]), .05)
    assert cycle[1][0] == pytest.approx(.1)
    assert cycle[2][0] == pytest.approx(.095162582)
    np.testing.assert_allclose(cycle[0], np.eye(2))


def test_long_depumping_and_shot_forecasts(profile):
    profile['calibration_cycles_ms'] = dict(status='measured', source='cycle scan',
        uncertainty='0.1 ms', value={'bdx': [[1000, 8, 5]]})
    out = benchmark.run(profile, scan_scales=(0, 1, 1000, 10000))
    zero, short, long, longest = out['calibration_scan']['bdx']
    assert zero['p_any'] == 0 and zero['readouts']['direct']['shots_per_arm'] is None
    assert short['readouts']['direct']['shots_per_arm'] == pytest.approx(5.45e8, rel=.01)
    assert short['readouts']['shelved_ideal_swap']['shots_per_arm'] == pytest.approx(1.37e7, rel=.01)
    assert long['leave_initial'] == pytest.approx(.04495, rel=.002)
    assert long['to_other_F'] == pytest.approx(.0351, rel=.002)
    assert longest['to_other_F'] == pytest.approx(.29, rel=.03)
    budget = long['readouts']['direct']
    np.testing.assert_allclose(budget['seconds_per_arm'], np.array([.008, .005])*budget['shots_per_arm'])
    assert longest['readouts']['direct']['total_seconds'] is None
    profile['shelved_bright_counts'] = dict(status='measured', source='swap', uncertainty='counting', value={'3,3': [0, 10]})
    row = benchmark.run(profile)['calibration_scan']['bdx'][1]['readouts']['shelved_profile_response']
    assert row['shots_per_arm'] is None


def test_event_matching_differs_from_mean(profile):
    out = benchmark.run(profile, match_event=.05, scan_scales=())
    for cases in out['beams'].values():
        pair = list(cases['profile'].values())
        assert sum(r['p_any'] for r in pair)/2 == pytest.approx(.05)
        assert sum(r['mean_photons'] for r in pair)/2 > .05
    profile['inputs']['red_polarisation']['value'] = [1, 0, 0]
    with pytest.raises(ValueError, match='unreachable'):
        benchmark.run(profile, match_event=.5, scan_scales=())


def test_audit_sequence_and_rounded_fractions(profile):
    seq = benchmark.template('tagged', 'tagged_ix')['sequence']
    profile['sequence'] = seq
    del seq['inputs']['sequence_timing']
    flags = benchmark.audit(profile)
    assert flags['sequence.sequence_timing'] == flags['sequence.branch_transfer_errors'] == 'missing'
    seq['inputs']['probe_off_contrast'].update(value=[.8, .9], status='measured', source='fit', uncertainty='.02')
    flags = benchmark.audit(profile)
    assert flags['sequence.probe_off_contrast'] == 'measured'
    pol = profile['inputs']['bdx_polarisation']
    pol['value'] = [.987, .009, .0041]
    result = benchmark.run(profile)
    np.testing.assert_allclose(result['effective_polarisation']['bdx'], np.array(pol['value'])/1.0001)
    assert result['profile']['inputs']['bdx_polarisation']['value'] == pol['value']
    pol['source'] = ' '
    with pytest.raises(ValueError, match='source'):
        benchmark.audit(profile)


def test_linear_warnings_jeffreys_and_sensitivities(profile):
    profile['inputs']['bdx_reference_probability']['value'] = 1.
    assert benchmark.run(profile, solver='linear')['warnings']
    profile['inputs']['bright_counts']['value']['2,2'] = [0, 1000]
    profile['inputs']['bdx_reference_probability']['value'] = .2
    out = benchmark.run(profile)
    assert out['beams']['bdx']['profile']['r']['readout_se'] > 6e-4
    linear = benchmark.run(profile, solver='linear')
    assert linear['five_se_forecast_prepared_r']['shots_per_beam'] > 0
    base = out['beams']['bdx']['pi_1pct']['b']
    for key, unit, step in [('field_mT', 'per_mT', .002), ('bdx_detuning_MHz', 'per_MHz', .02)]:
        varied = copy.deepcopy(profile)
        varied['inputs'][key]['value'] += step
        increased = benchmark.run(varied)['beams']['bdx']['pi_1pct']['b']
        for observable in ('leave_initial', 'to_other_F'):
            slope = (increased[observable] - base[observable])/step
            assert base['sensitivity'][unit][observable] == pytest.approx(slope, rel=.005)


def test_hyperfine_override(profile):
    reference = benchmark.run(profile)['beams']['bdx']['pi_1pct']['b']
    profile['excited_hfs_MHz'] = dict(status='assumed', source='perturbation test', uncertainty='illustrative',
                                      value={'A_D1': -102., 'A_D2': -18., 'B_D2': 24.})
    changed = benchmark.run(profile)['beams']['bdx']['pi_1pct']['b']
    assert changed['to_other_F'] > reference['to_other_F'] * 1.1


def test_long_fluence_cli(tmp_path):
    output = tmp_path / 'long-scan.json'
    subprocess.run([sys.executable, str(ROOT/'mg25_benchmark.py'), str(RESEARCH/'example-profile.json'),
                    '--scan-scale', '1e5', '--out', str(output)], check=True)
    bdx, = json.loads(output.read_text())['calibration_scan']['bdx']
    assert bdx['reference_fluence'] == pytest.approx(20000.)
    # Independent implicit Radau integration of the population and count ODEs.
    assert bdx['to_other_F'] == pytest.approx(.820461534, abs=1e-8)
    assert bdx['mean_photons'] == pytest.approx(3543.280917, rel=1e-8)


def test_long_fluence_reward_and_conservation():
    # A slow irreversible 0→1 jump amid rapid elastic returns. At the final
    # dose the population has relaxed while photons continue to accumulate.
    jump = .0002
    rates = np.array([[.9, 0.], [jump, .025]])
    for dose in (14008., 20000., 1e7):
        pop, mean, any_event = scattering.propagate(rates, dose)
        transfer = -np.expm1(-dose*jump)
        np.testing.assert_allclose(pop, [[np.exp(-dose*jump), 0.], [transfer, 1.]], atol=2e-13)
        np.testing.assert_allclose(pop.sum(axis=0), 1., atol=1e-13, rtol=0)
        expected = .025*dose + (.9+jump-.025)*transfer/jump
        np.testing.assert_allclose(mean, [expected, .025*dose], rtol=2e-12)
        np.testing.assert_allclose(any_event, -np.expm1(-dose*rates.sum(axis=0)))


def test_d2_interval_record(profile):
    assert benchmark.template('spectroscopy')['d2_pi_interval_MHz']['status'] == 'missing'
    # Casimir interval E(3)-E(4) = -4 A - 4 B/5 for I=5/2, J=3/2.
    assert scattering.d2_pi_interval(0.) == pytest.approx(-4*(-19.29) - .8*22)
    prior = profile.pop('d2_pi_interval_MHz')
    legacy = benchmark.run(profile)['d2_interval_check']
    assert legacy['predicted_MHz'] == pytest.approx(53.273366)
    assert legacy['measured_minus_predicted_MHz'] is None
    profile['excited_hfs_MHz'] = dict(value={'A_D1': -102.87, 'A_D2': -18.74, 'B_D2': 24.54},
                                      status='assumed', source='Hao abstract, comparison only')
    profile['d2_pi_interval_MHz'] = dict(prior, value=50., status='measured', source='test scan',
                                         uncertainty='1 MHz, illustrative')
    assert benchmark.audit(profile)['d2_pi_interval_MHz'] == 'measured'
    fitted = benchmark.run(profile)['d2_interval_check']
    assert fitted['field_free_MHz'] == pytest.approx(55.328)
    assert fitted['predicted_MHz'] == pytest.approx(49.079156)
    assert fitted['measured_minus_predicted_MHz'] == pytest.approx(.920844)
