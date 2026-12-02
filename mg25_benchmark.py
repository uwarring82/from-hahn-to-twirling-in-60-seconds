"""Run the magnesium scattering benchmark or audit an experiment's calibrations."""
import argparse
import csv
import json
import math
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from mg25_scattering import B_STATE, R_STATE, component_weights

MODEL = 'mg25-weak-probe/v1'
FIELDS = ['field_mT', 'bright_counts'] + [
    beam + '_' + key for beam in ('bdx', 'red')
    for key in ('polarisation', 'detuning_MHz', 'reference_probability', 'cycle_ms')]
BEAMS = ('bdx', 'red')


def template(experiment):
    return {'format': 'mg25-calibration/v1', 'experiment': experiment,
            'inputs': {key: dict(status='missing', value=None, source='', uncertainty='')
                       for key in FIELDS}}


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
    for key, entry in inputs.items():
        if not isinstance(entry, dict) or entry.get('status') not in ('missing', 'assumed', 'measured'):
            raise ValueError(f'{key}: use missing, assumed or measured')
        value = entry.get('value')
        if entry['status'] == 'missing':
            if value is not None:
                raise ValueError(f'{key}: set missing values to null')
            continue
        if entry['status'] == 'measured' and not all(isinstance(entry.get(k), str) and entry[k].strip()
                                                      for k in ('source', 'uncertainty')):
            raise ValueError(f'{key}: record measurement source and uncertainty')
        if key.endswith('_polarisation'):
            valid = (isinstance(value, list) and len(value) == 3 and
                     all(numeric(x) and 0 <= x <= 1 for x in value) and
                     abs(sum(value) - 1) < 1e-10)
        elif key == 'bright_counts':
            states = {f'{f},{m}' for f in (2, 3) for m in range(-f, f+1)}
            valid = isinstance(value, dict) and set(value) <= states and all(counts(x) for x in value.values())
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
    return {k: inputs[k]['status'] for k in FIELDS}


def population_row(labels, channel, initial, fractions, dose, readout):
    jumps = dose * (np.asarray(fractions) @ channel)
    emitted = float(jumps.sum())
    if emitted > 1:
        raise ValueError('exposure gives emission probability above one in the single-scattering model')
    final = jumps.copy()
    initial_index = labels.index(initial)
    final[initial_index] += 1 - emitted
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
        efficiency = k / n
        bright += p * efficiency
        variance += p*p * efficiency*(1-efficiency)/n
    return dict(emission=emitted, leave_initial=float(sum(jumps[k] for k in range(len(jumps)) if k != initial_index)),
                final_population={f'{f},{m}': float(p) for (f, m), p in zip(labels, final) if p > 0},
                to_other_F=float(sum(p for (f, _), p in zip(labels, jumps) if f != initial[0])),
                bright_bounds=[bright, bright + unknown_weight], missing_readout=missing,
                readout_se=None if missing else math.sqrt(variance))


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
        var = {s: (k + .5)*(n - k + .5)/((n + 1)**2 * (n + 2)) for s, (k, n) in data.items()}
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


def run(profile, match_emission=None):
    states = audit(profile)
    v = {k: rec['value'] for k, rec in profile['inputs'].items()}
    required = [k for k in FIELDS if k != 'bright_counts' and not k.endswith('_cycle_ms')]
    if match_emission is not None:
        if not numeric(match_emission) or not 0 <= match_emission <= 0.5:
            raise ValueError('use a matched emission probability between 0 and 0.5')
        required = [k for k in required if not k.endswith('_reference_probability')]
    missing = [k for k in required if states[k] == 'missing']
    if missing:
        raise ValueError('missing physics inputs: ' + ', '.join(missing))
    output = dict(format='mg25-populations/v1', model=MODEL, profile=profile, calibration=states, beams={},
                  matched_mean_emission=match_emission, reference_probabilities={})
    for beam in BEAMS:
        labels, channels = component_weights(beam, v['field_mT'], v[beam+'_detuning_MHz'])
        cases = {'profile': v[beam+'_polarisation'], 'pure': [1, 0, 0],
                 'pi_1pct': [.99, .01, 0], 'minus_1pct': [.99, 0, .01]}
        dose = v[beam+'_reference_probability']
        if match_emission is not None:
            weights = np.array(cases['profile'])
            mean_emission = sum(float((weights @ channels[s]).sum()) for s in (B_STATE, R_STATE)) / 2
            if mean_emission <= 0:
                raise ValueError(f'{beam}: zero response on matching preparation')
            dose = match_emission / mean_emission
        output['reference_probabilities'][beam] = dose
        simulations = {}
        for case, fractions in cases.items():
            simulations[case] = {
                name: population_row(labels, channels[state], state, fractions,
                                     dose, v['bright_counts'] or {})
                for name, state in [('b', B_STATE), ('r', R_STATE)]}
        output['beams'][beam] = simulations
    red = output['beams']['red']['profile']['r']
    blue = output['beams']['bdx']['profile']['r']
    forecast = dict(shots_per_beam=None, total_seconds=None)
    if not (red['missing_readout'] or blue['missing_readout']):
        a, b = red['bright_bounds'][0], blue['bright_bounds'][0]
        if a != b:
            n = max(1, math.ceil(25*(a*(1-a) + b*(1-b)) / (a-b)**2))
            forecast['shots_per_beam'] = n
            if all(v[k+'_cycle_ms'] is not None for k in BEAMS):
                forecast['total_seconds'] = n*(v['red_cycle_ms'] + v['bdx_cycle_ms'])/1000
    output['five_se_forecast_prepared_r'] = forecast
    return output


def scenario_ranges(base, alternatives):
    """Extrema of supplied profiles at their own polarisation and exposure."""
    out = {}
    for beam in BEAMS:
        out[beam] = {}
        for state in ('b', 'r'):
            rows = [r['beams'][beam]['profile'][state] for r in [base, *alternatives]]
            out[beam][state] = {key: [min(row[key] for row in rows), max(row[key] for row in rows)]
                                for key in ('emission', 'leave_initial', 'to_other_F')}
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
    parser.add_argument('--match-emission', type=float, metavar='P',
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
        if args.match_emission is not None and (not args.profile or args.audit):
            raise ValueError('--match-emission requires a model run')
        if args.alternative and not args.profile:
            raise ValueError('--alternative requires a reference profile')
        if args.template is not None:
            if args.counts or not args.template.strip():
                raise ValueError('--template needs a session ID and takes no counts')
            result = template(args.template)
        elif args.profile:
            profile = json.loads(args.profile.read_text(encoding='utf8'))
            result = audit(profile) if args.audit else run(profile, args.match_emission)
            if args.alternative:
                alternatives = [run(json.loads(p.read_text(encoding='utf8')), args.match_emission) for p in args.alternative]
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
