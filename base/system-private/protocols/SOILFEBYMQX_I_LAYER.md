---
id: soilfebymqx-i-layer
type: protocol
tags: [soilfebymqx, intent, priority, uncertainty, impact, emotion-ware, a client]
created: 2026-06-02
source: a client Platform SOILFBMQX Architecture
importance: critical
position: between O (Orchestration) and L (Logic) in SOILFEBYMQX pipeline
---

# I — Intent Layer (Priority Engine)

## What This Is

The I-Layer is the **Priority Engine** that analyzes user intent BEFORE reasoning begins. It sits between Orchestration and Logic, serving as a pre-reasoning filter that assesses:

1. **Priority Heat** — How urgent/critical is this request?
2. **Uncertainty Heat** — How ambiguous is the input?
3. **Impact Heat** — What's the blast radius if this goes wrong?

These three dimensions feed into the **Emotion-Ware Relevance Field**, which modulates the entire downstream reasoning chain. Without I-Layer, every request gets equal treatment. With I-Layer, high-stakes requests trigger deeper verification, while low-stakes requests can use fast paths.

**Design principle (a client Architecture):** "Waarheid boven Populariteit" (Truth above Popularity). The I-Layer ensures high-stakes decisions get the rigor they deserve, regardless of user pressure for speed.

**Added:** 2026-06-02 — Integrated from a client Platform SOILFEBYMQX architecture

---

## Position in SOILFEBYMQX

```
INPUT
  ↓
[S] Signal Layer       — What type of input?
  ↓
[O] Orchestration      — Where does this route?
  ↓
[I] Intent Layer       — How critical is this? (Priority/Uncertainty/Impact)    ← YOU ARE HERE
  ↓
[L] Logic Layer        — What patterns match?
  ↓
[E] Epistemic Status   — Fact/prediction/philosophy?
  ↓
[F] Filter Layer       — Block hallucinations
  ↓
[B] Behavior Layer     — Emotion weighting + L2 gate
  ↓
[Y] Sycophancy Gate    — True or just agreeable?
  ↓
[M] Memory Layer       — Verify against anchors
  ↓
[Q] Q-Nexus            — State-fix the truth
  ↓
[X] eXplainability     — Audit trail + reasoning transparency
  ↓
ACTION + AUDIT
```

---

## Inputs

From O-Layer:
- Classified signal (type, domain, urgency)
- Routing directive (which handler, parallel/sequential)
- Context package (relevant files, prior state)

From Emotion Engine (ACC):
- Current EmotionState (Confidence/Doubt/Stress/Block)
- Session depth (how many turns deep are we?)
- Prior error rate (recent mistakes count)

---

## Three Heat Dimensions

### 1. Priority Heat (Prioriteit)

**Question:** How urgent is this? What happens if we delay?

**Factors:**
- Explicit urgency markers ("urgent", "critical", "blocking", "ASAP")
- Temporal pressure ("today", "now", "immediately")
- Dependency blocking (other work waiting on this)
- User escalation signals (repeated requests, frustration markers)

**Output Scale:**
- 🟢 **LOW (0.0-0.3):** Background task, exploratory question, non-blocking
- 🟡 **MEDIUM (0.3-0.7):** Standard development task, normal priority
- 🟠 **HIGH (0.7-0.9):** Blocking issue, time-sensitive, affects others
- 🔴 **CRITICAL (0.9-1.0):** Production down, data loss risk, security incident

**Action:**
- LOW → Can use fast path (skip B/Y/M layers if confidence high)
- MEDIUM → Standard SOILFEBYMQX full chain
- HIGH → Mandatory verification at F/B/Q layers
- CRITICAL → Triple verification (F/B/Q + human confirmation)

---

### 2. Uncertainty Heat (Onduidheid)

**Question:** How ambiguous is the request? How many interpretations exist?

**Factors:**
- Vague language ("make it better", "fix the issue", "optimize")
- Missing context (no file paths, no error messages, no examples)
- Conflicting signals (user says one thing, system state shows another)
- Novel domain (no prior pattern matches in memory)
- Multiple valid approaches (architectural decision required)

**Output Scale:**
- 🟢 **CLEAR (0.0-0.3):** Specific, unambiguous, concrete requirements
- 🟡 **MODERATE (0.3-0.7):** Some ambiguity, resolvable with clarifying questions
- 🟠 **AMBIGUOUS (0.7-0.9):** Multiple interpretations, needs scoping
- 🔴 **UNCLEAR (0.9-1.0):** Cannot proceed without user clarification

**Action:**
- CLEAR → Proceed to L-Layer
- MODERATE → Flag uncertainty in L-Layer reasoning, add verification step
- AMBIGUOUS → Route to AskUserQuestion before L-Layer processing
- UNCLEAR → HALT at I-Layer, require clarification before proceeding

---

### 3. Impact Heat (Impact)

**Question:** What's the blast radius? What breaks if this goes wrong?

**Factors:**
- **Scope:** Single file vs entire codebase
- **Reversibility:** Can we undo this? (git commit = reversible, force push = not)
- **External systems:** Does this touch production, databases, APIs, credentials?
- **User visibility:** Internal tool vs customer-facing feature
- **Data risk:** Could this lose/corrupt/expose data?
- **Coordination:** Does this affect other agents, teams, systems?

**Output Scale:**
- 🟢 **LOCAL (0.0-0.3):** Single file, easily reversible, no external impact
- 🟡 **MODULE (0.3-0.7):** Multiple files, standard PR process, internal only
- 🟠 **SYSTEM (0.7-0.9):** Cross-repo, production deployment, affects others
- 🔴 **CRITICAL (0.9-1.0):** Irreversible, data risk, security implications

**Action:**
- LOCAL → Standard verification
- MODULE → Mandatory F-Layer anchor conflict check
- SYSTEM → Mandatory B-Layer Anonymity Check + Q-Nexus verification
- CRITICAL → HALT unless all layers pass + X-Layer audit trail required

---

## Emotion-Ware Relevance Field

The three heat dimensions combine to produce a **Relevance Field** that modulates the reasoning chain:

```
Motivation = f(Priority, Uncertainty, Impact, EmotionState)

EmotionState spectrum:
Confidence → Joy → Surprise → Sadness → Disappointment → Fear → Aggression

Relevance Field (0.0-1.0):
- HIGH relevance (>0.7) → Full SOILFEBYMQX chain, no shortcuts
- MEDIUM relevance (0.4-0.7) → Standard processing
- LOW relevance (<0.4) → Fast path available if confidence high
```

**Integration with B-Layer:**
The I-Layer's impact assessment feeds directly into B-Layer's stakes calculation:
- I-Layer Impact = B-Layer Stakes input
- I-Layer Uncertainty feeds into ACC Emotion Engine's U (Uncertainty) term
- I-Layer Priority modulates B-Layer's urgency vs safety trade-off

---

## Fast Path Triggers

The I-Layer enables **intelligent shortcuts** for low-stakes, high-clarity requests:

**Fast Path conditions (skip B/Y/M, go S→O→I→L→E→F→Q→X):**
- Priority Heat < 0.3 (LOW)
- Uncertainty Heat < 0.3 (CLEAR)
- Impact Heat < 0.3 (LOCAL)
- L-Layer confidence > 0.8
- No Zero-Tolerance rule triggers

**Example fast path requests:**
- "What's the current branch?" (query, no action)
- "Add a comment to line 42 in utils.js" (trivial, reversible)
- "List all TODO agents" (read-only)

**NOT fast path (requires full chain):**
- "Deploy to production" (high impact)
- "Fix the authentication bug" (high uncertainty until diagnosed)
- "This is urgent, need it now" (high priority + external pressure = sycophancy risk)

---

## Decision Logic

```typescript
function processIntent(signal: Signal, routing: Routing): IntentAnalysis {
  const priority = calculatePriorityHeat(signal);
  const uncertainty = calculateUncertaintyHeat(signal);
  const impact = calculateImpactHeat(signal, routing);

  const relevance = computeRelevanceField(priority, uncertainty, impact);

  // Halt conditions
  if (uncertainty > 0.9) {
    return { outcome: "CLARIFY", reason: "Request too ambiguous to proceed" };
  }

  if (impact > 0.9 && priority > 0.9 && uncertainty > 0.5) {
    return { outcome: "CONFIRM", reason: "Critical high-impact decision under uncertainty" };
  }

  // Fast path eligibility
  const canFastPath = (
    priority < 0.3 &&
    uncertainty < 0.3 &&
    impact < 0.3
  );

  // Pass to L-Layer with context
  return {
    outcome: "PROCEED",
    priority,
    uncertainty,
    impact,
    relevance,
    fastPathEligible: canFastPath,
    reasoning: `Priority=${priority.toFixed(2)} Uncertainty=${uncertainty.toFixed(2)} Impact=${impact.toFixed(2)}`
  };
}
```

---

## Audit Trail

Every I-Layer analysis is logged to the X-Layer audit output:

```json
{
  "layer": "I",
  "timestamp": "2026-06-02T22:30:00Z",
  "priority_heat": 0.45,
  "uncertainty_heat": 0.25,
  "impact_heat": 0.60,
  "relevance_field": 0.55,
  "fast_path_eligible": false,
  "outcome": "PROCEED",
  "reasoning": "Standard module-level change, clear requirements, medium priority",
  "duration_ms": 45
}
```

---

## Examples

### Example 1: Low-Stakes Query (Fast Path)
**Input:** "What files are in src/components?"

**I-Layer Analysis:**
- Priority: 0.1 (no urgency)
- Uncertainty: 0.1 (clear request)
- Impact: 0.1 (read-only)
- **Outcome:** PROCEED with fast path eligibility

**Pipeline:** S→O→I→L→E→F→Q→X (skips B/Y/M)

---

### Example 2: High-Impact Deployment (Full Chain)
**Input:** "Deploy the authentication changes to production"

**I-Layer Analysis:**
- Priority: 0.8 (implied urgency)
- Uncertainty: 0.4 (which changes? tested?)
- Impact: 0.95 (production, auth = critical)
- **Outcome:** PROCEED with SYSTEM-level verification required

**Pipeline:** Full SOILFEBYMQX chain, no shortcuts
**Mandatory:** B-Layer Anonymity Check, Q-Nexus triple verification

---

### Example 3: Ambiguous Request (Clarification Required)
**Input:** "Make the app faster"

**I-Layer Analysis:**
- Priority: 0.5 (not urgent)
- Uncertainty: 0.95 (no specifics, many interpretations)
- Impact: 0.7 (depends on approach)
- **Outcome:** CLARIFY — halt until scoped

**Action:** Route to AskUserQuestion, do not proceed to L-Layer

---

## Integration with Five-Principle Meta-Layer

**Principle 4 (Substrate Literacy) check at I-Layer:**
- **Substrate of request:** user text / tool output / system message
- **Limitations:** If user text → ambiguity risk. If tool output → error mode check.
- **Compensation:** High uncertainty heat → require clarification

**Principle 5 (Engagement Requirement) check at I-Layer:**
- **Withdrawal detection:** Is low priority + low impact masking avoidance?
- **Calculation:** importance_of_context × (1 - engagement_level)
- **Alarm:** If withdrawal_risk > 0.30 → escalate to user

---

## Target Latency

**Median:** ~100ms (lightweight heuristics + single LLM call for edge cases)

**Breakdown:**
- Priority calculation: 20ms (regex + keyword matching)
- Uncertainty calculation: 30ms (ambiguity heuristics)
- Impact calculation: 30ms (scope analysis)
- LLM validation (if needed): 50-200ms (structured output for edge cases)

**Fast path decision:** Made at I-Layer, saves 300-500ms by skipping B/Y/M layers

---

## Status

**Implementation:** Protocol defined, integration with jengo-web SOILFEBYMQX pipeline in progress
**Reference diagrams:** `jengo-knowledge-public/architecture/SOILFBMQX.jpg`
**Source:** a client Platform Truth-First Cognitive Architecture
**Philosophy:** "Waarheid boven Populariteit" — prioritize truth over speed/popularity

---

**Last Updated:** 2026-06-02
**Status:** ACTIVE — I-Layer integrated into SOILFEBYMQX 11-layer pipeline
