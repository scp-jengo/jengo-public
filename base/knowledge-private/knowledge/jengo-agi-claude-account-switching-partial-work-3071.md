---
title: jengo-agi Claude account switching — partial existing work found via transcript + code cross-check
source: JengoWork task 3071, meeting transcripts YI9AK7 + BMWZUL (2026-09-09)
type: pattern
date_integrated: 2026-09-09
tags: [jengo-agi, refinement, meeting-transcript-verification, claude-cli, rate-limit]
relevance_to_jengo: refinement sessions on any ticket citing "the owner already started this" from a meeting
---

## What happened

Task 3071 asked jengo-agi to support multiple Claude Code accounts with automatic
switching when one runs out of tokens, and explicitly said "the owner mentioned he
already started on a switching mechanism — check for existing work in jengo-agi
before starting."

The cited meeting transcript itself (YI9AK7, 20:19:08–20:19:16) is genuinely
uncertain about this: the owner says "ik werk op een mechanismus dat nu in Jengo
ook kan schakelen ... ik heb het al ergens geïmplementeerd, misschien is het
hier, wie weet, ik denk dat het het nog niet geïmplementeerd heeft" — i.e. he
isn't sure himself whether he finished it.

## The pattern

When a task cites a human's own uncertain self-report of prior work ("I think
I already built this, not sure"), don't resolve it from the transcript alone in
either direction — verify against the actual codebase, the same way an
already-shipped PR citation would be verified (skill pitfall #125-class check,
extended here to a spoken claim instead of a written ticket claim).

## What the code check found (ground truth)

`Services/RateLimitAutoProbeSchedulerService.cs` (merged 2026-09-06, direct
merge `fix/ratelimit-credential-watch` → develop) is real, already-shipped work
that matches HALF of what the owner described: it watches the Claude CLI's
credentials file and re-probes the rate-limit breaker within seconds of a
MANUAL `claude /login` account switch, instead of waiting up to 240 minutes.
Its own doc comment is explicit that this is *detection-latency* work only:
"The account this server dispatches under is NOT pooled/rotated automatically
— a human fixes a limited account by running `claude /login` themselves."

The other half — a registered pool of multiple accounts with AUTOMATIC
rotation on breaker-arm, no human `claude /login` needed — does not exist.
Confirmed by grepping the whole repo for `CLAUDE_CONFIG_DIR`: it's read in
exactly one place (that same file, as a fallback for locating the watched
credentials path) and never set as an env var on any of the four
`ProcessStartInfo` spawn sites in `AgentCoordinator.cs` (lines 223, 943, 1285,
1638) or in `AutonomousAgentService.cs`/`SeoVisibilityAgentService.cs`.

## Reusable architectural fact

The Claude CLI already supports `CLAUDE_CONFIG_DIR` as a per-invocation
override for where it reads/writes `.credentials.json`. This is the natural
mechanism for a future multi-account pool: each account = its own
`CLAUDE_CONFIG_DIR` folder, logged in once manually via `claude /login`, then
selected per spawn by setting the env var before starting the process. No
other multi-account primitive exists in the CLI or this codebase today.

## Related — confirms a same-day sibling finding

`[[jengowork-score-fields-preset-without-refinement-3072]]` (task 3072, same
board, refined earlier the same day) documented that pre-set
value/effort/intent_confidence on a still-`backlog` task should not be trusted
as evidence of prior refinement, and that refinement owns all three score
fields to set from its own honest judgment regardless of what's already
sitting there. This task independently repeated the mistake that doc warns
against: 3071 arrived with `value=34,effort=21` pre-set on an unrefined task
(raw description, zero comments — same signature as 3072), and this session
initially left them unchanged out of over-caution about "clobbering someone
else's value," before catching the sibling doc mid-session and correcting to
13/13 (own honest judgment: useful reliability work, not business-critical,
reuses an existing mechanism rather than building new infrastructure — see
the `jengo-agi-claude-account-switching-partial-work-3071` correction comment
on the task itself). Two same-day, same-board instances of the identical
score-field trap is worth flagging as a real pattern, not a one-off — a
refinement session should grep `insights/insights.jsonl` for
"score-fields-preset" (or similarly: recently-touched knowledge on the same
board) *before* deciding whether to trust pre-set scores, not just after.

## Reuse

Any future refinement/implementation touching jengo-agi's Claude account
handling should start from `AgentCoordinator.cs:83-299` (the existing
`IsRateLimited`/`ReportExternalRateLimit`/`DetectRateLimitSignal`/
`ProbeRateLimitAsync` breaker) for detection, and
`RateLimitAutoProbeSchedulerService.cs` for the fast-pickup-on-credential-change
pattern — don't rebuild either. Local meeting transcripts are readable at
`C:\meeting\transcripts\meeting-<ID>-<date>.md` when a task cites a transcript
ID — grep them directly rather than treating the task's paraphrase as the full
context.
