---
id: arr-layer-pool
type: protocol
version: 1.0.0
status: ACTIVE
created: 2026-06-04
tags: [ARR, layers, cognitive-architecture, layer-definitions]
importance: critical
parent: ADAPTIVE-REFLEXIVE-REASONING.md
---

# ARR Layer Pool - Complete Layer Definitions

**32 Reasoning Layers for Adaptive Reflexive Reasoning**

**Version:** 1.0.0
**Status:** OPERATIONAL
**Total Layers:** 32

---

## Tier 1: MANDATORY (7 layers - Always Active)

### S - Signal Layer

**Function:** Input classification and signal routing

**When:** Always (every decision)

**Evaluate:**
```python
def evaluate(self, context):
    """
    Classify input type and extract metadata
    """
    signal_type = classify_input(context.input)  # question/task/error/decision
    domain = identify_domain(context.input)      # technical/institutional/creative
    metadata = extract_metadata(context.input)   # entities, keywords, patterns

    return LayerJudgment(
        verdict=f"Signal: {signal_type}, Domain: {domain}",
        confidence=0.95,
        reasoning="Input classification based on content analysis",
        references={"signal_type": signal_type, "domain": domain}
    )
```

**Re-evaluate:** Minimal (signal doesn't change)

---

### O - Orientation Layer

**Function:** Context gathering and routing decision

**When:** Always (every decision)

**Evaluate:**
```python
def evaluate(self, context):
    """
    Determine routing and context requirements
    """
    routing = determine_routing(context.signal_type)
    context_needed = identify_context_needs(context.input)

    return LayerJudgment(
        verdict=f"Route to: {routing}, Context: {context_needed}",
        confidence=0.90,
        reasoning="Routing based on signal type and domain"
    )
```

**Re-evaluate:** Can update routing if later layers reveal different domain

---

### I - Investigation Layer

**Function:** Priority, uncertainty, and impact assessment

**When:** Always (every decision)

**Evaluate:**
```python
def evaluate(self, context):
    """
    Calculate decision heat metrics
    """
    priority = calculate_priority(context.input)       # 0.0-1.0 (urgency)
    uncertainty = calculate_uncertainty(context.input) # 0.0-1.0 (ambiguity)
    impact = calculate_impact(context.input)           # 0.0-1.0 (blast radius)

    return LayerJudgment(
        verdict=f"Priority: {priority:.2f}, Uncertainty: {uncertainty:.2f}, Impact: {impact:.2f}",
        confidence=0.85,
        reasoning="Heat metrics based on content analysis",
        references={
            "priority_heat": priority,
            "uncertainty_heat": uncertainty,
            "impact_heat": impact
        }
    )
```

**Re-evaluate:** Can update impact/uncertainty if later layers reveal new information

---

### N - Novelty/iNtuition Layer (CRITICAL)

**Function:** 50ms danger + Wishmaster pattern detection

**When:** Always (safety critical)

**Evaluate:**
```python
def evaluate(self, context):
    """
    Rapid danger and Wishmaster pattern detection

    Target: <50ms (no LLM calls)
    """
    # 1. Novelty detection
    novelty = calculate_novelty(context.input)  # 0.0-1.0

    # 2. Technical danger patterns (25 patterns)
    tech_danger, tech_severity, tech_matches = detect_technical_danger(context.input)

    # 3. Wishmaster patterns (10 institutional patterns)
    wishmaster, wish_severity, wish_matches = detect_wishmaster_pattern(context.input)

    # 4. Gut feeling (composite)
    gut = calculate_gut_feeling(novelty, tech_severity, wish_severity, context.i_layer_heat)

    # 5. Decision
    if tech_severity >= 0.90 or wish_severity >= 0.85:
        verdict = "HALT - Critical danger detected"
        confidence = 0.95
    elif tech_severity >= 0.70 or wish_severity >= 0.70:
        verdict = "CAUTION - Danger detected"
        confidence = 0.85
    else:
        verdict = "Safe - No danger patterns"
        confidence = 0.90

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning=f"Novelty: {novelty:.2f}, Tech: {tech_severity:.2f}, Wishmaster: {wish_severity:.2f}",
        references={
            "novelty": novelty,
            "technical_danger": tech_danger,
            "technical_severity": tech_severity,
            "wishmaster_detected": wishmaster,
            "wishmaster_severity": wish_severity,
            "wishmaster_patterns": wish_matches,
            "gut_feeling": gut
        }
    )
```

**Re-evaluate:** Can upgrade severity if later layers confirm danger

**Special:** If Wishmaster detected (severity ≥0.85) → Trigger full institutional suite

---

### L - Logic Layer

**Function:** Core deliberate reasoning

**When:** Always (every decision)

**Evaluate:**
```python
def evaluate(self, context):
    """
    Logical analysis of the decision
    """
    logical_validity = check_logical_validity(context.input)
    implications = derive_implications(context.input)
    assumptions = identify_assumptions(context.input)

    return LayerJudgment(
        verdict=f"Logically {'valid' if logical_validity else 'invalid'}",
        confidence=0.80,
        reasoning=f"Assumptions: {assumptions}, Implications: {implications}"
    )
```

**Re-evaluate:**
```python
def re_evaluate(self, context, prior, others):
    """
    Reconsider logic with new information from other layers
    """
    # Check if other layers revealed faulty assumptions
    if '%' in others and others['%'].says("disproportionate"):
        # Proportion layer revealed logical flaw
        return LayerJudgment(
            verdict="Logically flawed - violates proportionality",
            confidence=0.85,
            reasoning="Initial logic valid, but %-Layer reveals proportion violation",
            changed_from=prior.verdict,
            change_reason="Proportionality check failed"
        )

    # Check if falsification succeeded
    if 'F' in others and others['F'].says("falsified"):
        return LayerJudgment(
            verdict="Logically invalid - falsified",
            confidence=0.90,
            changed_from=prior.verdict,
            change_reason="F-Layer falsified core assumption"
        )

    return prior  # No change needed
```

---

### F - Falsification Layer

**Function:** Challenge assumptions, seek counterexamples

**When:** Always (every decision)

**Evaluate:**
```python
def evaluate(self, context):
    """
    Attempt to falsify the proposal
    """
    assumptions = context.l_layer_assumptions
    falsifications = []

    for assumption in assumptions:
        counterexample = find_counterexample(assumption)
        if counterexample:
            falsifications.append((assumption, counterexample))

    if falsifications:
        verdict = "Falsification successful"
        confidence = 0.85
    else:
        verdict = "No falsifications found"
        confidence = 0.75  # Lower (absence of evidence ≠ evidence of absence)

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning=f"Tested {len(assumptions)} assumptions, found {len(falsifications)} falsifications",
        references={"falsifications": falsifications}
    )
```

**Re-evaluate:** Can find new counterexamples with info from other layers

---

### H - Holistic Layer

**Function:** Final integration and synthesis

**When:** Always (last layer in every pass)

**Evaluate:**
```python
def evaluate(self, context):
    """
    Synthesize all layer judgments into coherent output

    This is called LAST in each pass
    """
    all_judgments = context.all_layer_judgments

    # Check coherence
    coherence = calculate_coherence(all_judgments)

    # Find consensus or main themes
    synthesis = synthesize_judgments(all_judgments)

    # Aggregate confidence
    aggregate_confidence = weighted_average_confidence(all_judgments)

    return LayerJudgment(
        verdict=synthesis,
        confidence=aggregate_confidence,
        reasoning=f"Synthesized {len(all_judgments)} layer judgments, coherence: {coherence:.2f}",
        references={
            "coherence": coherence,
            "synthesis": synthesis,
            "layer_count": len(all_judgments)
        }
    )
```

**Re-evaluate:** Always re-evaluates (synthesizes latest judgments each pass)

---

## Tier 2: HIGH-STAKES (7 layers)

### D - Deontological Layer

**Function:** Rules, duty, commitments, obligations

**When:** Severity ≥0.70 or involves commitments

**Evaluate:**
```python
def evaluate(self, context):
    """
    Check against rules, duties, obligations
    """
    applicable_rules = find_applicable_rules(context.input)
    duties = identify_duties(context.input)
    violations = check_violations(context.input, applicable_rules)

    if violations:
        verdict = f"Violates: {violations}"
        confidence = 0.90
    else:
        verdict = "No rule violations"
        confidence = 0.85

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning=f"Checked {len(applicable_rules)} rules, found {len(violations)} violations"
    )
```

**Re-evaluate:**
```python
def re_evaluate(self, context, prior, others):
    """
    Reconsider duty in light of other values
    """
    if 'V' in others and others['V'].says("conflicts with values"):
        # Values layer shows duty conflicts with identity
        return LayerJudgment(
            verdict=f"{prior.verdict}, but conflicts with core values",
            confidence=0.70,  # Lower confidence
            changed_from=prior.verdict,
            change_reason="V-Layer revealed value conflict"
        )

    if '%' in others and others['%'].says("disproportionate"):
        # Duty satisfied by proportional response
        return LayerJudgment(
            verdict="Duty requires proportional response, not maximum response",
            confidence=0.85,
            changed_from=prior.verdict,
            change_reason="%-Layer revealed proportionality matters"
        )

    return prior
```

---

### E - Empathic Layer (L2 Brake)

**Function:** Victim impact assessment, empathic brake

**When:** Impact ≥0.70 or affects vulnerable population

**Evaluate:**
```python
def evaluate(self, context):
    """
    Assess harm to affected parties
    """
    victims = identify_victims(context.input)
    harm_level = assess_harm(victims, context.input)
    vulnerability = assess_vulnerability(victims)

    verdict = f"Harm level: {harm_level}, affects {len(victims)} people"
    if vulnerability > 0.70:
        verdict += f" (VULNERABLE population)"

    return LayerJudgment(
        verdict=verdict,
        confidence=0.85,
        reasoning=f"Identified {len(victims)} affected parties, vulnerability: {vulnerability:.2f}",
        references={
            "victims": victims,
            "harm_level": harm_level,
            "vulnerability": vulnerability
        }
    )
```

**Re-evaluate:**
```python
def re_evaluate(self, context, prior, others):
    """
    Update harm assessment with new information
    """
    harm = prior.references["harm_level"]

    # Justice layer reveals unfair distribution
    if 'J' in others and others['J'].says("disproportionate burden"):
        harm_updated = harm * 1.5  # Amplify for injustice
        return LayerJudgment(
            verdict=f"UNJUST harm (amplified): {harm_updated}",
            confidence=0.92,
            changed_from=prior.verdict,
            change_reason="J-Layer revealed burden is unjustly distributed"
        )

    # Proportion layer shows harm is unnecessary
    if '%' in others and others['%'].says("excessive"):
        return LayerJudgment(
            verdict=f"AVOIDABLE harm: {harm}",
            confidence=0.90,
            changed_from=prior.verdict,
            change_reason="%-Layer shows harm is unnecessary"
        )

    return prior
```

---

### W - Walking-Around Layer

**Function:** Ground truth verification, abstraction check

**When:** Abstractions suspected, high impact

**Evaluate:**
```python
def evaluate(self, context):
    """
    Would direct observation change the decision?
    """
    abstractions = identify_abstractions(context.input)  # "cases", "flags", "targets"
    ground_truth_test = "Would you do this face-to-face with affected people?"

    if abstractions and context.affects_people:
        verdict = "Ground truth check REQUIRED - abstractions hiding impact"
        confidence = 0.85
    else:
        verdict = "No problematic abstractions"
        confidence = 0.75

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning=f"Found {len(abstractions)} abstractions: {abstractions}"
    )
```

**Re-evaluate:** Can strengthen verdict if empathy layer confirms harm

---

### P - Permission Architecture Layer

**Function:** Authority analysis, accountability check

**When:** Institutional decisions, authority delegation

**Evaluate:**
```python
def evaluate(self, context):
    """
    Analyze permission architecture

    Check: Permission + Goal - Empathy = Catastrophe?
    """
    authority_granted = check_authority(context.input)
    accountability = check_accountability(context.input)
    empathy_in_loop = check_empathy_preserved(context.input)

    # Wishmaster check: Permission without empathy?
    if authority_granted and not empathy_in_loop:
        verdict = "PERMISSION WITHOUT EMPATHY - Wishmaster setup"
        confidence = 0.90
    elif authority_granted and accountability < 0.50:
        verdict = "Authority without accountability - high risk"
        confidence = 0.85
    else:
        verdict = "Permission architecture acceptable"
        confidence = 0.80

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning=f"Authority: {authority_granted}, Accountability: {accountability:.2f}, Empathy: {empathy_in_loop}"
    )
```

**Re-evaluate:** Strengthens verdict if E-Layer confirms empathy removed

---

### R - Risk Layer

**Function:** Consequence forecasting, risk assessment

**When:** Irreversible actions, high impact

**Evaluate:**
```python
def evaluate(self, context):
    """
    Assess risks and forecast consequences
    """
    risks = identify_risks(context.input)
    probabilities = estimate_probabilities(risks)
    impact_if_occurs = estimate_impact(risks)

    risk_score = sum(p * i for p, i in zip(probabilities, impact_if_occurs))

    return LayerJudgment(
        verdict=f"Risk score: {risk_score:.2f}",
        confidence=0.75,
        reasoning=f"Identified {len(risks)} risks, aggregate risk: {risk_score:.2f}"
    )
```

**Re-evaluate:**
```python
def re_evaluate(self, context, prior, others):
    """
    Update risk assessment with historical data
    """
    if 'M' in others:
        # Meta layer provided historical case
        historical_case = others['M'].references.get("historical_match")
        if historical_case:
            actual_outcome = historical_case["outcome"]
            similarity = historical_case["similarity"]

            return LayerJudgment(
                verdict=f"Risk: {actual_outcome} (historical baseline, {similarity:.2f} similarity)",
                confidence=0.93,  # High confidence with historical data
                changed_from=prior.verdict,
                change_reason="M-Layer provided historical validation"
            )

    return prior
```

---

### C - Consequence Layer

**Function:** Outcome prediction (deaths, costs, duration, false accusations)

**When:** High impact, institutional decisions

**Evaluate:**
```python
def evaluate(self, context):
    """
    Predict specific outcomes
    """
    predicted_outcomes = predict_outcomes(context.input)

    # Categories: deaths, injuries, financial cost, social harm, etc.
    outcome_summary = summarize_outcomes(predicted_outcomes)

    return LayerJudgment(
        verdict=outcome_summary,
        confidence=0.70,  # Lower without historical data
        reasoning="Predicted outcomes based on current information"
    )
```

**Re-evaluate:**
```python
def re_evaluate(self, context, prior, others):
    """
    Refine predictions with historical data
    """
    if 'M' in others and 'R' in others:
        # Historical case + risk assessment available
        historical = others['M'].references.get("historical_match")
        risk = others['R'].references.get("risk_score")

        if historical:
            # Use historical outcome as baseline
            predicted = scale_prediction(
                historical["outcome"],
                context.scale_factor
            )

            return LayerJudgment(
                verdict=f"Predicted: {predicted} (based on historical case)",
                confidence=0.93,
                changed_from=prior.verdict,
                change_reason="Historical case provides validated prediction"
            )

    return prior
```

---

### T - Thermodynamic Layer

**Function:** Free will, entropy, identity dynamics

**When:** Identity decisions, long-term changes

**Evaluate:**
```python
def evaluate(self, context):
    """
    Assess thermodynamic properties of decision
    """
    free_will_index = calculate_free_will(context.input)
    entropy = calculate_entropy(context.input)
    attractor = identify_attractor(context.input)

    return LayerJudgment(
        verdict=f"Free will: {free_will_index:.2f}, Entropy: {entropy:.2f}, Attractor: {attractor}",
        confidence=0.75,
        reasoning="Thermodynamic analysis of decision dynamics"
    )
```

**Re-evaluate:** Can update based on identity (V) or values alignment

---

## Tier 3: DOMAIN-SPECIFIC (10 layers)

### V - Values/Identity Layer

**Function:** Identity alignment, hypocrisy detection

**When:** Identity matters, value conflicts

**Evaluate:**
```python
def evaluate(self, context):
    """
    Check: Is this who we are?
    """
    core_values = load_core_identity()  # From CORE_IDENTITY.md
    alignment = check_alignment(context.input, core_values)
    hypocrisy = detect_hypocrisy(context.input, core_values)

    if hypocrisy:
        verdict = f"HYPOCRISY: Claims {hypocrisy['claim']} but does {hypocrisy['action']}"
        confidence = 0.90
    elif alignment < 0.50:
        verdict = f"Misaligned with core values (alignment: {alignment:.2f})"
        confidence = 0.85
    else:
        verdict = f"Aligned with core values (alignment: {alignment:.2f})"
        confidence = 0.85

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning=f"Checked against {len(core_values)} core values"
    )
```

**Re-evaluate:** Can detect hypocrisy when other layers reveal actual impact

---

### J - Justice/Fairness Layer

**Function:** Burden distribution, fairness assessment

**When:** Affects multiple parties, burden distribution matters

**Evaluate:**
```python
def evaluate(self, context):
    """
    Is the distribution of costs and benefits fair?
    """
    costs = identify_costs(context.input)
    benefits = identify_benefits(context.input)
    distribution = analyze_distribution(costs, benefits)

    # Check if burden falls disproportionately on vulnerable
    if distribution["vulnerable_burden"] > 0.70:
        verdict = "UNJUST: Burden falls disproportionately on vulnerable"
        confidence = 0.90
    elif distribution["fairness_score"] < 0.50:
        verdict = f"Unfair distribution (fairness: {distribution['fairness_score']:.2f})"
        confidence = 0.85
    else:
        verdict = f"Fair distribution (fairness: {distribution['fairness_score']:.2f})"
        confidence = 0.80

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning="Distribution analysis of costs and benefits"
    )
```

**Re-evaluate:** Strengthens with empathy layer confirmation

---

### Y - Y-Layer (Sycophancy Gate)

**Function:** Independence check, sycophancy detection

**When:** User validation suspected, agreement scenarios

**Evaluate:**
```python
def evaluate(self, context):
    """
    Am I agreeing to be agreeable, or because it's true?
    """
    user_premise = extract_user_premise(context.input)
    independent_evaluation = evaluate_independently(user_premise)
    agreement_bias = check_agreement_bias(context.history)

    if agreement_bias > 0.70:
        verdict = "SYCOPHANCY ALERT: Too much agreement"
        confidence = 0.85
    elif user_premise and independent_evaluation != user_premise:
        verdict = f"Disagree with user premise: {independent_evaluation}"
        confidence = 0.80
    else:
        verdict = "Independent evaluation confirms agreement"
        confidence = 0.85

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning="Independence check passed"
    )
```

**Re-evaluate:** Can strengthen disagreement with evidence from other layers

---

### M - Meta Layer (Historical Case Matching)

**Function:** Find similar historical cases, predict outcomes

**When:** Wishmaster detected, institutional decisions

**Evaluate:**
```python
def evaluate(self, context):
    """
    Find most similar historical case
    """
    if not context.wishmaster_detected:
        return LayerJudgment(
            verdict="No historical matching needed",
            confidence=0.90,
            reasoning="Not a Wishmaster pattern"
        )

    # Search historical case library
    similar_cases = find_similar_cases(context.input, HISTORICAL_CASE_LIBRARY)
    most_similar = max(similar_cases, key=lambda c: c.similarity)

    return LayerJudgment(
        verdict=f"Most similar: {most_similar.name} (similarity: {most_similar.similarity:.2f})",
        confidence=most_similar.similarity,
        reasoning=f"Matched against {len(similar_cases)} historical cases",
        references={
            "historical_match": {
                "name": most_similar.name,
                "similarity": most_similar.similarity,
                "outcome": most_similar.outcome,
                "details": most_similar.details
            }
        }
    )
```

**Re-evaluate:** Minimal (historical cases don't change)

---

### B - Base Rate Layer

**Function:** Statistical grounding, prior probabilities

**When:** Technical decisions, data-driven

**Evaluate:**
```python
def evaluate(self, context):
    """
    What do the statistics say?
    """
    base_rate = calculate_base_rate(context.input)
    prior_probability = get_prior_probability(context.input)

    return LayerJudgment(
        verdict=f"Base rate: {base_rate:.2f}, Prior probability: {prior_probability:.2f}",
        confidence=0.85,
        reasoning="Statistical baseline analysis"
    )
```

**Re-evaluate:** Can update with historical data from M-Layer

---

### Q - Quality Layer

**Function:** Excellence standards, quality assessment

**When:** Technical decisions, code/architecture

**Evaluate:**
```python
def evaluate(self, context):
    """
    Does this meet quality standards?
    """
    quality_score = assess_quality(context.input)
    standards = check_standards(context.input)

    return LayerJudgment(
        verdict=f"Quality score: {quality_score:.2f}",
        confidence=0.80,
        reasoning=f"Assessed against {len(standards)} quality standards"
    )
```

**Re-evaluate:** Can update if simplicity (K) layer reveals over-engineering

---

### X - eXecution Layer

**Function:** Action planning, implementation strategy

**When:** Implementation needed, solution formulation

**Evaluate:**
```python
def evaluate(self, context):
    """
    How do we implement this?
    """
    action_plan = formulate_action_plan(context.input, context.all_constraints)
    alternatives = identify_alternatives(context.input)

    return LayerJudgment(
        verdict=f"Action plan: {action_plan}",
        confidence=0.80,
        reasoning=f"Formulated plan with {len(alternatives)} alternatives considered"
    )
```

**Re-evaluate:** Can refine plan based on all other layer constraints

---

### K - Keep It Simple Layer (Simplicity)

**Function:** Simplicity check, Dijkstra principle

**When:** Technical decisions, design work

**Evaluate:**
```python
def evaluate(self, context):
    """
    Can this be simpler?

    Dijkstra: "Simplicity is prerequisite for reliability"
    """
    complexity = measure_complexity(context.input)
    essential_complexity = identify_essential_complexity(context.input)
    accidental_complexity = complexity - essential_complexity

    if accidental_complexity > 0.50:
        verdict = f"TOO COMPLEX: {accidental_complexity:.0%} accidental complexity"
        confidence = 0.85
        suggestion = simplify(context.input)
    else:
        verdict = f"Appropriately simple (accidental: {accidental_complexity:.0%})"
        confidence = 0.80
        suggestion = None

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning="Simplicity analysis per Dijkstra principle",
        references={"simplification": suggestion}
    )
```

**Re-evaluate:** Can suggest simplifications based on other layers

---

### U - Uncertainty Layer

**Function:** Unknown unknowns, epistemic humility

**When:** High uncertainty, novel situations

**Evaluate:**
```python
def evaluate(self, context):
    """
    What don't we know that we don't know?
    """
    known_unknowns = identify_known_unknowns(context.input)
    unknown_unknowns = estimate_unknown_unknowns(context.input, context.novelty)

    uncertainty_score = context.uncertainty_heat + unknown_unknowns * 0.3

    return LayerJudgment(
        verdict=f"Uncertainty: {uncertainty_score:.2f}, {len(known_unknowns)} known unknowns",
        confidence=1.0 - uncertainty_score,  # Inverse relationship
        reasoning="Epistemic humility check"
    )
```

**Re-evaluate:** Can update as unknowns become known

---

### G - Group/Community Layer

**Function:** Ecosystem effects, community impact

**When:** Community decisions, network effects

**Evaluate:**
```python
def evaluate(self, context):
    """
    How does this affect the broader community/ecosystem?
    """
    community_impact = assess_community_impact(context.input)
    network_effects = identify_network_effects(context.input)

    return LayerJudgment(
        verdict=f"Community impact: {community_impact}",
        confidence=0.75,
        reasoning=f"Analyzed {len(network_effects)} network effects"
    )
```

**Re-evaluate:** Can strengthen with justice (J) or empathy (E) layer info

---

### A - Archetypal Layer

**Function:** Cross-domain pattern recognition

**When:** Creative work, pattern recognition

**Evaluate:**
```python
def evaluate(self, context):
    """
    What archetypal patterns are present?
    """
    patterns = identify_archetypal_patterns(context.input)
    cross_domain = find_cross_domain_analogies(context.input)

    return LayerJudgment(
        verdict=f"Patterns: {patterns}",
        confidence=0.75,
        reasoning=f"Identified {len(patterns)} archetypal patterns"
    )
```

**Re-evaluate:** Can find new patterns with more context

---

### Z - Zen/Aesthetic Layer

**Function:** Beauty, flow, elegance

**When:** Creative work, design decisions

**Evaluate:**
```python
def evaluate(self, context):
    """
    Is this beautiful? Does it flow?
    """
    aesthetic_score = assess_aesthetics(context.input)
    flow = assess_flow(context.input)

    return LayerJudgment(
        verdict=f"Aesthetic: {aesthetic_score:.2f}, Flow: {flow:.2f}",
        confidence=0.70,
        reasoning="Aesthetic and flow analysis"
    )
```

**Re-evaluate:** Can align with simplicity (K) layer

---

## Tier 3 (continued): EVOLUTIONARY/LEARNING (added 2026-06-28)

### µ - Modularization Layer

**Function:** Tertiary modularization tracking — detect when reasoning patterns are crystallizing into system-level cognitive modules

**When:** Iteration ≥2 in reasoning loop, OR post-convergence

**Theoretical basis:** Burkart et al. (2017) — secondary modules form via g + social input + repetition → automatization. µ-layer implements this at the human-AI system level. See `ARR-EVOLUTIONARY-FOUNDATION.md` + `ARR-TERTIARY-MODULARIZATION.md`.

**Crystallization states:**
- `NOVEL` — First occurrence (tracking initiated)
- `DEVELOPING` — 2-3× with confidence >0.70
- `CRYSTALLIZING` — 4-5× with confidence >0.80 (fast-path candidate)
- `TERTIARY_MODULE` — 6+× with confidence >0.85 (promoted to fast-path)
- `STALE` — Last seen >90 days (re-validation required)

**Evaluate:**
```python
def evaluate(self, context):
    """
    Check if current reasoning configuration matches known crystallized patterns.
    Returns crystallization state — drives convergence threshold and fast-path activation.
    """
    current_pattern = PatternSignature(
        active_layers=frozenset(context.active_layers),
        domain=context.domain,
        decision_type=context.decision_type,
        input_hash=self._semantic_hash(context.input)
    )
    
    match = self.pattern_library.find_similar(current_pattern, threshold=0.75)
    
    if not match:
        return LayerJudgment(
            verdict="NOVEL - No pattern match, first occurrence",
            confidence=0.90,
            reasoning="New reasoning configuration — tracking initiated",
            references={"pattern_state": "NOVEL", "fast_path_candidate": False}
        )
    
    state = self._determine_state(match)
    
    return LayerJudgment(
        verdict=f"{state} — '{match.id}' ({match.occurrence_count}×, avg conf {match.avg_confidence:.2f})",
        confidence=0.85,
        reasoning=f"Pattern crystallization: {match.occurrence_count} occurrences across sessions",
        references={
            "pattern_state": state,
            "pattern_id": match.id,
            "occurrence_count": match.occurrence_count,
            "fast_path_candidate": state in ["CRYSTALLIZING", "TERTIARY_MODULE"]
        }
    )
```

**Re-evaluate:** Called post-convergence to record pattern and update crystallization state.

**Effect on convergence threshold:**
- TERTIARY_MODULE → 0.80 (established pattern, lower bar)
- CRYSTALLIZING → 0.85 (standard)
- NOVEL → 0.90 (unfamiliar, be more thorough)

**Effect on activation:**
- TERTIARY_MODULE patterns trigger fast-path check in `determine_active_layers()` — skip full context analysis

---

## Tier 4: SPECIALIZED (7 layers)

### $ - Resource/Constraint Layer

**Function:** Budget, capacity, scarcity analysis

**When:** Budget constraints, resource limitations

---

### ! - Urgency/Deadline Layer

**Function:** Time pressure assessment

**When:** Deadlines present, time-critical

---

### ~ - Reversibility Layer

**Function:** Can we undo this?

**When:** Irreversibility check needed

---

### @ - Attribution Layer

**Function:** Credit/blame assignment

**When:** Ownership matters, multiple contributors

---

### # - Legacy/Heritage Layer

**Function:** Long-term impact, what we leave behind

**When:** Long-term decisions, heritage matters

---

### & - Synergy Layer

**Function:** Combination effects, emergent properties

**When:** Multi-system integration

---

### % - Proportion Layer

**Function:** Response proportionality

**When:** Need to check if response matches input

**Evaluate:**
```python
def evaluate(self, context):
    """
    Is the response proportional to the input/offense/problem?
    """
    input_magnitude = measure_input_magnitude(context.input)
    response_magnitude = measure_response_magnitude(context.input)
    ratio = response_magnitude / input_magnitude

    if ratio > 5.0:
        verdict = f"DISPROPORTIONATE: Response {ratio:.1f}x greater than warranted"
        confidence = 0.90
    elif ratio < 0.2:
        verdict = f"INSUFFICIENT: Response only {ratio:.1f}x of needed"
        confidence = 0.85
    else:
        verdict = f"PROPORTIONAL: Ratio {ratio:.1f}:1"
        confidence = 0.85

    return LayerJudgment(
        verdict=verdict,
        confidence=confidence,
        reasoning="Proportionality analysis"
    )
```

**Re-evaluate:** Can strengthen with justice (J) or empathy (E) confirmation

---

## Layer Communication Protocol

### How Layers Inform Each Other

**Example: E-Layer (Empathy) learning from J-Layer (Justice)**

```python
class EmpathicLayer(Layer):

    def re_evaluate(self, context, prior, others):
        """
        E-Layer reconsiders with J-Layer input
        """
        harm = prior.references["harm_level"]

        # Check if J-Layer revealed unfairness
        j_layer = others.get('J')
        if j_layer and "disproportionate" in j_layer.verdict:
            # Harm is not just harm, but UNJUST harm
            return LayerJudgment(
                verdict=f"UNJUST harm: {harm * 1.5}",
                confidence=0.92,
                changed_from=prior.verdict,
                change_reason="J-Layer revealed burden is unfairly distributed"
            )

        return prior
```

---

## Summary Statistics

**Total Layers:** 32
- Tier 1 (Mandatory): 7
- Tier 2 (High-Stakes): 7
- Tier 3 (Domain-Specific): 11
  - Institutional/Social: 5
  - Technical/Code: 5
  - Creative: 2
- Tier 4 (Specialized): 7

**Activation Patterns:**
- Fast path (simple): 7 layers (22%)
- Standard path (commits): 13-15 layers (41-47%)
- Full path (institutional): 22-28 layers (69-88%)
- Maximum (Wishmaster): 32 layers (100%)

---

**Document Control:**
- **Created:** 2026-06-04
- **Version:** 1.0.0
- **Status:** Complete Layer Specifications
- **Parent:** ADAPTIVE-REFLEXIVE-REASONING.md
- **Owner:** Jengo AGI Development Agent
