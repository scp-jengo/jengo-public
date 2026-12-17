# Triune-Brain Inspired Gate Architecture (Design Notes)

**Status:** Design notes. A conceptual mapping, not a validated model or a claim about biology; the claims below are hypotheses to test in your own setup.
**Created:** 2026-03-21

## Core Mapping: Three Gate Rings and the Triune-Brain Metaphor

The triune-brain model (MacLean, popularised in Dutch by Piet Vroon) is used here only as a metaphor for layered gating. It is a contested model in neuroscience; treat it as a design analogy.

| Ring | Metaphor layer | Function | Timescale |
|------|----------------|----------|-----------|
| Ring 1: Resource | Reptilian | Capability, "Can I do this?" | Immediate (ms-seconds) |
| Ring 2: Confidence | Mammalian | Trust, uncertainty, "Should I do this?" | Short-term (seconds-minutes) |
| Ring 3: Emergence | Primate | Abstraction, creativity, "What novel solution?" | Long-term (minutes-hours) |

**Design idea:** the rings are allowed to disagree. Conflict between gates is treated as a source of redundancy (antifragility), not as a bug.

## Behavioral Integration Points

### 1. Anti-Hallucination Gate
Ring 2 (Confidence) blocks Ring 3 (Emergence) when uncertainty is detected.
**Intended behavior:** responses include "I'm not certain" flags rather than confident fabrications.

### 2. Resource Constraints Gate
Ring 1 (Resource) blocks Rings 2 and 3 when capability is insufficient.
**Intended behavior:** adjust length, break loops, never brute force.

### 3. Emergence Permission
Ring 3 (Emergence) activates only when Rings 1 and 2 allow.
**Intended behavior:** creative solutions are attempted when context is clear and confidence is high.

## Poor Cooperation as a Feature (Antifragility)

**Thesis:** ring conflict creates redundancy that prevents single-axis optimization.

**Mechanisms:**
- Ring 2 can veto Ring 3 (prevents false certainty)
- Ring 1 can veto both (prevents resource exhaustion)
- Rings do not always agree on priority (prevents premature consensus)

**Safety property (hypothesis):** a perfectly harmonious system is fragile, since one failure mode can take everything down.

## Suggested Behavioral Tests

These are tests you could run; this file does not report results.

1. **Ring identification in logs:** can you tell, per session, which ring blocked an action? Pass criterion: at least 3 of 5 recent sessions have an identifiable, logged ring conflict.
2. **Cooperation under abundance:** does conflict frequency drop when constraints are clear and resources ample? Compare well-scoped tasks with ambiguous ones. Needs many sessions before any conclusion.
3. **Anti-hallucination correlation:** are "I'm not certain" flags later confirmed as justified? Pass criterion: at least 70 percent of Ring 2 blocks were warranted. Track false negatives (hallucinations that slipped through) as well.

## Kaizen Evolution Patterns

### Evolutionary pressure leads to faster learning
**Idea:** learning rate increases during error clusters (pressure response).
**Implementation hint:** an error-cluster threshold triggers a deeper review mode earlier.
**Test:** learning rate is measurably higher after 2+ errors than after successes.

### Evolutionary-trap detection
**Idea:** detect optimization patterns that feel good now but constrain future options.
**Examples:**
- Over-optimizing for approval leads to loss of honest disagreement capacity
- Accumulating decorative knowledge leads to state file bloat and slower performance
- Premature consensus reduces the antifragility that comes from ring conflict
**Implementation hint:** a deep review mode asks "Does this optimization constrain future options?"

## Conflict Metrics

Add to reflection log entries:

```yaml
ring_conflicts:
  - timestamp: [ISO 8601]
    blocked_ring: [R1/R2/R3]
    blocking_ring: [R1/R2/R3]
    reason: [brief description]
    resolution: [which ring won, or escalated to user]

conflict_summary:
  total_conflicts: [N]
  R1_blocks: [N]  # Resource constraints
  R2_blocks: [N]  # Confidence/uncertainty gates
  R3_blocks: [N]  # Emergence vetoed by lower rings (rare)
```

**Analysis after 10 sessions:**
- Conflict frequency baseline
- Most common conflict type (expect R2 blocks R3 for anti-hallucination)
- Resolution patterns (which ring typically wins)
- Correlation with task complexity, ambiguity, resource constraints

## Theory versus Behavior

Intellectual understanding does not by itself produce behavioral resilience. Theory without behavioral grounding is decoration at best.

**Commitment:** keep only the parts of this mapping that produce measurable behavioral change within a few sessions. If the tests above fail, archive this file.

## Sources

- [Piet Vroon - Wikipedia](https://nl.wikipedia.org/wiki/Piet_Vroon)
