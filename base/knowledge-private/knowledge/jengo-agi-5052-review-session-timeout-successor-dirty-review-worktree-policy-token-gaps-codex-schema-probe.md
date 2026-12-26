---
title: jengo-agi 5052 review - REVIEW sessions also die at 30 min, successor finds a pushed fix plus a dirty review worktree; shell-policy token gaps; offline Codex schema probe
source: task 5052 (REVIEW dispatch, 2026-10-08, JengoWork board 1, PR <github-org>/jengo-agi#249)
type: pattern
date_integrated: 2026-10-08
tags: [jengo-agi, review, session-timeout, codex-provider, approval-policy, cmd-injection, self-deploy, held-merge]
relevance_to_jengo: any large jengo-agi review; any dispatch that finds a *-review worktree already modified
---

# 5052 review: what was non-obvious

1. **REVIEW sessions are killed at 30 minutes too** (agent record `Timed out after 30 minutes`, state `Success`, no
   verdict comment). The first reviewer (agent-99d498) had already PUSHED a fix commit (`f882062`: chat stays on the agent's
   own account, no remove/sign-out under a running agent, queued Codex cancel, reconcile) and left 4 files modified in
   `<jengo-root>-agi-5052-review`. Check `curl localhost:8199/api/agents` for a same-task record before assuming a
   clean slate; the worktree list shows the `*-review` checkout. Right move: run the FULL suite on the dirty tree first
   (it was green, 1243/1243), then commit + push the predecessor's work, then review the whole thing. Post the verdict
   early: a 9k-line PR needs about 20 minutes of reading, so do not start another long background job after minute 15.
2. **Allow-list shell policies need token coverage for BOTH shells.** The first version only blocked `; && || | ` $( > <
   \n`. Review found: single `&` (cmd.exe chain / PowerShell background), `(` `)` and `$` (PowerShell nested command,
   `dir (Remove-Item ...)`), bare `\r`; and `StartsWith("ls")` matched `lsblk`, `StartsWith("git branch")` matched
   `git branch -D`. Fix = whole-word prefix match + read-only `git branch` forms. Also check tool flags that execute or write (a search tool's preprocessor option, a diff tool's output-file option); a read-only prefix list can still hide those.
3. **Probe a CLI client against the real CLI without logging in**: `codex app-server generate-json-schema --out <dir>`
   (offline, any CODEX_HOME) gives `v2/LoginAccountParams.json` / `LoginAccountResponse.json`. For 0.153.4 device-code login
   is `{type:"chatgptDeviceCode"}` -> `loginId`, `userCode`, `verificationUrl`; `chatgptAuthTokens` is marked OpenAI-internal
   and must not be used.
4. **Held-merge precedent for jengo-agi**: #240 (4284), #242 (1046) and #249 (5052) were all approved then held for
   the owner's deploy OK because merge = self-deploy that drains running agents. JengoWork `review -> needs input` is
   rejected by the lane rules, so the parking status is `feedback` (score PUT first, then comment, then status; read
   `err`/`gate` in the body). The ask in the task comment must be one decision plus the exact login step.
5. Behaviour change worth surfacing in a verdict: PR #249 turns the legacy Claude account-pool rotation (task 3071) OFF by
   default (`Providers:AutomaticClaudeAccountRotation`), undocumented in the PR doc.

6. **Pushing jengo-knowledge-private from the shared clone**: the embedded https token is stale (use `user@example.com<github-org>:<github-org>/jengo-knowledge-private.git`), and when another session pushed first, `git merge FETCH_HEAD` in the shared clone aborts because the remote now tracks files that exist there as untracked. Do not delete them: `git worktree add --detach <tmp> FETCH_HEAD`, cherry-pick your commits there, resolve the append-only JSONL / session-counter conflicts (keep both sides, counter = remote + 1), push from the temp worktree, then `git worktree remove`.

## Related
[[jengo-agi-5052-multi-account-revision-session-timeout-lane-path-startup-gate-test-traps]],
[[review-self-deploying-pr-no-deploy-clause-hold-merge-real-cli-probe-check-4284]],
[[jengo-agi-dispatch-pr241-review-comment-before-move-outbox-node-scoped-results-di-validate-on-build-merge-is-deploy-1045]]
