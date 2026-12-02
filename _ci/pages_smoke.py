"""Exercise archived runs through the built project Pages site and its worker."""
import argparse
import json
import math
import subprocess
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urljoin

from jsonschema import Draft202012Validator, FormatChecker
from playwright.sync_api import expect, sync_playwright

from validate_runs import validate
from check_research_links import check_research_links


REPO = Path(__file__).resolve().parents[1]
PROJECT = "from-hahn-to-twirling-in-60-seconds"


def downloaded_json(page, button):
    with page.expect_download() as download:
        page.locator(button).click()
    return json.loads(download.value.path().read_bytes())


def check_refit(full):
    with TemporaryDirectory() as root:
        path = Path(root) / "download.json"
        path.write_text(json.dumps(full))
        output = subprocess.check_output(["node", str(REPO / "refit-run.mjs"), str(path)], text=True)
    refit = json.loads(output)
    assert refit["seed"] == full["sampling"]["seed"]
    for key in ["difference_mrad", "lower_gain_mrad"]:
        assert math.isclose(refit[key], full["summary"][key], rel_tol=0, abs_tol=1e-8), key


def check_calibration(page, validator):
    # Artificial prepared-state histogram exercises the measured-input path.
    page.select_option("#s-repeats", "1")
    page.locator("#detector summary").click()
    page.select_option("#detector-mode", "measured")
    page.fill("#cal-source", "Artificial browser test")
    page.fill("#cal-threshold", "1")
    page.fill("#cal-bins", "photons,bright,dark\n0,2,98\n1,98,2")
    page.locator("#parameters button[type=submit]").click()
    expect(page.locator("#status")).to_contain_text("Run complete")
    page.click("#repo-save")
    expect(page.locator("#save-status")).to_contain_text("detection window")
    page.fill("#cal-window", "125")
    page.fill("#cal-terms", "CC0-1.0")
    page.locator("#parameters button[type=submit]").click()
    expect(page.locator("#status")).to_contain_text("Run complete")
    page.click("#repo-save")
    compact = json.loads(page.locator("#repo-json").input_value())
    validate(compact, validator, shared=True)
    assert compact["sampling"]["calibration"] == {
        "source": "Artificial browser test", "threshold": 1, "window_us": 125,
        "reuse_terms": "CC0-1.0", "bins": [[0, 2, 98], [1, 98, 2]],
    }
    page.click("#close-dialog")
    full = downloaded_json(page, "#json")
    validate(full, validator)
    assert full["sampling"] == compact["sampling"]
    check_refit(full)


def check_workbench(page, base):
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(base + "research/")
    assert page.locator("html").evaluate("(e) => e.scrollWidth") == 390, "Workbench overflows a phone viewport"
    expect(page.get_by_role("heading", name="Research workbench")).to_be_visible()
    for title in ("Theory", "Experiment", "Numerics"):
        expect(page.get_by_role("heading", name=title, exact=True)).to_be_visible()
    expect(page.locator("#status")).to_contain_text("Illustrative Mg-25 session")
    expect(page.locator("#calibrations tbody tr")).to_have_count(11)
    expect(page.locator("#constants")).to_contain_text("53.3 MHz")
    expect(page.locator("#scan tbody tr")).to_have_count(4)
    expect(page.locator("#sensitivity")).to_contain_text("/MHz")
    page.select_option("#beam", "red")
    page.select_option("#mix", "pure")
    expect(page.locator("#predictions tbody tr").first.locator("td").nth(2)).to_have_text("0%")
    modified = json.loads((REPO / "research/example-result.json").read_text())
    modified["profile"]["experiment"] = "Independent example"
    page.locator("#file").set_input_files({"name": "local.json", "mimeType": "application/json",
                                           "buffer": json.dumps(modified).encode()})
    expect(page.locator("#status")).to_contain_text("Independent example")
    # Check that every route resolves under the project prefix.
    for link in page.locator("main a[href]").all():
        href = link.get_attribute("href")
        if href.startswith("https:"):
            continue
        response = page.request.get(urljoin(page.url, href))
        assert response.ok, f"Workbench link failed: {href}"
    page.set_viewport_size({"width": 1280, "height": 800})


def check_site(page, base):
    check_workbench(page, base)
    runs = REPO / "runs"
    expected = sorted(p.name for p in runs.glob("*.json") if p.name != "catalog.json")
    catalog = page.request.get(base + "runs/catalog.json")
    assert catalog.ok, f"Could not fetch rendered catalogue: {catalog.status}"
    assert sorted(catalog.json()) == expected, "Rendered catalogue differs from source runs"

    guide = page.request.get(base + "run-format.html")
    assert guide.ok and "node refit-run.mjs" in guide.text(), "Could not read the built refit guide"
    schema = page.request.get(base + "schemas/run-v1.json")
    assert schema.ok, "Cannot retrieve the published run schema"
    validator = Draft202012Validator(schema.json(), format_checker=FormatChecker())
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    for filename in ["reference-sweep.json", "synthetic-projection-budget.json"]:
        stored = json.loads((runs / filename).read_bytes())
        validate(stored, validator)
        page.goto(base + "simulator.html?run=" + filename)
        expect(page.locator("#status")).to_contain_text("Opened " + stored["name"], timeout=60000)
        expect(page.locator("#archive-items button")).to_have_count(len(expected))
        expect(page.locator("#replay-models")).to_contain_text(stored["model_revision"][:7])
        assert downloaded_json(page, "#source-json") == stored, "Original archive changed on replay"
        if stored["mode"] == "sampled":
            expect(page.locator("#plot-kind")).to_contain_text(f"seed {stored['sampling']['seed']}")
            full = downloaded_json(page, "#json")
            assert full["data_kind"] == "synthetic"
            assert full["sampling"]["seed"] == stored["sampling"]["seed"]
            assert full["synthetic_data"]["counts"]
            assert len(full["synthetic_data"]["reps"]) == stored["sampling"]["repeats"]
            validate(full, validator)
            check_refit(full)
            check_calibration(page, validator)
    assert not errors, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Jekyll output directory")
    parser.add_argument("--chromium", help="use a locally installed Chromium executable")
    args = parser.parse_args()
    check_research_links(args.site)
    with TemporaryDirectory() as root:
        # The server root has no lab assets. An accidental absolute URL must fail here.
        (Path(root) / PROJECT).symlink_to(args.site.resolve(strict=True), target_is_directory=True)
        handler = partial(SimpleHTTPRequestHandler, directory=root)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with sync_playwright() as pw:
                    browser = pw.chromium.launch(executable_path=args.chromium)
                    try:
                        check_site(browser.new_page(), f"http://127.0.0.1:{server.server_port}/{PROJECT}/")
                    finally:
                        browser.close()
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
