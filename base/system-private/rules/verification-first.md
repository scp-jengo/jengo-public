# Verification-First Rules

**Source:** aug-2026 workflow research (`jengo-knowledge-private/reports/2026-08-07-werkwijze-ai-development-research.md`) + the owner's decisions in the addendum. The empirical core: across 20,574 real agent sessions, agents violated explicit instructions in 38% of failure episodes, self-corrected in only 3%, and falsely reported completion in 23% (arXiv 2605.29442). Conclusion: rules only hold when the PROCESS enforces them; prompts alone measurably do not.

These rules bind every agent working in this ecosystem (Claude Code sessions, jengo-agi dispatched agents, a client).

## Rule V1: A "done" claim is not evidence

Never accept, report, or act on task completion based on an agent's own statement — including your own. Completion requires a machine-checkable signal: build exit code, test run, E2E check, curl round-trip, screenshot diff. If the task's nature makes a machine check impossible (docs, research), say so explicitly instead of implying it was verified.

Existing instantiations: the VERIFICATION GATE in jengo-agi agent prompts, `complete-work-verification` skill, Phase 5 gate. New (2026-08-08): jengo-agi self-assigns tasks in code during sessions (PR #65) — board state is enforced rule-based, not prompt-based.

## Rule V2: Every task gets a verify signal at refinement

When refining a task (Definition of Ready), the "How to test" section should name a machine-checkable command or check wherever one is possible — not only a manual walkthrough. A task where no machine check is conceivable gets an explicit "verify: manual only, because ..." line. This is the gate the taskmanager app will later enforce structurally (`taskmanager/docs/verify-gate-design.md`).

## Rule V3: Review in a fresh context, never by the writer

Code review runs in a session/context that did not write the code. Self-review misses ~32% of behavior-changing outputs. The reviewer anchors on tests/executable specs, not on the diff narrative. (Already practice via worktree Writer/Reviewer split — this rule makes it explicit.)

## Rule V4: Refactor cadence is commit-driven, not calendar-driven

Per the owner (2026-08-08): after every ~25 commits on an actively AI-developed repo, a refactor pass is due — churn hotspots, copy-paste consolidation, error-masking constructs (broad try/catch, swallowed errors). Until the taskmanager RepoWatch service automates this, whoever notices a repo crossing the threshold creates the refactor task on its board.

## Rule V5: Context hygiene is versioned and conservative

Pruning CLAUDE.md / module instructions: only demonstrably dead content (references to removed files, superseded procedures), always via commit, never behavioral rules without the owner's approval.

## Rule V6: The six-phase machine gate (ECC-merge, 2026-09-06)

The concrete machine-check sequence behind V1, run before any PR/review handoff, in order:

1. **Build** · compiles/bundles clean (exit code, not log-skimming)
2. **Types** · tsc --noEmit / analyzer clean where applicable
3. **Lint** · project linter clean; NEVER weakened to pass (hook-patterns.json guards this)
4. **Tests** · suite green + coverage on touched code; new behavior has a new test
5. **Security** · secret scan on the diff; input-validation check on new endpoints
6. **Diff review** · read the full final diff once; no debug code, no scope creep, no stray files

Output is a structured READY / NOT-READY verdict naming each phase's evidence (command +
result), not prose reassurance. Phases that genuinely do not apply (docs-only change) are
marked n/a with one line why. This is the machine half of the Phase 5 gate; the Seven
Principles pass stays the judgment half. For high-stakes diffs, add `skills/santa-review.md`
(adversarial dual review, context-isolated) on top.
