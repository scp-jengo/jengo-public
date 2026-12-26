# Experiment gate — expected-effect notes for every harness change

**Since:** 2026-09-05 (JengoWork task 1117) · **Schema:** `jengo-knowledge-private/events/SCHEMA.md`
**Enforced by:** jengo-agi `ExperimentGateSchedulerService` (daily cron) + wrap-up Step G in every dispatch prompt

## The rule

Rules, skills and CLAUDE.md files are Jengo's own harness. Changing them is an **experiment**,
and experiments without measured outcomes are how ineffective changes stick around forever and
failed approaches get retried with no memory that they failed.

Therefore, every commit touching:

- `jengo-system-private/rules/`
- `jengo-system-private/skills/`
- any `CLAUDE.md` file

MUST be accompanied by ONE `experiment_proposed` event (appended to
`jengo-knowledge-private/events/<role>.jsonl`, usually `session.jsonl`) stating in one line what
observable effect the change is expected to produce. See `events/SCHEMA.md` for the exact line
shape (payload: `id`, `target`, `expected_effect`; `refs.commit` = the sha).

`payload.target` MUST be the bare repo-relative path exactly as `git log --name-only` reports it
from the repo root (e.g. `CLAUDE.md`, `skills/clickup-refinement.md`, `rules/hook-patterns.json`)
— NOT a descriptive string like `jengo-system-private/CLAUDE.md (some bullet list)`.
`ExperimentGateService.HasMatchingProposal` matches a harness commit as "already proposed" via
`string.Equals` on this exact path (in addition to the `refs.commit` prefix match) — a
descriptive/prefixed target never equals the bare path, so it silently fails BOTH match axes and
the commit gets flagged as unproposed anyway. Confirmed on task 2538: 3 of the batched
backfill proposals used a descriptive target and needed a follow-up corrective entry
(`2026-09-07-claude-md-batch-target-path-fix` etc.) with the bare path before they'd actually
resolve.

## The loop

1. **Before changing anything:** read `jengo-knowledge-private/knowledge/REJECTED_EXPERIMENTS.md`
   (also loaded at session startup, BOOTSTRAP.md Phase 2). If your intended approach is listed
   there, it is a documented dead end — do NOT retry it without new evidence.
2. **With the change:** append the `experiment_proposed` event in the same session as the commit.
   `refs.commit` MUST be the actual content commit's own sha (the commit whose diff makes the
   change), never a later `git merge`/pull commit sha captured via a post-merge `git rev-parse
   HEAD`. A merge-commit sha doesn't match the flagged commit by prefix or by `payload.target`
   path, so the gate's own de-dupe treats the change as still-unproposed and re-flags it — this
   is exactly how task 2538's `exp-1638-css-swap-verify` proposal (session.jsonl:441, correct
   content but cited merge commit `651e398c`) got a duplicate flag for its real content commit
   `e1152ba2` the same day.
3. **Later:** a session that can judge whether the expected effect actually happened appends an
   `experiment_verdict` event (`worked` / `failed` / `unknown` + one-line evidence, same
   `payload.id`).
4. **Automatically:** failed verdicts are projected into `knowledge/REJECTED_EXPERIMENTS.md`
   (generated file — never hand-edit); harness commits with no proposal, and proposals with no
   verdict after 5 sessions, are flagged as JengoWork tasks by the daily gate.

## Why this shape

- One line each — the gate must stay cheaper than the change itself.
- Events, not prose: reflection.log.md stays the human narrative; the gate needs the typed,
  greppable machine layer.
- Flags are JengoWork tasks, never WhatsApp: task creation needs no send gate, and the
  the owner-only WA gate stays untouched.

## Rules for ANY automated scanner filing JengoWork tasks (task 2585)

On 2026-09-06 this gate's own commit-flag loop (and, separately, the SEO-visibility mission)
dumped 35+ near-identical, unscored `[experiment-gate]` tasks straight into `todo` — one per
commit — flooding the human-prioritized queue and requiring a manual cleanup (task 2538). `todo`
is where a HUMAN has already decided what to work on next; an agent finding a problem has not
made that decision and must never file directly into it. Every scanner that creates JengoWork
tasks from automated findings (this gate, the SEO-visibility mission, and any future one) MUST
follow all four rules below:

1. **File in `refined` (or `backlog`), never `todo`.** A finding is a candidate for
   prioritization, not a pre-approved next action.
2. **Set `value`/`effort`/`urgency`/`intent_confidence` on every created task** (see
   `JengoWorkMonitor.CreateTaskAsync`'s optional score params; creating past `backlog` without
   `urgency` is a 422 since TaskManager task 5253) — scored per finding from the
   scanner's own evidence, never a copy-pasted constant across dissimilar findings. Fixed
   constants are only acceptable for a genuinely uniform, mechanical finding class (e.g. this
   gate's own harness-commit flag — see `HarnessFlagValue`/`HarnessFlagEffort`/
   `HarnessFlagUrgency`/`HarnessFlagIntentConfidence` in `ExperimentGateService.cs`); a scanner producing varied
   findings (e.g. SEO/AI-visibility audits) must have the agent judge each one.
3. **Dedupe against the FULL task history before creating anything** — fetch every status
   (`?include_closed=true`, no status filter), not just open work, and match on the underlying
   issue rather than exact wording. Never re-file a finding that already has a task in any
   status; comment on the existing one only if its state genuinely changed.
4. **Batch same finding-class items into one rolling task, never one per commit/URL/instance.**
   Append new evidence (a commit sha, a URL, an occurrence) as a new bullet to an existing OPEN
   task for that same finding class/repo/site; only create a new task when none exists yet.

`jengo-system-private/tools/startup/missions/seo-visibility.md` (Phase 3) already implements
rules 3-4 for its own findings and is the reference implementation for the dedupe/batch shape;
this gate's `ExperimentGateService.FlagUnproposedHarnessCommitsAsync` is the reference
implementation for rules 1-2-4 together (delegate-injected so it's unit-testable without a live
JengoWork server — see `JengoAGI.Tests/ExperimentGateServiceTests.cs`).
