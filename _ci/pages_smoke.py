"""Exercise the first experiment, replay and worker on the built Pages site."""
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


def check_first_experiment(page, base):
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(base + "simulator.html")
    expect(page.locator("#experiment")).to_be_visible()
    expect(page).to_have_title("Where did the spin signal go? · Hahn & Twirl")
    expect(page.locator("#observation")).to_contain_text("Predict first")
    probe = page.locator("#probe-index")
    sort = page.locator("#sort-branches")
    frequency = page.locator("#probe-frequency")
    jitter = page.locator("#toggle-jitter")
    readout = page.locator("#probe-title")
    for selector in ("#question", "#spin", "#sort-branches", "#positions"):
        expect(page.locator(selector)).to_be_in_viewport(ratio=0.95)
    page.keyboard.press("Tab")
    expect(page.locator(".skip")).to_be_focused()
    page.keyboard.press("Enter")
    expect(readout).to_be_focused()
    expect(page.locator("#view")).to_have_value("contrast")
    expect(probe).to_have_value("50")
    expect(frequency).to_contain_text("1.25 kHz")
    expect(page.locator("#probe-pooled")).to_contain_text("0.0025")
    expect(page.locator("#probe-echo")).to_contain_text("0.9493")
    expect(page.locator("#component-noise")).to_contain_text("0.02236 for X and 0.00757 for Y")
    expect(sort).not_to_be_checked()
    expect(page.locator("#probe-i")).to_be_hidden()
    expect(page.locator("#probe-x")).to_be_hidden()
    sort.press("Space")
    expect(page.locator("#probe-i")).to_be_visible()
    expect(page.locator("#probe-i")).to_contain_text("+0.9425")
    expect(page.locator("#probe-x")).to_be_visible()
    expect(page.locator("#probe-x")).to_contain_text("−0.9394")
    for width in (390, 320):
        page.set_viewport_size({"width": width, "height": 844})
        assert page.locator("html").evaluate("e => e.scrollWidth") == width, f"Lab overflows {width}px"
    # Enlarging text must leave the last column reachable, even inside a clipped panel.
    page.evaluate("document.documentElement.style.fontSize = '200%'")
    table = page.get_by_role("region", name="Spin readout at the selected detuning")
    table.evaluate("el => el.scrollLeft = el.scrollWidth")
    right = page.locator("#probe-pooled td").last.evaluate("el => el.getBoundingClientRect().right")
    assert right <= 320, "The contrast column is clipped with enlarged text"
    page.evaluate("document.documentElement.style.fontSize = ''")
    probe.press("End")
    expect(frequency).to_contain_text("2.5 kHz")
    expect(page.locator("#probe-pooled")).to_contain_text("−0.9333")
    # The jitter comparison returns to the quarter turn without changing the other inputs.
    baseline = downloaded_json(page, "#json")
    expect(jitter).to_be_visible()
    jitter.click()
    expect(probe).to_have_value("50")
    expect(page.locator("#jitter_hz")).to_have_value("600")
    expect(page.locator("#observation")).to_contain_text("Why is the echo longer?")
    for signal, contrast in (("i", "0.7150"), ("x", "0.7121"), ("echo", "0.9486"), ("pooled", "0.0030")):
        expect(page.locator(f"#probe-{signal} td").last).to_have_text(contrast)
    noisy = downloaded_json(page, "#json")
    assert noisy["settings"] == {**baseline["settings"], "jitter_hz": 600}
    assert round(noisy["summary"]["pooled_contrast"], 4) == 0.0030
    page.click("#recovery summary")
    choices = page.locator("#recovery select")
    expect(choices).to_have_count(5)
    for index, choice in enumerate(["Yes", "No", "Yes", "No", "No"]):
        choices.nth(index).select_option(choice)
    page.click("#check-prediction")
    expect(page.locator("#recovery td span", has_text="Correct")).to_have_count(5)
    choices.nth(1).select_option("Yes")
    expect(page.locator("#recovery-answer")).to_be_hidden()
    page.click("#check-prediction")
    expect(page.locator("#recovery td span", has_text="Correct")).to_have_count(4)
    page.click("#recovery summary")
    jitter.click()
    expect(page.locator("#jitter_hz")).to_have_value("100")
    expect(page.locator("#probe-i td").last).to_have_text("0.9425")
    page.set_viewport_size({"width": 1280, "height": 800})
    chart = page.locator("#chart")
    chart.click(position={"x": chart.bounding_box()["width"] * 0.8, "y": 80})
    assert 50 < int(probe.input_value()) < 100, "Chart did not move the probe"
    page.click('[data-index="50"]')
    page.fill("#wait_us", "100")
    expect(page.locator("#pending")).to_be_visible()
    expect(page.locator("#json")).to_be_disabled()
    expect(jitter).to_be_disabled()
    page.click("#parameters button[type=submit]")
    expect(frequency).to_contain_text("2.5 kHz")
    page.click("#reset")
    expect(frequency).to_contain_text("1.25 kHz")
    expect(sort).not_to_be_checked()
    page.set_viewport_size({"width": 390, "height": 844})
    page.locator("#reading summary").nth(1).click()
    page.click('#reading a[href="#closing"]')
    page.select_option("#closing", "-1")
    page.click("#parameters button[type=submit]")
    expect(readout).to_be_focused()
    expect(readout).to_be_in_viewport()
    expect(page.locator("#probe-pooled")).to_contain_text("0.0004")
    run = downloaded_json(page, "#json")
    assert run["settings"]["closing"] == -1
    assert len(run["results"]["rows"]) == 101
    assert round(run["summary"]["pooled_contrast"], 4) == 0.0004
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
    check_first_experiment(page, base)
    for filename in ["reference-sweep.json", "synthetic-projection-budget.json"]:
        stored = json.loads((runs / filename).read_bytes())
        validate(stored, validator)
        page.goto(base + "simulator.html?run=" + filename)
        expect(page.locator("#status")).to_contain_text("Opened " + stored["name"], timeout=60000)
        expect(page.locator("#archive-items button")).to_have_count(len(expected))
        expect(page.locator("#replay-models")).to_contain_text(stored["model_revision"][:7])
        assert downloaded_json(page, "#source-json") == stored, "Original archive changed on replay"
        if stored["mode"] == "sweep":
            expect(page.locator("#view")).to_have_value(stored["view"])
        if stored["mode"] == "sampled":
            expect(page.locator("#experiment")).to_be_hidden()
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
