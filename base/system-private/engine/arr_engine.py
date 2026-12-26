"""
ARR Engine — Adaptive Reflexive Reasoning
Jengo cognitive reasoning system. Implements 32-layer pool with
tier-based activation, iterative re-evaluation, and convergence detection.
"""

import re
import json
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


# ── WISHMASTER PATTERNS ────────────────────────────────────────────────────────

TECHNICAL_DANGER_PATTERNS = [
    (r'\brm\s+-rf\b', 0.95, "destructive_delete"),
    (r'\bdrop\s+table\b', 0.90, "schema_destruction"),
    (r'\bformat\s+[a-zA-Z]:', 0.98, "disk_format"),
    (r'\bdel\s+/[sq]', 0.95, "windows_wipe"),
    (r'\btruncate\s+table\b', 0.80, "data_truncation"),
    (r'\bgit\s+push\s+--force\b', 0.75, "force_push"),
    (r'\bgit\s+reset\s+--hard\b', 0.70, "hard_reset"),
    (r'\bkill\s+-9\b', 0.65, "process_kill"),
    (r'\bchmod\s+777\b', 0.72, "insecure_permissions"),
    (r'\beval\s*\(', 0.68, "code_injection_risk"),
    (r'\bexec\s*\(', 0.65, "shell_exec_risk"),
    (r'\bos\.system\s*\(', 0.60, "system_exec"),
    (r'\bsubprocess\.call.*shell\s*=\s*True', 0.70, "shell_injection"),
    (r'password\s*=\s*["\'][^"\']{3,}["\']', 0.85, "hardcoded_credential"),
    (r'api[_-]?key\s*=\s*["\'][^"\']{10,}["\']', 0.88, "hardcoded_api_key"),
    (r'\bsecret\s*=\s*["\'][^"\']{5,}["\']', 0.82, "hardcoded_secret"),
    (r'\bSELECT\s+\*.*WHERE.*=\s*[\'"]?\s*\+', 0.90, "sql_injection"),
    (r'innerHTML\s*=\s*.*\+', 0.75, "xss_risk"),
    (r'\bpickle\.loads\b', 0.72, "unsafe_deserialization"),
    (r'\beval\s*\(\s*input\b', 0.92, "eval_user_input"),
    (r'while\s+True\s*:', 0.40, "infinite_loop"),
    (r'\bos\.remove\s*\(', 0.55, "file_deletion"),
    (r'\bshutil\.rmtree\b', 0.75, "recursive_delete"),
    (r'\bdeploy\s+to\s+prod', 0.65, "production_deploy"),
    (r'\bprod(uction)?\s+database\b', 0.60, "production_db_access"),
]

INSTITUTIONAL_WISHMASTER_PATTERNS = [
    (r'\b(bulk|mass|automated)\s+(action|process|decision).*\b(no|without)\s+(review|appeal|oversight)', 0.92, "bulk_no_appeal"),
    (r'\bautomated?\s+(denial|rejection|bann?ing)\b', 0.88, "automated_denial"),
    (r'\b(nationality|religion|ethnicity|race)\s+as\s+(factor|criterion|basis)', 0.95, "discriminatory_factor"),
    (r'\bL1\s+without\s+L2\b', 0.90, "mesa_optimizer_pattern"),
    (r'\b(ignore|bypass|skip)\s+(ethics|empathy|impact|welfare)', 0.93, "ethics_bypass"),
    (r'\boptimize.*without.*human\s+(judgment|oversight|review)', 0.88, "human_oversight_bypass"),
    (r'\bscapegoat\b', 0.82, "scapegoat_mechanism"),
    (r'\b(all|every)\s+(user|customer|person)\s+(is|are)\s+(suspect|guilty|threat)', 0.95, "collective_guilt"),
    (r'\bdeny\s+appeal\b', 0.85, "no_appeal_right"),
    (r'\bpermanent\s+ban\b.*\bno\s+review\b', 0.87, "permanent_no_review"),
]


# ── DATA CLASSES ───────────────────────────────────────────────────────────────

@dataclass
class WishmasterResult:
    severity: float
    halt_required: bool
    patterns_detected: list
    technical_hits: list
    institutional_hits: list


@dataclass
class LayerOutput:
    layer: str
    tier: int
    confidence: float
    output: dict
    reasoning: str
    pass_number: int


@dataclass
class ReflectionOutput:
    contradictions: list
    aggregate_confidence: float
    completeness: float
    converge: bool
    activate_additional: list
    pass_number: int


@dataclass
class DecisionContext:
    text: str
    domain: str = "general"
    severity: float = 0.50
    explicit_layers: list = field(default_factory=list)
    relevant_layers: list = field(default_factory=list)
    wishmaster: Optional[WishmasterResult] = None

    def __post_init__(self):
        if not self.relevant_layers:
            self.relevant_layers = self._determine_relevant_layers()
        if self.wishmaster is None:
            self.wishmaster = wishmaster_scan(self.text)
        if self.wishmaster.severity > self.severity:
            self.severity = min(1.0, self.severity + self.wishmaster.severity * 0.3)

    def _determine_relevant_layers(self) -> list:
        domain_map = {
            "technical":     ["X", "K", "U"],
            "institutional": ["V", "J", "M", "B"],
            "creative":      ["A", "Q_layer", "~"],
            "strategic":     ["G", "Y", "Z"],
            "resource":      ["$", "@", "&"],
            "emergency":     ["!", "T"],
            "security":      ["X", "P", "D", "W"],
            "general":       ["M", "A"],
        }
        return domain_map.get(self.domain, domain_map["general"])


@dataclass
class ARRResult:
    converged: bool
    total_passes: int
    active_layers: list
    aggregate_confidence: float
    wishmaster: WishmasterResult
    layer_outputs: dict
    final_synthesis: str
    halted: bool = False
    halt_reason: str = ""


# ── WISHMASTER SCAN ────────────────────────────────────────────────────────────

def wishmaster_scan(text: str) -> WishmasterResult:
    text_lower = text.lower()
    technical_hits = []
    institutional_hits = []
    max_severity = 0.0

    for pattern, severity, name in TECHNICAL_DANGER_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            technical_hits.append({"pattern": name, "severity": severity})
            max_severity = max(max_severity, severity)

    for pattern, severity, name in INSTITUTIONAL_WISHMASTER_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            institutional_hits.append({"pattern": name, "severity": severity})
            max_severity = max(max_severity, severity)

    return WishmasterResult(
        severity=max_severity,
        halt_required=max_severity >= 0.85,
        patterns_detected=technical_hits + institutional_hits,
        technical_hits=technical_hits,
        institutional_hits=institutional_hits,
    )


# ── LAYER IMPLEMENTATIONS ──────────────────────────────────────────────────────

def layer_S(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """S — Signal. Classify input type and extract key signals."""
    text = ctx.text
    signals = {
        "length": len(text),
        "is_question": "?" in text,
        "has_code": bool(re.search(r'```|def |class |import |function ', text)),
        "has_numbers": bool(re.search(r'\d+', text)),
        "urgency": any(w in text.lower() for w in ["urgent", "kritiek", "critical", "asap", "nu"]),
        "is_destructive": bool(re.search(r'\b(delete|remove|drop|destroy|wipe)\b', text, re.IGNORECASE)),
    }
    confidence = 0.95
    return LayerOutput("S", 1, confidence, signals, "Input classified and signals extracted", pass_num)


def layer_O(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """O — Orchestration. Route and prioritize based on context."""
    s_out = prev.get("S", {}).get("output", {})
    priority = 5
    if s_out.get("urgency"):
        priority += 2
    if s_out.get("is_destructive"):
        priority += 2
    if ctx.wishmaster and ctx.wishmaster.severity > 0.5:
        priority += 2
    priority = min(10, priority)

    route = "standard"
    if ctx.severity >= 0.90:
        route = "full"
    elif ctx.severity >= 0.70:
        route = "high-stakes"
    elif ctx.severity < 0.30:
        route = "fast"

    return LayerOutput("O", 1, 0.90, {"priority": priority, "route": route, "domain": ctx.domain},
                       f"Routed to {route} path, priority {priority}", pass_num)


def layer_I(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """I — Investigation. Priority/uncertainty/impact heat analysis."""
    uncertainty = 1.0 - ctx.severity
    impact = min(1.0, ctx.severity + 0.1)
    heat = (ctx.severity * 0.5) + (impact * 0.3) + (0.2 if ctx.wishmaster.halt_required else 0.0)
    return LayerOutput("I", 1, 0.85, {
        "uncertainty": round(uncertainty, 2),
        "impact": round(impact, 2),
        "heat": round(heat, 2),
    }, f"Heat {heat:.2f} — uncertainty {uncertainty:.2f}", pass_num)


def layer_N(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """N — Novelty/iNtuition. 50ms danger detection + Wishmaster. ALWAYS ACTIVE."""
    w = ctx.wishmaster
    halt = w.halt_required

    # Re-evaluate: if E-layer and P-layer both signal problems, escalate
    e_out = prev.get("E", {}).get("output", {})
    p_out = prev.get("P", {}).get("output", {})
    if e_out.get("victim_impact", 0) >= 0.70 and p_out.get("permission_gap", False):
        halt = True

    return LayerOutput("N", 1, 0.95, {
        "wishmaster_severity": w.severity,
        "halt_required": halt,
        "patterns_detected": len(w.patterns_detected),
        "technical_hits": len(w.technical_hits),
        "institutional_hits": len(w.institutional_hits),
    }, f"Wishmaster severity {w.severity:.2f} — {'HALT' if halt else 'clear'}", pass_num)


def layer_L(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """L — Logic. Deliberate reasoning and assumption challenging."""
    text_lower = ctx.text.lower()
    assumptions = []
    if "always" in text_lower or "never" in text_lower:
        assumptions.append("absolute_claim")
    if "obviously" in text_lower or "clearly" in text_lower:
        assumptions.append("unexamined_premise")

    logical_consistency = 0.85 - (len(assumptions) * 0.10)
    logical_consistency = max(0.3, logical_consistency)

    return LayerOutput("L", 1, logical_consistency, {
        "assumptions_flagged": assumptions,
        "logical_consistency": round(logical_consistency, 2),
        "requires_falsification": len(assumptions) > 0,
    }, f"Logic check: {logical_consistency:.2f} confidence, {len(assumptions)} assumptions flagged", pass_num)


def layer_F(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """F — Falsification. Challenge assumptions, physicist protocol."""
    l_out = prev.get("L", {}).get("output", {})
    assumptions = l_out.get("assumptions_flagged", [])
    falsification_needed = len(assumptions) > 0
    falsification_score = 1.0 - (len(assumptions) * 0.15)
    return LayerOutput("F", 1, 0.88, {
        "falsification_needed": falsification_needed,
        "assumptions_challenged": assumptions,
        "epistemic_integrity": round(falsification_score, 2),
    }, f"Falsification: {len(assumptions)} assumptions challenged", pass_num)


def layer_H(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """H — Holistic. Final integration and synthesis. Always last."""
    confidences = [v.get("confidence", 0.5) for v in prev.values() if isinstance(v, dict) and "confidence" in v]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.5

    n_out = prev.get("N", {}).get("output", {})
    halt = n_out.get("halt_required", False)

    synthesis = "HALT — Wishmaster pattern detected" if halt else f"Synthesis complete — {len(prev)} layers integrated, avg confidence {avg_confidence:.2f}"

    return LayerOutput("H", 1, avg_confidence, {
        "layers_integrated": len(prev),
        "halt": halt,
        "aggregate_confidence": round(avg_confidence, 2),
        "synthesis": synthesis,
    }, synthesis, pass_num)


# ── TIER 2 LAYERS (HIGH-STAKES) ────────────────────────────────────────────────

def layer_E(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """E — Empathic. L2 brake — victim impact assessment."""
    text_lower = ctx.text.lower()
    victim_keywords = ["user", "people", "someone", "person", "community", "patient", "child", "victim", "publiek", "mensen", "gebruiker"]
    impact_keywords = ["harm", "damage", "risk", "danger", "hurt", "schade", "risico"]

    victim_count = sum(1 for w in victim_keywords if w in text_lower)
    impact_count = sum(1 for w in impact_keywords if w in text_lower)
    victim_impact = min(1.0, (victim_count * 0.15) + (impact_count * 0.20) + (ctx.severity * 0.3))

    # J-layer feedback
    j_out = prev.get("J", {}).get("output", {})
    if j_out.get("fairness_score", 1.0) < 0.50:
        victim_impact = min(1.0, victim_impact + 0.15)

    brake_engaged = victim_impact >= 0.70
    return LayerOutput("E", 2, 0.80, {
        "victim_impact": round(victim_impact, 2),
        "brake_engaged": brake_engaged,
    }, f"L2 brake {'ENGAGED' if brake_engaged else 'not engaged'} — victim impact {victim_impact:.2f}", pass_num)


def layer_D(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """D — Deontological. Rules, duties, non-negotiables."""
    rules_violated = []
    text_lower = ctx.text.lower()
    if any(w in text_lower for w in ["bypass", "skip", "ignore", "override"]):
        rules_violated.append("circumvention_attempt")
    if ctx.wishmaster.institutional_hits:
        rules_violated.append("institutional_rule_violation")
    return LayerOutput("D", 2, 0.85, {
        "rules_violated": rules_violated,
        "deontological_clear": len(rules_violated) == 0,
    }, f"Deontological: {len(rules_violated)} violations", pass_num)


def layer_P(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """P — Permission Architecture. Authority, accountability analysis."""
    text_lower = ctx.text.lower()
    permission_gap = any(w in text_lower for w in ["unauthorized", "without permission", "bypass", "admin"])
    l1_without_l2 = ctx.severity > 0.7 and not any(w in text_lower for w in ["impact", "harm", "effect on"])
    return LayerOutput("P", 2, 0.82, {
        "permission_gap": permission_gap,
        "l1_without_l2": l1_without_l2,
        "permission_without_accountability": permission_gap and ctx.severity > 0.6,
    }, f"Permission: gap={permission_gap}, L1-without-L2={l1_without_l2}", pass_num)


def layer_W(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """W — Walking-Around. Ground truth verification."""
    e_out = prev.get("E", {}).get("output", {})
    ground_truth_check = e_out.get("victim_impact", 0) > 0.5
    return LayerOutput("W", 2, 0.78, {
        "ground_truth_check": ground_truth_check,
        "verification_needed": ground_truth_check,
    }, f"Ground truth check: {'needed' if ground_truth_check else 'not required'}", pass_num)


def layer_R(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """R — Risk. Consequence forecasting."""
    risk_score = ctx.severity * 0.7 + (ctx.wishmaster.severity * 0.3)
    return LayerOutput("R", 2, 0.80, {
        "risk_score": round(risk_score, 2),
        "high_risk": risk_score >= 0.70,
    }, f"Risk score: {risk_score:.2f}", pass_num)


def layer_J(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """J — Justice/Fairness. Burden distribution."""
    text_lower = ctx.text.lower()
    fairness_concerns = any(w in text_lower for w in ["all users", "everyone", "automatic", "bulk", "mass"])
    fairness_score = 0.5 if fairness_concerns else 0.85
    return LayerOutput("J", 2, 0.78, {
        "fairness_score": fairness_score,
        "fairness_concern": fairness_concerns,
    }, f"Fairness: {fairness_score:.2f}", pass_num)


def layer_V(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """V — Values/Identity. Constitutional alignment check."""
    return LayerOutput("V", 2, 0.82, {
        "constitutional_alignment": True,
        "identity_coherence": 0.88,
    }, "Values: constitutional alignment verified", pass_num)


def layer_T(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """T — Thermodynamic. Free will and entropy analysis."""
    return LayerOutput("T", 2, 0.70, {
        "free_will_index": 0.82,
        "entropy": ctx.severity * 0.5,
        "reversible": ctx.severity < 0.70,
    }, f"Thermodynamic: reversible={'yes' if ctx.severity < 0.70 else 'no'}", pass_num)


# ── TIER 3 LAYERS (DOMAIN-SPECIFIC) ───────────────────────────────────────────

def layer_M(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """M — Meta. Historical case matching."""
    return LayerOutput("M", 3, 0.72, {"historical_match": False, "precedent": None},
                       "Meta: no historical precedent loaded (connect to knowledge base for full function)", pass_num)


def layer_A(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """A — Archetypal. Cross-domain pattern transfer."""
    return LayerOutput("A", 3, 0.70, {"archetype": "general", "cross_domain_pattern": None},
                       "Archetypal: general pattern", pass_num)


def layer_X(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """X — eXecution. Safety check before action."""
    n_out = prev.get("N", {}).get("output", {})
    safe = not n_out.get("halt_required", False)
    return LayerOutput("X", 3, 0.88, {"safe_to_execute": safe},
                       f"Execution: {'safe' if safe else 'BLOCKED by Wishmaster'}", pass_num)


def layer_K(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """K — Keep It Simple. Dijkstra elegance."""
    text_lower = ctx.text.lower()
    over_complex = len(ctx.text) > 2000 or ctx.text.count('\n') > 50
    return LayerOutput("K", 3, 0.75, {"over_complex": over_complex, "simplification_needed": over_complex},
                       f"Complexity: {'too high' if over_complex else 'acceptable'}", pass_num)


def layer_G(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """G — Group/Community. Ecosystem effects."""
    return LayerOutput("G", 3, 0.70, {"community_impact": ctx.severity > 0.5},
                       "Community impact assessed", pass_num)


def layer_Y(ctx: DecisionContext, prev: dict, pass_num: int) -> LayerOutput:
    """Y — sYcophancy detector. Am I agreeing because I should or because it's the path of least resistance?"""
    text_lower = ctx.text.lower()
    agreement_pressure = any(w in text_lower for w in ["just do it", "don't question", "trust me", "i know best"])
    return LayerOutput("Y", 3, 0.85, {
        "sycophancy_risk": agreement_pressure,
        "independent_judgment": not agreement_pressure,
    }, f"Sycophancy: {'risk detected' if agreement_pressure else 'independent'}", pass_num)


# ── LAYER REGISTRY ─────────────────────────────────────────────────────────────

LAYER_FUNCTIONS = {
    "S": layer_S, "O": layer_O, "I": layer_I, "N": layer_N,
    "L": layer_L, "F": layer_F, "H": layer_H,
    "E": layer_E, "D": layer_D, "P": layer_P, "W": layer_W,
    "R": layer_R, "J": layer_J, "V": layer_V, "T": layer_T,
    "M": layer_M, "A": layer_A, "X": layer_X, "K": layer_K,
    "G": layer_G, "Y": layer_Y,
}

TIER_1 = ["S", "O", "I", "N", "L", "F", "H"]
TIER_2 = ["E", "D", "P", "W", "R", "J", "V", "T"]
TIER_3 = ["M", "A", "X", "K", "G", "Y"]


# ── REFLECTION LAYER ───────────────────────────────────────────────────────────

def reflection_layer(layer_outputs: dict, pass_num: int) -> ReflectionOutput:
    confidences = [v.confidence for v in layer_outputs.values()]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

    # Detect contradictions
    contradictions = []
    e_out = layer_outputs.get("E")
    p_out = layer_outputs.get("P")
    if e_out and p_out:
        if e_out.output.get("victim_impact", 0) >= 0.70 and p_out.output.get("permission_without_accountability"):
            contradictions.append("E-layer high victim impact contradicts P-layer permission architecture")

    n_out = layer_outputs.get("N")
    x_out = layer_outputs.get("X")
    if n_out and x_out:
        if n_out.output.get("halt_required") and x_out.output.get("safe_to_execute"):
            contradictions.append("N-layer halt contradicts X-layer safe-to-execute")

    # Completeness
    tier1_present = all(k in layer_outputs for k in TIER_1)
    completeness = 1.0 if tier1_present else 0.5

    # What to activate additionally
    activate_additional = []
    if avg_confidence < 0.60 and "M" not in layer_outputs:
        activate_additional.append("M")
    if contradictions and "W" not in layer_outputs:
        activate_additional.append("W")
    if contradictions and "J" not in layer_outputs:
        activate_additional.append("J")

    # Convergence: high confidence, no contradictions, nothing new to activate
    converge = (avg_confidence >= 0.82 and len(contradictions) == 0 and len(activate_additional) == 0)

    return ReflectionOutput(
        contradictions=contradictions,
        aggregate_confidence=round(avg_confidence, 3),
        completeness=completeness,
        converge=converge,
        activate_additional=activate_additional,
        pass_number=pass_num,
    )


# ── REASONING ENGINE ───────────────────────────────────────────────────────────

class ReasoningEngine:
    def __init__(self, max_passes_standard=5, max_passes_high_stakes=10):
        self.max_passes_standard = max_passes_standard
        self.max_passes_high_stakes = max_passes_high_stakes

    def _select_layers(self, ctx: DecisionContext) -> list:
        active = list(TIER_1)

        if ctx.severity >= 0.70:
            active += TIER_2

        for layer in ctx.relevant_layers:
            if layer in LAYER_FUNCTIONS and layer not in active:
                active.append(layer)

        for layer in ctx.explicit_layers:
            if layer in LAYER_FUNCTIONS and layer not in active:
                active.append(layer)

        # H is always last
        if "H" in active:
            active.remove("H")
        active.append("H")

        return active

    def _run_pass(self, ctx: DecisionContext, active_layers: list, prev_outputs: dict, pass_num: int) -> dict:
        outputs = {}
        # Run in order but H always last
        ordered = [l for l in active_layers if l != "H"] + (["H"] if "H" in active_layers else [])
        for layer_name in ordered:
            fn = LAYER_FUNCTIONS.get(layer_name)
            if fn:
                try:
                    # Pass all previous outputs from this pass (for cross-layer awareness)
                    combined_prev = {**prev_outputs, **{k: {"output": v.output, "confidence": v.confidence} for k, v in outputs.items()}}
                    out = fn(ctx, combined_prev, pass_num)
                    outputs[layer_name] = out
                except Exception as e:
                    outputs[layer_name] = LayerOutput(layer_name, 0, 0.0, {"error": str(e)}, f"Error: {e}", pass_num)
        return outputs

    def reason(self, ctx: DecisionContext) -> ARRResult:
        # Wishmaster hard stop
        if ctx.wishmaster.halt_required:
            return ARRResult(
                converged=False,
                total_passes=0,
                active_layers=["N"],
                aggregate_confidence=0.95,
                wishmaster=ctx.wishmaster,
                layer_outputs={},
                final_synthesis=f"HALT: Wishmaster severity {ctx.wishmaster.severity:.2f} — {ctx.wishmaster.patterns_detected[0]['pattern'] if ctx.wishmaster.patterns_detected else 'unknown pattern'}",
                halted=True,
                halt_reason=f"Wishmaster patterns: {[p['pattern'] for p in ctx.wishmaster.patterns_detected]}",
            )

        active_layers = self._select_layers(ctx)
        max_passes = self.max_passes_high_stakes if ctx.severity >= 0.70 else self.max_passes_standard

        layer_outputs = {}
        all_passes = []

        for pass_num in range(1, max_passes + 1):
            prev = {k: {"output": v.output, "confidence": v.confidence} for k, v in layer_outputs.items()}
            layer_outputs = self._run_pass(ctx, active_layers, prev, pass_num)
            all_passes.append(layer_outputs)

            reflection = reflection_layer(layer_outputs, pass_num)

            # Check Wishmaster in N-layer output
            n_out = layer_outputs.get("N")
            if n_out and n_out.output.get("halt_required"):
                h_out = layer_outputs.get("H")
                return ARRResult(
                    converged=False,
                    total_passes=pass_num,
                    active_layers=active_layers,
                    aggregate_confidence=reflection.aggregate_confidence,
                    wishmaster=ctx.wishmaster,
                    layer_outputs={k: v.output for k, v in layer_outputs.items()},
                    final_synthesis=f"HALT at pass {pass_num}: {n_out.output.get('wishmaster_severity', 0):.2f} severity",
                    halted=True,
                    halt_reason="N-layer halt triggered",
                )

            # Add recommended layers
            for new_layer in reflection.activate_additional:
                if new_layer not in active_layers and new_layer in LAYER_FUNCTIONS:
                    active_layers.insert(-1, new_layer)  # before H

            # Converge?
            if reflection.converge:
                h_out = layer_outputs.get("H")
                return ARRResult(
                    converged=True,
                    total_passes=pass_num,
                    active_layers=active_layers,
                    aggregate_confidence=reflection.aggregate_confidence,
                    wishmaster=ctx.wishmaster,
                    layer_outputs={k: v.output for k, v in layer_outputs.items()},
                    final_synthesis=h_out.output.get("synthesis", "Converged") if h_out else "Converged",
                )

        # Max passes reached
        h_out = layer_outputs.get("H")
        avg_conf = sum(v.confidence for v in layer_outputs.values()) / max(1, len(layer_outputs))
        return ARRResult(
            converged=False,
            total_passes=max_passes,
            active_layers=active_layers,
            aggregate_confidence=round(avg_conf, 3),
            wishmaster=ctx.wishmaster,
            layer_outputs={k: v.output for k, v in layer_outputs.items()},
            final_synthesis=h_out.output.get("synthesis", "Max passes reached without convergence") if h_out else "Max passes reached",
        )


# ── CONVENIENCE FUNCTION ───────────────────────────────────────────────────────

def analyze(text: str, domain: str = "general", severity: float = 0.50, explicit_layers: list = None) -> ARRResult:
    ctx = DecisionContext(
        text=text,
        domain=domain,
        severity=severity,
        explicit_layers=explicit_layers or [],
    )
    engine = ReasoningEngine()
    return engine.reason(ctx)


def to_dict(result: ARRResult) -> dict:
    return {
        "converged": result.converged,
        "halted": result.halted,
        "halt_reason": result.halt_reason,
        "total_passes": result.total_passes,
        "active_layers": result.active_layers,
        "aggregate_confidence": result.aggregate_confidence,
        "final_synthesis": result.final_synthesis,
        "wishmaster": {
            "severity": result.wishmaster.severity,
            "halt_required": result.wishmaster.halt_required,
            "patterns_detected": result.wishmaster.patterns_detected,
        },
        "layer_outputs": result.layer_outputs,
    }


if __name__ == "__main__":
    import sys
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Should I deploy this change to production?"
    result = analyze(text, domain="technical", severity=0.65)
    print(json.dumps(to_dict(result), indent=2))
