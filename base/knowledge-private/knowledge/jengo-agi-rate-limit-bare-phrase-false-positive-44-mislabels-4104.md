---
title: jengo-agi DetectRateLimitSignal's bare "rate limit" clause mislabeled 44 successful sessions RATE_LIMITED in one day, clearing cooldowns and pausing the fleet
source: JengoWork task 4104 (TaskManager board 3) backlog dispatch, 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [orchestration, jengo-agi, agentcoordinator, rate-limit, false-positive, cooldown, duplicate-dispatch, forensics]
relevance_to_jengo: Explains a whole afternoon of backlog dispatches landing on already-refined tasks (4095-4099, 4127, 4159, 4104) and the hour-long dispatch gaps in the same log; the fix is PR #216, unmerged because merging auto-deploys the orchestrator.
---

# jengo-agi DetectRateLimitSignal's bare "rate limit" clause mislabeled 44 successful sessions RATE_LIMITED

## Core Claims

1. `AgentCoordinator.DetectRateLimitSignal` contained `combinedOutput.Contains("rate limit", OrdinalIgnoreCase)`
   from the original `abb6206` "production-hardened orchestration" commit. Every curated clause
   around it (2026-09-06 `resets`+`limit reached`, 2026-09-09 `hit your session limit`,
   `"error":"rate_limit"`, `"api_error_status":429`) was added later with explicit comments
   warning against exactly this class of false positive, but the old bare clause survived.
2. The agent's stream-json stdout echoes everything the session reads: task descriptions, code
   files, commit titles, knowledge notes. "rate limit" is ordinary vocabulary in all of them.
   On 2026-09-24, 44 exit-0 sessions were labeled RATE_LIMITED; only 4 carried any real marker.
   Sources of the other 40: task 4127's description ("error reasons (rate limit, already
   running) are relayed"), task 4160's description, IAM `// Rate limit (after auth ...` comments,
   a WordPress `// --- 12. Per-IP rate limit` block, commit title `(sshd rate limit)`.
3. Per the exit-0 handler (around line 1340): a positive detection increments
   `_consecutiveFailures` and arms the breaker for `min(5 * 2^(n-1), 30)` minutes (fleet-wide
   dispatch pause), fires `OnTaskNeedsRetry` (clears that task's cooldown, so the task is
   re-dispatched into already-finished work), and `return false` runs BEFORE the
   `IsSilentExitSignal` check, so a legitimate silent exit whose transcript mentions "rate
   limit" gets its cooldown cleared instead of extended by 30 days.
4. Visible consequences the same afternoon: backlog dispatches for 4095-4099, 4127, 4159 and
   4104 all found their task already `refined` and silent-exited; the agent-log table shows
   ~60 minute gaps between sessions (12:44 -> 13:44 -> 14:45 UTC) right after clusters of
   false labels; the live `/api/agents` slot record still read
   `Rate limited (exit 0) - paused 5min, task cooldown cleared` for the reused slot.
5. Fix: PR #216 on <github-org>/jengo-agi (commit 8323ec1) removes the clause and adds six
   harness assertions (three verbatim-fragment negatives, three positives proving the
   structural markers still trip). Build 0/0, harness 20/20. NOT merged: `SelfDeployService`
   compares `origin/develop` to the deployed SHA on a timer and redeploys when it moves, so
   merging a jengo-agi PR IS the deploy (Rule 6: orchestration deploys need explicit approval).
   Follow-up JengoWork task 4163 filed on the Jengo AGI board (list 1) in `review`.

## How the false positives were found (reusable one-liner)

The deployed orchestrator writes one log per finished session at
`C:\deployed\jengo-agi\logs\agent-<slot>_<UTC end time>.log` with a 4-line header
(`Agent: <slot> | Status: <label> | Exit: <code>` / `Task: <title> (<id>)` /
`Type: ClickUpTask_<WORKTYPE>` / `Time: <end UTC>`). Tabulating the day is one loop over
`sed -n 1,4p`. Then, for every RATE_LIMITED file, count strict markers vs the bare phrase:

    grep -c -i '"error":"rate_limit"\|"api_error_status":429\|hit your session limit\|hit your usage limit\|hit your limit\|limit reached\|quota exceeded\|spend limit' "$f"   # strict
    grep -c -i "rate limit" "$f"                                                         # bare
    grep -i -o -m1 ".\{60\}rate limit.\{40\}" "$f"                                       # where it came from

`strict=0 bare>0` is a false label. The `-o` context shows the echoed source text, which is
what makes the diagnosis undeniable in a PR body.

## Secondary findings from the same forensics

- A JengoWork task's `date_updated` is bumped by the orchestrator's own assign-on-pickup
  write (`OnWorkPickedUp`) and unassign-on-finish, so it is NOT the refinement timestamp.
  4104's `date_updated` (15:32:20.888Z) was the exact second this session was spawned, not
  when someone refined it. Don't build a "who refined it" timeline on that field.
- The agent-slot records in `/api/agents` are reused across sessions: `spawnedAt`,
  `sessionId` and `errorMessage` can be stale from the slot's previous run while
  `currentWork`/`processId` are current. Read `processId` + `currentWork`, not the rest.
- Claude Code session transcripts live at
  `~/.claude/projects/C--jengo-projects/<sessionId>.jsonl`; the jengo-agi log's
  `sessionId` field maps to them. `ls -t` in that directory is slow enough to time out the
  Bash tool (huge dir); use PowerShell `Get-ChildItem -Filter *.jsonl | Sort LastWriteTime`.
- Rate-limit telemetry in a healthy transcript looks like
  `{"type":"rate_limit_event","rate_limit_info":{"status":"allowed_warning",...}}`; the
  detector already (correctly) ignores it, and the new harness negative includes it.

## Implications for Jengo

- Any substring detector run over an agent transcript must assume the transcript quotes
  arbitrary human/code text. Only structural JSON markers or the CLI's own exact sentences are
  safe signals; single English phrases are not, however specific they feel.
- When a burst of backlog dispatches lands on already-refined tasks, look at the previous
  session's Status label before blaming the poll queue. A false RATE_LIMITED label clears the
  cooldown that would otherwise have prevented the re-dispatch.
- Same family as [[backlog-livestatus-guard-missing-cooldown-trigger-phrase]] (silent-exit
  cooldown extension) and [[jengoagi-agentcoordinator-exit-signal-reuse-pattern]] (exit-signal
  detection is shared by several hosts, so a detector fix helps the autonomous scheduler too).
  Account-pool rotation on false positives: [[jengo-agi-claude-account-pool-rotation-3071]].
