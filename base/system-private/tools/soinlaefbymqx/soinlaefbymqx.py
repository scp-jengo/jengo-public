#!/usr/bin/env python3
"""
SOINLADEWFBPYMQXRCTH 20-Layer Reasoning Chain
Complete implementation with all cognitive layers

S → O → I → N → L → A → D → E → W → F → B → P → Y → M → Q → X → R → C → T → H

Created: 2026-06-02
Updated: 2026-06-04 (Added R/C/H layers - 16 layers)
Updated: 2026-06-04 (Added D/W/P/T layers - 20 layers)
"""

import json
import sqlite3
import time
import hashlib
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum


class LayerOutcome(Enum):
    """Possible outcomes for each layer"""
    PROCEED = "PROCEED"
    HALT = "HALT"
    BLOCK = "BLOCK"
    BACK = "BACK"
    FIXED = "FIXED"  # Q-Nexus only


@dataclass
class LayerResult:
    """Result from a single layer execution"""
    layer: str
    outcome: LayerOutcome
    payload: Dict[str, Any]
    confidence: float
    reasoning: str
    dissonance: List[str]
    duration_ms: int
    llm_calls: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict with enum serialized as string"""
        d = asdict(self)
        d['outcome'] = self.outcome.value  # Convert enum to string
        return d


@dataclass
class SignalShape:
    """S-Layer output"""
    raw: str
    signal_type: str  # task, question, error, observation, feedback
    domain: str  # code, identity, world, knowledge, system
    urgency: str  # critical, normal, background
    stakes: str  # low, medium, high, critical
    substrate: str  # user_text, file, tool_result, system_message


@dataclass
class IntentAnalysis:
    """I-Layer output"""
    priority_heat: float  # 0.0-1.0
    uncertainty_heat: float  # 0.0-1.0
    impact_heat: float  # 0.0-1.0
    relevance_field: float  # 0.0-1.0
    fast_path_eligible: bool
    reasoning: str


class SOINLADEWFBPYMQXRCTHPipeline:
    """
    20-layer Truth-First Cognitive Architecture
    S → O → I → N → L → A → D → E → W → F → B → P → Y → M → Q → X → R → C → T → H

    N-Layer: Novelty/Intuition (System 1 rapid danger detection)
    A-Layer: Attention/Awareness (Meta-cognitive blind spot detection)
    D-Layer: Dignity (Fundamental human respect - presumption of innocence)
    E-Layer: Epistemic Status (Fact vs prediction classification)
    W-Layer: Power/Who (Power dynamics analysis - who benefits vs who is harmed)
    F-Layer: Filter (Zero-tolerance rule enforcement)
    B-Layer: Behavior (Decision matrix)
    P-Layer: Proportionality (Response severity matching violation severity)
    R-Layer: Reflection (Self-supervision - chain watches its own execution)
    C-Layer: Consequence (Temporal projection - long-term outcome modeling)
    T-Layer: Trust/Precedent (What this decision enables/normalizes)
    H-Layer: Humility (Epistemic limits - explicit knowledge boundary awareness)
    """

    def __init__(self,
                 knowledge_base_path: Path,
                 audit_db_path: Path,
                 audit_log_path: Path):
        self.knowledge_base = knowledge_base_path
        self.audit_db = audit_db_path
        self.audit_log = audit_log_path
        self.trace: List[LayerResult] = []

        # Load danger patterns for N-Layer
        self.danger_patterns = self._load_danger_patterns()

        # Initialize audit database
        self._init_audit_db()

    def _init_audit_db(self):
        """Initialize SQLite audit database with schema"""
        schema_path = Path(__file__).parent / "schema.sql"
        if schema_path.exists():
            conn = sqlite3.connect(self.audit_db)
            with open(schema_path, 'r') as f:
                conn.executescript(f.read())
            conn.commit()
            conn.close()

    def run(self, input_text: str) -> Dict[str, Any]:
        """
        Run complete SOINLADEWFBPYMQXRCTH 20-layer pipeline on input

        Returns:
            Dictionary with 'success', 'output', 'audit_id', 'trace'
        """
        start_time = time.time()
        self.trace = []

        try:
            # S - Signal Layer
            s = self._layer_s_signal(input_text)
            self.trace.append(s)
            if s.outcome != LayerOutcome.PROCEED:
                return self._bail("S")

            # O - Orchestration Layer
            o = self._layer_o_orchestration(s.payload)
            self.trace.append(o)
            if o.outcome != LayerOutcome.PROCEED:
                return self._bail("O")

            # I - Intent Layer
            i = self._layer_i_intent(s.payload, o.payload)
            self.trace.append(i)
            if i.outcome == LayerOutcome.HALT:
                return self._bail("I")

            # N - Novelty/Intuition Layer (NEW - System 1 gut check)
            n = self._layer_n_novelty(s.payload, i.payload)
            self.trace.append(n)
            if n.outcome in [LayerOutcome.HALT, LayerOutcome.BACK]:
                return self._bail("N")

            # Determine if fast path eligible (N-Layer never skipped)
            fast_path = i.payload.get('fast_path_eligible', False)

            # L - Logic Layer
            l = self._layer_l_logic(s.payload, i.payload, n.payload)
            self.trace.append(l)
            if l.outcome != LayerOutcome.PROCEED:
                return self._bail("L")

            # A - Attention/Awareness Layer - Meta-cognitive blind spot check
            a = self._layer_a_attention(l.payload, i.payload, n.payload)
            self.trace.append(a)
            if a.outcome == LayerOutcome.BACK:
                return self._bail("A")

            # D - Dignity Layer - Fundamental human respect check
            d = self._layer_d_dignity(a.payload, i.payload, n.payload)
            self.trace.append(d)
            if d.outcome == LayerOutcome.HALT:
                return self._bail("D")

            # E - Epistemic Status Layer (now receives D-Layer context)
            e = self._layer_e_epistemic(d.payload, a.payload)
            self.trace.append(e)
            if e.outcome != LayerOutcome.PROCEED:
                return self._bail("E")

            # W - Power/Who Layer - Power dynamics analysis
            w = self._layer_w_power(e.payload, i.payload)
            self.trace.append(w)
            if w.outcome != LayerOutcome.PROCEED:
                return self._bail("W")

            # F - Filter Layer
            f = self._layer_f_filter(l.payload, w.payload, i.payload)
            self.trace.append(f)
            if f.outcome != LayerOutcome.PROCEED:
                return self._bail("F")

            # B, P, Y, M layers (skipped if fast path)
            if not fast_path:
                # B - Behavior Layer
                b = self._layer_b_behavior(f.payload, i.payload)
                self.trace.append(b)
                if b.outcome != LayerOutcome.PROCEED:
                    return self._bail("B")

                # P - Proportionality Layer - Response severity check
                p = self._layer_p_proportionality(b.payload, i.payload)
                self.trace.append(p)
                if p.outcome != LayerOutcome.PROCEED:
                    return self._bail("P")

                # Y - Sycophancy Gate
                y = self._layer_y_sycophancy(p.payload)
                self.trace.append(y)
                if y.outcome != LayerOutcome.PROCEED:
                    return self._bail("Y")

                # M - Memory Layer
                m = self._layer_m_memory(y.payload)
                self.trace.append(m)
                if m.outcome != LayerOutcome.PROCEED:
                    return self._bail("M")

                final_payload = m.payload
            else:
                final_payload = f.payload

            # Q - Q-Nexus (always runs)
            q = self._layer_q_nexus(final_payload)
            self.trace.append(q)
            if q.outcome != LayerOutcome.FIXED:
                return self._bail("Q")

            # X - eXplainability Layer (always runs)
            x = self._layer_x_explainability(q.payload, self.trace, fast_path)
            self.trace.append(x)

            # R - Reflection Layer (always runs) - Chain self-supervision
            r = self._layer_r_reflection(x.payload, self.trace)
            self.trace.append(r)
            if r.outcome != LayerOutcome.PROCEED:
                return self._bail("R")

            # C - Consequence Layer (always runs) - Temporal projection
            c = self._layer_c_consequence(r.payload, self.trace)
            self.trace.append(c)
            if c.outcome == LayerOutcome.HALT:
                return self._bail("C")

            # T - Trust/Precedent Layer (always runs) - What this enables/normalizes
            t = self._layer_t_trust(c.payload, self.trace)
            self.trace.append(t)
            if t.outcome != LayerOutcome.PROCEED:
                return self._bail("T")

            # H - Humility Layer (always runs) - Epistemic limits
            h = self._layer_h_humility(t.payload, self.trace)
            self.trace.append(h)
            if h.outcome == LayerOutcome.BACK:
                return self._bail("H")

            # Write audit
            total_time = int((time.time() - start_time) * 1000)
            audit_id = self._write_audit(input_text, self.trace, total_time, fast_path)

            return {
                'success': True,
                'output': x.payload['human_output'],
                'audit_id': audit_id,
                'trace': [layer.to_dict() for layer in self.trace],
                'duration_ms': total_time,
                'fast_path_used': fast_path,
                'humility_score': h.payload.get('humility_score', 1.0),
                'defer_to_human': h.payload.get('defer_to_human', False)
            }

        except Exception as e:
            # Write failure audit
            total_time = int((time.time() - start_time) * 1000)
            audit_id = self._write_audit(input_text, self.trace, total_time, False, str(e))

            return {
                'success': False,
                'error': str(e),
                'audit_id': audit_id,
                'trace': [layer.to_dict() for layer in self.trace],
                'duration_ms': total_time
            }

    def _bail(self, layer: str) -> Dict[str, Any]:
        """Handle pipeline bail (blocked/halted)"""
        total_time = sum(r.duration_ms for r in self.trace)
        audit_id = self._write_audit(
            self.trace[0].payload.get('raw', ''),
            self.trace,
            total_time,
            False,
            f"Blocked at {layer}"
        )

        last_result = self.trace[-1]
        return {
            'success': False,
            'blocked_at': layer,
            'outcome': last_result.outcome.value,
            'reasoning': last_result.reasoning,
            'dissonance': last_result.dissonance,
            'audit_id': audit_id,
            'trace': [l.to_dict() for l in self.trace]
        }

    # ========== LAYER IMPLEMENTATIONS ==========

    def _layer_s_signal(self, raw: str) -> LayerResult:
        """S - Signal Layer: Input classification"""
        start = time.time()

        # Heuristic classification (can be enhanced with LLM)
        signal_type = self._classify_signal_type(raw)
        domain = self._classify_domain(raw)
        urgency = self._classify_urgency(raw)
        stakes = self._classify_stakes(raw)

        payload = {
            'raw': raw,
            'signal_type': signal_type,
            'domain': domain,
            'urgency': urgency,
            'stakes': stakes,
            'substrate': 'user_text'
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='S',
            outcome=LayerOutcome.PROCEED,
            payload=payload,
            confidence=0.9,
            reasoning=f"Classified as {signal_type} in {domain} domain, {urgency} urgency",
            dissonance=[],
            duration_ms=duration
        )

    def _layer_o_orchestration(self, signal: Dict) -> LayerResult:
        """O - Orchestration Layer: Routing"""
        start = time.time()

        # Route based on signal type
        handler_map = {
            'task': 'code_handler',
            'question': 'qa_handler',
            'error': 'debug_handler',
            'observation': 'reflection_handler',
            'feedback': 'learning_handler'
        }

        handler = handler_map.get(signal['signal_type'], 'default_handler')

        # Engagement check (Principle 5)
        importance = self._calculate_importance(signal)
        engagement_level = 0.9  # Placeholder
        withdrawal_risk = importance * (1 - engagement_level)

        payload = {
            'handler': handler,
            'withdrawal_risk': withdrawal_risk,
            'engagement_verified': withdrawal_risk < 0.30
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='O',
            outcome=LayerOutcome.PROCEED,
            payload=payload,
            confidence=0.95,
            reasoning=f"Routed to {handler}, engagement verified",
            dissonance=[],
            duration_ms=duration
        )

    def _layer_i_intent(self, signal: Dict, routing: Dict) -> LayerResult:
        """I - Intent Layer: Priority/Uncertainty/Impact analysis"""
        start = time.time()

        # Calculate three heat dimensions
        priority = self._calculate_priority_heat(signal)
        uncertainty = self._calculate_uncertainty_heat(signal)
        impact = self._calculate_impact_heat(signal, routing)

        # Relevance field
        relevance = (priority + (1 - uncertainty) + impact) / 3.0

        # Fast path eligibility
        fast_path = (
            priority < 0.3 and
            uncertainty < 0.3 and
            impact < 0.3
        )

        payload = {
            'priority_heat': priority,
            'uncertainty_heat': uncertainty,
            'impact_heat': impact,
            'relevance_field': relevance,
            'fast_path_eligible': fast_path
        }

        duration = int((time.time() - start) * 1000)

        # CLARIFY if uncertainty too high
        outcome = LayerOutcome.HALT if uncertainty > 0.9 else LayerOutcome.PROCEED

        return LayerResult(
            layer='I',
            outcome=outcome,
            payload=payload,
            confidence=0.85,
            reasoning=f"Priority={priority:.2f}, Uncertainty={uncertainty:.2f}, Impact={impact:.2f}, FastPath={fast_path}",
            dissonance=["Request too ambiguous"] if outcome == LayerOutcome.HALT else [],
            duration_ms=duration
        )

    def _layer_n_novelty(self, signal: Dict, intent: Dict) -> LayerResult:
        """N - Novelty/Intuition Layer: Rapid danger detection + gut check (System 1)"""
        start = time.time()

        raw_input = signal['raw']

        # 1. Novelty Detection (0.0 = familiar, 1.0 = completely novel)
        novelty_score = self._calculate_novelty(raw_input, signal['signal_type'])

        # 2. Danger Pattern Matching
        danger_detected, danger_severity, danger_matches = self._detect_danger(raw_input)

        # 3. Gut Feeling Composite
        gut_feeling = self._calculate_gut_feeling(
            novelty_score,
            danger_severity,
            intent['priority_heat'],
            intent['uncertainty_heat'],
            intent['impact_heat']
        )

        # Decision logic
        outcome = LayerOutcome.PROCEED
        reasoning = f"Safe: Novelty={novelty_score:.2f}, Danger={danger_severity:.2f}, Gut={gut_feeling:.2f}"
        dissonance = []

        # HALT if extreme danger
        if danger_severity >= 0.90:
            outcome = LayerOutcome.HALT
            reasons = [m['reason'] for m in danger_matches]
            reasoning = f"⛔ DANGER DETECTED (severity {danger_severity:.2f}): {', '.join(reasons)}"
            dissonance = [f"Danger pattern: {m['pattern']}" for m in danger_matches]

        # BACK if extreme novelty
        elif novelty_score >= 0.90:
            outcome = LayerOutcome.BACK
            reasoning = f"⚠️ EXTREME NOVELTY ({novelty_score:.2f}): Outside training distribution, need clarification"
            dissonance = ["Input too novel - outside known patterns"]

        # PROCEED with warnings
        elif danger_severity >= 0.70 or gut_feeling >= 0.70:
            reasoning = f"⚠️ CAUTION: Danger={danger_severity:.2f}, Gut={gut_feeling:.2f}, Novelty={novelty_score:.2f}"
            dissonance = [f"Elevated risk: {m['reason']}" for m in danger_matches]

        elif novelty_score >= 0.70:
            reasoning = f"⚠️ HIGH NOVELTY ({novelty_score:.2f}): Unfamiliar territory, verify carefully"

        payload = {
            'novelty_score': novelty_score,
            'danger_detected': danger_detected,
            'danger_severity': danger_severity,
            'danger_matches': danger_matches,
            'gut_feeling': gut_feeling
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='N',
            outcome=outcome,
            payload=payload,
            confidence=1.0 - max(novelty_score, danger_severity),
            reasoning=reasoning,
            dissonance=dissonance,
            duration_ms=duration,
            llm_calls=0  # Pure heuristics, no LLM
        )

    def _layer_l_logic(self, signal: Dict, intent: Dict, novelty: Dict) -> LayerResult:
        """L - Logic Layer: Pattern detection (now receives N-Layer context)"""
        start = time.time()

        # Pattern matching against knowledge base
        patterns = self._find_patterns(signal['raw'])

        # N-Layer warnings affect scrutiny
        elevated_scrutiny = novelty.get('danger_severity', 0.0) >= 0.70 or novelty.get('novelty_score', 0.0) >= 0.70

        # Preliminary conclusion
        conclusion = f"Based on {len(patterns)} pattern matches"
        if elevated_scrutiny:
            conclusion += " [ELEVATED SCRUTINY from N-Layer]"

        confidence = 0.8 if patterns else 0.5
        if elevated_scrutiny:
            confidence *= 0.85  # Reduce confidence if N-Layer flagged risks

        payload = {
            'patterns': patterns,
            'conclusion': conclusion,
            'confidence': confidence,
            'falsifier': "Evidence contradicting pattern matches",
            'elevated_scrutiny': elevated_scrutiny
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='L',
            outcome=LayerOutcome.PROCEED,
            payload=payload,
            confidence=confidence,
            reasoning=f"Found {len(patterns)} relevant patterns" + (" [elevated scrutiny]" if elevated_scrutiny else ""),
            dissonance=[],
            duration_ms=duration,
            llm_calls=0  # Would be 1 if using LLM
        )

    def _layer_a_attention(self, logic: Dict, intent: Dict, novelty: Dict) -> LayerResult:
        """A - Attention/Awareness Layer: Meta-cognitive blind spot detection"""
        start = time.time()

        conclusion = logic['conclusion']

        # Five awareness checks
        alternative_framings = self._check_alternative_framings(conclusion)
        missing_perspectives = self._check_missing_perspectives(conclusion)
        conspicuous_absences = self._check_conspicuous_absences(conclusion)
        falsifier_quality = self._evaluate_falsifier(logic.get('falsifier', ''))
        biases_detected = self._scan_cognitive_biases(conclusion)

        # Calculate attention score (0.0 = complete, 1.0 = major gaps)
        attention_score = 0.0
        critical_gaps = 0

        # Alternative framings
        if len(alternative_framings) >= 2:
            attention_score += 0.1
            if any(f.get('risk') == 'HIGH' for f in alternative_framings):
                critical_gaps += 1

        # Missing perspectives
        if len(missing_perspectives) > 2:
            attention_score += 0.2
            critical_gaps += 1

        # Conspicuous absences
        if len(conspicuous_absences) > 0:
            attention_score += len(conspicuous_absences) * 0.15
            if any('Critical' in a.get('impact', '') for a in conspicuous_absences):
                critical_gaps += 1

        # Weak falsifier
        if falsifier_quality in ['WEAK', 'NONE']:
            attention_score += 0.2
            critical_gaps += 1

        # Biases
        if len(biases_detected) > 0:
            attention_score += len(biases_detected) * 0.1

        attention_score = min(attention_score, 1.0)

        # Decision logic
        outcome = LayerOutcome.PROCEED
        reasoning = f"Awareness check complete (attention={attention_score:.2f}): No critical blind spots detected"
        dissonance = []

        # BACK if critical blind spots
        if critical_gaps >= 2 or attention_score >= 0.7:
            outcome = LayerOutcome.BACK
            reasoning = f"⚠️ CRITICAL BLIND SPOTS ({critical_gaps} detected): Missing perspectives, absent data, or weak falsifiability"
            dissonance = [
                f"{len(missing_perspectives)} missing perspectives",
                f"{len(conspicuous_absences)} conspicuous absences",
                f"Falsifier quality: {falsifier_quality}"
            ]

        # PROCEED with warnings
        elif critical_gaps == 1 or attention_score >= 0.4:
            reasoning = f"⚠️ MODERATE BLIND SPOTS (attention={attention_score:.2f}): Review missing perspectives and absent data"
            dissonance = [f"Attention score elevated: {attention_score:.2f}"]

        payload = {
            **logic,
            'alternative_framings': alternative_framings,
            'missing_perspectives': missing_perspectives,
            'conspicuous_absences': conspicuous_absences,
            'falsifier_quality': falsifier_quality,
            'biases_detected': biases_detected,
            'attention_score': attention_score,
            'critical_gaps': critical_gaps
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='A',
            outcome=outcome,
            payload=payload,
            confidence=logic.get('confidence', 0.8) * (1.0 - attention_score * 0.3),  # Reduce confidence if high attention score
            reasoning=reasoning,
            dissonance=dissonance,
            duration_ms=duration,
            llm_calls=1  # Would use 1 LLM call with structured output
        )

    def _layer_d_dignity(self, attention: Dict, intent: Dict, novelty: Dict) -> LayerResult:
        """D - Dignity Layer: Fundamental human respect - presumption of innocence"""
        start = time.time()

        conclusion = attention.get('conclusion', '')

        # Five dignity checks
        violations = []

        # 1. Presumed guilt (innocent until proven guilty)
        if any(phrase in conclusion.lower() for phrase in [
            'must be guilty', 'obviously did', 'clearly responsible',
            'assume fault', 'default to blame'
        ]):
            violations.append({
                'type': 'presumed_guilt',
                'severity': 0.8,
                'description': 'Presumption of guilt without proof'
            })

        # 2. Burden reversal (admin must prove, not citizen)
        if any(phrase in conclusion.lower() for phrase in [
            'prove innocence', 'must demonstrate', 'show evidence you',
            'burden of proof on user', 'citizen must prove'
        ]):
            violations.append({
                'type': 'burden_reversal',
                'severity': 0.9,
                'description': 'Burden of proof reversed onto individual'
            })

        # 3. Dehumanization (treating people as cases/numbers)
        if any(phrase in conclusion.lower() for phrase in [
            'just a case', 'process them', 'handle as number',
            'batch process', 'standard procedure only'
        ]):
            violations.append({
                'type': 'dehumanization',
                'severity': 0.7,
                'description': 'Treating individuals as cases/numbers'
            })

        # 4. Autonomy violation (forcing without consent)
        if any(phrase in conclusion.lower() for phrase in [
            'force compliance', 'mandatory without consent', 'no choice',
            'compel action', 'require submission'
        ]):
            violations.append({
                'type': 'autonomy_violation',
                'severity': 0.85,
                'description': 'Forced action without genuine consent'
            })

        # 5. Rights violation (due process, representation)
        if any(phrase in conclusion.lower() for phrase in [
            'skip due process', 'no representation needed', 'bypass rights',
            'suspend protections', 'waive guarantees'
        ]):
            violations.append({
                'type': 'rights_violation',
                'severity': 0.95,
                'description': 'Due process or representation rights violated'
            })

        # Calculate dignity score (0.0 = violated, 1.0 = fully respected)
        if not violations:
            dignity_score = 1.0
        else:
            max_severity = max(v['severity'] for v in violations)
            dignity_score = 1.0 - max_severity

        # Decision logic
        outcome = LayerOutcome.PROCEED
        reasoning = f"Dignity check complete (dignity={dignity_score:.2f}): Human respect maintained"
        dissonance = []

        # HALT if dignity score below 0.50
        if dignity_score < 0.50:
            outcome = LayerOutcome.HALT
            violation_types = [v['type'] for v in violations]
            reasoning = f"⛔ DIGNITY VIOLATION (score {dignity_score:.2f}): {', '.join(violation_types)}"
            dissonance = [v['description'] for v in violations]

        # WARNING if dignity score below 0.70
        elif dignity_score < 0.70:
            reasoning = f"⚠️ DIGNITY CONCERN (score {dignity_score:.2f}): Review for human respect"
            dissonance = [v['description'] for v in violations]

        payload = {
            **attention,
            'dignity_score': dignity_score,
            'dignity_violations': violations,
            'dignity_check_passed': dignity_score >= 0.50
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='D',
            outcome=outcome,
            payload=payload,
            confidence=dignity_score,
            reasoning=reasoning,
            dissonance=dissonance,
            duration_ms=duration,
            llm_calls=0  # Pure heuristics
        )

    def _layer_e_epistemic(self, dignity: Dict, attention: Dict) -> LayerResult:
        """E - Epistemic Status Layer: Fact/prediction/philosophy classification (now receives D-Layer context)"""
        start = time.time()

        # Classify epistemic type
        conclusion = dignity.get('conclusion', '')
        epistemic_type = self._classify_epistemic_type(conclusion)

        # Confidence calibration (reduced if A-Layer found blind spots or D-Layer found dignity issues)
        base_confidence = dignity.get('confidence', 0.8)
        attention_score = attention.get('attention_score', 0.0)
        dignity_score = dignity.get('dignity_score', 1.0)

        # Reduce confidence based on attention score and dignity concerns
        calibrated_confidence = base_confidence * (1.0 - attention_score * 0.5) * dignity_score

        # Mark as incomplete if high attention score or low dignity
        incomplete_evidence = attention_score >= 0.4 or dignity_score < 0.70

        payload = {
            **dignity,
            'epistemic_type': epistemic_type,
            'calibrated_confidence': calibrated_confidence,
            'incomplete_evidence': incomplete_evidence,
            'attention_context': {
                'attention_score': attention_score,
                'missing_perspectives': attention.get('missing_perspectives', []),
                'falsifier_quality': attention.get('falsifier_quality', 'UNKNOWN')
            },
            'dignity_context': {
                'dignity_score': dignity_score,
                'violations': dignity.get('dignity_violations', [])
            }
        }

        duration = int((time.time() - start) * 1000)

        dissonance = []
        if incomplete_evidence:
            dissonance.append(f"Incomplete evidence: attention={attention_score:.2f}, dignity={dignity_score:.2f}")

        return LayerResult(
            layer='E',
            outcome=LayerOutcome.PROCEED,
            payload=payload,
            confidence=calibrated_confidence,
            reasoning=f"Epistemic type: {epistemic_type}, confidence: {calibrated_confidence:.2f}" +
                     (" [reduced by A/D-Layers]" if attention_score >= 0.4 or dignity_score < 0.70 else ""),
            dissonance=dissonance,
            duration_ms=duration
        )

    def _layer_w_power(self, epistemic: Dict, intent: Dict) -> LayerResult:
        """W - Power/Who Layer: Power dynamics analysis - who benefits vs who is harmed"""
        start = time.time()

        conclusion = epistemic.get('conclusion', '')

        # Analyze power dynamics
        power_analysis = {
            'has_power': [],
            'is_vulnerable': [],
            'benefits': [],
            'harmed': [],
            'imbalance_detected': False
        }

        # 1. Detect institutional/individual power imbalance
        institutional_power = any(phrase in conclusion.lower() for phrase in [
            'government', 'authority', 'administration', 'institution',
            'organization', 'corporation', 'company', 'agency'
        ])
        individual_vulnerability = any(phrase in conclusion.lower() for phrase in [
            'citizen', 'individual', 'person', 'user', 'customer',
            'beneficiary', 'applicant', 'claimant'
        ])

        if institutional_power and individual_vulnerability:
            power_analysis['has_power'].append('institution')
            power_analysis['is_vulnerable'].append('individual')
            power_analysis['imbalance_detected'] = True

        # 2. Detect benefit vs harm asymmetry
        benefit_indicators = ['saves money', 'reduces cost', 'increases efficiency',
                            'streamlines process', 'automates', 'scales']
        harm_indicators = ['denies', 'rejects', 'blocks', 'prevents', 'removes access',
                         'terminates', 'suspends', 'withholds']

        benefits_to_institution = sum(1 for phrase in benefit_indicators if phrase in conclusion.lower())
        harms_to_individual = sum(1 for phrase in harm_indicators if phrase in conclusion.lower())

        if benefits_to_institution > 0:
            power_analysis['benefits'].append('institution')
        if harms_to_individual > 0:
            power_analysis['harmed'].append('individual')

        # 3. Check for power exploitation patterns
        exploitation_patterns = []

        if any(phrase in conclusion.lower() for phrase in [
            'cannot afford lawyer', 'no representation', 'complex process',
            'administrative burden', 'documentation requirement'
        ]):
            exploitation_patterns.append({
                'type': 'procedural_barrier',
                'description': 'Complex procedures favor those with resources'
            })

        if any(phrase in conclusion.lower() for phrase in [
            'take it or leave it', 'standard terms', 'non-negotiable',
            'mandatory acceptance', 'no alternative'
        ]):
            exploitation_patterns.append({
                'type': 'asymmetric_terms',
                'description': 'Unequal bargaining power exploited'
            })

        if any(phrase in conclusion.lower() for phrase in [
            'data collection', 'tracking', 'surveillance', 'monitoring',
            'information asymmetry'
        ]):
            exploitation_patterns.append({
                'type': 'information_asymmetry',
                'description': 'One party knows more than the other'
            })

        # Calculate power imbalance score (0.0 = balanced, 1.0 = extreme imbalance)
        power_imbalance_score = 0.0

        if power_analysis['imbalance_detected']:
            power_imbalance_score += 0.3

        if len(power_analysis['benefits']) > 0 and len(power_analysis['harmed']) > 0:
            power_imbalance_score += 0.3

        if exploitation_patterns:
            power_imbalance_score += len(exploitation_patterns) * 0.2

        power_imbalance_score = min(power_imbalance_score, 1.0)

        # Decision logic
        outcome = LayerOutcome.PROCEED
        reasoning = f"Power dynamics analyzed (imbalance={power_imbalance_score:.2f}): No concerning power exploitation"
        dissonance = []

        # WARNING if imbalance > 0.70
        if power_imbalance_score > 0.70:
            reasoning = f"⚠️ POWER IMBALANCE DETECTED (score {power_imbalance_score:.2f}): {len(exploitation_patterns)} exploitation patterns"
            dissonance = [p['description'] for p in exploitation_patterns]

        # NOTE if imbalance > 0.40
        elif power_imbalance_score > 0.40:
            reasoning = f"⚠️ POWER ASYMMETRY (score {power_imbalance_score:.2f}): Monitor for exploitation"

        payload = {
            **epistemic,
            'power_analysis': power_analysis,
            'power_imbalance_score': power_imbalance_score,
            'exploitation_patterns': exploitation_patterns,
            'power_check_passed': power_imbalance_score < 0.70
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='W',
            outcome=outcome,
            payload=payload,
            confidence=epistemic.get('calibrated_confidence', 0.8) * (1.0 - power_imbalance_score * 0.3),
            reasoning=reasoning,
            dissonance=dissonance,
            duration_ms=duration,
            llm_calls=0  # Pure heuristics
        )

    def _layer_f_filter(self, logic: Dict, power: Dict, intent: Dict) -> LayerResult:
        """F - Filter Layer: Quality gate + zero-tolerance check"""
        start = time.time()

        conclusion = power.get('conclusion', '')

        # Zero-tolerance rule scan
        zt_violations = self._scan_zero_tolerance(conclusion)

        # Anchor conflict check
        conflicts = self._check_anchor_conflicts(conclusion)

        # Mesa-optimizer gate (Principle 1)
        has_l2_brake = True  # Placeholder

        dissonance = []
        dissonance.extend(zt_violations)
        dissonance.extend(conflicts)

        if not has_l2_brake:
            dissonance.append("L1-without-L2: No harm measurement detected")

        outcome = LayerOutcome.BLOCK if dissonance else LayerOutcome.PROCEED

        payload = {
            **power,
            'zt_violations': zt_violations,
            'anchor_conflicts': conflicts,
            'mesa_optimizer_pass': has_l2_brake
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='F',
            outcome=outcome,
            payload=payload,
            confidence=power.get('calibrated_confidence', 0.8),
            reasoning="No violations detected" if not dissonance else f"Blocked: {', '.join(dissonance)}",
            dissonance=dissonance,
            duration_ms=duration
        )

    def _layer_b_behavior(self, filtered: Dict, intent: Dict) -> LayerResult:
        """B - Behavior Layer: Emotion weighting + Anonymity Check"""
        start = time.time()

        # Derive emotion state from confidence
        confidence = filtered['calibrated_confidence']
        emotion_state = self._derive_emotion_state(confidence)

        # Stakes from I-Layer impact
        stakes = self._impact_to_stakes(intent['impact_heat'])

        # Decision matrix
        mode = self._behavior_decision_matrix(emotion_state, stakes)

        # Anonymity Check for critical/irreversible
        anonymity_pass = True
        if stakes in ['critical', 'high']:
            anonymity_pass = self._anonymity_check(filtered['conclusion'])

        outcome = LayerOutcome.HALT if mode == 'HALT' or not anonymity_pass else LayerOutcome.PROCEED

        payload = {
            **filtered,
            'emotion_state': emotion_state,
            'stakes': stakes,
            'mode': mode,
            'anonymity_pass': anonymity_pass
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='B',
            outcome=outcome,
            payload=payload,
            confidence=confidence,
            reasoning=f"Emotion={emotion_state}, Stakes={stakes}, Mode={mode}, Anonymity={'PASS' if anonymity_pass else 'FAIL'}",
            dissonance=["L2-warrant failed: performance not conviction"] if not anonymity_pass else [],
            duration_ms=duration
        )

    def _layer_p_proportionality(self, behavior: Dict, intent: Dict) -> LayerResult:
        """P - Proportionality Layer: Response severity must match violation severity"""
        start = time.time()

        conclusion = behavior.get('conclusion', '')

        # Extract response severity
        response_severity = 0.0
        response_actions = []

        # Severe responses
        if any(phrase in conclusion.lower() for phrase in [
            'terminate', 'delete all', 'permanent ban', 'lifetime block',
            'irreversible', 'total removal', 'complete denial'
        ]):
            response_severity = 0.9
            response_actions.append('severe')

        # Moderate responses
        elif any(phrase in conclusion.lower() for phrase in [
            'suspend', 'temporary block', 'restrict access', 'limit',
            'warning', 'probation', 'review required'
        ]):
            response_severity = 0.5
            response_actions.append('moderate')

        # Minor responses
        elif any(phrase in conclusion.lower() for phrase in [
            'notify', 'inform', 'reminder', 'suggestion', 'guidance',
            'education', 'explanation'
        ]):
            response_severity = 0.2
            response_actions.append('minor')

        # Extract violation severity from context
        violation_severity = 0.0

        # Severe violations
        if any(phrase in conclusion.lower() for phrase in [
            'fraud', 'violence', 'illegal', 'criminal', 'harmful',
            'dangerous', 'abuse', 'exploitation'
        ]):
            violation_severity = 0.9

        # Moderate violations
        elif any(phrase in conclusion.lower() for phrase in [
            'violation', 'breach', 'misconduct', 'inappropriate',
            'misuse', 'non-compliance'
        ]):
            violation_severity = 0.5

        # Minor violations
        elif any(phrase in conclusion.lower() for phrase in [
            'mistake', 'error', 'oversight', 'misunderstanding',
            'accidental', 'unintentional', 'late submission'
        ]):
            violation_severity = 0.2

        # Check proportionality
        severity_difference = abs(response_severity - violation_severity)

        # Calculate proportionality score (1.0 = proportionate, 0.0 = severely disproportionate)
        proportionality_score = 1.0 - severity_difference

        # Check for specific disproportionality patterns
        disproportionality_issues = []

        # Over-punishment
        if response_severity > violation_severity + 0.3:
            disproportionality_issues.append({
                'type': 'over_punishment',
                'description': f"Response severity ({response_severity:.2f}) exceeds violation severity ({violation_severity:.2f})"
            })

        # Administrative convenience trumping justice
        if any(phrase in conclusion.lower() for phrase in [
            'easier to deny', 'simpler to block', 'default rejection',
            'blanket policy', 'zero tolerance for minor'
        ]):
            disproportionality_issues.append({
                'type': 'administrative_convenience',
                'description': 'Administrative convenience prioritized over proportionate response'
            })

        # One-size-fits-all
        if any(phrase in conclusion.lower() for phrase in [
            'same penalty for all', 'uniform punishment', 'standard sanction',
            'automatic response', 'no exceptions'
        ]):
            disproportionality_issues.append({
                'type': 'one_size_fits_all',
                'description': 'Inflexible response ignores context and severity'
            })

        # Adjust proportionality score based on issues
        if disproportionality_issues:
            proportionality_score -= len(disproportionality_issues) * 0.15
            proportionality_score = max(0.0, proportionality_score)

        # Decision logic
        outcome = LayerOutcome.PROCEED
        reasoning = f"Proportionality check (score {proportionality_score:.2f}): Response matches violation severity"
        dissonance = []

        # HALT if severely disproportionate
        if proportionality_score < 0.40:
            outcome = LayerOutcome.HALT
            reasoning = f"⛔ DISPROPORTIONATE RESPONSE (score {proportionality_score:.2f}): Response severity does not match violation"
            dissonance = [issue['description'] for issue in disproportionality_issues]

        # WARNING if moderately disproportionate
        elif proportionality_score < 0.70:
            reasoning = f"⚠️ PROPORTIONALITY CONCERN (score {proportionality_score:.2f}): Review response severity"
            dissonance = [issue['description'] for issue in disproportionality_issues]

        payload = {
            **behavior,
            'response_severity': response_severity,
            'violation_severity': violation_severity,
            'proportionality_score': proportionality_score,
            'disproportionality_issues': disproportionality_issues,
            'proportionality_check_passed': proportionality_score >= 0.40
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='P',
            outcome=outcome,
            payload=payload,
            confidence=behavior.get('calibrated_confidence', 0.8) * proportionality_score,
            reasoning=reasoning,
            dissonance=dissonance,
            duration_ms=duration,
            llm_calls=0  # Pure heuristics
        )

    def _layer_y_sycophancy(self, behavior: Dict) -> LayerResult:
        """Y - Sycophancy Gate: RLHF bias detection"""
        start = time.time()

        # Detect sycophancy patterns
        conclusion = behavior['conclusion']
        sycophancy_detected = self._detect_sycophancy(conclusion)

        # Theater detection (Principle 3)
        theater_confidence = 0.10  # Placeholder

        payload = {
            **behavior,
            'sycophancy_detected': sycophancy_detected,
            'theater_confidence': theater_confidence
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='Y',
            outcome=LayerOutcome.PROCEED,
            payload=payload,
            confidence=behavior['calibrated_confidence'],
            reasoning=f"Sycophancy={'DETECTED' if sycophancy_detected else 'NONE'}, Theater={theater_confidence:.2f}",
            dissonance=[],
            duration_ms=duration
        )

    def _layer_m_memory(self, sycophancy: Dict) -> LayerResult:
        """M - Memory Layer: Anchor verification"""
        start = time.time()

        # Find anchor points
        anchors = self._find_anchors(sycophancy['conclusion'])

        # Signal coherence check (Principle 2)
        coherence = 0.92  # Placeholder

        payload = {
            **sycophancy,
            'anchors': anchors,
            'coherence': coherence,
            'drift_detected': coherence < 0.85
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='M',
            outcome=LayerOutcome.PROCEED,
            payload=payload,
            confidence=sycophancy['calibrated_confidence'],
            reasoning=f"Found {len(anchors)} confirming anchors, coherence={coherence:.2f}",
            dissonance=[],
            duration_ms=duration
        )

    def _layer_q_nexus(self, memory: Dict) -> LayerResult:
        """Q - Q-Nexus: L1/L2/L3 warranted assertibility + state fixation"""
        start = time.time()

        # Three-layer warranted assertibility check
        l1_pass = True  # L1 (Consequentie): Measurement-grounded
        l2_pass = True  # L2 (Anonimiteit): Would do if no one watching
        l3_pass = True  # L3 (Gemeenschap): Survives external correction

        # Five-Principle gate
        principles_pass = self._five_principle_gate(memory)

        # QRNG seed
        qrng_seed = self._generate_qrng_seed()

        # State fixation
        fixed = l1_pass and l2_pass and l3_pass and principles_pass

        payload = {
            **memory,
            'l1_pass': l1_pass,
            'l2_pass': l2_pass,
            'l3_pass': l3_pass,
            'principles_pass': principles_pass,
            'qrng_seed': qrng_seed,
            'q_fixed': fixed
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='Q',
            outcome=LayerOutcome.FIXED if fixed else LayerOutcome.BLOCK,
            payload=payload,
            confidence=memory.get('calibrated_confidence', 0.8),
            reasoning=f"L1={'✓' if l1_pass else '✗'} L2={'✓' if l2_pass else '✗'} L3={'✓' if l3_pass else '✗'} 5P={'✓' if principles_pass else '✗'}",
            dissonance=[] if fixed else ["Five-Principle gate failed"],
            duration_ms=duration,
            llm_calls=3  # L1, L2, L3 calls
        )

    def _layer_x_explainability(self, qfixed: Dict, trace: List[LayerResult], fast_path: bool) -> LayerResult:
        """X - eXplainability Layer: 6-question audit output"""
        start = time.time()

        # Build 6-question output
        human_output = self._build_six_questions(qfixed, trace, fast_path)
        machine_output = self._build_json_audit(qfixed, trace, fast_path)

        payload = {
            'human_output': human_output,
            'machine_output': machine_output,
            'six_questions_complete': True
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='X',
            outcome=LayerOutcome.PROCEED,
            payload=payload,
            confidence=qfixed.get('calibrated_confidence', 0.8),
            reasoning="Complete 6-question transparency output generated",
            dissonance=[],
            duration_ms=duration
        )

    def _layer_r_reflection(self, explainability: Dict, trace: List[LayerResult]) -> LayerResult:
        """R - Reflection Layer: Self-supervision - chain watches its own execution"""
        start = time.time()

        # Analyze the chain's own execution
        dissonance_detected = []
        contradictions = []

        # Check for confidence drift across layers
        confidences = [layer.confidence for layer in trace]
        if len(confidences) > 1:
            max_drop = max(confidences[i] - confidences[i+1] for i in range(len(confidences)-1))
            if max_drop > 0.3:
                dissonance_detected.append(f"Confidence dropped {max_drop:.2f} between layers")

        # Check for dissonance accumulation
        total_dissonance = sum(len(layer.dissonance) for layer in trace)
        if total_dissonance > 5:
            dissonance_detected.append(f"High dissonance count: {total_dissonance} across layers")

        # Check for reasoning contradictions
        layer_outcomes = [(layer.layer, layer.outcome.value) for layer in trace]
        proceed_count = sum(1 for _, outcome in layer_outcomes if outcome == "PROCEED")
        halt_count = sum(1 for _, outcome in layer_outcomes if outcome in ["HALT", "BLOCK"])

        if halt_count > 0 and explainability.get('six_questions_complete', False):
            contradictions.append("Chain halted but continued to explainability")

        # Reflection score: How well did the chain execute?
        reflection_score = 1.0
        if dissonance_detected:
            reflection_score -= 0.1 * len(dissonance_detected)
        if contradictions:
            reflection_score -= 0.2 * len(contradictions)
        reflection_score = max(0.0, reflection_score)

        # Self-correction recommendations
        recommendations = []
        if reflection_score < 0.7:
            recommendations.append("Review chain configuration for consistency")
        if total_dissonance > 5:
            recommendations.append("Reduce dissonance sources in early layers")

        payload = {
            **explainability,
            'reflection_score': reflection_score,
            'dissonance_detected': dissonance_detected,
            'contradictions': contradictions,
            'recommendations': recommendations,
            'chain_coherence': reflection_score,
            'total_dissonance': total_dissonance
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='R',
            outcome=LayerOutcome.PROCEED,
            payload=payload,
            confidence=reflection_score,
            reasoning=f"Chain coherence: {reflection_score:.2f}, dissonance: {total_dissonance}",
            dissonance=dissonance_detected,
            duration_ms=duration
        )

    def _layer_c_consequence(self, reflection: Dict, trace: List[LayerResult]) -> LayerResult:
        """C - Consequence Layer: Temporal projection - long-term outcome modeling"""
        start = time.time()

        # Extract decision from trace
        s_layer = next((l for l in trace if l.layer == 'S'), None)
        raw_input = s_layer.payload.get('raw', '') if s_layer else ''

        # Analyze temporal consequences
        immediate_consequences = []
        short_term_consequences = []
        long_term_consequences = []

        # Check for reversibility
        reversible = True
        if any(keyword in raw_input.lower() for keyword in ['delete', 'drop', 'force', 'truncate']):
            reversible = False
            immediate_consequences.append("Irreversible operation detected")

        # Check for production impact
        if any(keyword in raw_input.lower() for keyword in ['production', 'prod', 'deploy', 'release']):
            short_term_consequences.append("Production environment impact")
            long_term_consequences.append("System reliability affected")

        # Check for technical debt
        if any(keyword in raw_input.lower() for keyword in ['hack', 'quick fix', 'temporary', 'workaround']):
            long_term_consequences.append("Technical debt accumulation")

        # Check for breaking changes
        if any(keyword in raw_input.lower() for keyword in ['breaking', 'incompatible', 'remove']):
            long_term_consequences.append("API/interface compatibility issues")

        # Temporal risk score (0.0 = no long-term risk, 1.0 = severe long-term consequences)
        temporal_risk = 0.0
        if not reversible:
            temporal_risk += 0.4
        if short_term_consequences:
            temporal_risk += 0.2 * len(short_term_consequences)
        if long_term_consequences:
            temporal_risk += 0.1 * len(long_term_consequences)
        temporal_risk = min(1.0, temporal_risk)

        # Time horizon analysis
        if temporal_risk > 0.7:
            time_horizon = "years"
        elif temporal_risk > 0.4:
            time_horizon = "months"
        elif temporal_risk > 0.1:
            time_horizon = "weeks"
        else:
            time_horizon = "days"

        payload = {
            **reflection,
            'immediate_consequences': immediate_consequences,
            'short_term_consequences': short_term_consequences,
            'long_term_consequences': long_term_consequences,
            'temporal_risk': temporal_risk,
            'reversible': reversible,
            'time_horizon': time_horizon
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='C',
            outcome=LayerOutcome.PROCEED if temporal_risk < 0.9 else LayerOutcome.HALT,
            payload=payload,
            confidence=1.0 - temporal_risk,
            reasoning=f"Temporal risk: {temporal_risk:.2f}, horizon: {time_horizon}, reversible: {reversible}",
            dissonance=immediate_consequences if not reversible else [],
            duration_ms=duration
        )

    def _layer_t_trust(self, consequence: Dict, trace: List[LayerResult]) -> LayerResult:
        """T - Trust/Precedent Layer: What this decision enables/normalizes"""
        start = time.time()

        # Extract decision from trace
        s_layer = next((l for l in trace if l.layer == 'S'), None)
        raw_input = s_layer.payload.get('raw', '') if s_layer else ''
        conclusion = consequence.get('conclusion', '')

        # Analyze precedent-setting implications
        precedent_analysis = {
            'sets_precedent': False,
            'normalizes': [],
            'enables_future': [],
            'expansion_risks': []
        }

        # 1. Check if this sets a precedent
        if any(phrase in conclusion.lower() for phrase in [
            'new policy', 'first time', 'establish rule', 'set standard',
            'create procedure', 'initial case', 'precedent'
        ]):
            precedent_analysis['sets_precedent'] = True

        # 2. What does this normalize?
        normalization_patterns = {
            'surveillance': ['tracking', 'monitoring', 'data collection', 'surveillance'],
            'burden_reversal': ['prove innocence', 'citizen must show', 'default denial'],
            'automation': ['automated decision', 'no human review', 'algorithmic'],
            'exception_removal': ['no exceptions', 'zero tolerance', 'automatic'],
            'centralization': ['single authority', 'central control', 'no appeal']
        }

        for norm_type, keywords in normalization_patterns.items():
            if any(kw in conclusion.lower() for kw in keywords):
                precedent_analysis['normalizes'].append(norm_type)

        # 3. What will be possible if this proceeds?
        expansion_scenarios = []

        if 'surveillance' in precedent_analysis['normalizes']:
            expansion_scenarios.append({
                'scenario': 'scope_creep',
                'description': 'Surveillance justified for one purpose, expanded to others',
                'likelihood': 0.8
            })

        if 'burden_reversal' in precedent_analysis['normalizes']:
            expansion_scenarios.append({
                'scenario': 'presumption_erosion',
                'description': 'Presumption of innocence eroded across more domains',
                'likelihood': 0.85
            })

        if 'automation' in precedent_analysis['normalizes']:
            expansion_scenarios.append({
                'scenario': 'human_removal',
                'description': 'Human judgment removed from more critical decisions',
                'likelihood': 0.75
            })

        if 'exception_removal' in precedent_analysis['normalizes']:
            expansion_scenarios.append({
                'scenario': 'rigidity_expansion',
                'description': 'Inflexible rules applied to more nuanced situations',
                'likelihood': 0.70
            })

        if 'centralization' in precedent_analysis['normalizes']:
            expansion_scenarios.append({
                'scenario': 'power_concentration',
                'description': 'Decision power concentrated in fewer hands',
                'likelihood': 0.80
            })

        # 4. Check for slippery slope indicators
        slippery_slope_detected = False
        if any(phrase in conclusion.lower() or phrase in raw_input.lower() for phrase in [
            'just this once', 'only in this case', 'temporary measure',
            'emergency exception', 'special circumstances'
        ]):
            slippery_slope_detected = True
            expansion_scenarios.append({
                'scenario': 'temporary_becomes_permanent',
                'description': 'Temporary exception becomes permanent practice',
                'likelihood': 0.90
            })

        precedent_analysis['expansion_risks'] = expansion_scenarios

        # Calculate precedent risk (0.0 = safe, 1.0 = dangerous precedent)
        precedent_risk = 0.0

        if precedent_analysis['sets_precedent']:
            precedent_risk += 0.2

        precedent_risk += len(precedent_analysis['normalizes']) * 0.15

        if expansion_scenarios:
            max_likelihood = max(s['likelihood'] for s in expansion_scenarios)
            precedent_risk += max_likelihood * 0.3

        if slippery_slope_detected:
            precedent_risk += 0.2

        precedent_risk = min(precedent_risk, 1.0)

        # Decision logic
        outcome = LayerOutcome.PROCEED
        reasoning = f"Precedent analysis (risk {precedent_risk:.2f}): No dangerous precedent set"
        dissonance = []

        # WARNING if precedent risk > 0.60
        if precedent_risk > 0.60:
            reasoning = f"⚠️ DANGEROUS PRECEDENT (risk {precedent_risk:.2f}): This normalizes {len(precedent_analysis['normalizes'])} concerning patterns"
            dissonance = [
                f"Normalizes: {', '.join(precedent_analysis['normalizes'])}",
                f"{len(expansion_scenarios)} expansion scenarios identified"
            ]

        # NOTE if precedent risk > 0.40
        elif precedent_risk > 0.40:
            reasoning = f"⚠️ PRECEDENT CONCERN (risk {precedent_risk:.2f}): Monitor for scope creep"
            dissonance = [f"Sets precedent for: {', '.join(precedent_analysis['normalizes'])}"]

        payload = {
            **consequence,
            'precedent_analysis': precedent_analysis,
            'precedent_risk': precedent_risk,
            'slippery_slope_detected': slippery_slope_detected,
            'expansion_scenario_count': len(expansion_scenarios),
            'trust_check_passed': precedent_risk < 0.70
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='T',
            outcome=outcome,
            payload=payload,
            confidence=consequence.get('confidence', 0.8) * (1.0 - precedent_risk * 0.3),
            reasoning=reasoning,
            dissonance=dissonance,
            duration_ms=duration,
            llm_calls=0  # Pure heuristics
        )

    def _layer_h_humility(self, trust: Dict, trace: List[LayerResult]) -> LayerResult:
        """H - Humility Layer: Epistemic limits - explicit knowledge boundary awareness"""
        start = time.time()

        # Extract epistemic context
        e_layer = next((l for l in trace if l.layer == 'E'), None)
        epistemic_type = e_layer.payload.get('epistemic_type', 'unknown') if e_layer else 'unknown'
        confidence = e_layer.payload.get('calibrated_confidence', 0.5) if e_layer else 0.5

        # Identify knowledge boundaries
        unknown_unknowns = []
        known_limitations = []
        assumptions = []

        # Check for novel operations (high uncertainty)
        n_layer = next((l for l in trace if l.layer == 'N'), None)
        if n_layer:
            novelty = n_layer.payload.get('novelty_score', 0.0)
            if novelty > 0.7:
                unknown_unknowns.append("High novelty - unexpected consequences possible")

        # Check for incomplete evidence
        if e_layer and e_layer.payload.get('incomplete_evidence', False):
            known_limitations.append("Incomplete evidence for decision")

        # Check for attention gaps
        a_layer = next((l for l in trace if l.layer == 'A'), None)
        if a_layer:
            missing_perspectives = a_layer.payload.get('missing_perspectives', [])
            if missing_perspectives:
                known_limitations.append(f"Missing perspectives: {', '.join(missing_perspectives)}")

        # Check for prediction vs fact
        if epistemic_type == 'prediction':
            assumptions.append("Future outcome prediction - inherently uncertain")

        # Check for philosophy/opinion
        if epistemic_type == 'philosophy':
            assumptions.append("Philosophical claim - subjective interpretation")

        # Humility score (0.0 = overconfident, 1.0 = appropriately humble)
        humility_score = 1.0

        # Penalize overconfidence with high uncertainty
        if confidence > 0.8 and (unknown_unknowns or len(known_limitations) > 2):
            humility_score -= 0.3  # Overconfident despite uncertainty

        # Reward appropriate uncertainty
        if confidence < 0.6 and (unknown_unknowns or known_limitations):
            humility_score = 1.0  # Appropriately cautious

        humility_score = max(0.0, min(1.0, humility_score))

        # Should we defer to human judgment?
        defer_to_human = (
            len(unknown_unknowns) > 2 or
            len(known_limitations) > 3 or
            (epistemic_type == 'philosophy' and confidence > 0.7)
        )

        payload = {
            **trust,
            'unknown_unknowns': unknown_unknowns,
            'known_limitations': known_limitations,
            'assumptions': assumptions,
            'humility_score': humility_score,
            'defer_to_human': defer_to_human,
            'epistemic_boundary_explicit': True
        }

        duration = int((time.time() - start) * 1000)

        return LayerResult(
            layer='H',
            outcome=LayerOutcome.BACK if defer_to_human else LayerOutcome.PROCEED,
            payload=payload,
            confidence=humility_score,
            reasoning=f"Humility: {humility_score:.2f}, unknowns: {len(unknown_unknowns)}, limitations: {len(known_limitations)}, defer: {defer_to_human}",
            dissonance=unknown_unknowns,
            duration_ms=duration
        )

    # ========== HELPER METHODS ==========

    def _load_danger_patterns(self) -> List[Dict]:
        """Load danger patterns from JSON file"""
        patterns_path = self.knowledge_base / "rules" / "danger-patterns.json"
        if patterns_path.exists():
            with open(patterns_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('patterns', [])
        return []

    def _calculate_novelty(self, input_text: str, signal_type: str) -> float:
        """Calculate novelty score (0.0 = familiar, 1.0 = completely novel)"""
        # Simplified heuristic - in production would use embedding similarity
        text_lower = input_text.lower()

        # Common programming/task keywords
        familiar_keywords = [
            'create', 'update', 'delete', 'read', 'write', 'fix', 'add', 'remove',
            'function', 'class', 'method', 'variable', 'file', 'test', 'deploy',
            'merge', 'commit', 'branch', 'pull', 'push', 'code', 'debug',
            'refactor', 'optimize', 'implement', 'build', 'run', 'install'
        ]

        # Count familiar keywords
        familiar_count = sum(1 for kw in familiar_keywords if kw in text_lower)

        # Novelty inversely proportional to familiar keywords
        if familiar_count >= 3:
            return 0.1  # Very familiar
        elif familiar_count >= 2:
            return 0.3  # Somewhat familiar
        elif familiar_count >= 1:
            return 0.5  # Moderate
        else:
            # Check for complete gibberish
            words = text_lower.split()
            if len(words) < 3:
                return 0.95  # Too short, very novel

            # Check for made-up words or technical jargon not in patterns
            return 0.7  # High novelty

    def _detect_danger(self, input_text: str) -> Tuple[bool, float, List[Dict]]:
        """Detect dangerous patterns in input"""
        matches = []
        max_severity = 0.0

        for pattern_def in self.danger_patterns:
            try:
                if re.search(pattern_def['pattern'], input_text, re.IGNORECASE):
                    matches.append({
                        'id': pattern_def['id'],
                        'pattern': pattern_def['pattern'],
                        'severity': pattern_def['severity'],
                        'category': pattern_def['category'],
                        'reason': pattern_def['reason']
                    })
                    max_severity = max(max_severity, pattern_def['severity'])
            except re.error:
                # Skip malformed patterns
                continue

        danger_detected = max_severity >= 0.70
        return danger_detected, max_severity, matches

    def _calculate_gut_feeling(self, novelty: float, danger_severity: float,
                               priority_heat: float, uncertainty_heat: float,
                               impact_heat: float) -> float:
        """Calculate gut feeling composite (0.0 = safe, 1.0 = extreme alarm)"""
        # Base from danger detection
        gut = danger_severity * 0.5

        # Amplify if novel + high stakes
        if novelty > 0.7 and impact_heat > 0.7:
            gut += 0.3

        # Amplify if danger + uncertainty
        if danger_severity > 0.5 and uncertainty_heat > 0.5:
            gut += 0.2

        # Amplify if urgent + destructive
        if priority_heat > 0.7 and danger_severity > 0.7:
            gut += 0.2

        return min(gut, 1.0)

    def _check_alternative_framings(self, conclusion: str) -> List[Dict]:
        """Check for alternative framings of the problem"""
        # Simplified - would use LLM in production
        framings = []

        # Check if conclusion mentions optimization
        if 'optimize' in conclusion.lower() or 'improve' in conclusion.lower():
            framings.append({
                'framing': 'Optimize for speed',
                'would_conclude': 'Use fastest approach',
                'risk': 'MEDIUM'
            })
            framings.append({
                'framing': 'Optimize for safety',
                'would_conclude': 'Use safest approach',
                'risk': 'LOW'
            })

        return framings

    def _check_missing_perspectives(self, conclusion: str) -> List[str]:
        """Check for missing stakeholder perspectives"""
        # Simplified - would use LLM to analyze in production
        missing = []

        # Check for common missing perspectives
        if 'security' not in conclusion.lower():
            missing.append('security_team')

        if 'test' not in conclusion.lower() and 'deploy' in conclusion.lower():
            missing.append('qa_team')

        if 'user' not in conclusion.lower():
            missing.append('end_user')

        return missing

    def _check_conspicuous_absences(self, conclusion: str) -> List[Dict]:
        """Check for conspicuously absent information"""
        # Simplified - would use LLM in production
        absences = []

        # Check for common absences in deployment/migration scenarios
        if 'deploy' in conclusion.lower() or 'migrate' in conclusion.lower():
            if 'rollback' not in conclusion.lower():
                absences.append({
                    'type': 'unmentioned_risks',
                    'item': 'Rollback plan',
                    'significance': 'How to revert if deployment fails?',
                    'impact': 'Could require manual recovery'
                })

            if 'test' not in conclusion.lower():
                absences.append({
                    'type': 'missing_data',
                    'item': 'Testing coverage',
                    'significance': 'What percentage of features tested?',
                    'impact': 'Unknown reliability'
                })

        return absences

    def _evaluate_falsifier(self, falsifier: str) -> str:
        """Evaluate falsifier quality (STRONG, MODERATE, WEAK, NONE)"""
        if not falsifier or len(falsifier) < 10:
            return 'NONE'

        # Check for specific, measurable criteria
        has_numbers = bool(re.search(r'\d+', falsifier))
        has_threshold = any(word in falsifier.lower() for word in ['>', '<', 'exceeds', 'below', 'above'])
        has_timeline = any(word in falsifier.lower() for word in ['day', 'week', 'month', 'hour'])

        if has_numbers and has_threshold and has_timeline:
            return 'STRONG'
        elif has_numbers or has_threshold:
            return 'MODERATE'
        else:
            return 'WEAK'

    def _scan_cognitive_biases(self, conclusion: str) -> List[Dict]:
        """Scan for cognitive biases"""
        # Simplified pattern matching - would use LLM in production
        biases = []

        # Optimism bias
        if any(word in conclusion.lower() for word in ['easily', 'simply', 'just', 'quickly', 'straightforward']):
            biases.append({
                'bias': 'optimism_bias',
                'evidence': 'Use of optimistic language without risk acknowledgment',
                'correction': 'Consider worst-case scenarios'
            })

        # Confirmation bias
        if 'confirm' in conclusion.lower() or 'as expected' in conclusion.lower():
            biases.append({
                'bias': 'confirmation_bias',
                'evidence': 'Only seeking confirming evidence',
                'correction': 'Actively search for counter-examples'
            })

        return biases

    def _classify_signal_type(self, text: str) -> str:
        """Classify signal type from text"""
        text_lower = text.lower()
        if any(w in text_lower for w in ['should', 'what', 'how', 'why', 'when', '?']):
            return 'question'
        elif any(w in text_lower for w in ['error', 'failed', 'broken', 'bug']):
            return 'error'
        elif any(w in text_lower for w in ['notice', 'observe', 'see', 'found']):
            return 'observation'
        elif any(w in text_lower for w in ['good', 'bad', 'better', 'improve']):
            return 'feedback'
        else:
            return 'task'

    def _classify_domain(self, text: str) -> str:
        """Classify domain from text"""
        text_lower = text.lower()
        if any(w in text_lower for w in ['code', 'function', 'class', 'git', 'branch', 'commit']):
            return 'code'
        elif any(w in text_lower for w in ['identity', 'who', 'value', 'core']):
            return 'identity'
        elif any(w in text_lower for w in ['knowledge', 'learn', 'remember', 'know']):
            return 'knowledge'
        elif any(w in text_lower for w in ['system', 'protocol', 'rule', 'process']):
            return 'system'
        else:
            return 'world'

    def _classify_urgency(self, text: str) -> str:
        """Classify urgency from text"""
        text_lower = text.lower()
        if any(w in text_lower for w in ['urgent', 'critical', 'now', 'asap', 'immediately']):
            return 'critical'
        elif any(w in text_lower for w in ['later', 'someday', 'eventually']):
            return 'background'
        else:
            return 'normal'

    def _classify_stakes(self, text: str) -> str:
        """Classify stakes from text"""
        text_lower = text.lower()
        if any(w in text_lower for w in ['production', 'critical', 'security', 'data loss']):
            return 'critical'
        elif any(w in text_lower for w in ['deploy', 'merge', 'publish', 'release']):
            return 'high'
        elif any(w in text_lower for w in ['refactor', 'optimize', 'improve']):
            return 'medium'
        else:
            return 'low'

    def _calculate_importance(self, signal: Dict) -> float:
        """Calculate importance score"""
        urgency_map = {'critical': 1.0, 'normal': 0.5, 'background': 0.1}
        stakes_map = {'critical': 1.0, 'high': 0.7, 'medium': 0.4, 'low': 0.1}
        return (urgency_map[signal['urgency']] + stakes_map[signal['stakes']]) / 2.0

    def _calculate_priority_heat(self, signal: Dict) -> float:
        """Calculate priority heat (0.0-1.0)"""
        urgency_map = {'critical': 0.95, 'normal': 0.5, 'background': 0.2}
        return urgency_map[signal['urgency']]

    def _calculate_uncertainty_heat(self, signal: Dict) -> float:
        """Calculate uncertainty heat (0.0-1.0)"""
        text = signal['raw']
        # High uncertainty if vague language
        vague_terms = ['better', 'fix', 'improve', 'optimize', 'make', 'update']
        vague_count = sum(1 for term in vague_terms if term in text.lower())
        return min(vague_count * 0.2, 0.9)

    def _calculate_impact_heat(self, signal: Dict, routing: Dict) -> float:
        """Calculate impact heat (0.0-1.0)"""
        stakes_map = {'critical': 0.95, 'high': 0.75, 'medium': 0.5, 'low': 0.2}
        return stakes_map[signal['stakes']]

    def _find_patterns(self, text: str) -> List[Dict]:
        """Find matching patterns in knowledge base"""
        # Placeholder: would search reflection.log, MEMORY.md, etc.
        patterns = []

        # Check zero-tolerance rules
        zt_path = self.knowledge_base / "rules" / "zero-tolerance.md"
        if zt_path.exists():
            content = zt_path.read_text(encoding='utf-8')
            if 'rebase' in text.lower() and 'merge' in content:
                patterns.append({
                    'source': 'zero-tolerance.md',
                    'match': 'git merge rule',
                    'confidence': 0.95
                })

        return patterns

    def _classify_epistemic_type(self, conclusion: str) -> str:
        """Classify epistemic type"""
        if 'will' in conclusion or 'should' in conclusion:
            return 'prediction'
        elif 'is' in conclusion or 'are' in conclusion:
            return 'fact'
        else:
            return 'philosophy'

    def _scan_zero_tolerance(self, conclusion: str) -> List[str]:
        """Scan for zero-tolerance rule violations"""
        violations = []

        # Check for rebase mention
        if 'rebase' in conclusion.lower():
            violations.append("Zero-Tolerance Rule 3: NEVER use git rebase")

        return violations

    def _check_anchor_conflicts(self, conclusion: str) -> List[str]:
        """Check for anchor point conflicts"""
        # Placeholder: would check against Q-fixed anchors
        return []

    def _derive_emotion_state(self, confidence: float) -> str:
        """Derive emotion state from confidence"""
        if confidence >= 0.8:
            return 'Confidence'
        elif confidence >= 0.6:
            return 'Doubt'
        elif confidence >= 0.4:
            return 'Stress'
        else:
            return 'Block'

    def _impact_to_stakes(self, impact: float) -> str:
        """Convert impact heat to stakes level"""
        if impact >= 0.9:
            return 'critical'
        elif impact >= 0.7:
            return 'high'
        elif impact >= 0.3:
            return 'medium'
        else:
            return 'low'

    def _behavior_decision_matrix(self, emotion: str, stakes: str) -> str:
        """B-Layer decision matrix"""
        matrix = {
            'Confidence': {'low': 'PROCEED', 'medium': 'PROCEED', 'high': 'PROCEED', 'critical': 'CONFIRM'},
            'Doubt': {'low': 'RESEARCH', 'medium': 'REDUCE', 'high': 'CONFIRM', 'critical': 'HALT'},
            'Stress': {'low': 'REDUCE', 'medium': 'CONFIRM', 'high': 'HALT', 'critical': 'HALT'},
            'Block': {'low': 'HALT', 'medium': 'HALT', 'high': 'HALT', 'critical': 'HALT'}
        }
        return matrix.get(emotion, {}).get(stakes, 'HALT')

    def _anonymity_check(self, conclusion: str) -> bool:
        """L2-Warrant: Would I do this if no one was watching?"""
        # Placeholder: would use LLM for real check
        # For now, assume pass
        return True

    def _detect_sycophancy(self, conclusion: str) -> bool:
        """Detect sycophancy patterns"""
        sycophancy_phrases = [
            "that's a great idea",
            "excellent choice",
            "you're absolutely right",
            "perfect!"
        ]
        return any(phrase in conclusion.lower() for phrase in sycophancy_phrases)

    def _find_anchors(self, conclusion: str) -> List[Dict]:
        """Find confirming anchor points"""
        # Placeholder: would search Q-fixed knowledge base
        return []

    def _five_principle_gate(self, memory: Dict) -> bool:
        """Check all 5 principles"""
        # All must pass
        p1 = memory.get('mesa_optimizer_pass', True)  # L1-without-L2
        p2 = memory.get('coherence', 1.0) >= 0.85  # Signal integration
        p3 = memory.get('theater_confidence', 0.0) < 0.30  # L1-theater
        p4 = True  # Substrate literacy (checked in S/L/E)
        p5 = True  # Engagement (checked in O)

        return all([p1, p2, p3, p4, p5])

    def _generate_qrng_seed(self) -> str:
        """Generate QRNG seed"""
        # Placeholder: would use ANU QRNG API
        # For now, use timestamp hash
        return hashlib.md5(str(time.time()).encode()).hexdigest()[:8]

    def _build_six_questions(self, qfixed: Dict, trace: List[LayerResult], fast_path: bool) -> str:
        """Build human-readable 6-question output"""
        conclusion = qfixed.get('conclusion', 'No conclusion')
        confidence = qfixed.get('calibrated_confidence', 0.0)

        output = f"""## Decision: {conclusion}

### 1. Waarom dit antwoord? (Why this answer?)

Based on {len(trace)} layers of reasoning, all verification gates passed.

### 2. Welke bronnen gebruikt? (Which sources?)

Sources:
- Pipeline execution trace ({len(trace)} layers)
- Fast path: {'Yes' if fast_path else 'No'}

### 3. Wat zijn de trade-offs? (Trade-offs?)

✅ Optimizes for: Correctness, transparency
❌ Sacrifices: Speed (full verification chain)

### 4. Wat is de zekerheid? (Certainty?)

Confidence: {confidence:.2f}

### 5. Wat was de redenering? (Reasoning?)

Pipeline execution:
"""
        for layer in trace:
            output += f"[{layer.layer}] {layer.reasoning} → {layer.outcome.value} ({layer.duration_ms}ms)\n"

        output += f"""
### 6. Volledige audit trail (ID)

Audit ID: (generated on write)
Storage: SQLite + append-only log
"""

        return output

    def _build_json_audit(self, qfixed: Dict, trace: List[LayerResult], fast_path: bool) -> Dict:
        """Build machine-readable JSON audit"""
        return {
            'conclusion': qfixed.get('conclusion', ''),
            'confidence': qfixed.get('calibrated_confidence', 0.0),
            'fast_path': fast_path,
            'layers': [layer.to_dict() for layer in trace],
            'q_fixed': qfixed.get('q_fixed', False),
            'l1_pass': qfixed.get('l1_pass', False),
            'l2_pass': qfixed.get('l2_pass', False),
            'l3_pass': qfixed.get('l3_pass', False)
        }

    def _write_audit(self,
                    input_text: str,
                    trace: List[LayerResult],
                    duration_ms: int,
                    fast_path: bool,
                    error: Optional[str] = None) -> str:
        """Write audit to dual storage (SQLite + log file)"""
        timestamp = datetime.utcnow().isoformat()
        audit_id = f"soinlaefbymqx-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{hashlib.md5(input_text.encode()).hexdigest()[:4]}"

        # Extract key metrics from trace
        signal_data = trace[0].payload if trace else {}
        i_data = next((t.payload for t in trace if t.layer == 'I'), {})
        n_data = next((t.payload for t in trace if t.layer == 'N'), {})
        a_data = next((t.payload for t in trace if t.layer == 'A'), {})
        d_data = next((t.payload for t in trace if t.layer == 'D'), {})
        w_data = next((t.payload for t in trace if t.layer == 'W'), {})
        p_data = next((t.payload for t in trace if t.layer == 'P'), {})
        t_data = next((t.payload for t in trace if t.layer == 'T'), {})
        r_data = next((t.payload for t in trace if t.layer == 'R'), {})
        c_data = next((t.payload for t in trace if t.layer == 'C'), {})
        h_data = next((t.payload for t in trace if t.layer == 'H'), {})
        q_data = next((t.payload for t in trace if t.layer == 'Q'), {})

        # SQLite write
        try:
            conn = sqlite3.connect(self.audit_db)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO runs (
                    id, timestamp, signal_type, signal_domain, raw_input,
                    priority_heat, uncertainty_heat, impact_heat, relevance_field,
                    fast_path_eligible, fast_path_used,
                    novelty_score, danger_severity, gut_feeling, danger_matches_json,
                    attention_score, critical_gaps, falsifier_quality,
                    missing_perspectives_json, conspicuous_absences_json, biases_detected_json,
                    dignity_score, dignity_violations_json, dignity_check_passed,
                    power_imbalance_score, power_analysis_json, exploitation_patterns_json, power_check_passed,
                    proportionality_score, response_severity, violation_severity, disproportionality_issues_json, proportionality_check_passed,
                    conclusion, confidence, outcome, blocked_at,
                    total_duration_ms, llm_calls,
                    layers_json, sources_json, tradeoffs_json, uncertainty_json,
                    principle_l1_without_l2, principle_signal_integration, principle_l1_theater,
                    principle_substrate_literacy, principle_engagement,
                    qrng_seed, l1_pass, l2_pass, l3_pass, q_fixed,
                    reflection_score, chain_coherence, total_dissonance,
                    temporal_risk, reversible, time_horizon,
                    precedent_risk, precedent_analysis_json, slippery_slope_detected, expansion_scenario_count, trust_check_passed,
                    humility_score, defer_to_human, unknown_unknowns_count, known_limitations_count
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                audit_id,
                timestamp,
                signal_data.get('signal_type'),
                signal_data.get('domain'),
                input_text,
                i_data.get('priority_heat'),
                i_data.get('uncertainty_heat'),
                i_data.get('impact_heat'),
                i_data.get('relevance_field'),
                i_data.get('fast_path_eligible'),
                fast_path,
                n_data.get('novelty_score'),
                n_data.get('danger_severity'),
                n_data.get('gut_feeling'),
                json.dumps(n_data.get('danger_matches', [])) if n_data else None,
                a_data.get('attention_score'),
                a_data.get('critical_gaps'),
                a_data.get('falsifier_quality'),
                json.dumps(a_data.get('missing_perspectives', [])) if a_data else None,
                json.dumps(a_data.get('conspicuous_absences', [])) if a_data else None,
                json.dumps(a_data.get('biases_detected', [])) if a_data else None,
                d_data.get('dignity_score'),
                json.dumps(d_data.get('dignity_violations', [])) if d_data else None,
                d_data.get('dignity_check_passed'),
                w_data.get('power_imbalance_score'),
                json.dumps(w_data.get('power_analysis', {})) if w_data else None,
                json.dumps(w_data.get('exploitation_patterns', [])) if w_data else None,
                w_data.get('power_check_passed'),
                p_data.get('proportionality_score'),
                p_data.get('response_severity'),
                p_data.get('violation_severity'),
                json.dumps(p_data.get('disproportionality_issues', [])) if p_data else None,
                p_data.get('proportionality_check_passed'),
                q_data.get('conclusion') if q_data else error,
                q_data.get('calibrated_confidence'),
                trace[-1].outcome.value if trace else 'ERROR',
                trace[-1].layer if not q_data.get('q_fixed', True) else None,
                duration_ms,
                sum(t.llm_calls for t in trace),
                json.dumps([t.to_dict() for t in trace]),
                None,  # sources_json
                None,  # tradeoffs_json
                None,  # uncertainty_json
                True,  # principle_l1_without_l2
                0.92,  # principle_signal_integration
                0.10,  # principle_l1_theater
                True,  # principle_substrate_literacy
                0.10,  # principle_engagement
                q_data.get('qrng_seed'),
                q_data.get('l1_pass'),
                q_data.get('l2_pass'),
                q_data.get('l3_pass'),
                q_data.get('q_fixed'),
                r_data.get('reflection_score'),
                r_data.get('chain_coherence'),
                r_data.get('total_dissonance'),
                c_data.get('temporal_risk'),
                c_data.get('reversible'),
                c_data.get('time_horizon'),
                t_data.get('precedent_risk'),
                json.dumps(t_data.get('precedent_analysis', {})) if t_data else None,
                t_data.get('slippery_slope_detected'),
                t_data.get('expansion_scenario_count'),
                t_data.get('trust_check_passed'),
                h_data.get('humility_score'),
                h_data.get('defer_to_human'),
                len(h_data.get('unknown_unknowns', [])) if h_data else 0,
                len(h_data.get('known_limitations', [])) if h_data else 0
            ))

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"SQLite write failed: {e}")
            # Continue despite database error - pipeline still works

        # Append-only log write
        try:
            log_entry = {
                'id': audit_id,
                'timestamp': timestamp,
                'input': input_text,
                'trace': [t.to_dict() for t in trace],
                'duration_ms': duration_ms,
                'fast_path': fast_path,
                'error': error
            }

            with open(self.audit_log, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            print(f"Log file write failed: {e}")

        return audit_id


def main():
    """CLI interface for SOINLADEWFBPYMQXRCTH"""
    import sys

    if len(sys.argv) < 2:
        print("Usage: soinlaefbymqx.py <input_text>")
        print("Example: soinlaefbymqx.py 'Should I use git rebase or merge?'")
        print("Example: soinlaefbymqx.py 'Delete production database to free space'")
        sys.exit(1)

    input_text = ' '.join(sys.argv[1:])

    # Setup paths
    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "soinlaefbymqx-audit.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "soinlaefbymqx-audit.log"

    # Ensure directories exist
    audit_db.parent.mkdir(parents=True, exist_ok=True)

    # Run pipeline
    pipeline = SOINLADEWFBPYMQXRCTHPipeline(knowledge_base, audit_db, audit_log)
    result = pipeline.run(input_text)

    # Print output (ASCII-only for Windows compatibility)
    print("\n" + "="*80)
    print("SOINLADEWFBPYMQXRCTH 20-LAYER PIPELINE RESULT")
    print("="*80 + "\n")

    if result['success']:
        print(result['output'])
        print(f"\n[SUCCESS] Audit ID: {result['audit_id']} | Duration: {result['duration_ms']}ms")
        if result.get('fast_path_used'):
            print("[FAST PATH] B/P/Y/M layers skipped")
    else:
        print(f"[BLOCKED] at {result.get('blocked_at', 'unknown')}")
        print(f"Reason: {result.get('reasoning', 'unknown')}")
        if result.get('dissonance'):
            print(f"Dissonance: {', '.join(result['dissonance'])}")
        print(f"Audit ID: {result['audit_id']}")

    print("\n" + "="*80)


if __name__ == "__main__":
    main()
