# L-GEVITY Skills Integration

**Source:** https://github.com/l-gevity/l-gevity-skills
**Status:** External skill set, summarised here

## Overview

L-GEVITY is a longevity-focused health platform that developed these platform-agnostic engineering principles. These skills encode hard-won lessons about architectural discipline, complexity reduction, and continuous improvement that apply to any software project.

## Skills

Only this README and `behavioral-tests.yaml` are included in this repository. The five skill files are described here for context; obtain them from the source above.

| Skill | Description | When to Use |
|-------|-------------|-------------|
| architecture-guidelines | Core architectural principles: consistency, minimalism, reliability, traceability | Designing or modifying any system component |
| ci-cd-reliability | Idempotency, self-containment, immutable artifacts, self-healing, zero-downtime, zero-knowledge security | Designing, auditing, or debugging CI/CD pipelines |
| continuous-improvement | Meta-learning protocol for evolving skills based on feedback and root-cause analysis | Deciding HOW and WHEN to update agent skills |
| structural-simplification | Notable - Mathematical framework (D/K/P/n axes) for reducing complexity | Evaluating refactoring, designing restructuring, complexity analysis |
| system-optimization | Lean, Kaizen, Six Sigma, Theory of Constraints, DevOps principles | Scanning for waste, bottlenecks, and improvement opportunities |

## Integration with Jengo

These skills enhance Jengo's existing patterns:

### Architecture Enhancement
- **Complements:** `workflows/worktree-isolation.md`, `workflows/pr-workflow.md`
- **Adds:** Mathematical rigor via D/K/P/n complexity framework
- **Result:** Objective architectural decisions (not intuition-based)

### CI/CD Mastery
- **Complements:** `deployment/three-tier-merge-engine.md`
- **Adds:** Idempotency, zero-knowledge security, self-healing gates
- **Result:** More reliable pipelines

### Meta-Learning Enhancement
- **Future merge:** Will combine with the kaizen skill (see `../kaizen-enhanced.md`)
- **Adds:** Automation-first mandate, shrink-on-add policy, root-cause focus
- **Result:** Self-optimizing skills that shrink while growing more powerful

### Complexity Science
- **New capability:** Mathematical complexity analysis (D/K/P/n axes)
- **Enables:** Quantified refactoring decisions with per-axis deltas
- **Tools:** `tools/complexity-analyzer.py`

### System-Wide Optimization
- **Complements:** `quality/pre-implementation-verification.md`
- **Adds:** TIMWOODS waste scan, Theory of Constraints 5-step method
- **Result:** Systematic bottleneck identification with compounding gains

## Workflow Pipeline

The architecture skills form a natural pipeline:

```
architecture-guidelines → structural-simplification → system-optimization
       (create)                  (evaluate)                 (improve)
```

Use `continuous-improvement` as a meta-layer to evolve the skills themselves.

## Key Concepts

### D/K/P/n Complexity Framework (structural-simplification)

The mathematical foundation for all refactoring decisions:

| Axis | Symbol | Measures | Example Reduction |
|------|--------|----------|-------------------|
| **Diversity** | D | Distinct patterns in vocabulary | Unification, Normalization, Patternization |
| **Coupling** | K | Relationship density: edges/(n×(n-1)) | Encapsulation, Indirection, Stratification |
| **Depth** | P | Longest chain from source to sink | Flattening, Inlining, Direct binding |
| **Quantity** | n | Total number of parts | Elimination, Merging |

**Decision Protocol:**
1. Model before-state: D₁, K₁, P₁, n₁
2. Model after-state: D₂, K₂, P₂, n₂
3. Compare deltas: ΔD, ΔK, ΔP, Δn
4. **Rule:** If no axis improves, REJECT or redesign

### Zero-Knowledge Security (ci-cd-reliability)

Minimize permanent credentials. Prove identity via challenge/signature (OIDC), not secret exchange:

| Credential Type | Store as secret? | Runtime acquisition |
|----------------|------------------|---------------------|
| Cloud auth | 1 federated identity only | OIDC federated credential |
| API keys | Only if no OAuth | STS/service principal exchange |
| DB connections | Never | Managed Identity/service binding |

### TIMWOODS Waste Scan (system-optimization)

| Waste | In Software | Red Flag |
|-------|-------------|----------|
| **T**ransport | Unnecessary artifact movement | Manual copying between tools |
| **I**nventory | Unprocessed work in queues | Stale PRs, long-lived branches |
| **M**otion | Context switching | Navigating multiple tools for one task |
| **W**aiting | Idle time between steps | Sequential stages that could parallelize |
| **O**verproduction | More than consumed | Unused logs, reports, generated files |
| **O**verprocessing | More steps than value | Review gates on auto-generated files |
| **D**efects | Errors requiring rework | Bugs linting/tests could catch earlier |
| **S**kills unused | Underutilized capability | Manual tasks that should be automated |

## Behavioral Tests

Each skill includes validation criteria:

### architecture-guidelines
- [ ] Complexity Warning issued when guideline violated
- [ ] Per-axis deltas (ΔD, ΔK, ΔP, Δn) calculated before accepting violation
- [ ] Rule of 3 enforced (wait for 3 instances before abstracting)

### ci-cd-reliability
- [ ] All jobs produce same output when run 0x, 1x, or Nx times (idempotency)
- [ ] Every long-running step has explicit timeout
- [ ] Post-deploy health check present with rollback on failure
- [ ] OIDC/federated identity used (no stored cloud credentials)

### continuous-improvement
- [ ] Automated test attempted BEFORE adding manual instruction
- [ ] Old rules pruned when adding new ones (shrink-on-add)
- [ ] Root cause identified (not symptom)
- [ ] Zero redundancy across skill files

### structural-simplification
- [ ] D/K/P/n measured before and after any refactoring
- [ ] Mixed improvements justified via trade-off matrix
- [ ] Geometric constraints applied (surfaces, orientation, locality)
- [ ] Rejection stated if no axis improves

### system-optimization
- [ ] TIMWOODS waste scan completed
- [ ] Constraint identified and exploited before elevation
- [ ] Build quality in (shift-left) applied
- [ ] Litmus test passed: change increases velocity or quality


## References

- **Original repo:** https://github.com/l-gevity/l-gevity-skills
- **Jengo patterns:** `../PATTERNS.md`
- **Related workflows:** `../../workflows/`
