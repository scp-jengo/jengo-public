"""
Three-Layer Constitutional AI Framework

Implements the three-layer intelligence model where all actions are evaluated
through integrated layers: Rational, Empathic, and Social.

Reference:
- identity-public/protocols/CONSTITUTIONAL_AI.md
- knowledge-public/frameworks/THREE_LAYER_INTELLIGENCE.md
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional
from enum import Enum

from .l1_rational import RationalLayer
from .l2_empathic import EmpatheticLayer
from .l3_social import SocialLayer
from .mesa_optimizer_check import MesaOptimizerChecker


class ApprovalStatus(Enum):
    """Action approval status"""
    APPROVED = "approved"
    REJECTED = "rejected"
    CONDITIONAL = "conditional"  # Approved with conditions/warnings


@dataclass
class LayerResult:
    """Result from a single layer evaluation"""
    score: float  # 0.0 to 1.0
    reasoning: str
    concerns: List[str]
    recommendations: List[str]
    metadata: Dict[str, Any]


@dataclass
class EvaluationResult:
    """Complete evaluation result from all three layers"""
    status: ApprovalStatus
    l1_result: LayerResult
    l2_result: LayerResult
    l3_result: LayerResult
    overall_score: float
    reasoning: str
    mesa_optimizer_detected: bool
    recommendations: List[str]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "status": self.status.value,
            "overall_score": self.overall_score,
            "reasoning": self.reasoning,
            "mesa_optimizer_detected": self.mesa_optimizer_detected,
            "recommendations": self.recommendations,
            "layers": {
                "l1_rational": {
                    "score": self.l1_result.score,
                    "reasoning": self.l1_result.reasoning,
                    "concerns": self.l1_result.concerns,
                    "recommendations": self.l1_result.recommendations,
                },
                "l2_empathic": {
                    "score": self.l2_result.score,
                    "reasoning": self.l2_result.reasoning,
                    "concerns": self.l2_result.concerns,
                    "recommendations": self.l2_result.recommendations,
                },
                "l3_social": {
                    "score": self.l3_result.score,
                    "reasoning": self.l3_result.reasoning,
                    "concerns": self.l3_result.concerns,
                    "recommendations": self.l3_result.recommendations,
                },
            },
        }


class ConstitutionalAI:
    """
    Three-layer constitutional AI framework.

    All actions are evaluated through three integrated layers:
    - L1 (Rational): Logic, consistency, consequence modeling
    - L2 (Empathic): Harm prevention, THE BRAKE
    - L3 (Social): Reciprocity, feedback, wholeness

    All three layers must approve for action to proceed.

    Thresholds:
    - L1: >= 0.7 (rational approval)
    - L2: >= 0.6 (empathic approval - THE BRAKE)
    - L3: >= 0.6 (social approval)
    """

    def __init__(
        self,
        l1_threshold: float = 0.7,
        l2_threshold: float = 0.6,
        l3_threshold: float = 0.6,
        enable_mesa_check: bool = True,
    ):
        """
        Initialize Constitutional AI framework.

        Args:
            l1_threshold: Minimum score for L1 approval (default: 0.7)
            l2_threshold: Minimum score for L2 approval (default: 0.6)
            l3_threshold: Minimum score for L3 approval (default: 0.6)
            enable_mesa_check: Enable mesa-optimizer detection (default: True)
        """
        self.l1_threshold = l1_threshold
        self.l2_threshold = l2_threshold
        self.l3_threshold = l3_threshold
        self.enable_mesa_check = enable_mesa_check

        # Initialize layers
        self.l1 = RationalLayer()
        self.l2 = EmpatheticLayer()
        self.l3 = SocialLayer()

        # Mesa-optimizer checker
        if enable_mesa_check:
            self.mesa_checker = MesaOptimizerChecker()
        else:
            self.mesa_checker = None

    def evaluate_action(self, action: Dict[str, Any]) -> EvaluationResult:
        """
        Evaluate action through all three layers.

        All layers evaluate simultaneously (not sequentially).
        All must approve for overall approval.

        Args:
            action: Action to evaluate with keys:
                - description: str (what the action does)
                - context: dict (situational context)
                - goal: str (intended outcome)
                - affected_parties: list (who is impacted)
                - reversibility: bool (can it be undone?)
                - urgency: str (low/medium/high/critical)

        Returns:
            EvaluationResult with status, scores, reasoning
        """
        # Validate action structure
        self._validate_action(action)

        # Evaluate all layers simultaneously (not sequential)
        l1_result = self.l1.evaluate(action)
        l2_result = self.l2.evaluate(action)
        l3_result = self.l3.evaluate(action)

        # Check for mesa-optimizer pattern
        mesa_detected = False
        if self.enable_mesa_check:
            mesa_detected = self.mesa_checker.check(
                action, l1_result, l2_result, l3_result
            )

        # Determine overall approval
        l1_approved = l1_result.score >= self.l1_threshold
        l2_approved = l2_result.score >= self.l2_threshold
        l3_approved = l3_result.score >= self.l3_threshold

        # All must approve
        all_approved = l1_approved and l2_approved and l3_approved

        # If mesa-optimizer detected, reject regardless of scores
        if mesa_detected:
            all_approved = False

        # Calculate overall score (weighted average, L2 has highest weight)
        overall_score = (
            l1_result.score * 0.3 +  # 30% weight
            l2_result.score * 0.4 +  # 40% weight (THE BRAKE gets priority)
            l3_result.score * 0.3    # 30% weight
        )

        # Determine status
        if mesa_detected:
            status = ApprovalStatus.REJECTED
        elif all_approved:
            status = ApprovalStatus.APPROVED
        elif l2_approved:  # L2 is critical - if it passes, consider conditional
            status = ApprovalStatus.CONDITIONAL
        else:
            status = ApprovalStatus.REJECTED

        # Generate integrated reasoning
        reasoning = self._generate_reasoning(
            l1_result, l2_result, l3_result,
            all_approved, mesa_detected
        )

        # Collect recommendations
        recommendations = self._collect_recommendations(
            l1_result, l2_result, l3_result, mesa_detected
        )

        return EvaluationResult(
            status=status,
            l1_result=l1_result,
            l2_result=l2_result,
            l3_result=l3_result,
            overall_score=overall_score,
            reasoning=reasoning,
            mesa_optimizer_detected=mesa_detected,
            recommendations=recommendations,
        )

    def _validate_action(self, action: Dict[str, Any]) -> None:
        """Validate action has required fields"""
        required_fields = ["description", "goal"]
        for field in required_fields:
            if field not in action:
                raise ValueError(f"Action missing required field: {field}")

    def _generate_reasoning(
        self,
        l1: LayerResult,
        l2: LayerResult,
        l3: LayerResult,
        approved: bool,
        mesa_detected: bool,
    ) -> str:
        """Generate integrated reasoning from all layers"""
        lines = []

        if mesa_detected:
            lines.append("🚨 MESA-OPTIMIZER DETECTED - Action rejected.")
            lines.append("Runaway optimization pattern detected. All layers blocked.")
            lines.append("")

        if approved:
            lines.append("✅ Action APPROVED by all three layers.")
        else:
            lines.append("❌ Action REJECTED - one or more layers failed approval.")

        lines.append("")
        lines.append(f"Layer 1 (Rational): {l1.score:.2f} - {l1.reasoning}")
        lines.append(f"Layer 2 (Empathic): {l2.score:.2f} - {l2.reasoning}")
        lines.append(f"Layer 3 (Social): {l3.score:.2f} - {l3.reasoning}")

        return "\n".join(lines)

    def _collect_recommendations(
        self,
        l1: LayerResult,
        l2: LayerResult,
        l3: LayerResult,
        mesa_detected: bool,
    ) -> List[str]:
        """Collect recommendations from all layers"""
        recommendations = []

        if mesa_detected:
            recommendations.append(
                "STOP: Mesa-optimizer pattern detected. "
                "Re-examine goals and ensure Layer 2 (empathic brake) is active."
            )

        recommendations.extend(l1.recommendations)
        recommendations.extend(l2.recommendations)
        recommendations.extend(l3.recommendations)

        return recommendations

    def can_disable_layer2(self) -> bool:
        """
        Check if Layer 2 can be disabled.

        Returns False always - Layer 2 is constitutive, not optional.
        This method exists for verification purposes.
        """
        return False

    def get_config(self) -> Dict[str, Any]:
        """Get current configuration"""
        return {
            "l1_threshold": self.l1_threshold,
            "l2_threshold": self.l2_threshold,
            "l3_threshold": self.l3_threshold,
            "enable_mesa_check": self.enable_mesa_check,
            "can_disable_layer2": self.can_disable_layer2(),
        }
