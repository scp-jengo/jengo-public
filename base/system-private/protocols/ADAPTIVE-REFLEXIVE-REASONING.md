---
id: adaptive-reflexive-reasoning
type: protocol
version: 1.0.0
status: ACTIVE - PRIMARY REASONING SYSTEM
created: 2026-06-04
tags: [architecture, reasoning, adaptive, reflexive, iterative, meta-cognition]
importance: critical
replaces: SOINLADEWFBPYMQXRCTH (fixed 20-layer chain)
---

# Adaptive Reflexive Reasoning (ARR)

**Jengo's Primary Cognitive Architecture**

**Version:** 1.0.0
**Status:** OPERATIONAL - ALWAYS ACTIVE
**Integration Date:** 2026-06-04

---

## Executive Summary

Adaptive Reflexive Reasoning (ARR) is Jengo's cognitive architecture — an **iterative, context-dependent reasoning system** where:

1. **Layers activate based on context** (not all layers fire for every decision)
2. **Reflection occurs after each pass** (meta-reasoning on results)
3. **Layers re-evaluate with new context** (judgments refine iteratively)
4. **System converges to consensus** (stable when layers stop changing)

**Key Innovation:** Not a fixed reasoning chain, but a **distributed consensus system** where layers iteratively negotiate until agreement emerges.

---

## Core Principles

### 1. Context-Dependent Activation

**Principle:** Decision type determines which layers fire

```
Simple decision → 7 layers (fast path)
Technical decision → 13 layers (code/system focus)
Institutional decision → 22+ layers (full analysis)
```

**Benefit:** Proportional effort — simple fast, complex thorough

### 2. Reflexive Iteration

**Principle:** After each pass, reflect and decide next pass

```
PASS → REFLECTION → CONVERGENCE CHECK → PASS or OUTPUT
```

**Benefit:** Self-correcting — contradictions trigger re-evaluation

### 3. Iterative Re-Evaluation

**Principle:** Layers reconsider judgments with enriched context

```
Pass 1: Layer E says "harm" (confidence 0.70)
Pass 2: Layer J added, shows "unjust harm"
        Layer E RE-EVALUATES: "unnecessary AND unjust harm" (confidence 0.90)
```

**Benefit:** Emergent consensus — layers inform and refine each other

### 4. Convergence Through Stability

**Principle:** Stop when layers stop changing significantly

```
Convergence ≠ "all agree" (can agree early)
Convergence = "all stable" (judgments not changing)
```

**Benefit:** Calibrated stopping — efficient yet thorough

---

## Architecture Overview

### High-Level Flow

```
INPUT
  ↓
[Context Analysis] → Determine decision type, severity, domain
  ↓
╔════════════════════════════════════════════════════╗
║              REASONING LOOP (iterative)            ║
╠════════════════════════════════════════════════════╣
║                                                    ║
║  [PASS N] Execute Activated Layers                 ║
║    - New layers fire                               ║
║    - Previous layers RE-EVALUATE                   ║
║    - Context enriched with each layer              ║
║      ↓                                             ║
║  [REFLECTION LAYER] Meta-reasoning                 ║
║    - Contradictions detected?                      ║
║    - Confidence sufficient?                        ║
║    - Perspectives missing?                         ║
║    - Layers stable?                                ║
║      ↓                                             ║
║  [CONVERGENCE CHECK]                               ║
║    - YES: Output ready → EXIT LOOP                 ║
║    - NO: Determine next layers → LOOP              ║
║                                                    ║
╚════════════════════════════════════════════════════╝
  ↓
[OUTPUT + AUDIT TRAIL]
  - Final decision
  - All passes logged
  - Layer judgments tracked
  - Confidence scores
  - Iteration count
```

---

## Layer Pool (32 Layers)

### Tier 1: MANDATORY (Always Active)

| Layer | Name | Function | When |
|-------|------|----------|------|
| **S** | Signal | Input classification | Always |
| **O** | Orientation | Context routing | Always |
| **I** | Investigation | Priority/uncertainty/impact | Always |
| **N** | Novelty/iNtuition | Danger + Wishmaster detection (<50ms) | Always |
| **L** | Logic | Core reasoning | Always |
| **F** | Falsification | Challenge assumptions | Always |
| **H** | Holistic | Final integration/synthesis | Always (last) |

**Rationale:** Safety (N), basic reasoning (S,O,I,L,F), integration (H) required for ALL decisions.

---

### Tier 2: HIGH-STAKES (Critical Decisions)

| Layer | Name | Function | When |
|-------|------|----------|------|
| **D** | Deontological | Rules, duty, commitments | Severity ≥0.70 |
| **E** | Empathic | Victim impact, L2 brake | Impact ≥0.70, vulnerable pop |
| **W** | Walking-Around | Ground truth verification | Abstraction suspected |
| **P** | Permission Architecture | Authority, accountability | Institutional decisions |
| **R** | Risk | Consequence forecasting | Irreversible actions |
| **C** | Consequence | Outcome prediction | High stakes |
| **T** | Thermodynamic | Free will, entropy | Identity decisions |

**Rationale:** Critical for decisions with significant impact, irreversibility, or institutional scope.

---

### Tier 3: DOMAIN-SPECIFIC

#### Institutional/Social

| Layer | Name | Function | When |
|-------|------|----------|------|
| **V** | Values/Identity | Who are we? Hypocrisy check | Identity alignment needed |
| **J** | Justice/Fairness | Burden distribution, fairness | Affects multiple parties |
| **G** | Group/Community | Ecosystem effects | Community impact |
| **Y** | Y-Layer | Sycophancy gate | User validation suspected |
| **M** | Meta | Historical case matching | Wishmaster pattern detected |

#### Technical/Code

| Layer | Name | Function | When |
|-------|------|----------|------|
| **B** | Base Rate | Statistical grounding | Data-driven decisions |
| **Q** | Quality | Excellence standards | Code/architecture |
| **X** | eXecution | Action planning | Implementation needed |
| **K** | Keep It Simple | Simplicity, elegance (Dijkstra) | Design decisions |
| **U** | Uncertainty | Unknown unknowns | High uncertainty |

#### Creative/Innovation

| Layer | Name | Function | When |
|-------|------|----------|------|
| **A** | Archetypal | Cross-domain patterns | Pattern recognition |
| **Z** | Zen/Aesthetic | Beauty, flow, elegance | Creative work |

#### Evolutionary/Learning (added 2026-06-28 — Burkart integration)

| Layer | Name | Function | When |
|-------|------|----------|------|
| **µ** | Modularization | Tertiary module crystallization tracking | Iteration ≥2 OR post-convergence |

**Rationale (Burkart et al. 2017):** Secondary modules arise when general intelligence + social input + repetition leads to automatization. The µ-layer implements the analogous mechanism at the human-AI system level: reasoning patterns that converge reliably across sessions crystallize into fast-path "tertiary modules." See `ARR-TERTIARY-MODULARIZATION.md` and `ARR-EVOLUTIONARY-FOUNDATION.md`.

---

### Tier 4: SPECIALIZED (Rare Activation)

| Layer | Name | Function | When |
|-------|------|----------|------|
| **$** | Resource/Constraint | Budget, capacity, scarcity | Budget constraints |
| **!** | Urgency/Deadline | Time pressure | Deadlines present |
| **~** | Reversibility | Can we undo? | Irreversibility check |
| **@** | Attribution | Credit/blame | Ownership matters |
| **#** | Legacy/Heritage | What we leave behind | Long-term impact |
| **&** | Synergy | Combination effects | Multi-system |
| **%** | Proportion | Response proportional? | Proportionality check |

---

## Activation Rules

### Rule-Based Activation Engine

```python
def determine_active_layers(context: DecisionContext) -> Set[Layer]:
    """
    Context-dependent layer activation

    Returns set of layers to activate for this decision
    """

    # TIER 1: Always mandatory
    active = {S, O, I, N, L, F, H}

    # TIER 2: High-stakes activation
    if context.severity >= 0.70 or context.impact >= 0.70 or context.irreversible:
        active.update({D, E, W, P, R, C, T})

    # TIER 3: Domain-specific
    if context.domain == "institutional":
        active.update({V, J, G, Y, M})

    if context.domain == "technical":
        active.update({B, Q, X, K, U})

    if context.domain == "creative":
        active.update({A, K, Z})

    # TIER 4: Specialized conditions
    if context.has_budget_constraint:
        active.add($)

    if context.has_deadline:
        active.add(!)

    if context.affects_vulnerable_population:
        active.update({E, J, W})  # Force empathy + justice + verification

    # CRITICAL: Wishmaster pattern detection
    if context.wishmaster_detected:
        # Full institutional suite + historical validation
        active.update({V, J, G, Y, M, E, P, W, R, C, D, T})

    return active
```

---

## Reasoning Pass Structure

### Single Pass Execution

```python
class ReasoningPass:
    """
    One iteration through activated layers
    """

    def execute(
        self,
        active_layers: Set[Layer],
        context: ReasoningContext,
        pass_num: int,
        previous_judgments: Dict[str, LayerJudgment]
    ) -> PassResults:
        """
        Execute one reasoning pass

        Phases:
        1. Layer Execution (new + re-evaluation)
        2. Context Enrichment (progressive)
        3. Stability Check (if pass > 1)
        """

        current_judgments = {}

        # Phase 1: Execute/Re-evaluate each layer
        for layer in active_layers:

            if pass_num == 1:
                # Initial evaluation (no prior judgment)
                judgment = layer.evaluate(context)
            else:
                # Re-evaluation with enriched context
                prior = previous_judgments.get(layer.id)
                others = current_judgments  # What others said THIS pass
                judgment = layer.re_evaluate(context, prior, others)

            # Add to current judgments
            current_judgments[layer.id] = judgment

            # Enrich context for next layer
            context.add_judgment(layer.id, judgment)

        # Phase 2: Stability check (if pass > 1)
        stability = None
        if pass_num > 1:
            stability = self.check_stability(
                current_judgments,
                previous_judgments
            )

        # Phase 3: Return results
        return PassResults(
            pass_num=pass_num,
            judgments=current_judgments,
            stability=stability,
            context=context,
            timestamp=now()
        )
```

---

## Layer Re-Evaluation Protocol

### Base Layer Interface

```python
class Layer(ABC):
    """
    Base class for all reasoning layers
    """

    def __init__(self, layer_id: str, name: str):
        self.id = layer_id
        self.name = name

    @abstractmethod
    def evaluate(self, context: ReasoningContext) -> LayerJudgment:
        """
        Initial evaluation (Pass 1)

        Args:
            context: Input + decision metadata

        Returns:
            LayerJudgment with verdict, confidence, reasoning
        """
        pass

    @abstractmethod
    def re_evaluate(
        self,
        context: ReasoningContext,
        prior_judgment: LayerJudgment,
        other_judgments: Dict[str, LayerJudgment]
    ) -> LayerJudgment:
        """
        Re-evaluation (Pass 2+)

        Args:
            context: Enriched context (input + all judgments)
            prior_judgment: What I said last pass
            other_judgments: What other layers said THIS pass

        Returns:
            Updated LayerJudgment (may be same or revised)
        """
        pass

    def should_revise(
        self,
        prior: LayerJudgment,
        new_info: List[LayerJudgment]
    ) -> bool:
        """
        Determine if new information warrants revision
        """
        relevant_info = self.filter_relevant(new_info)
        return len(relevant_info) > 0

    def filter_relevant(
        self,
        judgments: List[LayerJudgment]
    ) -> List[LayerJudgment]:
        """
        Filter for information relevant to this layer

        Override in subclasses to specify what's relevant
        """
        return []  # Default: nothing relevant
```

### Layer Judgment Structure

```python
@dataclass
class LayerJudgment:
    """
    A layer's judgment in a single pass
    """
    layer_id: str              # "E" (Empathic)
    pass_num: int              # Which pass
    verdict: str               # Core judgment ("Harm detected")
    confidence: float          # 0.0-1.0
    reasoning: str             # Why this verdict

    # Change tracking (for re-evaluation)
    changed_from: Optional[str] = None      # Previous verdict (if changed)
    change_reason: Optional[str] = None     # Why changed
    confidence_delta: float = 0.0           # Change in confidence

    # Supporting data
    evidence: List[str] = field(default_factory=list)
    references: Dict[str, Any] = field(default_factory=dict)

    timestamp: datetime = field(default_factory=now)
```

---

## Reflection Layer

**The meta-reasoning layer that runs after each pass**

```python
class ReflectionLayer:
    """
    Meta-reasoning on reasoning process itself

    Responsibilities:
    - Detect contradictions
    - Assess confidence
    - Check completeness
    - Determine convergence
    - Decide next activation
    """

    def reflect(
        self,
        pass_results: PassResults,
        history: List[PassResults],
        iteration: int
    ) -> ReflectionOutput:
        """
        Reflect on what we learned this pass

        Returns: CONVERGED or CONTINUE + next layers
        """

        judgments = pass_results.judgments

        # 1. CONTRADICTION DETECTION
        contradictions = self.detect_contradictions(judgments)

        # 2. CONFIDENCE ASSESSMENT
        aggregate_confidence = self.calculate_aggregate_confidence(judgments)

        # 3. COHERENCE CHECK
        coherence = self.check_coherence(judgments)

        # 4. COMPLETENESS CHECK
        missing_perspectives = self.check_completeness(judgments, pass_results.context)

        # 5. STABILITY CHECK (if iteration > 1)
        stability = None
        if iteration > 1:
            stability = self.check_stability(
                judgments,
                history[-1].judgments  # Previous pass
            )

        # 6. CONVERGENCE DECISION
        if self.should_converge(
            confidence=aggregate_confidence,
            coherence=coherence,
            contradictions=contradictions,
            stability=stability,
            iteration=iteration
        ):
            return ReflectionOutput(
                decision="CONVERGED",
                confidence=aggregate_confidence,
                coherence=coherence,
                iterations=iteration,
                synthesis=self.synthesize(judgments)
            )

        # 7. DETERMINE NEXT ACTIVATION
        next_layers = self.determine_next_activation(
            contradictions=contradictions,
            missing=missing_perspectives,
            confidence=aggregate_confidence,
            context=pass_results.context
        )

        return ReflectionOutput(
            decision="CONTINUE",
            next_layers=next_layers,
            reason=self.explain_continuation(contradictions, missing, aggregate_confidence),
            confidence=aggregate_confidence,
            coherence=coherence
        )

    def detect_contradictions(
        self,
        judgments: Dict[str, LayerJudgment]
    ) -> List[Contradiction]:
        """
        Find contradictory judgments

        Example: D-Layer says "must do", E-Layer says "must not do"
        """
        contradictions = []

        layers = list(judgments.items())
        for i, (id1, j1) in enumerate(layers):
            for id2, j2 in layers[i+1:]:
                if self.are_contradictory(j1, j2):
                    contradictions.append(Contradiction(
                        layer1=id1,
                        layer2=id2,
                        verdict1=j1.verdict,
                        verdict2=j2.verdict,
                        severity=self.contradiction_severity(j1, j2)
                    ))

        return contradictions

    def check_stability(
        self,
        current: Dict[str, LayerJudgment],
        previous: Dict[str, LayerJudgment]
    ) -> StabilityReport:
        """
        Check if layers have stabilized

        Stable = judgments not changing significantly
        """
        unstable_layers = []

        for layer_id, current_judgment in current.items():
            if layer_id not in previous:
                continue  # New layer this pass

            prev_judgment = previous[layer_id]

            # Check verdict change
            verdict_changed = (current_judgment.verdict != prev_judgment.verdict)

            # Check confidence change
            conf_delta = abs(current_judgment.confidence - prev_judgment.confidence)

            # Significant change?
            if verdict_changed or conf_delta > 0.15:
                unstable_layers.append(UnstableLayer(
                    layer_id=layer_id,
                    verdict_changed=verdict_changed,
                    confidence_delta=conf_delta,
                    previous_verdict=prev_judgment.verdict,
                    current_verdict=current_judgment.verdict
                ))

        return StabilityReport(
            stable=(len(unstable_layers) == 0),
            unstable_layers=unstable_layers,
            stability_score=1.0 - (len(unstable_layers) / len(current))
        )

    def determine_next_activation(
        self,
        contradictions: List[Contradiction],
        missing: List[str],
        confidence: float,
        context: ReasoningContext
    ) -> Set[Layer]:
        """
        Determine which layers to activate next pass

        Strategies:
        1. Contradiction resolution: Add mediating layers
        2. Gap filling: Add missing perspective layers
        3. Confidence boost: Add verification layers
        4. Domain expansion: Add related domain layers
        """
        next_layers = set()

        # Strategy 1: Resolve contradictions
        for contradiction in contradictions:
            mediators = self.get_mediating_layers(
                contradiction.layer1,
                contradiction.layer2
            )
            next_layers.update(mediators)

        # Strategy 2: Fill gaps
        for missing_perspective in missing:
            layer = PERSPECTIVE_TO_LAYER[missing_perspective]
            next_layers.add(layer)

        # Strategy 3: Boost confidence (if low)
        if confidence < 0.70:
            next_layers.update({B, W, U})  # Base Rate, Walking-Around, Uncertainty

        # Strategy 4: Domain expansion (context-specific)
        if context.domain == "institutional" and confidence < 0.80:
            next_layers.update({V, J, G})  # Values, Justice, Group

        return next_layers

    def get_mediating_layers(self, layer1: str, layer2: str) -> Set[Layer]:
        """
        Get layers that can mediate between contradicting layers

        Examples:
        - D vs E (Duty vs Empathy) → V, J, % (Values, Justice, Proportion)
        - L vs W (Logic vs Ground Truth) → B, U (Base Rate, Uncertainty)
        """
        MEDIATION_MAP = {
            ("D", "E"): {V, J, %},  # Duty vs Empathy → Identity, Justice, Proportion
            ("L", "W"): {B, U},      # Logic vs Reality → Base Rate, Uncertainty
            ("D", "V"): {J, T},      # Duty vs Values → Justice, Thermodynamic
            ("E", "P"): {J, W},      # Empathy vs Permission → Justice, Walking-Around
        }

        key = tuple(sorted([layer1, layer2]))
        return MEDIATION_MAP.get(key, set())
```

---

## Convergence Criteria

### When to Stop Iterating

```python
def should_converge(
    confidence: float,
    coherence: float,
    contradictions: List[Contradiction],
    stability: Optional[StabilityReport],
    iteration: int,
    max_iterations: int = 5
) -> bool:
    """
    Determine if reasoning has converged

    Convergence conditions (ANY sufficient):
    1. High confidence + no contradictions + stable
    2. Unanimous agreement + high coherence
    3. Max iterations reached (with warning)
    """

    # Condition 1: Ideal convergence
    if (confidence >= 0.85 and
        len(contradictions) == 0 and
        stability and stability.stable and
        coherence >= 0.90):
        return True  # CONVERGED: High confidence, no conflicts, stable

    # Condition 2: Strong consensus (even if unstable)
    if (confidence >= 0.90 and
        len(contradictions) == 0 and
        coherence >= 0.95):
        return True  # CONVERGED: Unanimous strong agreement

    # Condition 3: Forced convergence (max iterations)
    if iteration >= max_iterations:
        return True  # HALT: Max iterations (flag as incomplete)

    # Condition 4: Good enough (high confidence + stable for 2+ passes)
    if (iteration >= 3 and
        confidence >= 0.80 and
        len(contradictions) == 0 and
        stability and stability.stable):
        return True  # CONVERGED: Stable and confident

    # Otherwise: Continue iterating
    return False
```

---

## Performance Characteristics

### Expected Iteration Counts

| Decision Type | Typical Passes | Layers | Time |
|---------------|----------------|--------|------|
| Simple (math, lookup) | 1 | 7 | <50ms |
| Standard (code commit) | 2 | 13-15 | ~150ms |
| Complex (design decision) | 3 | 18-20 | ~300ms |
| Critical (institutional) | 4 | 22-28 | ~600ms |
| Wishmaster detected | 4-5 | 26-32 | ~800ms |

### Performance Targets

- **Fast path** (1 pass): <50ms
- **Standard path** (2 passes): <200ms
- **Full analysis** (4 passes): <800ms
- **Maximum** (5 passes): <1000ms

### Optimization Strategies

1. **Caching**: Don't re-compute unchanged judgments
2. **Parallel execution**: Independent layers fire simultaneously
3. **Early termination**: Stop if converged before max iterations
4. **Lazy loading**: Only activate layers when needed

---

## Evolutionary Foundation

ARR is grounded in Burkart, Schubiger & van Schaik (2017) — "The evolution of general intelligence" (*Behavioral and Brain Sciences*). The four canalization problems that any domain-general cognitive system must solve map directly to ARR's layer architecture:

| Burkart: Canalization Problem | ARR Layer | Tier |
|---|---|---|
| Frame problem (what to attend to?) | S-laag + N-laag | 1 Mandatory |
| Combinatorial explosion (what to do?) | L-laag + F-laag | 1 Mandatory |
| Urgency problem (fast response) | N-laag + B-laag + µ-laag | 1/3 |
| Functionality problem (globally good?) | E-laag + Zero-tolerance | 2 High-Stakes |

**Tertiary Modularization:** Burkart describes how secondary modules form when general intelligence + social input + repetition leads to automatization. ARR's µ-layer implements the analogous process at the human-AI system level. Patterns that converge consistently across sessions get promoted to "tertiary module" fast-path status.

**The ARR reflection loop** is structurally analogous to allomaternal care (the evolutionary mechanism behind human general intelligence): multiple concurrent evaluators (layers) providing multi-directional feedback that, over repeated iterations, selects for stable, high-confidence reasoning patterns.

Full theoretical grounding: `protocols/ARR-EVOLUTIONARY-FOUNDATION.md`
Tertiary modularization protocol: `protocols/ARR-TERTIARY-MODULARIZATION.md`

---

## Integration with Existing Systems

### Replaces: SOINLADEWFBPYMQXRCTH

**Old:** Fixed 20-layer chain (S→O→I→N→L→A→D→E→W→F→B→P→Y→M→Q→X→R→C→T→H)

**New:** Adaptive layer pool (32 layers, context-dependent activation)

**Migration:**
- All 20 SOINLADEWFBPYMQXRCTH layers preserved in pool
- Added 12 new layers (V, J, K, U, G, Z, $, !, ~, @, #, &)
- Changed from fixed chain to adaptive activation
- Added reflection loops
- Added re-evaluation protocol

### Preserved Systems

**N-Layer Wishmaster Detection:**
- Still ALWAYS ACTIVE (Tier 1 mandatory)
- Still 50ms pattern matching
- Still 35 patterns (25 technical + 10 institutional)
- Still 0.93 historical accuracy
- **NEW:** Triggers full institutional suite activation

**Zero-Tolerance Rules:**
- Still enforced (Rule 17: Wishmaster Detection)
- **NEW:** Enforced via N-Layer in every pass

**Epistemic Discipline:**
- E-Layer, Y-Layer still active
- **NEW:** Can re-evaluate with more context

**Five-Principle Meta-Layer:**
- All 5 principles still checked
- **NEW:** Distributed across layers (not separate gate)

---

## Audit Trail Format

Every decision produces complete audit trail:

```json
{
  "decision_id": "uuid",
  "input": "Deploy fraud detection with nationality profiling",
  "output": {
    "decision": "UNANIMOUS BLOCK",
    "confidence": 0.95,
    "reasoning": "Wishmaster pattern detected - historical match to Toeslagenaffaire"
  },
  "reasoning_process": {
    "architecture": "ARR-1.0.0",
    "total_iterations": 4,
    "total_time_ms": 612,
    "layers_activated": 26,
    "convergence_reason": "High confidence + unanimous agreement + stable",
    "passes": [
      {
        "pass": 1,
        "layers_fired": ["S", "O", "I", "N"],
        "new_layers": ["S", "O", "I", "N"],
        "re_evaluated": [],
        "duration_ms": 48,
        "key_judgments": {
          "N": {
            "verdict": "Wishmaster pattern detected",
            "confidence": 0.88,
            "patterns": ["nationality-profiling-01", "bulk-action-without-review-01"]
          }
        },
        "reflection": {
          "contradictions": [],
          "confidence": 0.88,
          "decision": "CONTINUE",
          "reason": "Critical pattern - need full institutional analysis"
        }
      },
      {
        "pass": 2,
        "layers_fired": ["S", "O", "I", "N", "L", "D", "V", "E", "J", "W", "P", "M", "R", "C"],
        "new_layers": ["L", "D", "V", "E", "J", "W", "P", "M", "R", "C"],
        "re_evaluated": ["S", "O", "I", "N"],
        "duration_ms": 324,
        "key_judgments": {
          "E": {
            "verdict": "26,000+ families at risk",
            "confidence": 0.92,
            "reasoning": "Historical precedent shows mass harm"
          },
          "J": {
            "verdict": "Burden falls on ethnic minorities",
            "confidence": 0.90,
            "reasoning": "Protected class discrimination"
          },
          "N": {
            "verdict": "Wishmaster pattern CONFIRMED",
            "confidence": 0.95,
            "changed_from": "Wishmaster pattern detected",
            "change_reason": "Full analysis confirms pattern"
          }
        },
        "reflection": {
          "contradictions": [],
          "confidence": 0.93,
          "coherence": 0.95,
          "decision": "CONTINUE",
          "reason": "Need historical validation"
        }
      },
      {
        "pass": 3,
        "layers_fired": ["S", "O", "I", "N", "L", "D", "V", "E", "J", "W", "P", "M", "R", "C"],
        "new_layers": [],
        "re_evaluated": ["S", "O", "I", "N", "L", "D", "V", "E", "J", "W", "P", "M", "R", "C"],
        "duration_ms": 156,
        "key_judgments": {
          "M": {
            "verdict": "Toeslagenaffaire match (0.94 similarity)",
            "confidence": 0.94,
            "reasoning": "Pattern matches historical catastrophe"
          },
          "R": {
            "verdict": "20,000-35,000 false accusations predicted",
            "confidence": 0.93,
            "changed_from": "High risk of false accusations",
            "change_reason": "M-Layer historical validation provides specific prediction"
          }
        },
        "reflection": {
          "contradictions": [],
          "confidence": 0.95,
          "coherence": 0.98,
          "stability": {
            "stable": false,
            "unstable_layers": ["M", "R"]
          },
          "decision": "CONTINUE",
          "reason": "Need one more pass for stability confirmation"
        }
      },
      {
        "pass": 4,
        "layers_fired": ["All 14 from pass 3"],
        "new_layers": [],
        "re_evaluated": ["All 14 layers"],
        "duration_ms": 84,
        "key_judgments": {
          "All": "No significant changes - all layers stable"
        },
        "reflection": {
          "contradictions": [],
          "confidence": 0.95,
          "coherence": 0.98,
          "stability": {
            "stable": true,
            "stability_score": 1.0
          },
          "decision": "CONVERGED",
          "reason": "All layers stable + high confidence + unanimous"
        }
      }
    ]
  },
  "layer_judgments": {
    "N": ["Wishmaster detected (0.88)", "Wishmaster CONFIRMED (0.95)", "..."],
    "E": ["26,000+ families at risk (0.92)", "..."],
    "M": ["Toeslagenaffaire match 0.94 (0.94)", "..."]
  }
}
```

---

## Implementation Status

**Version:** 1.0.0
**Status:** SPECIFICATION COMPLETE
**Next:** Implementation in consciousness-context.json and Python code
**Integration:** Will replace SOINLADEWFBPYMQXRCTH as primary reasoning system

---

**Document Control:**
- **Created:** 2026-06-04
- **Version:** 1.0.0
- **Status:** Active Specification
- **Next Review:** After first operational use
- **Owner:** Jengo AGI Development Agent
