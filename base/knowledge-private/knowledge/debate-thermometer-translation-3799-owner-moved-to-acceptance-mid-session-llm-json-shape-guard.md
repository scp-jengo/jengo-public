# Debate Thermometer 3799: translation mechanism already in the batch PR, owner advanced the task mid-session, LLM-JSON shape guard

Date: 2026-09-20. Task 3799 (JengoWork board 73, <github-org>/debate-thermometer). Sibling notes: 3801 and 3800 (same batch-PR pattern).

## What happened

- Master already had the whole STM-style model from the ID-less batch PR #4 (`source_hash`, `translate_report` with `translation{from,sourceHash,engine,status,translatedAt}`, `delete_stale_translations`, translate-after-measure). The predecessor 3798 (per-language storage) was delivered by the same PR while its ticket still said `todo`, so the "blocked by unmet upstream" rule would have been a false block: check the code on master, not the predecessor's status.
- The gaps were qualitative, not missing features: translator output trusted blindly, stale translations served if one ever sat on disk, note only in the header (task said footer), zero tests. That became PR #6, not a rebuild.
- Master moved twice during the session (PR #7 merged between my first fetch and finalize). The pre-finalize PR search caught it; merge (never rebase), re-run tests, check that stubs still fit the changed function signatures.
- 4 minutes after I started, the owner's session moved the task to `acceptance` and commented "delivered by PR #4 + #7, verified live". I had not seen it until the unconditional pre-POST comment re-check. Decision: do NOT move a task back from `acceptance` to `review`; leave the PR ready-but-unmerged as optional hardening, post one comment saying exactly that, set my own implementation_confidence (75 -> 78) with the rationale. The status was already further along than my flow's own maximum.

## Reusable pattern: structured JSON through an LLM translator

`pipeline.conform_to_source(source, translated)` walks both trees. Text leaves come from the model; numbers/bools/null and the key set and list lengths come from the source. Missing key, changed list length, text/non-text mix-up raises (i18n key `errors.translation_shape`, path kept on the exception). A dropped top-level section is an error, never a half-translated report. Prompt instructions alone ("keep the numbers") are not a guarantee; enforce it in code.

Read-time stale guard: compare `translation.sourceHash` to the canonical's current hash and fall back to the canonical variant (non-destructive, no delete on GET). Before shipping it, run it read-only over the live data dir: 18/18 live translations fresh means no false positives.

## Verification recipe that worked

Mutation-check each guard (break it, expect specific tests to fail, restore). Real-browser check: seed into the worktree's git-ignored data dir, run the app on a spare port, kill only the listener of that port (venv launcher spawns a child python, so `$!` is not the server PID).
