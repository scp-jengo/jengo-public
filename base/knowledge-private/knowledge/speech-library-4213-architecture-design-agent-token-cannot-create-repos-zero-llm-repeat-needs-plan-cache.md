---
id: speech-library-4213-architecture-design-agent-token-cannot-create-repos-zero-llm-repeat-needs-plan-cache
type: knowledge
tags: [speech-library, board-79, architecture-design, github, repo-creation, caching, jengowork]
created: 2026-10-09
source: task 4213 (Jengo Speech & Expression Library, board 79)
confidence: 0.9
---

# Speech library 4213: a design task that must "pick the repo", and a spec gap in the demo

## What happened
Task 4213 (root of the 12-item Speech & Expression Library plan) asked for an architecture document. No library
repo existed, and the agent GitHub token (vault entry, fine-grained "jengo-ci", all repos,
Contents + PR + Workflows) cannot create one: `POST /user/repos` returns 403 "Resource not accessible by
personal access token". Repo creation therefore is a human step (or needs a token with Administration).

## What worked
* Park the design docs in an existing private sibling repo (`<github-org>/jengo-components`, `docs/speech-expression-library/`,
  PR #51 against `main` because that repo has no `develop`), state in the PR and ADR-001 that they move unchanged
  to the new repo, and file the human step as its own `needs input` task (5185) that names what it blocks.
  The design is reviewable now; the blocker is visible instead of buried in prose.
* `jengo-components` has no live base clone (the `-679` directory was deleted, see
  [[jengo-components-shared-worktree-base-clone-deleted-breaks-all-worktrees-682]]): a fresh `git clone` over the
  SSH alias into a task-stamped directory is the working path.
* A cache key spec is only implementable if it pins serialization. Used RFC 8785 JSON, numeric settings as fixed
  3-decimal strings, and shipped a 40-line reference script plus 14 vectors. The vectors file is written with
  `ensure_ascii=True` so an editor cannot NFC-normalize the deliberately-NFD vector and silently weaken the test.
* Mermaid diagrams can be validated headlessly: Playwright (python) + mermaid 10 from the jsdelivr CDN, call
  `mermaid.render` per block and fail on any error. Cheap proof that GitHub will render them.

## The spec gap worth remembering
Board 79's E2E demo (4225) says an identical repeat request must cost zero LLM calls and zero TTS calls. An audio
cache can only remove the TTS call; the LLM sits *before* synthesis and is not deterministic. A "no LLM on repeat"
acceptance criterion needs a cache keyed on the normalized *input* (a plan/response cache) in front of the LLM.
Flagged as open question OQ-1 with a default (plan cache in 4217) so the human decision is accept-or-drop.

## Reuse
For any "design the architecture of X" task: (1) check whether the deliverable's home exists and whether the agent
token can create it before promising a repo; (2) when an AC promises "zero calls on repeat", locate which layer
the repeat is actually caught in; (3) write normative formats with a reference implementation and vectors.
