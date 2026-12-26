# Experiment 2026-09-06-ecc-instinct-layer: verdict `failed` reviewed and approved, with two caveats

**Task:** 5741 (JengoWork board 1), review 2026-10-18. Verdict commit `4cd303c` on knowledge origin/main.
Expected effect (proposal `events/session.jsonl:1207`): within 2 weeks at least one injected instinct
with confirm-count > 0 that demonstrably prevented a repeat error, and wrap-ups structurally add instincts.

## Re-counted from origin/main `instincts/instincts.jsonl`

- 92 rows, all active. 59 created on 2026-09-06 (seed + mined), 33 after.
- Zero confirms: `instinct.py confirm` and `weaken` always set `updated = now`, and no row has
  `updated != created`. This is a sound proxy; confidence values alone are not (seeds start at 0.9).
- The verdict text said "1 in the last 3 weeks"; the file has 3 (2026-10-07 x2, 2026-10-17). Small
  overstatement of the decline, no effect on the verdict.
- Exactly one verdict line and one proposal line for the id.

## Why `failed` stands

The pre-registered measure (confirm-count > 0) is 0 after 6 weeks, on the machine where capture worked.
The design relied on a model-driven step 2 in wrap-ups and that step is never run. That is a genuine
failure of the design as written. `REJECTED_EXPERIMENTS.md` should therefore be read as "model-driven
confirm does not happen", not "instincts are useless".

## Caveat 1: the test only ran on half the fleet

All 33 additions are commits by `owner` (interactive sessions on the old dev machine, where `E:`
exists) until Jengo's single add on 2026-10-17. On the orchestration host:

- `tools/instinct.py` hard-coded `E:/...` and failed with FileNotFoundError until task 4007 (PR #23,
  2026-10-17) added a resolver.
- `engine/session_start_hook.py` still hard-codes `E:/...`, fails open (no output), and is not in this
  host's `~/.claude/settings*.json`. Autonomous sessions never saw an injected instinct.
  Tracked in task 5698 (refined, A/B for the owner): see
  `engine-hooks-5698-no-hook-registered-on-this-host-path-fix-alone-injects-nothing.md`.

A retry with an automatic confirm plus a working hook on this host is new evidence, not a blocked dead end.

## Caveat 2: the gate reads a diverged clone, and the log cannot take a correction

- `ExperimentGateSchedulerService` loads `jengoRoot/jengo-knowledge-private` (the local clone, ahead 653 /
  behind 1381 vs origin). That clone lacks 15 of the 24 verdicts on origin, this one included (local: 9
  verdicts, 72 unjudged proposals; origin: 24 verdicts, 62 unjudged). Verdicts pushed from a scratch clone
  are invisible to the gate and to its `REJECTED_EXPERIMENTS.md` projection until the clone is reconciled.
  Re-nag is limited because the gate keeps nagged proposal ids as dedupe state.
- `RenderRejectedExperiments` projects every `failed` verdict and the log is append-only, so a later
  `unknown` for the same id would not remove the entry. Pick `failed` vs `unknown` carefully the first time:
  when the test was confounded (host, missing telemetry), sibling gates 5740, 5773 chose `unknown`.

## Reuse

For a "layer X works" experiment, check per host which half of the loop actually ran (hook registered,
store path resolves, tool writes) before choosing `failed`; `git log --format=%an` on the store shows which
machine produced the data.
