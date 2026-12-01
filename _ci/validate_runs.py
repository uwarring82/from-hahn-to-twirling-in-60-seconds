"""Validate saved Hahn & Twirl records, including relations across table columns."""
import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import ValidationError

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas/run-v1.json").read_bytes())


def check(condition, message):
    if not condition:
        raise ValueError(message)


def validate(run, validator, shared=False):
    validator.validate(run)
    if "results" in run:
        table = run["results"]
        rows = table["rows"]
        check(all(len(r) == len(table["columns"]) for r in rows), "A scan row has the wrong width")
        check(len({r[0] for r in rows}) == len(rows), "Repeated scan coordinate")
    if run["mode"] != "sampled":
        return
    config = run["sampling"]
    cycles, shots = config["cycles"], run["settings"]["shots"]
    check(shots >= 2 * cycles, "Insufficient shots for paired cycles")
    cal = config["calibration"]
    if cal:
        bins = cal["bins"]
        check(len({r[0] for r in bins}) == len(bins), "Repeated photon bin")
        check(all(sum(column) > 0 for column in list(zip(*bins))[1:]), "Empty prepared-state histogram")
        if shared:
            check("window_us" in cal and "reuse_terms" in cal, "Shared histogram needs window_us and reuse_terms")
    if "synthetic_data" not in run:
        return
    data = run["synthetic_data"]
    rows = [dict(zip(data["count_columns"], row)) for row in data["counts"]]
    waits = (100, 200, 400, 800)
    check(len(rows) == 4 * cycles, "Expected four count rows per cycle")
    check(len(data["reps"]) == config["repeats"], "Wrong number of repeat fits")
    for coordinate, values in [("wait_us", waits), ("slot", range(1, 5))]:
        expected = {(c, v) for c in range(1, cycles + 1) for v in values}
        check({(r["cycle"], r[coordinate]) for r in rows} == expected, f"Incomplete cycle/{coordinate} grid")
    for allocation, ramsey, tagged, expected in [
        ("n_plus_or_i", "ramsey_plus_bright", "tag_i_bright", shots // 2),
        ("n_minus_or_x", "ramsey_minus_bright", "tag_x_bright", shots - shots // 2),
    ]:
        for r in rows:
            n, a, b = r[allocation], r[ramsey], r[tagged]
            check(all(v == int(v) for v in (n, a, b)) and n > 0 and
                  0 <= a <= n and 0 <= b <= n, f"Invalid counts for {allocation}")
        for wait in waits:
            check(sum(r[allocation] for r in rows if r["wait_us"] == wait) == expected,
                  f"Shot budget for {allocation} at {wait} µs")
    for gain in ["ramsey_gain_mrad", "tagged_gain_mrad"]:
        for wait in waits:
            factors = {r[gain] for r in rows if r["wait_us"] == wait}
            check(len(factors) == 1 and 0 not in factors, f"Inconsistent {gain} at {wait} µs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path)
    args = parser.parse_args()
    Draft202012Validator.check_schema(SCHEMA)
    validator = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
    files = args.files or sorted((ROOT / "runs").glob("*.json"))
    for path in files:
        if path.resolve() == ROOT / "runs/catalog.json":
            continue
        try:
            validate(json.loads(path.read_bytes()), validator, shared=path.resolve().parent == ROOT / "runs")
        except (ValidationError, ValueError) as exc:
            raise SystemExit(f"{path}: {exc}") from exc
        print(f"Validated {path}")


if __name__ == "__main__":
    main()
