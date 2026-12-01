"""Validate CFF 1.2 and check agreement with the project's CodeMeta record."""
import argparse
import ast
import json
from pathlib import Path

import yaml
from jsonschema import FormatChecker, validate

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("cff_schema", type=Path, help="official CFF 1.2.0 schema.json")
args = parser.parse_args()
cff = yaml.safe_load((ROOT / "CITATION.cff").read_text())
meta = json.loads((ROOT / "codemeta.json").read_bytes())
validate(cff, json.loads(args.cff_schema.read_bytes()), format_checker=FormatChecker())

# Read the declared software version without installing the numerical model's dependencies.
module = ast.parse((ROOT / "echo_twirl.py").read_text())
version = next(ast.literal_eval(s.value) for s in module.body if isinstance(s, ast.Assign)
               and any(isinstance(t, ast.Name) and t.id == "__version__" for t in s.targets))
assert cff["version"] == meta["version"] == version, "Release version mismatch"
assert cff["title"] == meta["name"] and cff["repository-code"] == meta["codeRepository"]
assert cff["url"] == meta["url"] and meta["@type"] == "SoftwareSourceCode"
assert set(cff["license"]) == {url.rsplit("/", 1)[-1] for url in meta["license"]}
assert [(a["given-names"], a["family-names"]) for a in cff["authors"]] == [
    (a["givenName"], a["familyName"]) for a in meta["author"]]
assert {"Python", "JavaScript"} <= {lang["name"] for lang in meta["programmingLanguage"]}
print(f"Validated citation and CodeMeta consistency for {version}")
