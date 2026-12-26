---
title: jengo-agi 5361 - "validated experience learning" must start from the fact that the existing experiment gate proposes 78 changes but judges 6, with no baseline, and that run records carry no strategy, worker or cost
source: JengoWork board 1 task 5361, backlog refinement session 2026-10-12
type: pattern
date_integrated: 2026-10-12
tags: [jengo-agi, refinement, self-optimization, experiment-gate, holdout, baseline, anti-reward-hacking, 5361, 5360, 5140, 4280, 1117]
relevance_to_jengo: before specifying any "Jengo learns from its own runs" feature, measure how much of the existing learning loop is actually closed (verdicts vs proposals, baseline, independent outcome) and name the one lever the first pilot may move
---

# The ask

"Validated experience learning and safe self-optimization": record objective, strategy, selected worker, trace IDs, independent outcome, intervention, cost and reusable lesson per run; promote only tested strategies (holdout, baseline, scoped approvals, versioned policy, rollback, anti-reward-hacking checks); done = >= 20 comparable runs, before/after measures, a documented improvement OR negative result, a rollback demonstration. No autonomous production self-modification without approval.

# Outcome

Refined (was `backlog`; creator-seeded value 8 / effort 8 / intent_confidence 92 replaced by 21 / 21 / 62, urgency 5, risk 55). Title: "Let Jengo AGI learn from verified run outcomes and promote only tested strategies, with approval and rollback". Description 2474 chars (drafts 2733 -> 2674 -> 2581 -> 2474; the 2485 cap needs four trim passes). Moved to `refined` with an explicit status PUT; the combined description+value+effort+urgency+risk+intent_confidence PUT returned `backlog` again (auto-advance did not fire, third confirmed time with extra score fields).

# What exists (jengo-agi origin/develop, 2026-10-12)

| Concept | Where | Gap for this task |
|---|---|---|
| Run record | `TaskOutcomeRecord` + `RunCorrelation` (4114/4119, `task-outcomes.json`) | success, times, error, repo, branch, runId, KnowledgeVersion; NO strategy version, worker, model, cost, task class, intervention |
| Experiment gate | `ExperimentGateService` / `ExperimentGateSchedulerService` (1117), events in `jengo-knowledge-private/events/session.jsonl` | measured today: 78 distinct `experiment_proposed`, 6 distinct `experiment_verdict` (5 worked, 1 unknown, 0 failed); `REJECTED_EXPERIMENTS.md` is still empty. Verdicts are one self-written line, no baseline, no holdout |
| Lesson injection | `KnownProjectContextService` (788): up to 6 knowledge notes whose FILENAME matches the project slug | never compared with outcomes; the natural first lever to A/B |
| Approval | `IntakeDecisionEngine` escalate path + `IntakeDecisionRecordStore` (4046, done) | reuse instead of a new approval system (4280 made the same assumption) |
| Test evidence | 5140 test-repair-retest pipeline, PR #256 (review, unmerged, self-deploys on merge) | evidence file shape is read by the 5141 deploy gate; use as an outcome source once merged |
| Worker/model/cost fields | 5360 (refined) plans the same optional run-record fields | whoever lands first adds them, the other reuses |
| Closed-loop proof | 4280 is only `planned` (restart/replay/approval work NOT built) | not a blocker for the ledger; described as "build on" only |

# Findings that shaped the spec

1. **The existing self-optimization loop is open.** Proposals are cheap to emit and almost never judged (6 of 78), so "learning" today is accumulation, not validation. The new work must reuse the experiment-gate events as the ledger rather than start a second one, and add what it lacks: a baseline arm, an assignment the agent cannot choose, and an outcome the agent does not write.
2. **Independent outcome must exclude every agent-written field.** Self-reported `implementation_confidence`/`review_confidence`, status moves and comments are all optimizable by the thing being optimized. Candidate independent signals that already exist: merged PR + CI/test evidence (5140), a review verdict from a different session, `human_acceptance` (server 403s agent writes), reopen/`regression_count` within 14 days.
3. **Arm assignment = stable hash of the task id**, inside an approved envelope (task class, max runs, max cost, expiry). A treatment arm on real tasks is itself a production behaviour change, so the envelope needs a human approval; promotion needs a second one.
4. **20 runs is a pilot, not proof.** The spec says so: the report shows uncertainty and a negative or inconclusive result counts as done. Do not let an implementer tune the metric until 20 runs "win".
5. **Anti-gaming tests are part of Done:** a candidate that touches the scorer, holdout or approval path is rejected; metrics are judged together (cheaper but more reopened fails).
6. **Holdout precedent:** the Wave evolution pool note (3970) already argued that the loop, not the candidate, must own the holdout.

# Open points posted for the owner (not blocking slice 1)

1. Pilot lever: assumed knowledge-note selection in dispatch prompts (low blast radius); worker/model routing overlaps 5360.
2. Independent outcome per task class (the list in finding 2).
3. the owner approves each trial envelope and each promotion.
4. 20 runs = pilot-level evidence only.

# Ops notes

- The task URL slug (`.../task/ZR62TD7tYF`) is NOT an API id: `GET /api/v2/task/ZR62TD7tYF` returns the SPA index.html (200, not JSON). Use the numeric id (5361).
- Python `json.load` on a curl output that is HTML fails with "Expecting value: line 1 column 1" - that error means "wrong id form", not "task missing".
- Build the PUT body with Python from a Write-tool text file and assert `len <= 2485` before curl, chained with `&&`; then compare name/description in the PUT response to the payload and scan for `??`/U+FFFD (none this time).

# Related

- `jengo-agi-5360-capability-registry-refined-run-outcomes-lack-worker-model-cost-routing-may-only-narrow-executionguard.md` (shares the run-record extension and the "creator-seeded 8/8/92 was not trustworthy" pattern)
- `experiment-gate-first-real-proposed-verdict-pair-1117.md`, `experiment-gate-task-races-own-bulk-consolidation-1819.md`
- `wave-board76-evolution-pool-3970-loop-owns-holdout-and-seeded-ranking-operators-belong-to-3964-and-postmessage-of-candles-costs-2s-per-worker.md` (holdout owned by the loop)
- `rsi-recursive-self-improvement-fractal-search.md`
