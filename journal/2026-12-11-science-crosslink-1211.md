# 2026-12-11 · science-crosslink-1211

**Task:** crosslink this repository with [signals-in-darkness](https://github.com/uwarring82/signals-in-darkness) and prepare a seminar briefing on sequential hypothesis testing. AI use: Claude Sonnet 5.5 (this session).

## Done

- Branch `crosslink-1211` from `origin/main` 8b9e667 (local `main` was 25 commits behind at 502f24e; left unchanged).
- Cherry-picked the review note (bd5430a, now de87d86). Its references to `twirling-in-sensing.md` still hold at 8b9e667; the file differs from 502f24e only by one paragraph on shot ordering.
- ba24b5f: "Related project" passage, CodeMeta `relatedLink`, CHANGELOG line, links next to tests 1 and 2, GitHub URLs in the note.
- 2fb40af: three corrections to the note (force, not frequency, example for the factor 4; undecided traces cut off at 40 ms; section label V B).
- signals-in-darkness, branch `crosslink-1211` from c310f64: 2c29b7d and 28ec2c3 (README, `docs/where-we-are.md`, CodeMeta, CHANGELOG). Cards, ledgers and labbook untouched.
- The seminar briefing is a local file outside both repositories.

## Checks

- This repository: pytest 73 passed (Python 3.13), `node --test` 17 passed; at ba24b5f also reference CSV identical, run schema and citation/CodeMeta checks passed. Pages smoke test not run locally.
- signals-in-darkness at 28ec2c3: pytest 679 passed, 2 skipped.
- 32 added links checked, none broken. Links to the review note pin 2fb40af and resolve only after this branch is pushed; merge it without squashing or rebasing so that the commit id survives.

## Model use

| Job | Model | Time | Size | Rating |
|---|---|---|---|---|
| Briefing draft | openai/gpt-sol | 39 s | 12.3 kB | useful |
| Analogies and questions | openai/gpt-6.1-sol-llmlb | 47 s | 6.6 kB | useful |
| (first try, wrong model id) | gpt-6.1-sol-llmlb | 0 s | 0 | failed |
| Review against both papers | Codex, gpt-6-astra, high | 2 min 33 s | 6.2 kB | useful |

Prompts, answers and the review are kept outside git in the job folder `2026-12-11-sid-twirl-crosslink-briefing`. The review bundle was linted before the run.

## Open

- Neither the review note nor the briefing has been checked by a person.
- Neither repository declares its documents (`.desk/docs.json`).
- The seminar date was not found in the sources searched.

### How to resume (science-crosslink-1211, 2026-12-11)

Both branches are local and unpushed. Push this repository first (pull request, merge commit), then signals-in-darkness. Afterwards check that the three links pinned to 2fb40af resolve. Nothing else is pending.
