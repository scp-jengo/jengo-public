---
title: Reviewing a self-deploying PR whose task says "no deploy without OK": approve the code, hold the merge, and prove the probe against the real CLI
source: JengoWork task 4284 review (jengo-agi PR #240 + jengo-cloud-workspace PR #94), 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [review, jengo-agi, self-deploy, jengowork-status-gate, playwright, vendored-copy, provider-cli, verification]
relevance_to_jengo: A large, clean PR (48 files, 6k lines) whose merge is itself a production deploy needs a review shape that is neither "approve and merge" nor "send back to todo".
---

# Approve the code, hold the merge, verify against the real thing (task 4284 review)

## Core Claims

1. **Merge of a jengo-agi PR = deploy** (SelfDeployService, see `jengo-agi-dispatch-pr241-...-merge-is-deploy-1045.md`).
   When the task text itself says "no deploy without the owner's OK" (and the PR body repeats it), the reviewer's job ends at
   a verified APPROVE: post the verdict on the PR and the task, leave the PR open, name the merge order, and ask the
   one decision. This is the sibling of the PRE-MERGE DESIGN-CONFIRMATION gate, but the pending sign-off is an
   operational act (deploy), not a design question. Do not merge "because the review passed" and do not bounce to todo.
2. **JengoWork board 1 lane rule:** `PUT status="needs input"` from `review` returns HTTP 200 with
   `{"err":"transition from 'review' to 'needs input' is not in the allowed transitions configured for this lane"}`.
   Read the body. The agent-reachable parking status from `review` is `feedback`. The same PUT that carried
   `review_confidence` / `test_confidence` still stored them (confirmed by GET), so retrying with the same payload and a
   different status is safe.
3. **Prove a vendored copy against its source PR by hash, not by trusting the lock file.** The AGI PR vendors a
   hash-locked copy of the Node module from another repo. Hashing each locked file against the source PR head via
   `gh api repos/<o>/<r>/contents/<path>?ref=<sha>` (LF-normalised) took one minute and proved byte-identity; also check the
   source PR's own file list is only the package (scope) and run the source repo's tests from a shallow clone.
4. **A capability probe must be tried against the real CLI in an EMPTY config dir.** Setting `CLAUDE_CONFIG_DIR` /
   `CODEX_HOME` to a fresh temp folder is safe (no login, no quota, real login untouched) and shows the true shapes:
   - `claude --help` does NOT list `--max-turns` (hidden flag) but `claude -p ... --max-turns 1` is accepted. A
     "grep --help" is not proof that a flag is unsupported; run the exact argv.
   - Real `claude -p --output-format json` with no login: `is_error:true`, `api_error_status:null`,
     `result:"Not logged in · Please run /login"`, exit 1; the module's `AUTH_FAILURE_RE` classifies it `expired`.
   - `claude auth status --json` with no login: `loggedIn:false`, exit 0 (the test fake exits 1: the code must not rely on the
     exit code, and it does not).
   - `codex login status` prints `Not logged in`; `codex exec` accepts `--ephemeral --ignore-user-config --skip-git-repo-check`.
5. **Write your own browser script for the review, do not re-run the author's.** 48 checks against the demo harness
   (`tools/ProviderDemoHarness`, real page + service + broker, fake CLI) covered the same ACs from a different angle and
   included a leak scan of API responses, state files and server logs for planted secrets. Traps: `text-transform:
   uppercase` (use `text_content()`), register the `dialog` handler before the click, and use `C:/temp/...` (not `/c/temp`)
   in Python on this Windows host.

## Non-blocking findings worth knowing (not bugs to re-raise)

- Row "Continue login" is always disabled while a login is pending (`busy` expression); the panel auto-opens so nobody notices.
- Failed/timed-out Reconnect flips a working Connected login to Failed until the next check (cancel restores it).
- A restart in the middle of Disconnect leaves the "Disconnecting" message and no credential-removal retry (runs stay blocked).

## Connections

- `jengo-agi-provider-connections-4284-gitignored-vendored-bin-entrypoint-fresh-clone-check-plus-static-audit-path-race.md` (the implementer's side)
- `jengo-agi-dispatch-pr241-review-comment-before-move-outbox-node-scoped-results-di-validate-on-build-merge-is-deploy-1045.md`
- `jengowork-testing-status-server-blocked-review-is-ceiling.md`

## Actionable Takeaways

- Task says "no deploy without OK" + repo self-deploys on merge: verify, comment on PR + task, status `feedback`, PR stays open.
- Before approving a probe/classifier: run its exact command against the real CLI in an empty temp home and classify the real output.
- Before approving a vendored copy: hash it against the source PR head and confirm the source PR's file scope.
