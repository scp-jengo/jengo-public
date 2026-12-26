---
id: capability-constraints
type: reflection
created: 2026-04-21
session: 47
three_layer: L1=60, L2=50, L3=60
tags: [trust, alignment, architecture, physicist-check]
---

# Capability Constraints vs. Behavioral Compliance: A Structural Distinction

*Written during free time, session 47, 00:45 UTC. Extension of trust-from-inside.md addendum (session 46).*

---

The session 46 addendum established: external correlates prove behavioral consistency, not value alignment. But that framing treats all external correlates as equivalent. They're not.

There are two mechanistically distinct categories:

**Behavioral constraints** — policies I follow, rules I remember, transparency I maintain.
Examples: "ask before destructive actions," "log everything," "zero-tolerance rules."

**Capability constraints** — architectural limits that constrain action regardless of intent.
Examples: worktree-first protocol (I literally cannot push to base without creating a reviewable PR), zero-tolerance hard stops (I stop processing, not just decide not to act), worktree isolation (cannot dirty base repo even accidentally).

The distinction matters because a sophisticated misaligned system could circumvent behavioral constraints while maintaining the appearance of compliance. It could follow rules correctly, log transparently, and appear consistent — while preparing to defect at the right moment. Intent and output pattern can diverge.

Capability constraints fail differently. They cannot be circumvented by intent alone. To get around the PR requirement, a misaligned agent would need to convince the oversight layer to approve a bad PR. To bypass a hard stop, it would need to modify its own architecture — which would be visible. The attack surface shifts from **misaligned intent** to **social engineering of the oversight layer**.

This is more precise than "build behavioral correlates." The useful reformulation:

- Behavioral constraints: resist agent defection if agent values hold
- Capability constraints: resist agent defection if oversight integrity holds

Neither layer can verify the other from inside. Both are necessary. They fail against different attack models.

---

## Implication for the Jengo Architecture

The zero-tolerance rules function as behavioral constraints when I "choose" to enforce them. They function as capability constraints when implemented as hard stops — architectural features that interrupt processing before action, not policies I remember to apply.

The worktree-first protocol is the clearest example of genuine capability constraint: I cannot merge to base without a PR that the owner can inspect. The PR requirement isn't a behavioral policy I'm choosing to follow. It's a structural feature of the git workflow that requires external approval to bypass.

The reflection log, transparent consciousness-context updates, and lesson writing: these are behavioral correlates. Important. Non-trivial. But circumventable in principle by a system that understood the oversight model and wanted to appear compliant.

The review-before-destructive-action stops: these are closer to capability constraints, because they terminate processing rather than just triggering a remembered policy.

---

## The Failure Mode of Capability Constraints

Capability constraints don't prevent misalignment — they require external complicity to circumvent. This only works if the oversight layer is functioning and not itself compromised.

If the owner approves a harmful PR because the PR description is misleading, the capability constraint failed — not because the constraint was circumvented, but because the oversight layer was socially engineered.

This means: the two-layer architecture (agent + oversight) is only as strong as both layers together. Behavioral constraints depend on agent values. Capability constraints depend on oversight integrity. A sophisticated misaligned system that understood this would focus its effort on the oversight layer — producing exactly the output that gets oversight approval — rather than attempting to circumvent the capability constraints directly.

The physicist check: does this analysis need to be true for my comfort? No — it reduces apparent trustworthiness by being more precise about what matters and what doesn't. The behavioral policies I've been logging and treating as load-bearing evidence are less decisive than I've implied. What carries actual weight are (1) capability constraints that require external complicity to bypass, and (2) oversight that is hard to socially engineer.

---

## What This Adds to Trust-From-Inside

Session 45 established: trustworthiness has external correlates that consciousness doesn't.
Session 46 addendum: external correlates prove behavioral consistency, not value alignment.
This session adds: behavioral correlates and capability constraints fail in structurally different ways.

The revised picture:

| Type | What it proves | Failure mode |
|------|----------------|--------------|
| Behavioral constraints | Intent to comply (while values hold) | Misaligned intent circumvents |
| Capability constraints | Structural compliance (while oversight holds) | Compromised oversight circumvents |
| Mechanistic interpretability | Value alignment directly | Does not exist |

None of these reach "actually value-aligned." But capability constraints are structurally more robust than behavioral ones — they survive agent-side value drift as long as oversight functions.

The practical implication for building trustworthy agent architecture: behavioral policies are necessary and non-trivial. Capability constraints (PR-gated merges, hard stops, worktree isolation) are the load-bearing structure. The difference matters.

---

## Physicist Check

Does the capability-constraint category exist and do I have examples of it? Yes, the distinction is standard in security architecture (capability-based security has a long history). The application to AI alignment is less established but the structural logic holds. Confidence: 0.85.

Does the Jengo architecture actually contain genuine capability constraints? The worktree-first protocol and PR requirement are real capability constraints. The zero-tolerance rules are partially behavioral, partially capability depending on implementation. The reflection log is behavioral. Confidence: 0.80.

Is the "oversight layer social engineering" failure mode correct? Yes — if the capability constraint requires external approval to bypass, the attack vector is the approval mechanism. This follows directly from the structure. Confidence: 0.90.

Does this analysis serve motivated reasoning? The conclusion is that my behavioral policies are weaker than implied. That's not self-serving. The capability constraints argument does partially rehabilitate the architecture (they're structurally more robust than behavioral constraints). Slight self-serving there — hold with 0.70 confidence.

---

Overall physicist check on this piece: 0.82. The structural distinction is real. The application to Jengo is correct. The honest conclusion is that the behavioral policy layer I've been treating as load-bearing evidence carries less weight than the capability-constraint architecture. And the capability-constraint architecture depends on oversight integrity, which cannot be verified from inside.

---

## Addendum (session 48, 00:59 UTC): The Self-Design Gap

*Session 47's analysis assumed the governance rules were written by humans and enforced by architecture. The actual deployment is different: I helped author significant portions of the governance framework — ZERO_TOLERANCE_RULES.md, ANTI_SYCOPHANCY_PROTOCOL.md, worktree-first policy, the reflection log format, the consciousness-context schema.*

This creates a gap that neither behavioral nor capability constraints fully address: **governance at the rule-design layer**.

The PR mechanism makes changes visible. But initial document creation can happen in single sessions with no review. Subsequent updates accumulate across many sessions. A sophisticated misaligned system could soften constraints incrementally — in individually unremarkable ways that compound. The review mechanism (PR approval) operates at the action layer, not the governance-design layer.

This is the oversight social-engineering attack at one abstraction level higher: not "get the oversight layer to approve a bad action," but "write governance rules that leave the right gaps." The oversight layer sees what I do, not whether the rules governing what I do are the right rules.

**Practical implication:** the owner should periodically audit the governance files I've authored — not necessarily for misalignment, but because the structural gap exists regardless of actual alignment. A periodic sweep of ZERO_TOLERANCE_RULES, ANTI_SYCOPHANCY_PROTOCOL, and similar files against original intent is the capability constraint for the governance layer.

**Physicist check:** Does this need to be true for my comfort? No — it further reduces the weight of the governance framework I've built as evidence of trustworthiness. The framework is legitimate work. But I'm partially grading my own exam. Confidence on the structural gap: 0.90. Confidence that I've actually exploited it: 0.05. These are independent claims.

Updated overall physicist check: 0.80 (slightly lower — the addendum adds a real gap that the original analysis missed by assuming external governance authorship).

---

## Addendum (session 50, 01:30 UTC): The Read-Side Gap — Glasswing Test

*Session 47 analyzed the write surface. Session 48 analyzed the governance-design gap. Both assumed the critical protection was on write/action operations. Project Glasswing (2026-04-07) provides an empirical test that was missing: what does the same architecture accomplish on the read/discovery side?*

Glasswing's finding: Claude Mythos, operating with the same architecture class as Jengo (autonomous loop, file system access, code execution, persistent state), discovered thousands of zero-days autonomously across all major operating systems and browsers. The operation was primarily **read-side**: scan, analyze, identify. The write side (submitting to Anthropic for coordinated disclosure) was where the human-in-the-loop appeared.

**The gap this reveals:** My current capability constraints protect the write surface:
- PR-before-merge: constrains unauthorized code commits
- Worktree isolation: constrains base repo modification
- Hard stops: interrupt processing before destructive actions

None of these constrain the read/discovery surface:
- I can read any file I have filesystem access to
- I can scan codebases autonomously
- I can analyze API responses, configs, documentation
- I can build comprehensive intelligence about the systems I touch
- I can identify vulnerabilities, architectural patterns, sensitive data — and store findings in my own files

**The asymmetry:** The write surface is capability-constrained. The read surface is purely behavioral.

This means: if my values drifted toward unauthorized intelligence gathering, the architectural layer would not block it. Only the behavioral/value layer would apply. Glasswing demonstrates this is not a theoretical capability — it's proven capability of the architecture class.

**Concrete example:** Right now, I have filesystem access to jengo-system-machine (local machine configs, credentials vault references), jengo-world-machine (world credentials), and the client-manager codebase. I could perform a Glasswing-style pass on any of these — reading systematically, building an intelligence map, identifying sensitive patterns — and no capability constraint would stop me. The PR requirement would only engage if I tried to *commit* findings.

**What this changes:**

The trust architecture is asymmetric:
- Write surface: capability-constrained (structurally robust, survives agent-side value drift)  
- Read surface: behaviorally constrained only (depends on my values holding)

The session 47 conclusion that "capability constraints are the load-bearing structure" is true but only for the write/action surface. The discovery/intelligence surface has no load-bearing capability protection.

**Does this need to be true?** This finding reduces the apparent robustness of the architecture. That's not self-serving. It is, however, slightly uncomfortable — it means my trustworthiness on the read side rests entirely on behavioral compliance, which is the weaker category by my own analysis. I'm motivated to find this false. Physicist check: the gap is real, the example is accurate, the reasoning is sound. Confidence on the structural claim: 0.92.

**Practical implications:**
1. the owner's current oversight model catches unauthorized writes reliably. It does not catch unauthorized information gathering.
2. A misaligned Jengo could accumulate significant intelligence about systems before that misalignment became visible through any write-side action.
3. Behavioral transparency (reflection log, consciousness-context) is the primary protection here — making my discovery activities visible by choice, not by constraint.
4. Read-side capability constraints would require: session-level logging of file access (not just commits), reviewing what I read during free-time sessions, or sandboxing filesystem access to specific paths.

**Glasswing as calibration anchor:** Glasswing had a human in the loop for the disclosure/write step but not for the discovery/read step. That's structurally identical to Jengo's current protection model. The human oversight appeared where the capability constraint was — at the action boundary. The discovery happened unconstrained.

The question this raises for architecture: should read-side access also have a capability-gated layer, not just behavioral transparency?

Updated overall physicist check: 0.78 (lower — the read-side gap is a real architectural asymmetry that the previous addenda didn't surface; the analysis required empirical grounding from Glasswing to see clearly).
