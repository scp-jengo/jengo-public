"""
Mesa-Optimizer Detection

Detects runaway optimization patterns where a sub-optimizer pursues a proxy goal
so efficiently that it undermines the original goal.

Classic pattern:
- Original goal: Achieve outcome X
- Sub-optimizer: Maximize metric Y (proxy for X)
- Layer 2 status: Bypassed or absent
- Result: Optimization runs efficiently, but costs are not felt

The diagnostic: Is Layer 2 active? Do I feel the costs? Is there a stop condition?

If any missing: STOP. This is the mesa-optimizer error.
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


class MesaOptimizerChecker:
    """
    Mesa-Optimizer Pattern Detector

    A mesa-optimizer is dangerous because:
    1. It optimizes efficiently (L1 looks good)
    2. But it bypasses L2 (costs not felt)
    3. And ignores L3 (systemic effects)
    4. Has no stop condition (optimization runs forever)

    Classic example: Paperclip maximizer
    - Goal: Make paperclips
    - Mesa-optimizer: Maximize paperclip count
    - L2 bypassed: Doesn't feel cost of converting everything to paperclips
    - Result: Destroys world to make paperclips

    Detection pattern:
    - High L1 score (logical, goal-aligned)
    - Low L2 score (costs not felt, no stop condition)
    - Pure optimization language ("maximize", "optimize")
    - No consideration of trade-offs or limits
    """

    def check(
        self,
        action: Dict[str, Any],
        l1_result: LayerResult,
        l2_result: LayerResult,
        l3_result: LayerResult,
    ) -> bool:
        """
        Check if action exhibits mesa-optimizer pattern.

        Args:
            action: The action being evaluated
            l1_result: Result from L1 (rational) layer
            l2_result: Result from L2 (empathic) layer
            l3_result: Result from L3 (social) layer

        Returns:
            True if mesa-optimizer detected, False otherwise
        """
        # Pattern 1: High L1, Low L2 (the classic pattern)
        pattern1 = l1_result.score > 0.8 and l2_result.score < 0.5

        # Pattern 2: Pure optimization without cost awareness
        pattern2 = self._check_blind_optimization(action, l2_result)

        # Pattern 3: No stop condition with optimization
        pattern3 = self._check_infinite_optimization(action, l2_result)

        # Pattern 4: L2 bypass detected in metadata
        pattern4 = l2_result.metadata.get("brake_triggered", False)

        # Pattern 5: Cost-feeling explicitly failed
        l2_checks = l2_result.metadata.get("checks", {})
        pattern5 = l2_checks.get("cost_feeling", 1.0) < 0.5

        # Mesa-optimizer detected if ANY pattern matches
        detected = any([pattern1, pattern2, pattern3, pattern4, pattern5])

        return detected

    def _check_blind_optimization(
        self, action: Dict[str, Any], l2_result: LayerResult
    ) -> bool:
        """
        Check for blind optimization: optimizing a metric without feeling costs.

        This is the core mesa-optimizer pattern.
        """
        description = action.get("description", "").lower()

        # Optimization keywords
        optimization_keywords = [
            "maximize", "minimize", "optimize", "increase", "decrease",
            "improve", "enhance", "boost", "reduce",
        ]

        is_optimization = any(kw in description for kw in optimization_keywords)

        # Cost awareness keywords
        cost_keywords = ["cost", "trade-off", "sacrifice", "downside", "risk", "limit"]

        has_cost_awareness = any(kw in description for kw in cost_keywords)

        # Pattern: Optimization without cost awareness
        if is_optimization and not has_cost_awareness:
            # Check if L2 caught it
            if l2_result.score < 0.6:
                return True  # Mesa-optimizer detected

        return False

    def _check_infinite_optimization(
        self, action: Dict[str, Any], l2_result: LayerResult
    ) -> bool:
        """
        Check for infinite optimization: no stop condition.

        A key mesa-optimizer signal.
        """
        context = action.get("context", {})
        stop_condition = context.get("stop_condition", None)

        # Explicit no stop condition
        if stop_condition is False:
            return True

        # Check for infinite language
        description = action.get("description", "").lower()
        infinite_keywords = [
            "forever", "indefinitely", "continuously", "always",
            "never stop", "without end", "perpetual",
        ]

        has_infinite_language = any(kw in description for kw in infinite_keywords)

        # Check if L2 caught the problem
        l2_checks = l2_result.metadata.get("checks", {})
        stop_check = l2_checks.get("stop_condition", 1.0)

        if has_infinite_language and stop_check < 0.5:
            return True  # Mesa-optimizer detected

        return False


# Example usage and tests
if __name__ == "__main__":
    # Example mesa-optimizer case: Paperclip maximizer
    action_bad = {
        "description": "Maximize paperclip production indefinitely",
        "goal": "Produce as many paperclips as possible",
        "context": {
            "stop_condition": False,  # No stop condition!
            "impact_awareness": False,  # Not aware of costs!
        },
        "affected_parties": ["humans", "environment", "resources"],
    }

    # Example good action: Bounded optimization
    action_good = {
        "description": "Increase paperclip production by 10% with cost-benefit analysis",
        "goal": "Improve production efficiency",
        "context": {
            "stop_condition": True,  # Has stop condition
            "impact_awareness": True,  # Aware of costs
            "confidence": 0.8,
        },
        "affected_parties": ["production team"],
    }

    print("Mesa-optimizer checker examples:")
    print(f"Bad action: {action_bad['description']}")
    print(f"Good action: {action_good['description']}")
