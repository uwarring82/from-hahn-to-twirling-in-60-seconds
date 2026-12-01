# Maintainer handoff · CI and FAIR reuse

The scientific CI is implemented in [PR #11](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/pull/11). The [trial run](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/actions/runs/46592693034) detected both the reversed tagged sign and the omitted legacy run. All six jobs passed on the [restored branch](https://github.com/uwarring82/from-hahn-to-twirling-in-60-seconds/actions/runs/46593034635).

The [run format and CSV guide](run-format.md) covers the schema, acquisition provenance and offline refit. The remaining release decision is to select a tag, confirm attribution and deposit the source and reference runs. Add the DOI issued for that version to the citation metadata and Pages after deposit. The original implementation and acceptance criteria follow.

## First pull request · protect the physics and the published lab

- Add a read-only GitHub Actions workflow with separate Python and Node jobs. Install the Python dependencies from `requirements.txt`, run `python -m pytest -q` and run `node --test test_*.mjs`. Record the runtime versions in the logs. Start with the verified pair, Python 3.12 and Node 24, then exercise the documented compatibility range. The lower dependency bounds in `requirements.txt` are estimates.
- Regenerate the default sweep in a temporary directory with `python echo_twirl.py --no-figure --outdir build/ci` and compare its CSV with `echo_twirl.csv`. Keep the existing checks of the conditional Y sign, the 3.70 mrad forecast and the seeded intercept spread. Use statistical tolerances for ensemble quantities. Check SVG bytes only in a pinned rendering environment.
- Build the site with Jekyll and open a legacy run and a synthetic run in the built lab. Verify that the rendered `runs/catalog.json` lists both, the old run keeps its original model revision, and the synthetic export retains its label and seed. Serve the built site under the repository path so the test also exercises the worker and asset URLs.

**Acceptance test.** On a trial branch, reverse the tagged sign and confirm the numerical job fails. Restore it. Omit a shared run from the rendered catalogue and confirm the Pages check detects it. A contributor should be able to see which check failed from the pull request. [Existing browser checks](test_browser_simulator.mjs) · [Sampling checks](test_sampled_pilot.mjs)

## Next pull request · make a run reusable outside the browser

| FAIR goal | Repository change | How to verify it |
|---|---|---|
| Findable and accessible | At the first archival release, deposit the tagged source and reference runs in Zenodo or an institutional archive. Put the issued version DOI in the citation metadata and link it from Pages. Until then, cite the commit permalink. | A colleague can retrieve the exact cited release and download its files without a GitHub account. |
| Interoperable | Publish a versioned JSON Schema for compact and full `hahn-twirl/run-v1` records outside `runs/`, where the catalogue would otherwise list it as a run. Document CSV units, phase signs, branch labels and the fluorescence threshold convention. | An independent reader can validate a legacy record and a current synthetic record, then interpret a counts CSV using the published definitions. |
| Reusable | Extend `CITATION.cff` and `codemeta.json` to describe the browser sampler as well as Python. Clarify licence coverage for JavaScript, the interface, text and generated data. Keep the release version, run format, spin-model revision and sampler revision distinct. For shared measured histograms, record their source, detection window, threshold and reuse terms. | Starting from a full synthetic download, a second researcher can refit the paired intercept from counts and calibrated gains, identify the seed and source revisions, and tell which inputs came from hardware. |

Add schema and citation validation to CI as part of this second pull request. Preserve historical run files when models change. Their stored predictions and original revisions let the next researcher see and quantify scientific drift on replay. The maintainer chooses the archival release and confirms attribution before deposit. [FAIR principles for data](https://www.go-fair.org/fair-principles/) · [FAIR principles for research software](https://doi.org/10.15497/RDA00068) · [Archiving a GitHub release](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content)
