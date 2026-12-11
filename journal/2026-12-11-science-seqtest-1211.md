# 2026-12-11 · science-seqtest-1211 (Claude Sonnet 5.5)

**Task:** review "sequential hypothesis testing" against this repository. Result: [`reviews/2026-12-11-sequential-testing.md`](../reviews/2026-12-11-sequential-testing.md).

## Record

- 12:13 +01:00. Started on branch `seqtest-review-1211` from `502f24e`; signal green. Input hashes checked (task brief `29f6014b7e60…`, trigger record `bba131ff9e39…`). The repository has no `.desk/docs.json`.
- 12:14–12:17. Open WebUI, one request at a time, same prompt (5593 bytes, sha256 `4a7c3d4b3a0b…`: public talk title, abstract, two references, short summaries of two public repositories). None of the models could open the papers.

| Model | Time | Answer bytes | sha256 (start) | Rating |
|---|---:|---:|---|---|
| openai/gpt-sol | 52 s | 5747 | `cce6562466d5` | useful: clearest estimate and general Test 2 formula |
| openai/gpt-6.1-sol-llmlb | 69 s | 6578 | `092cde09cfd9` | useful: equivalence-tolerance point, CUSUM vs SPRT distinction |
| openai/gpt-6.1-terra-llmlb | 43 s | 5774 | `1c55401bb73e` | partly: correct, added little beyond the other two |

- 12:16:09. Card 20261211-121454-9ffd answered yes: the session may read the two open-access papers itself, read-only.
- 12:17–12:19. Two Claude web-fetch helpers (used because the Open WebUI models cannot read pages). Quantum journal page returned HTTP 502, so [1] was read as arXiv:2307.14954v3 (PDF sha256 `dcf0d7de15da…`; speed-up passages checked with `pdftotext`). [2] read as arXiv:2509.16177v1.
- Wald and fixed-size sample numbers recomputed locally (ratio of mean sequential to fixed size: 0.49 at 5 % errors, 0.42 at 1 %; 0.80 and 0.98 with the true value halfway).
- No Codex call. No post, push, merge, or host or instrument contact.

Prompt and answers: `~/dev/jobs/2026-12-11-sequential-testing-review/` (outside git).

### How to resume (science-seqtest-1211, 2026-12-11)

The note is complete and committed on `seqtest-review-1211`; nothing is merged or pushed. Open items: a person has not checked the note; [2]'s section numbers are not checked against its PDF; the journal version of [2] was not compared; `signals-in-darkness/references/verification.md` could be upgraded after someone reads the full texts. A possible next step is a group-sequential stopping rule run through the synthetic sampler for Test 1.
