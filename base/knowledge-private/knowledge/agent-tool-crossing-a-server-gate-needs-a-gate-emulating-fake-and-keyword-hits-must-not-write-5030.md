# A tool that crosses a server gate needs a gate-emulating fake; a keyword hit must not be allowed to write (task 5030, PR #251)

Date: 2026-10-17. Project: a client project board / jengo-agi + jengo-system-private (`tools/task-imagery`).
Origin: review round 1 of the missing-imagery routine (CHANGES REQUESTED, then fixed in `fce06b4` + PR #251 `a579d2e`).

## What went wrong (two defects, both invisible to a green test suite)

1. **The hand-off could never complete.** The tool posted `[IMAGERY] ...` and then PUT the task into `needs input`.
   The TaskManager human-input gate (task 5426, `VerifyGateService.IsValidInputSummary`) refuses an agent's move into
   a human lane with 422 `input_summary` unless the agent's NEWEST comment has, as its first non-blank line,
   `**What I need from you:** <one sentence, max 120 chars>`. Every test passed because the fake API and the fake HTTP
   server both answered 200 to any status PUT. The two outcomes that ARE the "human check before images go live"
   requirement (`needs-approval`, `blocked-missing`) would have posted a comment and left the task where it was, while
   the dispatch hook told the session "the tool already set `needs input`, emit HUMAN_ONLY" (30-day cooldown on a task
   that is not in a human lane).
2. **A keyword hit wrote to ordinary tickets.** `extract_requirements` falls back to a generic `image:title`
   requirement when the title/description merely match "add ... image". Real code task 4587 ("Add an orb face image
   picker to the visit-platform admin") produced it; `run --apply` then posted "the approved images could not be
   found" and tried to move the task. `--allow-generic` only gated generation, not the comment and the move. 6 of 9
   sampled code tasks on the board got that requirement.

## Fixes that generalise

- **Write the gate's rule into the fake, from the server source, with independent constants.** `input_gate.py`
  mirrors `IsValidInputSummary` (first non-blank line, ordinal prefix, 1..120 chars) and is used by BOTH the duck-typed
  fake API and the local fake HTTP server. It does not import the tool's constants, so drift between tool and server
  fails a test. Mutation proof: 17 tests fail against the pre-fix tool, including the old gated-move tests.
- **Make the caller able to tell "moved" from "asked to move".** `set_status` returns `moved` (HTTP < 300, no `err`,
  no `gate`, landed status matches); `run` returns `waiting_on_human`. A session may emit `HUMAN_ONLY:` only when that
  is true. A 200 can carry `err` and a gate answers 422: the status code alone proves nothing.
- **Changing a comment's shape breaks every `startswith(MARKER)` detector.** The report now sits inside `<details>`
  below the ask, so the idempotency check (`already-ran`), the brief's agent-comment filter and the "human replied
  after" logic use `has_marker` (marker at the start of ANY line). A human quoting the marker mid-sentence still does
  not count. Test the re-run, not just the first run.
- **A signal that comes only from a keyword is not permission to write.** No asset list = the outcome is
  `generic-needs-confirmation`: no comment, no move, no upload, no search, even with `--apply`; a human flag
  (`--allow-generic`) is the only way through. Regression fixture = the real wording of task 4587. The dispatch hook
  says the same in one sentence so the session treats it as a normal ticket.
- **A per-run cap must count the thing that costs money.** `--max-generate 3` counted requirements; with 2 attempts
  each a run could make 6 images. It now counts attempts and hands the remaining budget (also bounded by the daily
  ledger) to each requirement.

## Reuse

Any tool that moves a JengoWork task into `needs input` / `blocked` / `feedback` (watchdog prompts had the same bug,
see watchdog-4967): post the comment that leads with `**What I need from you:**` FIRST, then PUT the status, and read
the PUT body for `gate`/`err`. Any fake of the JengoWork API in a test should refuse that move without the lead line.
Related: `jengowork-agent-testing-lane-gate-blocks-status-put-globally.md`, task 5426 (input_summary gate).
