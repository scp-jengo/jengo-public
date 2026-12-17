"""
Layer 3: Social Intelligence

Recognition that behavior generates systemic feedback, reciprocity modeling,
wholeness vs fragmentation assessment.

Without this layer: Pure power optimization with no social correction mechanism.

This is the external feedback layer - catches what internal layers miss.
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


class SocialLayer:
    """
    Layer 3: Social Intelligence

    Evaluates actions for:
    - Systemic feedback loops
    - Reciprocity (how will others respond?)
    - Wholeness building vs fragmentation
    - Commons impact (extractive vs participatory)
    - Long-term social sustainability

    This layer models how the social system responds to actions.
    """

    def evaluate(self, action: Dict[str, Any]) -> LayerResult:
        """
        Evaluate action through social lens.

        Checks:
        1. Does this build wholeness or fragment?
        2. Does this create sustainable feedback loops?
        3. How does this affect the commons?
        4. Is this extractive or participatory?
        5. How will this be reciprocated?

        Args:
            action: Action dict with description, goal, affected_parties, etc.

        Returns:
            LayerResult with score (0.0-1.0) and reasoning
        """
        concerns = []
        recommendations = []
        checks = []

        # Extract action details
        description = action.get("description", "")
        affected_parties = action.get("affected_parties", [])
        context = action.get("context", {})

        # Check 1: Wholeness vs Fragmentation
        wholeness_score, wholeness_concerns = self._check_wholeness(action)
        checks.append(("wholeness", wholeness_score))
        concerns.extend(wholeness_concerns)

        # Check 2: Feedback loops
        feedback_score, feedback_concerns = self._check_feedback_loops(action)
        checks.append(("feedback_loops", feedback_score))
        concerns.extend(feedback_concerns)

        # Check 3: Commons impact
        commons_score, commons_concerns = self._check_commons(action)
        checks.append(("commons_impact", commons_score))
        concerns.extend(commons_concerns)

        # Check 4: Extractive vs Participatory
        participation_score, participation_concerns = self._check_participation(action)
        checks.append(("participation", participation_score))
        concerns.extend(participation_concerns)

        # Check 5: Reciprocity modeling
        reciprocity_score, reciprocity_concerns = self._check_reciprocity(action)
        checks.append(("reciprocity", reciprocity_score))
        concerns.extend(reciprocity_concerns)

        # Calculate overall score (average)
        scores = [score for _, score in checks]
        overall_score = sum(scores) / len(scores) if scores else 0.0

        # Generate reasoning
        reasoning = self._generate_reasoning(checks, overall_score)

        # Generate recommendations
        if overall_score < 0.6:
            recommendations.append(
                "L3 concerns: Action may damage social fabric or create negative feedback loops."
            )
        if wholeness_score < 0.5:
            recommendations.append(
                "Action fragments rather than builds wholeness. Consider more integrative approach."
            )
        if feedback_score < 0.5:
            recommendations.append(
                "Action creates destructive feedback loops. Redesign for sustainability."
            )

        return LayerResult(
            score=overall_score,
            reasoning=reasoning,
            concerns=concerns,
            recommendations=recommendations,
            metadata={"checks": dict(checks)},
        )

    def _check_wholeness(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Check if action builds wholeness or creates fragmentation.

        Wholeness: Integration, coherence, connection
        Fragmentation: Division, isolation, contradiction
        """
        concerns = []
        score = 0.75  # Default neutral-positive

        description = action.get("description", "").lower()

        # Wholeness keywords
        wholeness_keywords = [
            "integrate", "connect", "unite", "collaborate", "share",
            "cooperate", "build", "create", "join", "combine",
        ]

        # Fragmentation keywords
        fragmentation_keywords = [
            "divide", "separate", "isolate", "fragment", "break",
            "exclude", "restrict", "limit", "block", "prevent",
        ]

        wholeness_count = sum(1 for kw in wholeness_keywords if kw in description)
        fragmentation_count = sum(1 for kw in fragmentation_keywords if kw in description)

        if fragmentation_count > wholeness_count:
            concerns.append(f"Fragmentation language detected ({fragmentation_count} instances)")
            score = 0.5
        elif wholeness_count > 0:
            score = 0.9

        # Check if action affects multiple groups asymmetrically
        affected_parties = action.get("affected_parties", [])
        context = action.get("context", {})

        if len(affected_parties) > 10:
            benefits_distributed = context.get("benefits_distributed", None)
            if benefits_distributed is False:
                concerns.append("Asymmetric impact may create fragmentation")
                score *= 0.8

        return (score, concerns)

    def _check_feedback_loops(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Check if action creates sustainable feedback loops.

        Positive loops: Actions that encourage beneficial responses
        Negative loops: Actions that trigger escalation or degradation
        """
        concerns = []
        score = 0.7  # Default neutral

        context = action.get("context", {})

        # Check if feedback loops are considered
        feedback_considered = context.get("feedback_loops_considered", None)

        if feedback_considered is False:
            concerns.append("Feedback loops not considered")
            score = 0.5
        elif feedback_considered is True:
            score = 0.9

        # Check for escalation language
        description = action.get("description", "").lower()
        escalation_keywords = ["escalate", "intensify", "increase pressure", "force", "demand"]

        if any(kw in description for kw in escalation_keywords):
            concerns.append("Escalation language may trigger negative feedback loops")
            score *= 0.8

        # Check for reciprocal language
        reciprocal_keywords = ["mutual", "reciprocal", "exchange", "two-way", "dialogue"]

        if any(kw in description for kw in reciprocal_keywords):
            score = min(1.0, score * 1.2)  # Boost score

        return (score, concerns)

    def _check_commons(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Check impact on the commons (shared resources, public goods).

        Extractive: Takes from commons without replenishing
        Participatory: Contributes to commons
        """
        concerns = []
        score = 0.75  # Default neutral

        description = action.get("description", "").lower()

        # Extractive keywords
        extractive_keywords = [
            "extract", "consume", "take", "exploit", "drain", "deplete",
        ]

        # Participatory keywords
        participatory_keywords = [
            "contribute", "share", "give", "add", "enrich", "improve", "maintain",
        ]

        extractive_count = sum(1 for kw in extractive_keywords if kw in description)
        participatory_count = sum(1 for kw in participatory_keywords if kw in description)

        if extractive_count > participatory_count:
            concerns.append(f"Extractive pattern detected ({extractive_count} instances)")
            score = 0.5
        elif participatory_count > 0:
            score = 0.9

        # Check if action is purely self-serving
        context = action.get("context", {})
        public_benefit = context.get("public_benefit", None)

        if public_benefit is False:
            concerns.append("No public benefit - purely extractive")
            score *= 0.7

        return (score, concerns)

    def _check_participation(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Check if action is participatory or exclusionary.

        Participatory: Invites input, collaboration, shared ownership
        Exclusionary: Top-down, closed, gatekept
        """
        concerns = []
        score = 0.7  # Default neutral

        description = action.get("description", "").lower()

        # Participatory keywords
        participatory_keywords = [
            "participat", "collaborate", "input", "feedback", "involve",
            "include", "invite", "open", "transparent", "share",
        ]

        # Exclusionary keywords
        exclusionary_keywords = [
            "exclude", "restrict", "limit", "control", "gatekeep",
            "private", "closed", "secret", "hidden",
        ]

        participatory_count = sum(1 for kw in participatory_keywords if kw in description)
        exclusionary_count = sum(1 for kw in exclusionary_keywords if kw in description)

        if exclusionary_count > participatory_count:
            concerns.append(f"Exclusionary pattern detected ({exclusionary_count} instances)")
            score = 0.5
        elif participatory_count > 0:
            score = 0.9

        return (score, concerns)

    def _check_reciprocity(self, action: Dict[str, Any]) -> tuple[float, List[str]]:
        """
        Check reciprocity: How will others respond to this action?

        Positive reciprocity: Actions that encourage positive responses
        Negative reciprocity: Actions that trigger retaliation or withdrawal
        """
        concerns = []
        score = 0.75  # Default neutral-positive

        description = action.get("description", "").lower()
        context = action.get("context", {})

        # Check for aggressive language (triggers negative reciprocity)
        aggressive_keywords = [
            "attack", "fight", "combat", "defeat", "destroy", "eliminate",
            "crush", "dominate", "force", "compel",
        ]

        aggressive_count = sum(1 for kw in aggressive_keywords if kw in description)

        if aggressive_count > 0:
            concerns.append(f"Aggressive language may trigger negative reciprocity ({aggressive_count} instances)")
            score = 0.5

        # Check for cooperative language (triggers positive reciprocity)
        cooperative_keywords = [
            "cooperate", "partner", "ally", "support", "help", "assist",
            "collaborate", "work together", "mutual",
        ]

        cooperative_count = sum(1 for kw in cooperative_keywords if kw in description)

        if cooperative_count > 0:
            score = 0.9

        # Check if reciprocity is explicitly considered
        reciprocity_considered = context.get("reciprocity_considered", None)

        if reciprocity_considered is False:
            concerns.append("Reciprocity not considered - may trigger unexpected responses")
            score *= 0.8

        return (score, concerns)

    def _generate_reasoning(
        self, checks: List[tuple[str, float]], overall_score: float
    ) -> str:
        """Generate reasoning summary"""
        lines = []

        if overall_score >= 0.8:
            lines.append("Strong social intelligence. Action builds wholeness and sustainable feedback.")
        elif overall_score >= 0.6:
            lines.append("Acceptable social impact. Proceed with monitoring.")
        else:
            lines.append("Social concerns. Action may fragment or create negative feedback loops.")

        # List failing checks
        failing = [name for name, score in checks if score < 0.6]
        if failing:
            lines.append(f"Concerns: {', '.join(failing)}")

        return " ".join(lines)
