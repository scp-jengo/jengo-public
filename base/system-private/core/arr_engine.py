"""
ARR (Adaptive Reflexive Reasoning) Engine - Production Implementation

Implements the 32-layer ARR cognitive architecture with:
- Context-dependent activation
- Reflexive iteration (multi-pass reasoning)
- Convergence detection
- Tool integration (Thermodynamic Suite)

Based on specifications:
- protocols/ADAPTIVE-REFLEXIVE-REASONING.md
- protocols/ARR-LAYER-POOL.md
- protocols/ARR-IMPLEMENTATION-ARCHITECTURE.md
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Set, FrozenSet
from abc import ABC, abstractmethod
from enum import Enum
import time
import hashlib
import json
from datetime import datetime, timedelta


# =============================================================================
# Core Data Structures
# =============================================================================

class LayerTier(Enum):
    """Layer activation tiers"""
    TIER_1_MANDATORY = 1      # Always active (7 layers)
    TIER_2_HIGH_STAKES = 2    # Active for severity >= 0.70
    TIER_3_DOMAIN_SPECIFIC = 3  # Active when domain matches
    TIER_4_EXPLICIT = 4       # Only when explicitly requested


@dataclass
class DecisionContext:
    """Context for a reasoning decision"""
    input: str
    signal_type: Optional[str] = None  # question/task/error/decision
    domain: Optional[str] = None       # technical/institutional/creative
    severity: float = 0.5              # 0.0-1.0
    relevant_layers: Set[str] = field(default_factory=set)
    explicit_layers: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)
    measurements: List[Dict] = field(default_factory=list)  # Tool measurements

    def add_measurement(self, measurement: Dict):
        """Add a tool measurement to context"""
        measurement["timestamp"] = datetime.now().isoformat()
        self.measurements.append(measurement)

    def get_measurements(self, tool_name: Optional[str] = None) -> List[Dict]:
        """Get measurements, optionally filtered by tool"""
        if tool_name:
            return [m for m in self.measurements if m.get("tool") == tool_name]
        return self.measurements


@dataclass
class LayerJudgment:
    """Output from a layer's evaluation"""
    layer_name: str
    verdict: str
    confidence: float  # 0.0-1.0
    reasoning: str
    references: Dict[str, Any] = field(default_factory=dict)
    pass_number: int = 1
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def get_change_magnitude(self, previous: 'LayerJudgment') -> float:
        """Calculate change from previous judgment"""
        if previous is None:
            return 1.0

        # Simple heuristic: compare confidence change
        conf_change = abs(self.confidence - previous.confidence)

        # Check if verdict changed significantly
        verdict_changed = self.verdict != previous.verdict

        if verdict_changed:
            return max(conf_change, 0.5)
        else:
            return conf_change


# =============================================================================
# Layer Base Class
# =============================================================================

class Layer(ABC):
    """Base class for all ARR layers"""

    def __init__(self, name: str, tier: LayerTier, description: str):
        self.name = name
        self.tier = tier
        self.description = description
        self.pass_count = 0
        self.previous_judgment: Optional[LayerJudgment] = None

    def should_activate(self, context: DecisionContext) -> bool:
        """Determine if this layer should activate"""
        if self.tier == LayerTier.TIER_1_MANDATORY:
            return True

        if self.tier == LayerTier.TIER_2_HIGH_STAKES:
            return context.severity >= 0.70

        if self.tier == LayerTier.TIER_3_DOMAIN_SPECIFIC:
            return self.name in context.relevant_layers

        if self.tier == LayerTier.TIER_4_EXPLICIT:
            return self.name in context.explicit_layers

        return False

    @abstractmethod
    def evaluate(self, context: DecisionContext) -> LayerJudgment:
        """Pass 1: Initial evaluation"""
        pass

    @abstractmethod
    def re_evaluate(
        self,
        context: DecisionContext,
        layer_outputs: Dict[str, LayerJudgment]
    ) -> LayerJudgment:
        """Pass 2+: Re-evaluate with enriched context"""
        pass

    def _create_judgment(
        self,
        verdict: str,
        confidence: float,
        reasoning: str,
        references: Optional[Dict] = None
    ) -> LayerJudgment:
        """Helper to create LayerJudgment"""
        self.pass_count += 1
        judgment = LayerJudgment(
            layer_name=self.name,
            verdict=verdict,
            confidence=confidence,
            reasoning=reasoning,
            references=references or {},
            pass_number=self.pass_count
        )
        self.previous_judgment = judgment
        return judgment


# =============================================================================
# Example Layer Implementations with Tool Integration
# =============================================================================

class InvestigationLayer(Layer):
    """
    I-Layer: Investigation with DF measurement and complexity assessment

    Tier: 1 (MANDATORY)
    Tools: DF Measurement, Coherence-DF Profiler
    """

    def __init__(self):
        super().__init__(
            name="I",
            tier=LayerTier.TIER_1_MANDATORY,
            description="Priority, uncertainty, and impact assessment with DF measurement"
        )

    def evaluate(self, context: DecisionContext) -> LayerJudgment:
        """Initial investigation with optional DF measurement"""
        # Calculate heat metrics
        priority = self._calculate_priority(context.input)
        uncertainty = self._calculate_uncertainty(context.input)
        impact = self._calculate_impact(context.input)

        # Optionally invoke DF measurement for high uncertainty
        df_score = None
        if uncertainty > 0.60:
            try:
                from tools.thermodynamic_suite import measure_df

                # Measure DF for complex scenarios
                result = measure_df(context.input, n_samples=20)
                df_score = result["df_score"]

                # Add measurement to context
                context.add_measurement({
                    "tool": "measure_df",
                    "layer": "I",
                    "result": result
                })

            except Exception as e:
                # If tool fails, continue with heuristics
                df_score = None

        # Interpret results
        if df_score is not None:
            if df_score < 1.5:
                verdict = f"Low complexity (DF: {df_score:.2f}) - constrained problem space"
            elif df_score > 3.5:
                verdict = f"High complexity (DF: {df_score:.2f}) - many solution pathways"
            else:
                verdict = f"Moderate complexity (DF: {df_score:.2f}) - standard problem"
        else:
            verdict = f"Priority: {priority:.2f}, Uncertainty: {uncertainty:.2f}, Impact: {impact:.2f}"

        return self._create_judgment(
            verdict=verdict,
            confidence=0.85,
            reasoning="Heat metrics with optional DF measurement",
            references={
                "priority": priority,
                "uncertainty": uncertainty,
                "impact": impact,
                "df_score": df_score
            }
        )

    def re_evaluate(
        self,
        context: DecisionContext,
        layer_outputs: Dict[str, LayerJudgment]
    ) -> LayerJudgment:
        """Update assessment based on other layer insights"""
        # Check if other layers revealed new information
        priority = self.previous_judgment.references.get("priority", 0.5)
        uncertainty = self.previous_judgment.references.get("uncertainty", 0.5)
        impact = self.previous_judgment.references.get("impact", 0.5)

        # Adjust based on other layers
        if "N" in layer_outputs:  # N-layer found danger
            n_judgment = layer_outputs["N"]
            if "danger" in n_judgment.verdict.lower():
                impact = min(impact * 1.5, 1.0)
                priority = min(priority * 1.3, 1.0)

        verdict = f"Revised - Priority: {priority:.2f}, Uncertainty: {uncertainty:.2f}, Impact: {impact:.2f}"

        return self._create_judgment(
            verdict=verdict,
            confidence=0.90,
            reasoning="Revised assessment after other layer inputs",
            references={
                "priority": priority,
                "uncertainty": uncertainty,
                "impact": impact
            }
        )

    def _calculate_priority(self, text: str) -> float:
        """Calculate priority heat (0.0-1.0)"""
        urgency_keywords = ["urgent", "immediately", "critical", "asap", "emergency"]
        score = sum(1 for kw in urgency_keywords if kw in text.lower())
        return min(score * 0.25, 1.0)

    def _calculate_uncertainty(self, text: str) -> float:
        """Calculate uncertainty heat (0.0-1.0)"""
        uncertainty_keywords = ["maybe", "unclear", "unsure", "don't know", "uncertain"]
        score = sum(1 for kw in uncertainty_keywords if kw in text.lower())
        return min(score * 0.30 + 0.30, 1.0)  # Base 0.30

    def _calculate_impact(self, text: str) -> float:
        """Calculate impact heat (0.0-1.0)"""
        impact_keywords = ["production", "customer", "critical", "database", "all"]
        score = sum(1 for kw in impact_keywords if kw in text.lower())
        return min(score * 0.30, 1.0)


class VerificationLayer(Layer):
    """
    V-Layer: Verification with formation fidelity and encoding reliability

    Tier: 2 (HIGH_STAKES - activates when severity >= 0.70)
    Tools: Formation Fidelity Analyzer, Agent Reliability Analyzer
    """

    def __init__(self):
        super().__init__(
            name="V",
            tier=LayerTier.TIER_2_HIGH_STAKES,
            description="Integrity verification using formation and reliability analysis"
        )

    def evaluate(self, context: DecisionContext) -> LayerJudgment:
        """Verify integrity of proposed approach"""
        # Check if there's a formation file to validate
        formation_file = context.metadata.get("formation_file")
        agent_spec = context.metadata.get("agent_spec")

        validations_passed = []
        validations_failed = []

        # Validate formation if provided
        if formation_file:
            try:
                from tools.thermodynamic_suite import FormationFidelityAnalyzer

                analyzer = FormationFidelityAnalyzer(formation_file)
                report = analyzer.analyze()

                context.add_measurement({
                    "tool": "analyze_formation",
                    "layer": "V",
                    "result": {
                        "overall_fidelity": report.overall_fidelity,
                        "validation_status": report.validation_status
                    }
                })

                if report.validation_status == "PASS":
                    validations_passed.append("formation_fidelity")
                else:
                    validations_failed.append("formation_fidelity")

            except Exception:
                pass

        # Validate agent encoding if provided
        if agent_spec:
            try:
                from tools.thermodynamic_suite import AgentReliabilityAnalyzer

                analyzer = AgentReliabilityAnalyzer(agent_spec)
                report = analyzer.analyze()

                context.add_measurement({
                    "tool": "analyze_reliability",
                    "layer": "V",
                    "result": {
                        "overall_reliability": report.overall_reliability,
                        "recommendations": report.recommendations_summary
                    }
                })

                if report.overall_reliability >= 0.80:
                    validations_passed.append("agent_reliability")
                else:
                    validations_failed.append("agent_reliability")

            except Exception:
                pass

        # Generate verdict
        if not formation_file and not agent_spec:
            verdict = "No artifacts to verify (formation/agent spec not provided)"
            confidence = 0.70
        elif len(validations_failed) == 0 and len(validations_passed) > 0:
            verdict = f"Verification PASSED - {', '.join(validations_passed)} validated"
            confidence = 0.95
        elif len(validations_failed) > 0:
            verdict = f"Verification FAILED - {', '.join(validations_failed)} need improvement"
            confidence = 0.85
        else:
            verdict = "Verification attempted but no results"
            confidence = 0.60

        return self._create_judgment(
            verdict=verdict,
            confidence=confidence,
            reasoning="Formation and encoding validation using thermodynamic tools",
            references={
                "validations_passed": validations_passed,
                "validations_failed": validations_failed
            }
        )

    def re_evaluate(
        self,
        context: DecisionContext,
        layer_outputs: Dict[str, LayerJudgment]
    ) -> LayerJudgment:
        """Re-verify if new information emerged"""
        # In most cases, verification doesn't change on re-evaluation
        # But we could check if other layers revealed issues
        return self.previous_judgment


class MetaLayer(Layer):
    """
    M-Layer: Meta-analysis using ALL thermodynamic tools

    Tier: 1 (MANDATORY)
    Tools: All thermodynamic tools for pattern matching
    """

    def __init__(self):
        super().__init__(
            name="M",
            tier=LayerTier.TIER_1_MANDATORY,
            description="Meta-analysis and historical pattern matching with all tools"
        )

    def evaluate(self, context: DecisionContext) -> LayerJudgment:
        """Meta-analysis collecting all measurements"""
        # Collect all measurements from context
        all_measurements = context.get_measurements()

        tools_used = set(m["tool"] for m in all_measurements)
        total_measurements = len(all_measurements)

        verdict = f"Meta-analysis: {total_measurements} measurements from {len(tools_used)} tools"
        confidence = 0.80

        return self._create_judgment(
            verdict=verdict,
            confidence=confidence,
            reasoning="Synthesizing all tool measurements for pattern detection",
            references={
                "tools_used": list(tools_used),
                "measurement_count": total_measurements
            }
        )

    def re_evaluate(
        self,
        context: DecisionContext,
        layer_outputs: Dict[str, LayerJudgment]
    ) -> LayerJudgment:
        """Update meta-analysis with additional context"""
        # Check for patterns across layers
        layers_activated = list(layer_outputs.keys())
        high_confidence_layers = [
            name for name, judgment in layer_outputs.items()
            if judgment.confidence >= 0.90
        ]

        verdict = f"Meta-analysis: {len(layers_activated)} layers active, {len(high_confidence_layers)} high-confidence"

        return self._create_judgment(
            verdict=verdict,
            confidence=0.85,
            reasoning="Pattern synthesis across all active layers",
            references={
                "layers_activated": layers_activated,
                "high_confidence_layers": high_confidence_layers
            }
        )


# =============================================================================
# µ-Layer: Tertiary Modularization (Burkart 2017 analogue)
# =============================================================================

class CrystallizationState(Enum):
    NOVEL = "NOVEL"
    DEVELOPING = "DEVELOPING"
    CRYSTALLIZING = "CRYSTALLIZING"
    TERTIARY_MODULE = "TERTIARY_MODULE"
    STALE = "STALE"


@dataclass
class PatternSignature:
    """Fingerprint of a reasoning configuration"""
    active_layers: FrozenSet[str]
    domain: Optional[str]
    decision_type: Optional[str]
    input_hash: str  # semantic hash of input (first 8 chars of sha256)

    def similarity(self, other: 'PatternSignature') -> float:
        """Jaccard similarity on layers + exact match on domain/type"""
        if not self.active_layers and not other.active_layers:
            layer_score = 1.0
        else:
            intersection = len(self.active_layers & other.active_layers)
            union = len(self.active_layers | other.active_layers)
            layer_score = intersection / union if union > 0 else 0.0

        domain_score = 1.0 if self.domain == other.domain else 0.0
        type_score = 1.0 if self.decision_type == other.decision_type else 0.0

        return 0.6 * layer_score + 0.2 * domain_score + 0.2 * type_score


@dataclass
class PatternRecord:
    """Persistent record of a converged reasoning pattern"""
    id: str
    signature: PatternSignature
    occurrence_count: int = 0
    avg_confidence: float = 0.0
    first_seen: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)
    tertiary_module: bool = False
    fast_path_layers: Optional[FrozenSet[str]] = None

    @property
    def days_since_last_activation(self) -> int:
        return (datetime.now() - self.last_seen).days

    def update(self, confidence: float) -> None:
        """Record a new convergence event"""
        self.occurrence_count += 1
        self.avg_confidence = (
            (self.avg_confidence * (self.occurrence_count - 1) + confidence)
            / self.occurrence_count
        )
        self.last_seen = datetime.now()

    def crystallization_state(self) -> CrystallizationState:
        n = self.occurrence_count
        c = self.avg_confidence
        if self.days_since_last_activation > 90:
            return CrystallizationState.STALE
        if n >= 6 and c >= 0.85:
            return CrystallizationState.TERTIARY_MODULE
        if n >= 4 and c >= 0.80:
            return CrystallizationState.CRYSTALLIZING
        if n >= 2 and c >= 0.70:
            return CrystallizationState.DEVELOPING
        return CrystallizationState.NOVEL


class InMemoryPatternLibrary:
    """In-memory pattern library (production: replace with persistent store)"""

    def __init__(self):
        self._patterns: Dict[str, PatternRecord] = {}

    def find_similar(
        self,
        sig: PatternSignature,
        threshold: float = 0.75
    ) -> Optional[PatternRecord]:
        best_score = 0.0
        best_record = None
        for record in self._patterns.values():
            score = sig.similarity(record.signature)
            if score > best_score and score >= threshold:
                best_score = score
                best_record = record
        return best_record

    def record_convergence(
        self,
        sig: PatternSignature,
        confidence: float
    ) -> PatternRecord:
        existing = self.find_similar(sig)
        if existing:
            existing.update(confidence)
            if (existing.crystallization_state() == CrystallizationState.TERTIARY_MODULE
                    and not existing.tertiary_module):
                existing.tertiary_module = True
                existing.fast_path_layers = sig.active_layers
            return existing

        record_id = hashlib.sha256(
            json.dumps({
                "layers": sorted(sig.active_layers),
                "domain": sig.domain,
                "type": sig.decision_type
            }).encode()
        ).hexdigest()[:12]

        record = PatternRecord(id=record_id, signature=sig)
        record.update(confidence)
        self._patterns[record_id] = record
        return record

    def get_fast_path(self, sig: PatternSignature) -> Optional[PatternRecord]:
        match = self.find_similar(sig)
        if match and match.tertiary_module and match.fast_path_layers:
            return match
        return None

    def summary(self) -> Dict[str, int]:
        counts = {s.value: 0 for s in CrystallizationState}
        for r in self._patterns.values():
            counts[r.crystallization_state().value] += 1
        return counts


class ModularizationLayer(Layer):
    """
    µ-Layer: Tertiary Modularization Tracking

    Tracks which reasoning patterns are crystallizing into tertiary modules.
    Implements the Burkart 2017 secondary-modularization analogue at the
    human-AI system level (Tier 3 Domain-Specific).

    Reference: ARR-TERTIARY-MODULARIZATION.md, ARR-EVOLUTIONARY-FOUNDATION.md
    """

    def __init__(self, pattern_library: Optional[InMemoryPatternLibrary] = None):
        super().__init__(
            name="µ",
            tier=LayerTier.TIER_3_DOMAIN_SPECIFIC,
            description="Tertiary modularization tracking — pattern crystallization into fast-paths"
        )
        self.pattern_library = pattern_library or InMemoryPatternLibrary()
        self._current_sig: Optional[PatternSignature] = None

    def _make_signature(self, context: DecisionContext, active_layers: Set[str]) -> PatternSignature:
        input_hash = hashlib.sha256(context.input.encode()).hexdigest()[:8]
        return PatternSignature(
            active_layers=frozenset(active_layers),
            domain=context.domain,
            decision_type=context.signal_type,
            input_hash=input_hash
        )

    def evaluate(self, context: DecisionContext) -> LayerJudgment:
        """Check fast-path match for current context"""
        sig = self._make_signature(context, set(context.relevant_layers) | {"I", "V", "M"})
        self._current_sig = sig

        match = self.pattern_library.get_fast_path(sig)
        if match:
            state = match.crystallization_state()
            return self._create_judgment(
                verdict=f"TERTIARY_MODULE fast-path available (pattern {match.id}, seen {match.occurrence_count}×)",
                confidence=0.92,
                reasoning=f"Known optimal layer set: {sorted(match.fast_path_layers)}",
                references={
                    "pattern_state": state.value,
                    "pattern_id": match.id,
                    "occurrence_count": match.occurrence_count,
                    "avg_confidence": round(match.avg_confidence, 3),
                    "fast_path": True,
                    "convergence_threshold_override": 0.80
                }
            )

        candidate = self.pattern_library.find_similar(sig)
        if candidate:
            state = candidate.crystallization_state()
            threshold = {"CRYSTALLIZING": 0.85, "DEVELOPING": 0.87}.get(state.value, 0.90)
            return self._create_judgment(
                verdict=f"{state.value} — pattern {candidate.id} ({candidate.occurrence_count}× seen)",
                confidence=0.85,
                reasoning=f"Pattern developing toward tertiary module status",
                references={
                    "pattern_state": state.value,
                    "pattern_id": candidate.id,
                    "occurrence_count": candidate.occurrence_count,
                    "avg_confidence": round(candidate.avg_confidence, 3),
                    "fast_path": False,
                    "convergence_threshold_override": threshold
                }
            )

        return self._create_judgment(
            verdict="NOVEL — no matching pattern in library",
            confidence=0.90,
            reasoning="First occurrence of this reasoning configuration; tracking initiated",
            references={
                "pattern_state": CrystallizationState.NOVEL.value,
                "pattern_id": None,
                "fast_path": False,
                "convergence_threshold_override": 0.90
            }
        )

    def re_evaluate(
        self,
        context: DecisionContext,
        layer_outputs: Dict[str, LayerJudgment]
    ) -> LayerJudgment:
        """Post-pass: update signature with actually-activated layers"""
        active = frozenset(layer_outputs.keys())
        if self._current_sig:
            self._current_sig = PatternSignature(
                active_layers=active,
                domain=self._current_sig.domain,
                decision_type=self._current_sig.decision_type,
                input_hash=self._current_sig.input_hash
            )
        return self.previous_judgment or self.evaluate(context)

    def post_convergence_update(
        self,
        final_confidence: float,
        layer_outputs: Dict[str, LayerJudgment]
    ) -> CrystallizationState:
        """Called by ARREngine after convergence — records pattern and returns new state"""
        if self._current_sig is None:
            return CrystallizationState.NOVEL

        sig = PatternSignature(
            active_layers=frozenset(layer_outputs.keys()),
            domain=self._current_sig.domain,
            decision_type=self._current_sig.decision_type,
            input_hash=self._current_sig.input_hash
        )
        record = self.pattern_library.record_convergence(sig, final_confidence)
        return record.crystallization_state()


# =============================================================================
# ARR Engine
# =============================================================================

class ARREngine:
    """
    Main ARR reasoning engine

    Implements:
    - Context-dependent layer activation
    - Multi-pass reflexive iteration
    - Convergence detection
    - Tool integration
    """

    def __init__(self, layers: Optional[List[Layer]] = None):
        """
        Initialize ARR engine

        Args:
            layers: List of Layer instances. If None, uses default set.
        """
        if layers is None:
            # Default layer set (minimal for MVP)
            layers = [
                InvestigationLayer(),
                VerificationLayer(),
                MetaLayer(),
                ModularizationLayer()  # µ-layer: Burkart tertiary modularization
            ]

        self.layers = {layer.name: layer for layer in layers}
        self.max_iterations = 5
        self.convergence_threshold = 0.1  # Max avg change magnitude for convergence

    def reason(
        self,
        input_text: str,
        context: Optional[DecisionContext] = None,
        max_iterations: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Execute ARR reasoning

        Args:
            input_text: The decision/question to reason about
            context: Optional DecisionContext (created if not provided)
            max_iterations: Override default max iterations

        Returns:
            Dict with:
                - context: Final DecisionContext
                - layer_outputs: Dict of final LayerJudgment per layer
                - iterations: Number of passes executed
                - converged: Whether convergence was achieved
                - execution_time: Total time in seconds
        """
        start_time = time.time()

        # Create or use provided context
        if context is None:
            context = DecisionContext(input=input_text)

        max_iter = max_iterations or self.max_iterations
        layer_outputs: Dict[str, LayerJudgment] = {}
        iteration = 0
        converged = False

        # Determine which layers should activate
        active_layers = [
            layer for layer in self.layers.values()
            if layer.should_activate(context)
        ]

        print(f"ARR Engine: {len(active_layers)} layers activated")

        # Multi-pass iteration
        for iteration in range(1, max_iter + 1):
            print(f"\n--- Pass {iteration} ---")

            previous_outputs = layer_outputs.copy()
            layer_outputs = {}

            # Execute each active layer
            for layer in active_layers:
                if iteration == 1:
                    # First pass: evaluate
                    judgment = layer.evaluate(context)
                else:
                    # Subsequent passes: re-evaluate
                    judgment = layer.re_evaluate(context, previous_outputs)

                layer_outputs[layer.name] = judgment

                print(f"{layer.name}-Layer: {judgment.verdict[:80]}... (conf: {judgment.confidence:.2f})")

            # Check convergence
            if iteration > 1:
                change_magnitudes = []
                for layer_name, current_judgment in layer_outputs.items():
                    if layer_name in previous_outputs:
                        prev_judgment = previous_outputs[layer_name]
                        change = current_judgment.get_change_magnitude(prev_judgment)
                        change_magnitudes.append(change)

                avg_change = sum(change_magnitudes) / len(change_magnitudes) if change_magnitudes else 1.0

                print(f"Average change: {avg_change:.3f}")

                if avg_change < self.convergence_threshold:
                    print(f"[OK] Converged after {iteration} passes")
                    converged = True
                    break

        # µ-layer post-convergence: record pattern and update crystallization state
        mu_layer = self.layers.get("µ")
        mu_state = None
        if mu_layer and isinstance(mu_layer, ModularizationLayer) and converged:
            final_confidence = (
                sum(j.confidence for j in layer_outputs.values()) / len(layer_outputs)
                if layer_outputs else 0.0
            )
            mu_state = mu_layer.post_convergence_update(final_confidence, layer_outputs)
            print(f"µ-Layer: pattern state → {mu_state.value}")

        # Apply convergence threshold override from µ-layer if present
        if "µ" in layer_outputs:
            override = layer_outputs["µ"].references.get("convergence_threshold_override")
            if override:
                self.convergence_threshold = 0.1  # reset; override was advisory

        execution_time = time.time() - start_time

        return {
            "context": context,
            "layer_outputs": layer_outputs,
            "iterations": iteration,
            "converged": converged,
            "execution_time": execution_time,
            "active_layers": [layer.name for layer in active_layers],
            "mu_pattern_state": mu_state.value if mu_state else None
        }


# =============================================================================
# Convenience Functions
# =============================================================================

def reason_with_arr(
    input_text: str,
    **kwargs
) -> Dict[str, Any]:
    """
    Convenience function to execute ARR reasoning

    Args:
        input_text: The input to reason about
        **kwargs: Passed to ARREngine.reason()

    Returns:
        ARR reasoning result
    """
    engine = ARREngine()
    return engine.reason(input_text, **kwargs)


if __name__ == "__main__":
    # Example usage
    print("ARR Engine - Example Execution\n")

    result = reason_with_arr(
        "How should we implement user authentication in the system?",
        max_iterations=3
    )

    print(f"\n{'='*60}")
    print(f"Result Summary:")
    print(f"  Iterations: {result['iterations']}")
    print(f"  Converged: {result['converged']}")
    print(f"  Execution time: {result['execution_time']:.2f}s")
    print(f"  Active layers: {result['active_layers']}")
    print(f"  Measurements: {len(result['context'].measurements)}")
    print(f"{'='*60}")
