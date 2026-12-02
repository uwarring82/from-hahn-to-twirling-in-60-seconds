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
                assert row['leave_initial'] <= row['emission'] + 1e-14
                assert sum(row['final_population'].values()) == pytest.approx(1.)
    b = result['beams']['bdx']
    assert b['pure']['b']['leave_initial'] == pytest.approx(0, abs=1e-14)
    assert b['pi_1pct']['b']['leave_initial'] > b['pi_1pct']['b']['to_other_F'] > 0
    assert result['beams']['red']['profile']['b']['emission'] > 0
    assert b['pure']['b']['emission'] == pytest.approx(.1)


def test_equal_exposure_and_fixed_pulse_controls(profile):
    profile['inputs']['red_reference_probability'] = benchmark.template('t')['inputs']['red_reference_probability']
    matched = benchmark.run(profile, .05)
    for beam, cases in matched['beams'].items():
        assert sum(row['emission'] for row in cases['profile'].values())/2 == pytest.approx(.05)
        assert cases['pure']['b']['emission'] != cases['profile']['b']['emission']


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
