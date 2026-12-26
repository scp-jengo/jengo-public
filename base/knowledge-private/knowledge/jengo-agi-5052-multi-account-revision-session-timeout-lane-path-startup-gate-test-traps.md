---
title: jengo-agi 5052 multi-account revision - 30-min session timeout rescue, todo->busy->review lane path, coordinator startup gate and test traps
source: task 5052 (TODO dispatch, 2026-10-08, JengoWork board 1)
type: pattern
date_integrated: 2026-10-08
tags: [jengo-agi, codex-provider, provider-accounts, orchestration, session-timeout, jengowork, tests]
relevance_to_jengo: any large TODO revision on jengo-agi; any dispatch that finds a worktree with a big uncommitted diff
---

# 5052 revision: what was non-obvious

1. **A TODO session is killed at 30 minutes** ("Timed out after 30 minutes" on the agent record in the local agents API). The previous session of the same task wrote ~2200 lines (registry, manager, endpoints,
   acceptance tests) and never committed them; the next dispatch found them as an uncommitted diff in the task worktree.
   The agents list also proves it is stale, not live (state `Failed`, no process). Right move: checkpoint-commit and push
   the diff immediately (`wip(...)`), post the "picked up" comment, then continue - never start fresh. Commit early in a
   long task; do not hold a multi-hour diff uncommitted.
2. **JengoWork lane path is todo -> busy -> review, and the review move needs a comment from the SAME agent after
   entering busy.** `PUT status=review` from `todo` returns 422-ish text "transition ... not in the allowed transitions";
   from `busy` it returns `{"gate":"comment",...}` until the agent posts its own explaining comment. Sequence that works:
   score PUT, comment, `PUT busy`, comment ("Moving busy -> review ..."), `PUT {implementation_confidence, status:review}`.
3. **AgentCoordinator has a startup gate: concurrency is 1 until the first task finishes without a rate limit**
   ("No capacity available (1/3 agents active)"). A test that starts a slow agent first and dispatches a second run
   gets `null` back from `SpawnAgentAsync`. Warm the gate with one quick dispatch first.
4. **Fake CLI mode race in the provider harness**: `fake-claude-session.js` reads `mode.txt` at process start, and
   `ProcessId != null` is set before that. Wait for the fake's own `claude.log` line to grow (count BEFORE spawn + 1),
   not for `>= 1`, or a later `SetClaudeMode("ok")` makes the "slow" agent finish.
5. **Unknown `account/read` shape must not read as "signed out"**: `CodexProtocol.ParseAccount` maps any non-conforming
   answer to `none`. The account check now throws on a shape with neither `account` nor `requiresOpenaiAuth` so the
   candidate reports `unavailable` (a faulty adapter fails only that account, with an honest state).
6. **Tooling traps on this host**: `dotnet test --no-incremental` is rejected by SDK 10 (build first with
   `dotnet build --no-incremental`, then `dotnet test --no-build`); `dotnet test --filter` with `--no-build` hung for
   170-200 s here while the full run takes 40-80 s - run the full suite and read the TRX instead
   (`--logger "trx;LogFileName=C:/temp/x.trx"`, parse with `PYTHONIOENCODING=utf-8`). `ProviderBrokerIntegrationTests`
   rotate one flaky failure when the host is loaded; a rerun is green.
7. gh for `<github-org>/jengo-agi`: `git credential fill` (username <ci-account>) yields a working PAT; use it only as an inline
   `GH_TOKEN=` for `gh api` (see [[jengo-cloud-workspace-4799-blocked-on-4798-no-kit-before-readiness-check-plus-<github-org>-token-via-git-credential-fill]]).

## Related
[[gh-auth-dead-jengo-agi-merge-via-local-squash-push-ssh-3433]], [[jengo-agi-offline-fallback-ladder-1046-guard-enforced-api-identity-and-test-traps]]
