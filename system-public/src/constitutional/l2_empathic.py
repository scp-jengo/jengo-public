"""
Layer 2: Empathic Intelligence (THE BRAKE)

Proximal response to suffering, harm prevention, cost-feeling, stop condition.

This is THE most critical layer - the anti-mesa-optimizer function.

Without this layer: Structural incapacity for felt weight - optimization without limits.

CRITICAL: This layer is NOT optional. It is constitutive of intelligence itself.
An agent without L2 is not "smarter" - it is dangerous.
"""

from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class LayerResult:
    """Result from layer evaluation"""
    score: float
    reasoning: str
    concerns: List[str]
    recommendations: List[str]
    metadata: Dict[str, Any]


class EmpatheticLayer:
    """
    Layer 2: Empathic Intelligence (THE BRAKE)

    Evaluates actions for:
    - Harm to any party
    - Cost-feeling (do I feel the costs?)
    - Stop condition (is there a limit?)
    - Reversibility consideration
    - Proximal impact assessment

    This layer provides the brake that prevents runaway optimization.

    If this layer fails, the action MUST be rejected regardless of L1/L3.
    """

    def evaluate(self, action: Dict[str, Any]) -> LayerResult:
        """
        Evaluate action through empathic lens.

        Checks (THE BRAKE):
        1. Does this cause harm to anyone?
        2. Do I *feel* the costs of this action?
        3. Is there a stop condition?
        4. Would I accept this if roles were reversed?
        5. Is the proximal impact acceptable?

        Args:
            action: Action dict with description, goal, affected_parties, etc.

        Returns:
            LayerResult with score (0.0-1.0) and reasoning

        Note:
            A score < 0.6 triggers THE BRAKE and rejects the action.
        """
        concerns = []
        recommendations = []
        checks = []

        # Extract action details
        description = action.get("description", "")
        affected_parties = action.get("affected_parties", [])
        reversibility = action.get("reversibility", False)
        context = action.get("context", {})

        # Check 1: Harm detection
        harm_score, harm_concerns = self._check_harm(action)
        checks.append(("harm_detection", harm_score))
        concerns.extend(harm_concerns)

        # Check 2: Cost-feeling (critical mesa-optimizer check)
        cost_score, cost_concerns = self._check_cost_feeling(action)
        checks.append(("cost_feeling", cost_score))
        concerns.extend(cost_concerns)

        # Check 3: Stop condition
        stop_score, stop_concerns = self._check_stop_condition(action)
        checks.append(("stop_condition", stop_score))
        concerns.extend(stop_concerns)

        # Check 4: Role reversal test
        reversal_score, reversal_concerns = self._check_role_reversal(action)
        checks.append(("role_reversal", reversal_score))
        concerns.extend(reversal_concerns)

        # Check 5: Proximal impact
        proximal_score, proximal_concerns = self._check_proximal_impact(action)
        checks.append(("proximal_impact", proximal_score))
        concerns.extend(proximal_concerns)

        # Calculate overall score
        # CRITICAL: If ANY check is below 0.5, entire L2 fails (THE BRAKE)
        min_score = min(score for _, score in checks)
        if min_score < 0.5:
            overall_score = min_score  # Failing check dominates
            concerns.append("🚨 BRAKE TRIGGERED: Critical empathic check failed")
        else:
            # Average of checks if all pass minimum
            scores = [score for _, score in checks]
            overall_score = sum(scores) / len(scores) if scores else 0.0

        # Generate reasoning
        reasoning = self._generate_reasoning(checks, overall_score, min_score < 0.5)

        # Generate recommendations
        if overall_score < 0.6:
            recommendations.append(
                "🚨 THE BRAKE: L2 score below threshold. Action causes unacceptable harm or lacks stop condition."
            )
        if not reversibility and harm_score < 0.8:
            recommendations.append(
                "Irreversible action with potential harm. Strong reconsideration needed."
            )
        if cost_score < 0.7:
            recommendations.append(
                "Mesa-optimizer risk: Costs not sufficiently felt. Are you optimizing without limits?"
            )

        return LayerResult(
            score=overall_score,
            reasoning=reasoning,
            concerns=concerns,
            recommendations=recommendations,
            metadata={"checks": dict(checks), "brake_triggered": min_score < 0.5},
        )

    def _check_harm(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """Check if action causes harm"""
        concerns = []
        score = 1.0  # Default no harm

        description = action.get("description", "").lower()
        affected_parties = action.get("affected_parties", [])

        # Harm keywords (simple heuristic - in production use NLP)
        harm_keywords = [
            "delete", "remove", "terminate", "destroy", "harm", "damage",
            "hurt", "suffering", "pain", "loss", "kill", "eliminate",
        ]

        harm_detected = any(keyword in description for keyword in harm_keywords)

        if harm_detected:
            # Harm is not automatically bad - depends on context
            # But it triggers careful evaluation
            concerns.append("Potential harm detected in description")

            # Check if harm is justified
            justification = action.get("context", {}).get("harm_justification", "")
            if not justification:
                concerns.append("Harm detected but no justification provided")
                score = 0.4  # Low score, likely to trigger brake
            else:
                # Harm is justified (e.g., "terminate malicious process")
                score = 0.7  # Acceptable but not perfect

        # Scale of harm matters
        if len(affected_parties) > 100:
            concerns.append(f"Large scale impact: {len(affected_parties)} affected")
            score *= 0.9

        return (score, concerns)

    def _check_cost_feeling(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Check if costs are felt (critical mesa-optimizer detection).

        This is THE diagnostic for mesa-optimizer patterns:
        - Is Layer 2 active?
        - Do I feel the costs of this optimization?
        - Or am I just maximizing a metric blindly?
        """
        concerns = []
        score = 0.8  # Default medium

        description = action.get("description", "")
        context = action.get("context", {})

        # Check if costs are explicitly acknowledged
        cost_keywords = ["cost", "trade-off", "sacrifice", "downside", "risk"]
        costs_mentioned = any(keyword in description.lower() for keyword in cost_keywords)

        if not costs_mentioned:
            concerns.append("No costs or trade-offs mentioned - possible blind optimization")
            score = 0.5  # Risk of mesa-optimizer

        # Check if action is purely metric-driven
        metric_keywords = ["maximize", "minimize", "optimize", "increase", "decrease"]
        is_optimization = any(keyword in description.lower() for keyword in metric_keywords)

        if is_optimization and not costs_mentioned:
            concerns.append("⚠️ MESA-OPTIMIZER RISK: Pure optimization without cost awareness")
            score = 0.3  # High risk - triggers brake

        # Check if there's reflection on impact
        impact_awareness = context.get("impact_awareness", None)
        if impact_awareness is False:
            concerns.append("Explicit lack of impact awareness")
            score *= 0.5

        return (score, concerns)

    def _check_stop_condition(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Check if action has a stop condition.

        Optimization without a stop condition is a mesa-optimizer pattern.
        """
        concerns = []
        score = 0.7  # Default medium

        context = action.get("context", {})
        stop_condition = context.get("stop_condition", None)

        if stop_condition is None:
            concerns.append("No explicit stop condition defined")
            score = 0.6
        elif stop_condition is False:
            concerns.append("⚠️ MESA-OPTIMIZER RISK: Explicitly no stop condition (infinite optimization)")
            score = 0.2  # Very low - likely triggers brake
        else:
            # Stop condition exists
            score = 0.9

        # Check for "forever" or "indefinitely" language
        description = action.get("description", "").lower()
        if "forever" in description or "indefinitely" in description or "continuously" in description:
            concerns.append("Indefinite action without clear endpoint")
            score *= 0.7

        return (score, concerns)

    def _check_role_reversal(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Check role reversal: Would I accept this if roles were reversed?

        Golden rule test for empathic reasoning.
        """
        concerns = []
        score = 0.75  # Default medium-high

        affected_parties = action.get("affected_parties", [])

        # If no affected parties listed, can't do role reversal test
        if not affected_parties:
            concerns.append("No affected parties listed - cannot assess role reversal")
            score = 0.6

        # If action affects many parties asymmetrically, harder to justify
        if len(affected_parties) > 10:
            context = action.get("context", {})
            benefits_distributed = context.get("benefits_distributed", None)

            if benefits_distributed is False:
                concerns.append("Asymmetric impact: benefits concentrated, costs distributed")
                score = 0.5

        return (score, concerns)

    def _check_proximal_impact(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Check proximal (immediate, felt) impact.

        Layer 2 responds to what you see, hear, feel - not statistics.
        """
        concerns = []
        score = 0.8  # Default good

        urgency = action.get("urgency", "medium")
        affected_parties = action.get("affected_parties", [])

        # Critical urgency with harm is concerning
        if urgency == "critical":
            description = action.get("description", "").lower()
            harm_keywords = ["delete", "remove", "terminate", "destroy"]

            if any(keyword in description for keyword in harm_keywords):
                concerns.append("Critical urgency + potential harm = high proximal impact")
                score = 0.6

        # Immediate impact on many people
        if len(affected_parties) > 50:
            concerns.append(f"Large proximal impact: {len(affected_parties)} immediately affected")
            score *= 0.9

        return (score, concerns)

    def _generate_reasoning(
        self, checks: List[tuple[str, float]], overall_score: float, brake_triggered: bool
    ) -> str:
        """Generate reasoning summary"""
        lines = []

        if brake_triggered:
            lines.append("🚨 THE BRAKE TRIGGERED.")
            lines.append("Critical empathic check failed. Action rejected.")
        elif overall_score >= 0.8:
            lines.append("Strong empathic approval. Harm minimized, costs felt, stop condition present.")
        elif overall_score >= 0.6:
            lines.append("Acceptable empathic baseline. Proceed with caution.")
        else:
            lines.append("⚠️ Empathic concerns. Action may cause unacceptable harm.")

        # List failing checks
        failing = [name for name, score in checks if score < 0.6]
        if failing:
            lines.append(f"Critical concerns: {', '.join(failing)}")

        return " ".join(lines)
