---
name: jengo-live-meeting-4458-improvised-workaround-when-documented-fix-existed
description: jengo-live-meeting task 4458 - picked up an abandoned-but-real WIP worktree, fixed a stale PR base branch, worked around a better-sqlite3 build failure the hard way (documented fix existed and wasn't found first), and found a pre-existing test-runner hang unrelated to the change
metadata:
  type: project
---

## What happened

Task 4458 dispatched as TODO already had a draft PR (#81) from a same-day prior
session, with real, substantial, uncommitted work sitting in the task's own
worktree (`jengo-live-meeting-4458`) - not abandoned in the sense of
incomplete, just not yet committed/pushed/finalized. The work itself (signed
screenshot URLs, two new `/intelligence` API endpoints, an assistant
image-vision fix, a real regression test file) was well-designed and close to
done; this session's job was mostly finishing and verifying it, not building
it from scratch.

Three separate things went wrong or needed fixing along the way, each worth
keeping:

## 1. PR #81 was based on the stale `master`, not `develop`

Confirmed via `gh api .../compare/develop...master`: `master` was 11 commits
behind `develop` and only 2 ahead (both merge-bookkeeping commits with zero
real file changes). Retargeted with `gh pr edit --base develop`, then merged
`origin/develop` into the feature branch (never rebase) - clean, no
conflicts. This is the same repo, same trunk-confusion class already
documented in `jengo-live-meeting-dead-per-entry-sequence-field-4550.md`
(from a same-day sibling session) - two independent sessions hit the
develop-vs-master trap on the same repo within hours of each other.

## 2. Improvised a worse fix for a build failure a knowledge note already solved

See the update appended to
`knowledge/better-sqlite3-13-npm-ci-ignore-scripts-prebuilds-host-has-no-visual-studio.md`
for the full detail. Short version: hit the exact same `node-gyp`/no-Visual-Studio
failure that note already diagnosed and fixed (`npm ci --ignore-scripts`),
but didn't grep the knowledge base for `better-sqlite3` before improvising a
different fix (copying a sibling worktree's whole `node_modules` over) - which
worked, but leaked an unrelated `package-lock.json` diff into the working tree
that had to be caught and reverted before committing.

**The generalizable gap:** a dispatch prompt's own auto-assembled "KNOWN
PROJECT CONTEXT" block is NOT the full knowledge base - it's a truncated,
recency-biased sample ("...and N more matching note(s) not shown"). Treating
it as sufficient due diligence before improvising a workaround for any
tooling/environment failure is the mistake; the fix is a live grep
(`grep -rl <toolname> jengo-knowledge-private/knowledge`) at the moment the
failure happens, not trusting the prompt's pre-assembled list to have surfaced
it already.

## 3. A real gap the prior WIP session's local testing didn't catch

Local `node --test` (no `--test-force-exit`) showed a genuinely new failure on
push that CI then confirmed: `tests/screen-capture.spec.js` (a pre-existing
Playwright e2e test) asserted the saved transcript's screenshot line matched
the OLD bare-relative-path format (`screenshots/<meetingId>/<file>.jpg`) - but
that is exactly the format this task's own PR replaces with a signed URL.
`saveTranscript()`'s new output is objectively correct per this task's own
Done-when ("Transcript export embeds screenshot URLs at the right positions
in the timeline"); the pre-existing test was simply never updated to match the
new, intended output. Fixed by updating the regex to the signed-URL shape and
adding a live fetch-resolves assertion. **Lesson: when a change deliberately
alters a value shape/format that shipped output already existed in, grep
existing tests (unit AND e2e) for assertions on the OLD format before pushing
- `git diff` on the source files alone won't surface a test elsewhere in the
repo asserting the old behavior.** CI (which runs the full e2e suite) caught
this; a narrower local `node --test` (unit only) would not have, since this
was a Playwright spec.

## 4. Separately confirmed: `node --test` without `--test-force-exit` hangs on ~5
unrelated files on this host

A full local `node --test` (no flag) run showed `ai-meeting-title.test.js`,
`draft-extraction-dedup.test.js`, `meeting-language.live.test.js`,
`meeting-language.test.js`, and `tools.test.js` each hanging 90-300s past
their last real assertion (right after an `[embed] ... batch(es)` log line)
before being reported as failed. Reproduced IDENTICALLY on a throwaway,
completely unmodified `origin/develop` worktree - confirming this is a
pre-existing, environment-only artifact (likely a lingering embedding-queue
timer/interval not cleared between test files when the process is left to
idle-timeout naturally), not a regression. `package.json`'s own
`test:unit`/`test` scripts always pass `--test-force-exit`, and CI uses that
script - so this never surfaces in CI, only in a bare `node --test` run.
Worth remembering as background noise the next time a local (not CI) full
`node --test` run on this repo shows a cluster of whole-file failures with no
specific assertion error attached - check for `--test-force-exit` before
treating it as a real regression.

## Reuse

- Same repo (jengo-live-meeting): grep the knowledge base by dependency name
  before improvising any Windows-build workaround; check `develop` vs the
  PR's actual base before trusting an existing draft PR's target branch;
  prefer `--test-force-exit` locally to avoid chasing a phantom hang cluster.
- Any repo: before shipping a change that deliberately changes a previously
  shipped value's format/shape, grep ALL test files (not just the ones the
  diff touches) for assertions on the old shape.
