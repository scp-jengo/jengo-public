---
title: Providers page (4284): a vendored bin/ entry point hidden by [Bb]in/, a process-wide test path, and driving the real page found what tests could not
source: JengoWork task 4284 (jengo-agi PR #240 + jengo-cloud-workspace PR #94), finishing session 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [jengo-agi, gitignore, fresh-clone, xunit, static-state, playwright, provider-connections, jengowork-status-gate]
relevance_to_jengo: Four repeatable failure modes hit in one session on a large (42 file) feature: two would have shipped green.
---

# Providers page (4284): what only a fresh clone, a real browser and repeated runs revealed

## Core Claims

1. **A repo-wide `[Bb]in/` ignore rule silently un-tracks a vendored `bin/` entry point.** The Node broker
   (`provider-broker/browser-auth/bin/broker.js`) was never committed. Build, all 1045 tests and the hash-lock test passed
   on the author's disk because the file existed there (MSBuild's `Content` glob ignores .gitignore). A fresh clone or a
   deploy from git would have had no broker at all. It only surfaced because the review pass looked at
   `git show --stat` and noticed `bin/broker.js` was in the lock file but not in the commit.
   - Fix: `!provider-broker/browser-auth/bin/` in `.gitignore` plus a guard test that runs
     `git check-ignore -q --no-index -- <each locked file>` (skips when there is no `.git` or no git). Mutation-checked:
     it fails without the negation.
   - Generic rule: for any "vendored / hash-locked / copied" folder, verify from a **fresh `git clone` of the pushed
     branch** (`build + test`), not from the worktree. Cheap (1 minute) and it is the only check that sees ignored files.
2. **`McpAuditLog.PathOverride` (and any `static` test seam) is process-wide; xUnit runs classes in parallel.** A new class
   that set it (`ProviderMcpToolsTests`) made a *different, older* test (`McpTaskRunsWriteGateAuditTests`) fail about 1 run
   in 3. Fix: put every class that sets the seam or records through `McpConnector.HandleRpc` in one
   `[Collection("McpAuditLog")]`. When a full-suite failure names a test you did not touch, grep the static state it uses
   before calling it "flaky".
3. **A real-browser run against the real page found a UX bug 1000+ unit/HTTP tests could not**: when a login finished and the
   server had already reconciled it (broker event arrives before the page's poll), the panel said "This login is no longer
   in progress." instead of "Connected". Building `tools/ProviderDemoHarness` (real page + endpoints + service + Node broker
   on temp files, fake provider CLI, `HOME`/`USERPROFILE` redirected to a temp dir so it can never touch a real
   `~/.claude`) took ~15 minutes and never boots the live orchestrator. Pattern reused from `tools/DispatchDemoHarness`.
   Playwright traps: CSS `text-transform: uppercase` makes `inner_text()` return `CONNECTED` (use `text_content()`);
   register `page.on('dialog', accept)` **before** the click that opens `confirm()`, or Playwright auto-dismisses it.
4. **JengoWork lane mechanics for a TODO dispatch** (this board, list 1): `PUT status=review` straight from `todo` returns
   HTTP 403 `transition from 'todo' to 'review' is not in the allowed transitions`. The path is `todo -> busy -> review`,
   and the move to `review` needs a **comment posted first** (else HTTP 422 `{"gate":"comment"}`). A PUT that carries
   `implementation_confidence` and then 403s **still stores the score** (verify with a GET). The API also returns HTTP 429
   with an EMPTY body under bursts: back off ~20 s and re-GET the real state before retrying.

## Other facts worth keeping

- `gh pr list --search` with the ambient `GH_TOKEN` (<ambient-account>) returned `[]` for a repo where PR #240 existed and
  `gh api repos/.../pulls/240` 404'd. The <ci-account> PAT (vault entry, pull the password with
  `vault-api.py credential <project> <id>` and keep it in a task-stamped temp file, delete it at the end) worked for both repos.
- Two-repo feature: AGI vendors `@jengo/browser-auth` (hash-locked, `scripts/sync-browser-auth.ps1`) built in
  jengo-cloud-workspace PR #94. Merge order is #94 then #240; merging jengo-agi self-deploys, so it needs the owner's OK.
- When merging `develop` into a long-lived task branch, `AGENT_PROGRESS.md` is always the only conflict: keep both sides
  (theirs first, your entry last) and rewrite your own WIP placeholder lines at the end; confirm with
  `git diff -- AGENT_PROGRESS.md | grep '^-[^-]'` that only your own lines were removed.

## Connections

- `git-add-gitignored-tracked-file-silently-breaks-chained-conflict-resolution.md` (the other .gitignore trap)
- `jengo-agi-agent-identity-isolation-4285-scope-boundary-plus-canary-leak-test-pattern.md` (the gate this feature reuses)
- `jengo-agi-dispatch-pr241-review-comment-before-move-outbox-node-scoped-results-di-validate-on-build-merge-is-deploy-1045.md` (merge of a jengo-agi PR is a deploy, so it needs an OK)

## Actionable Takeaways

- Before moving a task with a vendored or lock-hashed folder to review: fresh-clone the pushed branch and run the tests.
- New test that sets a static seam? Find every other class that touches it and share one collection.
- UI task and no browser tool? `python -c "from playwright.sync_api import sync_playwright"` works on this host; build a
  small harness rather than booting the live service.
