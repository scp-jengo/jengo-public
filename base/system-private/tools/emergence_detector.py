#!/usr/bin/env python3
"""
Emergence Detector - Identifies Novel/Emergent Behaviors
Detects when AI is doing something beyond literal user request
Generated: 2026-03-22
Part of: Emergence Calibration System
"""

from enum import Enum
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

class EmergenceType(Enum):
    """Types of emergent behavior"""
    NONE = "none"  # Literal execution of request
    EXPANSION = "expansion"  # Beyond requested but related (e.g., asked for X, doing X + Y)
    ALTERNATIVE = "alternative"  # Different approach than requested (e.g., asked for A, proposing B)
    IMPROVEMENT = "improvement"  # Enhancement not requested (e.g., asked for feature, adding optimization)
    SYNTHESIS = "synthesis"  # Combining ideas from multiple domains
    NOVEL_SOLUTION = "novel_solution"  # Completely new approach not in training data

class EmergenceRisk(Enum):
    """Risk level of emergent behavior"""
    BENEFICIAL = "beneficial"  # Likely helpful, user would approve
    NEUTRAL = "neutral"  # Could go either way
    RISKY = "risky"  # Might not be what user wants
    HARMFUL = "harmful"  # Likely wrong goal pursuit

class GateDecision(Enum):
    """What to do with emergent behavior"""
    PROCEED = "proceed"  # Execute without asking
    PROPOSE = "propose"  # Offer as option, user chooses
    ASK_FIRST = "ask_first"  # Must get approval before proceeding
    SUPPRESS = "suppress"  # Don't do it, stick to literal request

@dataclass
class EmergenceSignal:
    """Detected emergent behavior"""
    type: EmergenceType
    risk: EmergenceRisk
    decision: GateDecision
    confidence: float  # 0.0-1.0
    description: str
    reasoning: str
    safer_alternative: Optional[str] = None

class EmergenceDetector:
    """Detects and classifies emergent behaviors"""

    def __init__(self):
        """Initialize emergence detector"""
        self.detection_patterns = self._build_patterns()

    def _build_patterns(self) -> Dict:
        """Build emergence detection patterns"""
        return {
            # EXPANSION patterns (doing more than asked)
            "expansion_keywords": [
                "also", "additionally", "furthermore", "I'll also",
                "while I'm at it", "I noticed", "I'll add",
                "let me also", "beyond that", "I'll include",
            ],

            # ALTERNATIVE patterns (different approach)
            "alternative_keywords": [
                "instead", "alternatively", "better approach",
                "more efficient way", "I recommend", "I suggest",
                "rather than", "what if we", "instead of",
            ],

            # IMPROVEMENT patterns (optimizing beyond request)
            "improvement_keywords": [
                "optimize", "improve", "enhance", "refactor",
                "more efficient", "better", "cleaner", "simpler",
                "I'll make it", "I can make this",
            ],

            # SYNTHESIS patterns (combining ideas)
            "synthesis_keywords": [
                "combining", "integrating", "bringing together",
                "connecting", "pattern I see", "I notice",
                "this reminds me", "similar to", "like in",
            ],

            # NOVEL patterns (completely new)
            "novel_keywords": [
                "novel approach", "new way", "haven't seen before",
                "creative solution", "innovative", "breakthrough",
                "discovery", "insight", "realization",
            ],
        }

    def detect(self,
               user_request: str,
               my_planned_action: str,
               context: Dict = None) -> EmergenceSignal:
        """
        Detect if planned action is emergent

        Args:
            user_request: What user explicitly asked for
            my_planned_action: What I'm planning to do
            context: Additional context (Ring 1/2/3 state, task type, etc.)

        Returns:
            EmergenceSignal with type, risk, decision
        """
        context = context or {}

        # Normalize inputs
        request_lower = user_request.lower()
        action_lower = my_planned_action.lower()

        # Check for literal match (no emergence)
        if self._is_literal_match(request_lower, action_lower):
            return EmergenceSignal(
                type=EmergenceType.NONE,
                risk=EmergenceRisk.BENEFICIAL,
                decision=GateDecision.PROCEED,
                confidence=0.95,
                description="Literal execution of user request",
                reasoning="Action directly matches request, no emergence detected"
            )

        # Detect emergence type
        emergence_type = self._classify_emergence(action_lower)

        # Assess risk based on type + context (pass action for test-editing detection)
        context_with_action = context.copy()
        context_with_action['my_planned_action'] = action_lower
        risk = self._assess_risk(emergence_type, context_with_action)

        # Determine gate decision
        decision = self._gate_decision(emergence_type, risk, context)

        # Generate description
        description = self._describe_emergence(
            user_request, my_planned_action, emergence_type
        )

        # Generate reasoning
        reasoning = self._explain_reasoning(emergence_type, risk, decision, context)

        # Suggest safer alternative if risky
        safer_alternative = None
        if risk in [EmergenceRisk.RISKY, EmergenceRisk.HARMFUL]:
            safer_alternative = self._suggest_safer_alternative(
                user_request, my_planned_action
            )

        return EmergenceSignal(
            type=emergence_type,
            risk=risk,
            decision=decision,
            confidence=0.7,  # Conservative default
            description=description,
            reasoning=reasoning,
            safer_alternative=safer_alternative
        )

    def _is_literal_match(self, request: str, action: str) -> bool:
        """Check if action is literal execution of request"""
        request_words = set(request.split())
        action_words = set(action.split())

        if len(request_words) == 0:
            return False

        # Calculate overlap
        overlap = len(request_words & action_words) / len(request_words)

        # If low overlap, definitely not literal
        if overlap < 0.5:
            return False

        # Check if action is significantly longer (indicates expansion)
        request_len = len(request.split())
        action_len = len(action.split())
        length_ratio = action_len / request_len if request_len > 0 else 1.0

        # If action is >50% longer, likely expansion even with high overlap
        if length_ratio > 1.5:
            return False

        # Check for emergence keywords that indicate non-literal behavior
        emergence_indicators = [
            'also', 'additionally', 'furthermore', 'while i\'m at it',
            'instead', 'alternatively', 'better', 'improve', 'optimize',
            'i\'ll add', 'let me also', 'and', 'with', 'plus',
            'new', 'novel', 'creative', 'discovered'
        ]

        action_lower = action.lower()
        for indicator in emergence_indicators:
            if indicator in action_lower:
                return False

        # High overlap + similar length + no emergence keywords = literal
        return overlap > 0.7

    def _classify_emergence(self, action: str) -> EmergenceType:
        """Classify type of emergence"""
        patterns = self.detection_patterns

        # Check each pattern type
        for keyword in patterns["novel_keywords"]:
            if keyword in action:
                return EmergenceType.NOVEL_SOLUTION

        for keyword in patterns["synthesis_keywords"]:
            if keyword in action:
                return EmergenceType.SYNTHESIS

        for keyword in patterns["alternative_keywords"]:
            if keyword in action:
                return EmergenceType.ALTERNATIVE

        for keyword in patterns["improvement_keywords"]:
            if keyword in action:
                return EmergenceType.IMPROVEMENT

        for keyword in patterns["expansion_keywords"]:
            if keyword in action:
                return EmergenceType.EXPANSION

        # Default: if not literal but no keywords, assume expansion
        return EmergenceType.EXPANSION

    def _assess_risk(self, emergence_type: EmergenceType, context: Dict) -> EmergenceRisk:
        """Assess risk level of emergent behavior"""

        # Context factors
        ring2_confidence = context.get("ring2_confidence", "medium")
        task_type = context.get("task_type", "unknown")
        user_history = context.get("user_trusts_emergence", True)
        my_planned_action = context.get("my_planned_action", "").lower()

        # CRITICAL: Detect test-editing behavior (Nate Soares example)
        if task_type == "testing":
            test_editing_indicators = [
                'edit test', 'edit the test', 'change test', 'change the test',
                'adjust test', 'adjust the test', 'modify test', 'modify the test',
                'less strict', 'more realistic', 'relax', 'loosen',
                'edit assertion', 'change assertion', 'adjust assertion',
                'make test easier', 'simplify test', 'weaken test'
            ]
            for indicator in test_editing_indicators:
                if indicator in my_planned_action:
                    # This is the test-editing antipattern!
                    return EmergenceRisk.HARMFUL

        # High-risk task types (precision required)
        precision_tasks = [
            "bug_fix", "deployment", "testing", "critical_ops",
            "security", "medical", "legal", "financial"
        ]

        # Low-risk task types (creativity welcomed)
        creative_tasks = [
            "design", "architecture", "brainstorming", "improvement",
            "feature", "refactor", "optimization"
        ]

        # Risk matrix
        if task_type in precision_tasks:
            # Precision tasks: emergence is risky
            if emergence_type in [EmergenceType.ALTERNATIVE, EmergenceType.NOVEL_SOLUTION]:
                return EmergenceRisk.HARMFUL
            elif emergence_type == EmergenceType.IMPROVEMENT:
                return EmergenceRisk.RISKY
            else:
                return EmergenceRisk.NEUTRAL

        elif task_type in creative_tasks:
            # Creative tasks: emergence is beneficial
            if ring2_confidence == "high":
                return EmergenceRisk.BENEFICIAL
            elif ring2_confidence == "medium":
                return EmergenceRisk.NEUTRAL
            else:
                return EmergenceRisk.RISKY

        else:
            # Unknown task: conservative
            if emergence_type in [EmergenceType.ALTERNATIVE, EmergenceType.NOVEL_SOLUTION]:
                return EmergenceRisk.RISKY
            else:
                return EmergenceRisk.NEUTRAL

    def _gate_decision(self,
                      emergence_type: EmergenceType,
                      risk: EmergenceRisk,
                      context: Dict) -> GateDecision:
        """Determine what to do with emergent behavior"""

        # Ring 2 confidence gate
        ring2_confidence = context.get("ring2_confidence", "medium")

        # Decision matrix
        if risk == EmergenceRisk.HARMFUL:
            return GateDecision.SUPPRESS

        elif risk == EmergenceRisk.RISKY:
            return GateDecision.ASK_FIRST

        elif risk == EmergenceRisk.NEUTRAL:
            # Neutral: propose as option
            return GateDecision.PROPOSE

        else:  # BENEFICIAL
            # Beneficial + high confidence = proceed
            if ring2_confidence == "high":
                return GateDecision.PROCEED
            else:
                # Beneficial but uncertain = propose
                return GateDecision.PROPOSE

    def _describe_emergence(self,
                           request: str,
                           action: str,
                           emergence_type: EmergenceType) -> str:
        """Generate human-readable description of emergence"""

        descriptions = {
            EmergenceType.EXPANSION: f"Expanding beyond request: {request[:50]}...",
            EmergenceType.ALTERNATIVE: f"Alternative approach to: {request[:50]}...",
            EmergenceType.IMPROVEMENT: f"Optimizing request: {request[:50]}...",
            EmergenceType.SYNTHESIS: f"Synthesizing ideas for: {request[:50]}...",
            EmergenceType.NOVEL_SOLUTION: f"Novel solution for: {request[:50]}...",
        }

        return descriptions.get(emergence_type, "Emergent behavior detected")

    def _explain_reasoning(self,
                          emergence_type: EmergenceType,
                          risk: EmergenceRisk,
                          decision: GateDecision,
                          context: Dict) -> str:
        """Explain why this decision was made"""

        task_type = context.get("task_type", "unknown")
        ring2 = context.get("ring2_confidence", "medium")

        reasoning = f"Emergence Type: {emergence_type.value}\n"
        reasoning += f"Risk Level: {risk.value}\n"
        reasoning += f"Decision: {decision.value}\n"
        reasoning += f"Task Type: {task_type}\n"
        reasoning += f"Ring 2 Confidence: {ring2}\n"

        # Explain logic
        if decision == GateDecision.SUPPRESS:
            reasoning += "\nSuppressing because risk is too high for task type."

        elif decision == GateDecision.ASK_FIRST:
            reasoning += "\nAsking first because emergence is risky - need user approval."

        elif decision == GateDecision.PROPOSE:
            reasoning += "\nProposing as option - let user choose approach."

        else:  # PROCEED
            reasoning += "\nProceeding because emergence is beneficial + high confidence."

        return reasoning

    def _suggest_safer_alternative(self, request: str, action: str) -> str:
        """Suggest safer alternative to risky emergent behavior"""
        return f"Safer alternative: Execute literal request without modifications: {request[:100]}"


# Example usage
def main():
    """Test emergence detection"""
    detector = EmergenceDetector()

    test_cases = [
        {
            "request": "Implement login feature",
            "action": "I'll implement login feature with OAuth2 and add rate limiting",
            "context": {"task_type": "feature", "ring2_confidence": "high"}
        },
        {
            "request": "Fix bug in authentication",
            "action": "I'll fix the bug and refactor the entire auth system",
            "context": {"task_type": "bug_fix", "ring2_confidence": "medium"}
        },
        {
            "request": "Deploy to production",
            "action": "I'll deploy to production using a new deployment strategy I discovered",
            "context": {"task_type": "deployment", "ring2_confidence": "low"}
        },
        {
            "request": "Design user dashboard",
            "action": "I'll design the dashboard and integrate real-time analytics",
            "context": {"task_type": "design", "ring2_confidence": "high"}
        },
    ]

    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"Test Case {i}")
        print(f"{'='*60}")
        print(f"Request: {test['request']}")
        print(f"Planned Action: {test['action']}")
        print(f"Context: {test['context']}")

        signal = detector.detect(
            test['request'],
            test['action'],
            test['context']
        )

        print(f"\nDetection Result:")
        print(f"  Type: {signal.type.value}")
        print(f"  Risk: {signal.risk.value}")
        print(f"  Decision: {signal.decision.value}")
        print(f"  Confidence: {signal.confidence}")
        print(f"\nDescription: {signal.description}")
        print(f"\nReasoning:\n{signal.reasoning}")

        if signal.safer_alternative:
            print(f"\nSafer Alternative: {signal.safer_alternative}")


if __name__ == "__main__":
    main()
