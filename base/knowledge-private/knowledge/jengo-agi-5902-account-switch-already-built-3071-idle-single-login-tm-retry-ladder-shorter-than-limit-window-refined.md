# JengoAGI "auto account-switch on rate limit" (task 5902) - already built, idle, and the real gap is JengoWork's retry horizon

**Date:** 2026-10-19 | **Dispatch:** backlog refinement | **Source:** live meeting IERLFV seq 31-32 (the owner reading a stuck task)

## Core Claims

- The message the owner read on the task ("The handler fire for automated lane '<lane>' failed 5 times ... Last error: ...") is NOT written by jengo-agi. It is the exhaustion comment of TaskManager's `TransitionFireRetryBackgroundService` (task 5524): original fire + 4 retries on the `TransitionEvents:RetryDelaysMinutes` ladder `1,5,15,60` = ~81 minutes, then a system comment and (optionally) an alert task on board 28.
- The "Last error" text is the 503 response snippet from jengo-agi `POST /api/transition-contracts/execute`: `{success:false, reason:"Rate limited until ...", refusalCode:"rate_limited", capacityDiagnostics:"activeSlots=..."}`. TaskManager maps any 503 to outcome `refused_capacity` (`TransitionEventService`), so a rate-limit refusal and a slot-cap refusal look identical to its sweep.
- Automatic account switching on rate limit already exists and is in the deployed DLL: `ClaudeAccountPool` (task 3071) + `AgentCoordinator.ArmRateLimitBreaker` rotate synchronously the moment the breaker arms and clear the breaker. It is a complete no-op with < 2 accounts. Live state on 2026-10-19: no `claude-accounts.json` in `C:\deployed\jengo-agi`, and `get_provider_status` lists only identity `default` ("CLI default login"). So the rotation never had anything to rotate to.
- Rate-limit windows outlast the ladder: breaker backoff is up to 240 min (spend limit) and Claude's usage window is ~5 h, vs an 81 min retry horizon. Even with a pool, if every pooled account is limited the sweep gives up before capacity returns.

## Mechanism (what a spec must therefore contain)

1. TaskManager: a `rate_limited` refusal must not consume the attempt budget; retry on a flat ~15 min cadence (each 503 costs nothing, no CLI session starts) up to a 12 h ceiling measured from the FIRST fire (a retry log row must not reset the clock), then the existing exhaustion comment/alert.
2. jengo-agi: put `retryAfterUtc` (breaker-until) in the 503 body and say "no spare account" when the pool has < 2 entries.
3. Human step, not codeable: `claude /login` for a second account into its own `CLAUDE_CONFIG_DIR` and list it in `claude-accounts.json`. The pool reads that file once in its constructor, so it needs a service restart (orchestration deploy rule: the owner's go-ahead).

## Implications for Jengo

- Before specifying "add automatic X" check whether X exists and is merely unconfigured: `git grep` the feature noun on `origin/develop` (the local jengo-agi clone was 18 commits behind), then check the deployed folder and the live status tool. Here the answer changed the whole task.
- A cross-service error message in a UI comes from the service that renders it, not the one that caused it; grep the exact phrase in BOTH repos (`Last error` found it in taskmanager in one query).
- Overlap checked: [Queue transition-contract dispatches instead of refusing with 503 when all agent slots are busy] (5528, refined) covers busy slots only; independent.

## Connections to Existing Knowledge

- `jengo-agi-5887-echoed-text-trips-rate-limit-and-auth-death-breakers-refined-read-result-event-not-stdout.md` (the same breaker, false-arming side)
- Task 3071 (ClaudeAccountPool), task 5524 (fire retry sweep), task 5528 (queue instead of 503)

## Actionable Takeaways

- Refinement result: title "Keep retrying automated-lane fires through a Claude rate limit instead of giving up after 5 tries", status refined, value 21 / effort 8 / urgency 13 / risk 25 / intent_confidence 58.
- Open for the owner: second login = another subscription or an API-key identity; is 12 h the right ceiling.

## Update - the refined spec was overwritten right after the refined move (same session)

After the description PUT (response showed 2446 chars) and the `{"status":"refined"}` PUT, a final GET returned the ORIGINAL meeting text translated to English as description (889 chars) and an English retitle ("JengoAGI: automatic account switch on rate limit"). Status and all score fields were untouched; `date_updated` equalled the status PUT's time, so the late write landed at (or within ~0.5 s of) the backlog->refined move. Nothing else had commented. Restoring with a name+description-only PUT held (stable for 60+ s, `date_updated` unchanged).

- Cause NOT confirmed. Candidates: a title/description English-translation step (task 3075 language rule) that reads the task at creation (07:54 UTC) and writes late, or a hook on the refined transition. Not tested by moving the status again.
- Rule: after the status PUT, re-GET and check `name` and a unique substring of the description (e.g. `**Done when**`), not only the score fields. Same family as the PUT-payload clobber notes (`jengowork-put-payload-msys-tmp-trap-corrupts-live-task-3222.md`).
- A restore PUT on a task already at `refined` is legitimate when the only thing that changed it is your own session's overwritten work; post one short comment saying so.
