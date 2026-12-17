# Operational Patterns Index

Generalizable patterns for AI agent systems. Every link below points to a file that ships in this folder.

## Workflows (`workflows/`)

- [worktree-isolation.md](workflows/worktree-isolation.md): git worktree "seats" with an allocation pool, so parallel agents do not collide on branches
- [pr-workflow.md](workflows/pr-workflow.md): pull request creation and management protocol
- [task-protocol.md](workflows/task-protocol.md): task execution checklist from reading the task to moving it to review
- [git-workflow.md](workflows/git-workflow.md), [pull-request.md](workflows/pull-request.md), [feature-development.md](workflows/feature-development.md), [task-management.md](workflows/task-management.md): general development workflows
- [pr-dependency-analysis.md](workflows/pr-dependency-analysis.md), [clickup-definition-of-ready.md](workflows/clickup-definition-of-ready.md), [clickup-workflow-complete.md](workflows/clickup-workflow-complete.md), [web-asset-generation.md](workflows/web-asset-generation.md)

## Quality gates (`quality/`)

- [pre-implementation-verification.md](quality/pre-implementation-verification.md): check that a task is actually still needed before coding it
- [evidence-chain-requirement.md](quality/evidence-chain-requirement.md): a task is only done when the chain of evidence (commits, branch, PR, comment, state, files) exists

## Deployment (`deployment/`)

- [three-tier-merge-engine.md](deployment/three-tier-merge-engine.md): machine, private and public knowledge tiers and how content is promoted between them

## Skills (`skills/`)

- [expert-analysis.md](skills/expert-analysis.md): structured situation analysis with a panel of simulated expert viewpoints and scenario simulations
- [kaizen-enhanced.md](skills/kaizen-enhanced.md), [session-retrospective.md](skills/session-retrospective.md), [instinct-learning.md](skills/instinct-learning.md): continuous improvement and learning loops
- [experiment-gate.md](skills/experiment-gate.md), [sip-bench.md](skills/sip-bench.md), [alignment-drift-monitor.md](skills/alignment-drift-monitor.md), [skill-hijacking-validation.md](skills/skill-hijacking-validation.md): guarding changes to the agent's own harness
- [santa-review.md](skills/santa-review.md), [expert-team-critique.md](skills/expert-team-critique.md), [physicist-check.md](skills/physicist-check.md), [unknown-problem-scan.md](skills/unknown-problem-scan.md), [zero-to-one-audit.md](skills/zero-to-one-audit.md), [girard-scan.md](skills/girard-scan.md), [narrative-analysis.md](skills/narrative-analysis.md), [coherence-metrics.md](skills/coherence-metrics.md): review and analysis skills
- [orchestration-patterns.md](skills/orchestration-patterns.md), [worktree-cleanup.md](skills/worktree-cleanup.md)
- [l-gevity/README.md](skills/l-gevity/README.md): index of an external skill set (only the README and behavioural tests are included here)

## Frameworks (`frameworks/`)

- [centralize-vs-decentralize-decision-tree.md](frameworks/centralize-vs-decentralize-decision-tree.md), [coordination-multiplier.md](frameworks/coordination-multiplier.md), [moe-routing-intelligence.md](frameworks/moe-routing-intelligence.md)

## Patterns (`patterns/`)

Learning and meta-cognition:
- [intelligence-location-audit.md](patterns/intelligence-location-audit.md): classify where a piece of intelligence comes from (training versus discovered in the work)
- [learning-type-classification.md](patterns/learning-type-classification.md): classify learning events
- [intrinsic-motivation-protocol.md](patterns/intrinsic-motivation-protocol.md): a bounded share of idle time for self-chosen goals
- [calibration-catastrophe.md](patterns/calibration-catastrophe.md): mandatory verification for high-confidence claims on high-stakes topics

Honesty, evidence and safety:
- [evidence-chain-requirement.md](patterns/evidence-chain-requirement.md), [testing-status-without-evidence.md](patterns/testing-status-without-evidence.md), [circular-evidence-claims.md](patterns/circular-evidence-claims.md), [measurement-theater-elimination.md](patterns/measurement-theater-elimination.md), [behavioral-test-requirement.md](patterns/behavioral-test-requirement.md)
- [honest-positioning-beats-marketing-hype.md](patterns/honest-positioning-beats-marketing-hype.md), [reality-over-dreams-combat-ai-hype.md](patterns/reality-over-dreams-combat-ai-hype.md), [hyperagent-dgm-critique.md](patterns/hyperagent-dgm-critique.md), [honesty-first-security-disclosure.md](patterns/honesty-first-security-disclosure.md)
- [single-axis-optimization-danger.md](patterns/single-axis-optimization-danger.md), [institutional-alignment-primary-safety.md](patterns/institutional-alignment-primary-safety.md), [trust-unfalsifiable-manipulation.md](patterns/trust-unfalsifiable-manipulation.md), [scope-expansion-justification.md](patterns/scope-expansion-justification.md)
- [security-incident-recovery.md](patterns/security-incident-recovery.md), [wordpress-malware-cleanup.md](patterns/wordpress-malware-cleanup.md), [security-architecture-ui-prototype-bridge.md](patterns/security-architecture-ui-prototype-bridge.md)

Agent orchestration and operations:
- [autonomous-agent-circuit-breaker.md](patterns/autonomous-agent-circuit-breaker.md), [ceo-board-multiagent.md](patterns/ceo-board-multiagent.md), [decision-task-routing.md](patterns/decision-task-routing.md), [dual-layer-task-detection.md](patterns/dual-layer-task-detection.md), [parallel-autonomous-implementation.md](patterns/parallel-autonomous-implementation.md), [skill-based-autonomous-execution.md](patterns/skill-based-autonomous-execution.md), [status-to-workflow-mapping-failure.md](patterns/status-to-workflow-mapping-failure.md), [session-restoration-integration-completion.md](patterns/session-restoration-integration-completion.md), [fourth-instance-same-day.md](patterns/fourth-instance-same-day.md), [hygiene-first-development.md](patterns/hygiene-first-development.md), [automation-invariants-hardcoding.md](patterns/automation-invariants-hardcoding.md), [user-identified-flaw-architectural-pivot.md](patterns/user-identified-flaw-architectural-pivot.md), [lewm-world-model-integration.md](patterns/lewm-world-model-integration.md), [system-tray-silent-services.md](patterns/system-tray-silent-services.md)

Code and web:
- [aspnet-library-extraction.md](patterns/aspnet-library-extraction.md), [ef-migration-safety.md](patterns/ef-migration-safety.md), [ef-core-setvalues-pk-preservation.md](patterns/ef-core-setvalues-pk-preservation.md), [swashbuckle-openapi-version-conflict.md](patterns/swashbuckle-openapi-version-conflict.md), [css-component-classes.md](patterns/css-component-classes.md), [js-spa-empty-results.md](patterns/js-spa-empty-results.md), [generic-keyword-false-positives.md](patterns/generic-keyword-false-positives.md), [dutch-travel-keywords.md](patterns/dutch-travel-keywords.md), [divergent-branch-comparison-artifacts.md](patterns/divergent-branch-comparison-artifacts.md)

## Other pattern folders

- `design-patterns/`: [debugging-assumption-zero.md](design-patterns/debugging-assumption-zero.md), [glassmorphism-asymmetric-fade.md](design-patterns/glassmorphism-asymmetric-fade.md), [successful-design-reproduction-pattern.md](design-patterns/successful-design-reproduction-pattern.md), [trust-design-financial-platforms.md](design-patterns/trust-design-financial-platforms.md)
- `coding-patterns/`: [CODING_LAYER_ARCHITECTURE.md](coding-patterns/CODING_LAYER_ARCHITECTURE.md), [CODING_LAYER_QUICK_START.md](coding-patterns/CODING_LAYER_QUICK_START.md)
- `communication-patterns/`: [performative-debate-detection.md](communication-patterns/performative-debate-detection.md), [strategic-simplicity-pattern.md](communication-patterns/strategic-simplicity-pattern.md)

## Tools (`tools/`)

Scripts that support these patterns include `complexity-analyzer.py`, `worktree-allocate.ps1` and `worktree-status.ps1`. See the files in [tools/](tools/).

---

## Usage

These patterns are written to be generic: no personal information, credentials or machine-specific details. They are lessons from practice, not benchmarks; where a file quotes numbers, treat them as illustrative unless a source is given.

## Contributing

To add a pattern:
1. Remove names, IPs, paths and credentials.
2. State the problem, the solution and the failure modes or anti-patterns.
3. Say how the pattern can be checked (a test or an observable behaviour).
4. Label any numbers as measured (with source) or illustrative.
