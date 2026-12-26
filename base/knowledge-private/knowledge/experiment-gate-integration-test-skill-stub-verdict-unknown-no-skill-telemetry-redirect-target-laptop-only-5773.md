# Experiment 2026-09-09-integration-test-skill-stub: verdict `unknown` - no skill telemetry, redirect target only on the laptop

**Task:** 5773 (JengoWork board 1), 2026-10-18. Gate flag: `experiment_proposed` at
`events/session.jsonl:866` (task 2981, commit `6a07580`, target `skills/integration-test.md`)
had no `experiment_verdict` after 5+ sessions. Sibling flag: task 5782 for the same change under
the id `2026-09-06-integration-test-skill-stub` (`events/session.jsonl:1213`, same commit, same
task 2981) - it can reuse everything below, but should re-check the numbers itself.

## What was judged

Expected effect: a session that used to reach for the standalone integration-test skill follows
the stub's redirect to `complete-work-verification` plus `rules/verification-first.md` V6, so
test-discipline guidance lives in one place.

## Findings

- **No session touched the stub.** Structured scan (tool_use blocks only) of all 4934 retained
  Claude transcripts on the orchestration host, 2026-09-17 to 2026-10-18: zero `Skill` calls for
  `integration-test`, zero reads of `skills/integration-test.md`, zero `Skill` calls for
  `complete-work-verification`. The nine raw-text hits were passive: this session, a secret-scan
  listing of the file's old pre-stub content (task 5368), a rule-text mention, an experiment list.
- **The redirect target is not on this host.** `complete-work-verification` lives at
  `C:\Users\<user>\.claude\skills\complete-work-verification\SKILL.md` (the owner's laptop profile,
  per `jengo-skill-verification-audit-2026-06-19.md`). Neither OS account on
  the dev server has it, and `jengo-system-private/skills/` does not either. Autonomous sessions
  can only follow the V6 half of the redirect; V6 exists in the repo.
- **No baseline, no telemetry.** Skill invocations are not logged anywhere durable except the
  Claude transcripts, which keep ~30 days. The window 2026-09-09..09-17 (the days right after the
  stub) is already gone, and there is no pre-stub count of how often the skill was used. So "nobody
  reached for it" cannot be told apart from "nobody ever did".

## Why `unknown`, not `worked` or `failed`

`worked` needs an observed session that wanted regression/integration-test discipline and landed
on V6; none is on record. `failed` needs divergent or stale test instructions, or a session stuck
on the stub; also none (the stub is 3 lines, nothing to drift). Same call as tasks 2538
(`exp-1638-css-swap-verify`) and 5740 (`2026-09-06-ecc-hook-extension-layer`).

## Reuse

- To judge a skill-stub or skill-merge experiment later, scan transcripts for `tool_use` blocks
  (name `Skill`, or Read/Bash of the path), not raw text: raw grep also hits prompts, scan
  output and the gate tasks themselves. Do it within 30 days of the change.
- A merge that redirects to a user-level skill is only half-reachable for headless sessions.
  If the redirect should hold everywhere, point the stub at the in-repo rule (V6) first and name
  the user-level skill as the optional second step. Not changed here (harness edit = new
  experiment proposal); worth folding into the next skill-stocktake pass.
- Before the next skill merge, add one line to the proposal on how usage will be observed
  (e.g. a counter in `events/`), otherwise the gate will land on `unknown` again.
- Closing a verdict-only task: `testing` needs a merged PR (see
  `experiment-gate-hook-layer-block-flip-pr19-left-open-warn-findings-not-persisted-5740.md`),
  so the task rests in `feedback` with a one-line ask to close it.
