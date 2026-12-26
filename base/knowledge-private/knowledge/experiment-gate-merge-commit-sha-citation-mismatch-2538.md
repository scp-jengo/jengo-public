# Experiment-gate `refs.commit`/`payload.target` citation bugs found during task 2538

**Task:** 2538 (JengoWork board 1, Jengo AGI), 2026-09-07

## What happened

Task 2538 consolidated 35 auto-generated `[experiment-gate]` tasks that had been dumped
one-per-commit into `todo` on 2026-09-06 (root cause already documented in
`skills/experiment-gate.md`'s "Rules for ANY automated scanner" section, task 2585). While
backfilling the missing `experiment_proposed` events for the 34 cited harness commits, one of
them — `e1152ba2` ("docs: a client-platform CSS-swap no-deploy verify + masked-specificity
oversize pattern (task 1638)") — turned out to already have a proposal on record:
`exp-1638-css-swap-verify` at `events/session.jsonl:441`, same content, same target
(`CLAUDE.md`'s a client-platform headless-verify bullet list), same task id (1638).

The proposal's `refs.commit` field, however, cited `651e398c81b6507962a347122ff2cd5d9be891f5` —
a `Merge remote-tracking branch 'origin/main'` commit, not `e1152ba2` itself. `git log --oneline
-1 651e398c` confirms it is a pure merge commit with no content diff of its own; the actual
CLAUDE.md content commit is `e1152ba2`.

## Why it happened

The session that did task 1638 (the CSS fix) almost certainly captured its harness-commit sha
for the `experiment_proposed` event via a post-hoc `git rev-parse HEAD` or similar, run AFTER a
`git pull`/merge had already happened locally — landing on the merge commit instead of the
actual content commit that had already been made a few operations earlier.

## Why it matters

The daily `ExperimentGateService.FindUnproposedHarnessCommitsAsync` scan matches harness commits
against existing proposals by `refs.commit` sha prefix (and `payload.target` path as a
secondary signal). A proposal citing the wrong sha is invisible to that match on the sha axis —
it only survived here because `payload.target` also matched loosely enough for a human/session
doing manual reconciliation to notice. Relying on the target-path match alone is fragile (two
unrelated commits can both touch `CLAUDE.md`), so the practical effect of a wrong sha citation is
a near-guaranteed duplicate flag for the correctly-shad commit — exactly what generated the
duplicate `[experiment-gate]` task (was task 1795) for `e1152ba2` even though the underlying
lesson was already proposed.

## Fix applied

`skills/experiment-gate.md` step 2 of "The loop" now states explicitly: `refs.commit` must be
the actual content commit's own sha, never a later merge/pull commit sha captured via a
post-merge `git rev-parse HEAD`. Commit `0ab2961daab0b713ff929814f1b476099639930c`.

## Reuse

Any session appending an `experiment_proposed` (or `pr_opened`/`pr_merged`, which also carry a
`refs.commit`) event should capture the sha at the moment right after making the content commit,
before running any subsequent `git pull`/`git merge`/`git fetch --merge` — or explicitly re-check
`git log --oneline -1 <sha>` isn't a bare `Merge ...` message before using it in an event.

## Second bug found the same session: `payload.target` must be the bare repo-relative path

While batching the 32 remaining commits into 5 logical `experiment_proposed` entries, the first
pass used descriptive target strings like `jengo-system-private/CLAUDE.md (headless-verify
bullet list)`. `ExperimentGateService.HasMatchingProposal` (jengo-agi) matches a harness commit
as already-proposed via `string.Equals` against the BARE path `git log --name-only` reports
relative to the repo root (e.g. `CLAUDE.md`, `skills/clickup-refinement.md`,
`rules/hook-patterns.json`) — a descriptive/prefixed string never equals that bare path, so it
fails the target-match axis silently (in addition to the comma-joined `refs.commit` list already
failing the sha-prefix match axis, since `commit.Sha.StartsWith(p.Commit)` can never be true for
a multi-value string). Net effect: a batched proposal with a descriptive target and a
comma-joined commit list satisfies neither match condition the gate actually checks, and the
commits it's meant to cover would still get flagged as unproposed on the next daily scan.

Fixed by appending 3 corrective entries (`2026-09-07-claude-md-batch-target-path-fix`,
`-clickup-refinement-batch-target-path-fix`, `-hook-extension-layer-target-path-fix`) using the
correct bare path — since the match only needs ONE proposal (any payload.id) with a matching bare
target, these three cover all 32 commits without needing to fix the original (still historically
useful, human-readable) entries. `skills/experiment-gate.md` now states the bare-path requirement
explicitly (commit `f1106e993707d627e10b82906f85e324f7b04eff`).
