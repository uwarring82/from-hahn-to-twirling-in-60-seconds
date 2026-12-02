"""Run the magnesium scattering benchmark or audit an experiment's calibrations."""
import argparse
import csv
import json
import math
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
from scipy.optimize import brentq

from mg25_scattering import B_STATE, R_STATE, component_weights, d2_pi_interval, propagate, transition_rates

MODEL = 'mg25-population-dynamics/v2'
FIELDS = ['field_mT', 'bright_counts'] + [
    beam + '_' + key for beam in ('bdx', 'red')
    for key in ('polarisation', 'detuning_MHz', 'reference_probability', 'cycle_ms')]
BEAMS = ('bdx', 'red')


# Each sequence calibration can hold a scalar, a fit table or a dataset reference.
SEQUENCE_FIELDS = {
    'hahn': ('probe_off_contrast', 'microwave_pulse_areas', 'analysis_phases',
             'ac_stark_phase_by_half', 'sequence_timing'),
    'tagged_ix': ('probe_off_contrast', 'microwave_pulse_areas', 'analysis_phases',
                  'ac_stark_phase_by_half', 'sequence_timing', 'branch_transfer_errors',
                  'branch_counts_and_timestamps'),
}


def empty_record():
    return dict(status='missing', value=None, source='', uncertainty='')


def template(experiment, sequence=None):
    profile = {'format': 'mg25-calibration/v1', 'experiment': experiment,
               'inputs': {key: empty_record() for key in FIELDS},
               'd2_pi_interval_MHz': empty_record()}
    if sequence:
        profile['sequence'] = {'kind': sequence, 'inputs': {
            key: empty_record() for key in SEQUENCE_FIELDS[sequence]}}
    return profile


def numeric(x):
    return type(x) in (float, int) and math.isfinite(x)


def counts(pair):
    return (isinstance(pair, list) and len(pair) == 2 and all(type(x) is int for x in pair)
            and 0 <= pair[0] <= pair[1] and pair[1] > 0)


def audit(profile):
    if not isinstance(profile, dict) or profile.get('format') != 'mg25-calibration/v1':
        raise ValueError('expected mg25-calibration/v1')
    if not isinstance(profile.get('experiment'), str) or not profile['experiment'].strip():
        raise ValueError('supply an experiment/session identifier')
    inputs = profile.get('inputs')
    if not isinstance(inputs, dict) or set(inputs) != set(FIELDS):
        raise ValueError('input fields must match the template: ' + ', '.join(FIELDS))
    records = dict(inputs)
    if 'sequence' in profile:
        seq = profile['sequence']
        if not isinstance(seq, dict) or seq.get('kind') not in SEQUENCE_FIELDS:
            raise ValueError('sequence kind must be hahn or tagged_ix')
        fields = SEQUENCE_FIELDS[seq['kind']]
        entries = seq.get('inputs', {})
        if not isinstance(entries, dict) or set(entries) - set(fields):
            raise ValueError('unknown sequence calibration field')
        records.update({'sequence.' + key: entries.get(key, empty_record()) for key in fields})
    for key in ('excited_hfs_MHz', 'd2_pi_interval_MHz', 'shelved_bright_counts', 'calibration_cycles_ms'):
        if key in profile:
            records[key] = profile[key]
    for key, entry in records.items():
        if not isinstance(entry, dict) or entry.get('status') not in ('missing', 'assumed', 'measured'):
            raise ValueError(f'{key}: use missing, assumed or measured')
        value = entry.get('value')
        if entry['status'] == 'missing':
            if value is not None:
                raise ValueError(f'{key}: set missing values to null')
            continue
        if not isinstance(entry.get('source'), str) or not entry['source'].strip():
            raise ValueError(f'{key}: record a source for the value and uncertainty for a measurement')
        if entry['status'] == 'measured' and not (isinstance(entry.get('uncertainty'), str) and entry['uncertainty'].strip()):
            raise ValueError(f'{key}: record measurement uncertainty')
        if key.endswith('_polarisation'):
            valid = (isinstance(value, list) and len(value) == 3 and
                     all(numeric(x) and 0 <= x <= 1 for x in value) and
                     abs(sum(value) - 1) <= 5e-4)
            if not valid:
                total = sum(value) if isinstance(value, list) and all(numeric(x) for x in value) else None
                raise ValueError(f'{key}: need three fractions in [0,1] with sum within 0.0005 of one; got sum {total}')
        elif key in ('bright_counts', 'shelved_bright_counts'):
            states = {f'{f},{m}' for f in (2, 3) for m in range(-f, f+1)}
            valid = isinstance(value, dict) and set(value) <= states and all(counts(x) for x in value.values())
        elif key == 'calibration_cycles_ms':
            valid = isinstance(value, dict) and set(value) <= set(BEAMS)
            if valid:
                for settings in value.values():
                    if not isinstance(settings, list) or not all(isinstance(row, list) and len(row) == 3 and
                            all(numeric(x) for x in row) and row[0] >= 0 and min(row[1:]) > 0 for row in settings):
                        valid = False
                        break
                    if len({row[0] for row in settings}) != len(settings):
                        valid = False
                        break
        elif key == 'excited_hfs_MHz':
            valid = isinstance(value, dict) and set(value) == {'A_D1', 'A_D2', 'B_D2'} and all(numeric(x) for x in value.values())
        elif key.startswith('sequence.'):
            valid = numeric(value) or isinstance(value, (str, list, dict)) and bool(value)
        elif key.endswith('_reference_probability'):
            valid = numeric(value) and 0 <= value <= 1
        elif key.endswith('_cycle_ms'):
            valid = numeric(value) and value > 0
        elif key == 'field_mT':
            valid = numeric(value) and value >= 0
        else:
            valid = numeric(value)
        if not valid:
            raise ValueError(f'{key}: invalid value {value!r}')
    return {k: record['status'] for k, record in records.items()}


def jeffreys_variance(k, n):
    return (k + .5)*(n - k + .5)/((n + 1)**2 * (n + 2))


def read_bright(labels, final, readout):
    missing, bright, variance = [], 0., 0.
    unknown_weight = 0.
    for (f, m), p in zip(labels, final):
        key = f'{f},{m}'
        if p <= 0:
            continue
        if key not in readout:
            missing.append(key)
            unknown_weight += p
            continue
        k, n = readout[key]
        bright += p * k/n
        variance += p*p * jeffreys_variance(k, n)
    return dict(bright_bounds=[min(1., bright), min(1., bright + unknown_weight)], missing_readout=missing,
                readout_se=None if missing else math.sqrt(variance))


def losses(labels, final, initial):
    return dict(leave_initial=float(sum(p for s, p in zip(labels, final) if s != initial)),
                to_other_F=float(sum(p for (f, _), p in zip(labels, final) if f != initial[0])))


def population_row(labels, evolution, initial, readout, solver):
    populations, mean, any_event = evolution
    k = labels.index(initial)
    final = populations[:, k]
    if final.min() < -1e-12 or (solver == 'linear' and mean[k] > 1):
        raise ValueError('linear fluence outside its probability range; use --solver rate')
    final = np.maximum(0., final)
    return dict(mean_photons=float(mean[k]), p_any=float(any_event[k]),
                final_population={f'{f},{m}': float(p) for (f, m), p in zip(labels, final) if p > 0},
                **losses(labels, final, initial), **read_bright(labels, final, readout))


def fit_counts(path):
    """Invert an independent two-source, bright-count calibration at each setting."""
    groups = {}
    with Path(path).open(newline='', encoding='utf-8-sig') as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ['setting', 'source', 'bright', 'shots']:
            raise ValueError('counts header must be setting,source,bright,shots')
        for row in reader:
            setting, name = row['setting'], row['source']
            if not setting or name not in ('off', 'bdx', 'red', 'blind'):
                raise ValueError('counts require a setting and off/bdx/red/blind source')
            pair = [int(row['bright']), int(row['shots'])]
            if not counts(pair) or name in groups.setdefault(setting, {}):
                raise ValueError(f'{setting}/{name}: invalid or duplicate counts')
            groups[setting][name] = pair
    if not groups:
        raise ValueError('empty counts file')
    estimates = {}
    for setting, data in groups.items():
        if set(data) != {'off', 'bdx', 'red', 'blind'}:
            raise ValueError(f'{setting}: supply off, bdx, red and blind counts')
        p = {s: k/n for s, (k, n) in data.items()}
        # Jeffreys beta variance avoids a spurious zero error for 0/n or n/n.
        # The point estimates above still use observed frequencies.
        var = {s: jeffreys_variance(k, n) for s, (k, n) in data.items()}
        gap = p['bdx'] - p['red']
        gap_se = math.sqrt(var['bdx'] + var['red'])
        estimates[setting] = out = dict(counts=data, probe_off_bright=p['off'], contrast=gap,
                                         contrast_se=gap_se, bdx_fraction=None, fraction_se=None)
        if gap == 0:
            out['status'] = 'identical fluorescence templates'
            continue
        f = (p['blind'] - p['red']) / gap
        out.update(bdx_fraction=f, fraction_se=math.sqrt(var['blind'] + f*f*var['bdx']
                                                         + (1-f)**2*var['red']) / abs(gap),
                   status='weak template separation' if abs(gap) <= 2*gap_se else
                          'outside mixture range' if not 0 <= f <= 1 else 'resolved')
    return estimates


def matched_dose(labels, rates, target, observable, solver):
    indices = [labels.index(s) for s in (B_STATE, R_STATE)]
    hazards = rates.sum(axis=0)[indices]
    if target == 0:
        return 0.
    if observable == 'event' and target >= np.count_nonzero(hazards)/2:
        raise ValueError('event matching target is unreachable for these prepared states')

    def residual(dose):
        if observable == 'event':
            value = -np.expm1(-dose * hazards)
        else:
            value = propagate(rates, dose, solver)[1][indices]
        return value.mean() - target

    hi = 1.
    while residual(hi) < 0:
        hi *= 2
        if hi > 1e10:
            raise ValueError('cannot bracket the matched exposure at finite fluence')
    return brentq(residual, 0., hi, xtol=1e-14)


def forecast(a, b, cycle_a, cycle_b):
    """Equal independent repeats in each arm, conditional on known response."""
    out = dict(shots_per_arm=None, seconds_per_arm=None, total_seconds=None)
    if a is None or b is None or a == b:
        return out
    n = max(1, math.ceil(25*(a*(1-a) + b*(1-b)) / (a-b)**2))
    out['shots_per_arm'] = n
    if cycle_a is not None and cycle_b is not None:
        out['seconds_per_arm'] = [n*cycle_a/1000, n*cycle_b/1000]
        out['total_seconds'] = sum(out['seconds_per_arm'])
    return out


def known_bright(row):
    return None if row['missing_readout'] else row['bright_bounds'][0]


def calibration_scan(beam, labels, rates, dose, scales, profile):
    """Probe-on vs off, same prepared state and readout in each pair."""
    v = profile['inputs']
    readout = v['bright_counts']['value'] or {}
    initial = B_STATE if beam == 'bdx' else R_STATE
    k = labels.index(initial)
    off = np.eye(len(labels))[:, k]
    mappings = {'direct': readout}
    if beam == 'bdx':
        # Ideal microwave pi pulse swaps b and r. Other F=2 states still read dark.
        if 'shelved_bright_counts' in profile:
            mappings['shelved_profile_response'] = profile['shelved_bright_counts']['value'] or {}
        else:
            swap = {'3,3': '2,2', '2,2': '3,3'}
            mappings['shelved_ideal_swap'] = {key: readout[swap.get(key, key)] for key in
                                              (f'{f},{m}' for f, m in labels) if swap.get(key, key) in readout}
    timings = profile.get('calibration_cycles_ms', {}).get('value') or {}
    cycles = {scale: (on, off) for scale, on, off in timings.get(beam, [])}
    rows = []
    for scale in scales:
        actual = dose*scale
        population, mean, any_event = propagate(rates, actual)
        final = population[:, k]
        row = dict(fluence_scale=scale, reference_fluence=actual, mean_photons=float(mean[k]),
                   p_any=float(any_event[k]), **losses(labels, final, initial), readouts={})
        for name, response in mappings.items():
            a = known_bright(read_bright(labels, final, response))
            b = known_bright(read_bright(labels, off, response))
            # The profile cycle time was measured at the unscaled pulse only.
            cycle = v[beam+'_cycle_ms']['value'] if scale == 1 else None
            row['readouts'][name] = dict(bright_on=a, bright_off=b,
                                         **forecast(a, b, *cycles.get(scale, (cycle, cycle))))
        rows.append(row)
    return rows


def run(profile, match_emission=None, solver='rate', match_event=None, scan_scales=(1., 1000.)):
    states = audit(profile)
    v = {k: rec['value'] for k, rec in profile['inputs'].items()}
    required = [k for k in FIELDS if k != 'bright_counts' and not k.endswith('_cycle_ms')]
    matched = match_event if match_event is not None else match_emission
    if matched is not None:
        if match_emission is not None and match_event is not None:
            raise ValueError('choose one exposure matching observable')
        if not numeric(matched) or not 0 <= matched <= .5:
            raise ValueError('use a matched target between 0 and 0.5')
        required = [k for k in required if not k.endswith('_reference_probability')]
    if not all(numeric(x) and x >= 0 for x in scan_scales):
        raise ValueError('calibration scan scales must be finite and nonnegative')
    missing = [k for k in required if states[k] == 'missing']
    if missing:
        raise ValueError('missing physics inputs: ' + ', '.join(missing))
    hyperfine = profile.get('excited_hfs_MHz', {}).get('value')
    output = dict(format='mg25-populations/v2', model=MODEL, solver=solver, profile=profile,
                  calibration=states, beams={}, matched_mean_emission=match_emission,
                  matched_event_probability=match_event, reference_fluences={}, effective_polarisation={},
                  calibration_scan={}, warnings=[], sensitivity_steps={'field_mT': .001, 'detuning_MHz': .01})
    field = v['field_mT']
    predicted = d2_pi_interval(field, hyperfine)
    interval = profile.get('d2_pi_interval_MHz', {})
    output['d2_interval_check'] = dict(field_mT=field, predicted_MHz=predicted,
        field_free_MHz=d2_pi_interval(0., hyperfine),
        measured_minus_predicted_MHz=interval['value'] - predicted if interval.get('status') == 'measured' else None)
    for beam in BEAMS:
        delta = v[beam+'_detuning_MHz']
        labels, channels = component_weights(beam, field, delta, hyperfine)
        raw = np.array(v[beam+'_polarisation'])
        effective = raw / raw.sum()
        output['effective_polarisation'][beam] = effective.tolist()
        cases = {'profile': effective, 'pure': [1, 0, 0], 'pi_1pct': [.99, .01, 0], 'minus_1pct': [.99, 0, .01]}
        rates = transition_rates(labels, channels, effective)
        dose = v[beam+'_reference_probability']
        if matched is not None:
            dose = matched_dose(labels, rates, matched, 'event' if match_event is not None else 'mean', solver)
        output['reference_fluences'][beam] = dose
        # The detuning is relative to the field-shifted reference throughout.
        b_lo, b_hi = max(0., field-.001), field+.001
        shifts = {'per_mT': (b_hi-b_lo, (b_lo, delta), (b_hi, delta)),
                  'per_MHz': (.02, (field, delta-.01), (field, delta+.01))}
        neighbours = {key: (step, component_weights(beam, *lo, hyperfine)[1],
                            component_weights(beam, *hi, hyperfine)[1])
                      for key, (step, lo, hi) in shifts.items()}
        cases_out = {}
        for case, fractions in cases.items():
            evolution = propagate(transition_rates(labels, channels, fractions), dose, solver)
            rows = {name: population_row(labels, evolution, initial, v['bright_counts'] or {}, solver)
                    for name, initial in [('b', B_STATE), ('r', R_STATE)]}
            if solver == 'linear' and any(r['mean_photons'] > .2 for r in rows.values()):
                output['warnings'].append(f'{beam}/{case}: linear mean exceeds 0.2; use the rate solver')
            for name, (step, lo, hi) in neighbours.items():
                low = propagate(transition_rates(labels, lo, fractions), dose, solver)[0]
                high = propagate(transition_rates(labels, hi, fractions), dose, solver)[0]
                for state, initial in [('b', B_STATE), ('r', R_STATE)]:
                    k = labels.index(initial)
                    rows[state].setdefault('sensitivity', {})[name] = losses(labels, (high[:, k]-low[:, k])/step, initial)
            cases_out[case] = rows
        output['beams'][beam] = cases_out
        output['calibration_scan'][beam] = calibration_scan(beam, labels, rates, dose, scan_scales, profile)
    red = known_bright(output['beams']['red']['profile']['r'])
    blue = known_bright(output['beams']['bdx']['profile']['r'])
    budget = forecast(red, blue, v['red_cycle_ms'], v['bdx_cycle_ms'])
    output['five_se_forecast_prepared_r'] = dict(shots_per_beam=budget['shots_per_arm'], total_seconds=budget['total_seconds'])
    return output


def scenario_ranges(base, alternatives):
    """Extrema of supplied profiles at their own polarisation and exposure."""
    out = {}
    for beam in BEAMS:
        out[beam] = {}
        for state in ('b', 'r'):
            rows = [r['beams'][beam]['profile'][state] for r in [base, *alternatives]]
            out[beam][state] = {key: [min(row[key] for row in rows), max(row[key] for row in rows)]
                                for key in ('mean_photons', 'p_any', 'leave_initial', 'to_other_F')}
            out[beam][state]['bright_bounds'] = [min(row['bright_bounds'][0] for row in rows),
                                                 max(row['bright_bounds'][1] for row in rows)]
    return out


def save(data, path):
    encoded = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    if path is None:
        sys.stdout.write(encoded)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile('w', encoding='utf8', dir=path.parent, delete=False) as f:
        f.write(encoded)
    Path(f.name).replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('profile', nargs='?', type=Path)
    source.add_argument('--template', metavar='EXPERIMENT')
    parser.add_argument('--audit', action='store_true', help='list measured, assumed and missing inputs')
    parser.add_argument('--counts', type=Path, help='independent off/pure/blind counts CSV')
    parser.add_argument('--sequence', choices=SEQUENCE_FIELDS, help='include the indicated sequence calibrations in a new template')
    parser.add_argument('--solver', choices=('rate', 'linear'), help='rate equations (default) or first-order populations')
    parser.add_argument('--scan-scale', action='append', type=float, help='scale profile fluence for a depumping scan; repeat for each duration (defaults: 1 and 1000)')
    matching = parser.add_mutually_exclusive_group()
    matching.add_argument('--match-event', type=float, metavar='P', help='match probability of at least one photon for an equal b/r mixture')
    matching.add_argument('--match-emission', type=float, metavar='P',
                        help='scale each beam in the model to mean emission P for equal b/r populations')
    parser.add_argument('--alternative', type=Path, action='append', default=[],
                        help='repeat with a jointly varied calibration profile and report the extrema')
    parser.add_argument('--out', type=Path, help='write JSON (default: stdout)')
    args = parser.parse_args()
    try:
        if args.out and args.out.resolve() in {p.resolve() for p in [args.profile, args.counts, *args.alternative] if p}:
            raise ValueError('output must differ from the input files')
        if args.audit and (not args.profile or args.counts or args.alternative):
            raise ValueError('--audit takes one calibration profile')
        run_options = (args.match_emission, args.match_event, args.solver, args.scan_scale)
        if any(o is not None for o in run_options) and (not args.profile or args.audit):
            raise ValueError('solver, exposure and scan options require a model run')
        if args.sequence and not args.template:
            raise ValueError('--sequence is used with --template')
        options = dict(match_emission=args.match_emission, match_event=args.match_event,
                       solver=args.solver or 'rate', scan_scales=args.scan_scale or (1., 1000.))
        if args.alternative and not args.profile:
            raise ValueError('--alternative requires a reference profile')
        if args.template is not None:
            if args.counts or not args.template.strip():
                raise ValueError('--template needs a session ID and takes no counts')
            result = template(args.template, args.sequence)
        elif args.profile:
            profile = json.loads(args.profile.read_text(encoding='utf8'))
            result = audit(profile) if args.audit else run(profile, **options)
            if args.alternative:
                alternatives = [run(json.loads(p.read_text(encoding='utf8')), **options) for p in args.alternative]
                result['alternative_profiles'] = [r['profile'] for r in alternatives]
                result['scenario_ranges'] = scenario_ranges(result, alternatives)
        elif args.counts:
            result = {'format': 'mg25-count-fit/v1'}
        else:
            raise ValueError('supply a profile, --counts CSV or --template EXPERIMENT')
        if args.counts:
            result['mixture_by_setting'] = fit_counts(args.counts)
        save(result, args.out)
    except (OSError, ValueError, TypeError) as err:
        parser.exit(2, f'{parser.prog}: {err}\n')


if __name__ == '__main__':
    main()
