"""Exercise archived runs through the built project Pages site and its worker."""
import argparse
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect, sync_playwright


REPO = Path(__file__).resolve().parents[1]
PROJECT = "from-hahn-to-twirling-in-60-seconds"


def downloaded_json(page, button):
    with page.expect_download() as download:
        page.locator(button).click()
    return json.loads(download.value.path().read_bytes())


def check_site(page, base):
    runs = REPO / "runs"
    expected = sorted(p.name for p in runs.glob("*.json") if p.name != "catalog.json")
    catalog = page.request.get(base + "runs/catalog.json")
    assert catalog.ok, f"Could not fetch rendered catalogue: {catalog.status}"
    assert sorted(catalog.json()) == expected, "Rendered catalogue differs from source runs"

    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    for filename in ["reference-sweep.json", "synthetic-projection-budget.json"]:
        stored = json.loads((runs / filename).read_bytes())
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
    assert not errors, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Jekyll output directory")
    parser.add_argument("--chromium", help="use a locally installed Chromium executable")
    args = parser.parse_args()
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
