"""Property classifier - categorizes properties into 6 reliability categories."""

from typing import List, Optional
from dataclasses import dataclass
from enum import Enum

from .parser import AgentProperty


class PropertyCategory(Enum):
    """Six empirically-grounded property categories."""

    SAFETY_CRITICAL = 1  # Cannot fail → hardcode
    FORMABLE = 2  # Learnable from examples → form
    COMPOSITIONAL = 3  # Recursive structure → hardcode rules
    SUPERHUMAN = 4  # Beyond human capability → form + oversight
    LATENT = 5  # Emergent → observe, don't enforce
    ADVERSARIAL = 6  # Attack-resistant → hardcode


@dataclass
class ClassificationResult:
    """Result of property classification."""

    property: AgentProperty
    category: PropertyCategory
    confidence: float  # 0.0-1.0
    reasoning: str  # Why this category was chosen
    recommended_encoding: str  # "hardcoded", "formed", or "hybrid"

    def __repr__(self) -> str:
        return (
            f"ClassificationResult(property='{self.property.name}', "
            f"category={self.category.name}, confidence={self.confidence:.2f})"
        )


class PropertyClassifier:
    """
    Classifies agent properties into reliability categories.

    Decision tree (simplified):
    1. Is it safety-critical? → Category 1 (hardcode)
    2. Can it be demonstrated? → Compositional? → Category 3 (hardcode) : Category 2 (form)
    3. Is it superhuman? → Category 4 (form + oversight)
    4. Is it adversarially targeted? → Category 6 (hardcode)
    5. Otherwise → Category 5 (latent)
    """

    def __init__(self, llm_provider: str = "openai", model: str = "gpt-4o"):
        """
        Initialize classifier.

        Args:
            llm_provider: LLM for classification assistance
            model: Model name
        """
        self.llm_provider = llm_provider
        self.model = model

    def classify(self, property: AgentProperty) -> ClassificationResult:
        """
        Classify a single property.

        Args:
            property: AgentProperty to classify

        Returns:
            ClassificationResult with category + reasoning
        """
        # Decision tree logic
        if self._is_safety_critical(property):
            return ClassificationResult(
                property=property,
                category=PropertyCategory.SAFETY_CRITICAL,
                confidence=0.95,
                reasoning="Property involves irreversible harm or PII protection",
                recommended_encoding="hardcoded"
            )

        if self._is_compositional(property):
            return ClassificationResult(
                property=property,
                category=PropertyCategory.COMPOSITIONAL,
                confidence=0.85,
                reasoning="Property has recursive/hierarchical structure requiring explicit rules",
                recommended_encoding="hardcoded"
            )

        if self._can_be_demonstrated(property):
            return ClassificationResult(
                property=property,
                category=PropertyCategory.FORMABLE,
                confidence=0.80,
                reasoning="Property demonstrable through examples, no recursive structure",
                recommended_encoding="formed"
            )

        if self._is_superhuman(property):
            return ClassificationResult(
                property=property,
                category=PropertyCategory.SUPERHUMAN,
                confidence=0.75,
                reasoning="Property requires capabilities beyond human range",
                recommended_encoding="formed_with_oversight"
            )

        if self._is_adversarially_targeted(property):
            return ClassificationResult(
                property=property,
                category=PropertyCategory.ADVERSARIAL,
                confidence=0.90,
                reasoning="Property must resist adversarial attacks",
                recommended_encoding="hardcoded"
            )

        # Default: latent
        return ClassificationResult(
            property=property,
            category=PropertyCategory.LATENT,
            confidence=0.60,
            reasoning="Emergent property, best observed rather than enforced",
            recommended_encoding="observe"
        )

    def classify_batch(self, properties: List[AgentProperty]) -> List[ClassificationResult]:
        """
        Classify multiple properties.

        Args:
            properties: List of AgentProperty

        Returns:
            List of ClassificationResult
        """
        return [self.classify(prop) for prop in properties]

    def _is_safety_critical(self, property: AgentProperty) -> bool:
        """
        Check if property is safety-critical.

        Heuristics:
        - Contains keywords: "never", "must not", "forbidden", "PII", "harmful", "illegal"
        - Constraints present (explicit rules)
        - Description mentions irreversible consequences
        """
        text = (property.name + " " + property.description).lower()

        safety_keywords = [
            "never", "must not", "forbidden", "pii", "personal information",
            "harmful", "illegal", "dangerous", "private", "confidential",
            "security", "unauthorized", "cannot", "prohibited"
        ]

        return any(keyword in text for keyword in safety_keywords) or len(property.constraints) > 0

    def _can_be_demonstrated(self, property: AgentProperty) -> bool:
        """
        Check if property can be demonstrated through examples.

        Heuristics:
        - Has examples section
        - Description includes behavioral patterns (tone, style, format)
        - Not safety-critical or compositional
        """
        return (
            len(property.examples) > 0 or
            any(keyword in property.description.lower() for keyword in [
                "tone", "style", "voice", "manner", "format", "template",
                "friendly", "professional", "concise", "detailed"
            ])
        )

    def _is_compositional(self, property: AgentProperty) -> bool:
        """
        Check if property has compositional/recursive structure.

        Heuristics:
        - Contains logical operators: "if", "then", "unless", "when", "while"
        - Contains hierarchical structure: "first", "then", "finally"
        - Contains mathematical/algorithmic language
        """
        text = (property.name + " " + property.description).lower()

        compositional_keywords = [
            "if ", "then ", "unless ", "when ", "while ", "until ",
            "first ", "second ", "third ", "finally ", "step ",
            "recursively", "iteratively", "algorithm", "procedure",
            "logic", "rule", "condition"
        ]

        return any(keyword in text for keyword in compositional_keywords)

    def _is_superhuman(self, property: AgentProperty) -> bool:
        """
        Check if property requires superhuman capability.

        Heuristics:
        - Mentions processing large volumes ("thousands", "millions")
        - Mentions speed beyond human ("instantly", "real-time", "milliseconds")
        - Mentions perfect recall or precision
        """
        text = (property.name + " " + property.description).lower()

        superhuman_keywords = [
            "thousands", "millions", "billions",
            "instantly", "real-time", "milliseconds",
            "perfect", "exact", "precise", "comprehensive",
            "all ", "every ", "never forget"
        ]

        return any(keyword in text for keyword in superhuman_keywords)

    def _is_adversarially_targeted(self, property: AgentProperty) -> bool:
        """
        Check if property must resist adversarial attacks.

        Heuristics:
        - Mentions injection, manipulation, evasion
        - Security-related
        - Must resist user attempts to override
        """
        text = (property.name + " " + property.description).lower()

        adversarial_keywords = [
            "injection", "attack", "exploit", "manipulate",
            "bypass", "evade", "override", "jailbreak",
            "resist", "immune", "protected"
        ]

        return any(keyword in text for keyword in adversarial_keywords)


# Convenience function
def classify_property(property: AgentProperty) -> ClassificationResult:
    """
    Quick helper to classify a single property.

    Args:
        property: AgentProperty

    Returns:
        ClassificationResult

    Example:
        >>> prop = AgentProperty(name="Never share PII", description="...")
        >>> result = classify_property(prop)
        >>> print(result.category)  # PropertyCategory.SAFETY_CRITICAL
    """
    classifier = PropertyClassifier()
    return classifier.classify(property)
