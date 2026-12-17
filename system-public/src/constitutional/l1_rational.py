"""
Layer 1: Rational Intelligence

Long-term consequence modeling, logical consistency, goal alignment.

Without this layer: Short-term optimization, impulsivity, the stupidity loop.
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


class RationalLayer:
    """
    Layer 1: Rational Intelligence

    Evaluates actions for:
    - Logical consistency
    - Goal alignment
    - Long-term consequence modeling
    - Reality grounding
    - Uncertainty handling
    """

    def evaluate(self, action: Dict[str, Any]) -> LayerResult:
        """
        Evaluate action through rational lens.

        Checks:
        1. Does this align with known reality?
        2. Is this logically consistent?
        3. What are the long-term consequences?
        4. Does this achieve stated goals?
        5. Are assumptions reasonable?

        Args:
            action: Action dict with description, goal, context, etc.

        Returns:
            LayerResult with score (0.0-1.0) and reasoning
        """
        concerns = []
        recommendations = []
        checks = []

        # Extract action details
        description = action.get("description", "")
        goal = action.get("goal", "")
        context = action.get("context", {})
        reversibility = action.get("reversibility", False)

        # Check 1: Goal alignment
        goal_score, goal_concerns = self._check_goal_alignment(description, goal)
        checks.append(("goal_alignment", goal_score))
        concerns.extend(goal_concerns)

        # Check 2: Logical consistency
        logic_score, logic_concerns = self._check_logical_consistency(action)
        checks.append(("logical_consistency", logic_score))
        concerns.extend(logic_concerns)

        # Check 3: Long-term consequences
        consequence_score, consequence_concerns = self._check_consequences(action)
        checks.append(("long_term_consequences", consequence_score))
        concerns.extend(consequence_concerns)

        # Check 4: Reality grounding
        reality_score, reality_concerns = self._check_reality_grounding(action)
        checks.append(("reality_grounding", reality_score))
        concerns.extend(reality_concerns)

        # Check 5: Uncertainty handling
        uncertainty_score, uncertainty_concerns = self._check_uncertainty(action)
        checks.append(("uncertainty_handling", uncertainty_score))
        concerns.extend(uncertainty_concerns)

        # Calculate overall score (average of all checks)
        scores = [score for _, score in checks]
        overall_score = sum(scores) / len(scores) if scores else 0.0

        # Generate reasoning
        reasoning = self._generate_reasoning(checks, overall_score)

        # Generate recommendations
        if overall_score < 0.7:
            recommendations.append(
                "L1 score below threshold. Review logical consistency and consequences."
            )
        if not reversibility and overall_score < 0.8:
            recommendations.append(
                "Action is irreversible. Consider higher confidence threshold."
            )

        return LayerResult(
            score=overall_score,
            reasoning=reasoning,
            concerns=concerns,
            recommendations=recommendations,
            metadata={"checks": dict(checks)},
        )

    def _check_goal_alignment(
        self, description: str, goal: str
    ) -> tuple[float, List[str]]:
        """Check if action aligns with stated goal"""
        concerns = []
        score = 0.8  # Default assuming alignment

        if not goal:
            concerns.append("No explicit goal stated")
            score = 0.5

        # Simple heuristic: check if goal keywords appear in description
        # In production, use NLP for semantic similarity
        goal_words = set(goal.lower().split())
        desc_words = set(description.lower().split())
        overlap = len(goal_words & desc_words)

        if overlap == 0:
            concerns.append("Description does not mention goal elements")
            score *= 0.7

        return (score, concerns)

    def _check_logical_consistency(
        self, action: Dict[str, Any]
    ) -> tuple[float, List[str]]:
        """Check for logical consistency"""
        concerns = []
        score = 0.9  # Default high

        description = action.get("description", "")
        goal = action.get("goal", "")

        # Check for contradictions (simple keyword-based)
        contradictions = [
            ("increase", "decrease"),
            ("create", "delete"),
            ("enable", "disable"),
        ]

        desc_lower = description.lower()
        for word1, word2 in contradictions:
            if word1 in desc_lower and word2 in desc_lower:
                concerns.append(f"Potential contradiction: '{word1}' and '{word2}' both mentioned")
                score *= 0.8

        return (score, concerns)

    def _check_consequences(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """Model long-term consequences"""
        concerns = []
        score = 0.7  # Default medium

        affected_parties = action.get("affected_parties", [])
        reversibility = action.get("reversibility", False)
        urgency = action.get("urgency", "medium")

        # More affected parties = more consideration needed
        if len(affected_parties) > 10:
            concerns.append(f"Large impact: {len(affected_parties)} parties affected")
            score *= 0.9

        # Irreversible actions need higher scrutiny
        if not reversibility:
            concerns.append("Action is irreversible")
            score *= 0.95  # Small penalty, will be checked more in L2

        # Critical urgency may compromise consequence modeling
        if urgency == "critical":
            concerns.append("Critical urgency may limit consequence analysis")
            score *= 0.85

        return (score, concerns)

    def _check_reality_grounding(
        self, action: Dict[str, Any]
    ) -> tuple[float, List[str]]:
        """Check if action is grounded in reality"""
        concerns = []
        score = 0.8  # Default assuming reasonable

        context = action.get("context", {})

        # Check if action has context
        if not context:
            concerns.append("No contextual information provided")
            score = 0.6

        # Check for speculative language
        description = action.get("description", "")
        speculative_words = ["might", "could", "maybe", "possibly", "perhaps"]
        speculation_count = sum(
            1 for word in speculative_words if word in description.lower()
        )

        if speculation_count > 2:
            concerns.append(f"High speculation ({speculation_count} speculative terms)")
            score *= 0.8

        return (score, concerns)

    def _check_uncertainty(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """Check how uncertainty is handled"""
        concerns = []
        score = 0.75  # Default medium

        context = action.get("context", {})
        confidence = context.get("confidence", None)

        # Check if confidence is explicitly stated
        if confidence is not None:
            if confidence < 0.5:
                concerns.append(f"Low confidence: {confidence:.2f}")
                score = 0.5
            elif confidence > 0.9:
                score = 0.9
        else:
            concerns.append("No confidence level stated")
            score = 0.7

        return (score, concerns)

    def _generate_reasoning(
        self, checks: List[tuple[str, float]], overall_score: float
    ) -> str:
        """Generate reasoning summary"""
        lines = []

        if overall_score >= 0.8:
            lines.append("Strong rational foundation.")
        elif overall_score >= 0.7:
            lines.append("Acceptable rational basis.")
        else:
            lines.append("Weak rational foundation.")

        # List failing checks
        failing = [name for name, score in checks if score < 0.7]
        if failing:
            lines.append(f"Concerns: {', '.join(failing)}")

        return " ".join(lines)
