---
title: JengoMail durable outbox state machine (task 5190) and merging the overlapping Sent-copy PR (5192)
source: JengoWork task 5190, <github-org>/jengomail PR #69 (includes PR #68)
type: pattern
date_integrated: 2026-10-09
tags: [jengomail, outbox, smtp, state-machine, idempotency, merge, windows, line-endings]
relevance_to_jengo: any "sent but not really sent" ticket in JengoMail, and any time two open PRs rewrite the same service
---

# JengoMail durable outbox + merging two overlapping PRs

## Core claims

1. **"Sent" must be a state with a proof, not a mood.** `smtp_accepted` is the only status that means "the server took it", and it says so (no delivery confirmation). Queue, approval and an exception never read as sent: the send endpoints answer `queued`, `sent:false` plus a status URL; the UI shows the real status.
2. **Seven statuses, one row per mail, every path.** queued, scheduled, sending, smtp_accepted, failed, cancelled, unknown on `OutboxQueueItem`; manual, scheduled, draft, proposal, policy, agent, API, MCP and the briefing all use it (the briefing used to call SMTP directly and swallow errors).
3. **Transitions are conditional UPDATEs.** Whoever wins the UPDATE owns the transition, so parallel workers and cancel-vs-claim races need no locks and survive a restart. A lease marks a dead worker.
4. **Classify SMTP failures by phase.** Refusal, auth, no connection = certainly not accepted (backoff, then failed). Timeout or dropped connection after DATA = `unknown`: reconcile via the Sent folder on the fixed Message-ID, then the *user* decides. Never auto-retry an uncertain send.
5. **Fix the Message-ID at queue time**, not at send time, so every attempt, reconciliation and the Sent copy talk about the same mail.

## Merging with the Sent-copy PR (#68)

- Both PRs rewrote `OutboxService.SendClaimedItemAsync` and `SmtpService.SendAsync`. A trial merge in a throwaway worktree (`git worktree add --detach C:/temp/trial HEAD; git merge --no-commit <other>`) sized it before committing to anything: 7 content files, 12 hunks.
- Resolution rule: keep the state machine, and call the other PR's seam at the one point where acceptance is recorded: serialize the exact MIME *before* `DeliverAsync`, then `SentCopyService.RecordAcceptedAsync` right after the accept is persisted; a failure there appends a note to the proposal result and never touches the accepted status. Where both sides added a table/tool/api method, keep both.
- Tests of the other PR assumed the old semantics: item status `sent` became `smtp_accepted`, scheduled items have status `scheduled`, an unclassified exception now means `unknown` not `failed`. Adapt their assertions to the new contract; do not weaken the new one.

## Trap: Python text mode rewrites LF files as CRLF on Windows

`open(p).read()` / `open(p,'w').write()` on this host silently converted five LF files (App.css, api.ts, types.ts, en.ts, nl.ts) to CRLF. `git diff` looked normal in a terminal, but a later merge showed a whole-file 1600-line conflict in App.css. Fix: read and write bytes (or `newline=''`), assert `b"\r\n" not in data` before and after, and check `git diff --stat` for a line count that is far larger than the edit. Recovery (unpushed commit): convert back to LF and `git commit --amend`.

## Other gotchas

- A reused worktree without `frontend/node_modules`: `npm ci` fails on lockfile drift; a directory junction to a sibling worktree's `node_modules` (same package.json) works and is not tracked.
- `todo -> busy` first (with the score), then the comments, then `review`: no dead round trips this time ([[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]).

## Connections

- [[jengomail-sent-copy-durable-outcome-plus-in-process-imap-smtp-e2e-rig-5192]] (the Sent-copy half and the fake IMAP/SMTP rig used for the live run)
- Follow-up filed: task 5202 (feed bounces/DSNs into the send status).
- Not deployed: live is `ef5653a`; deploy needs the owner's go, then run `GET /api/proposals/outbox/incidents`.
