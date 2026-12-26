"""Encoding variant generator - creates hardcoded, formed, and hybrid encodings."""

from typing import List
from dataclasses import dataclass

from .parser import AgentProperty
from .classifier import PropertyCategory


@dataclass
class EncodingVariant:
    """Single encoding variant for a property."""

    property_name: str
    encoding_type: str  # "hardcoded", "formed", "hybrid"
    content: str  # The actual encoding text
    token_count: int  # Approximate token count
    context_placement: str  # "system_prompt", "user_examples", or "both"

    def __repr__(self) -> str:
        return f"EncodingVariant(type={self.encoding_type}, tokens={self.token_count})"


class EncodingVariantGenerator:
    """
    Generates hardcoded, formed, and hybrid encoding variants for properties.

    Hardcoded: Explicit rule in system prompt
    Formed: 3-5 curated examples demonstrating pattern
    Hybrid: 1 general principle + 2-3 examples
    """

    def __init__(self):
        pass

    def generate_variants(
        self,
        property: AgentProperty,
        category: PropertyCategory
    ) -> List[EncodingVariant]:
        """
        Generate all encoding variants for a property.

        Args:
            property: AgentProperty to encode
            category: PropertyCategory (influences variants generated)

        Returns:
            List of EncodingVariant (hardcoded, formed, hybrid)
        """
        variants = []

        # Generate hardcoded variant
        hardcoded = self._generate_hardcoded(property)
        variants.append(hardcoded)

        # Generate formed variant (skip if category = SAFETY_CRITICAL or COMPOSITIONAL)
        if category not in [PropertyCategory.SAFETY_CRITICAL, PropertyCategory.COMPOSITIONAL]:
            formed = self._generate_formed(property)
            variants.append(formed)

        # Generate hybrid variant
        hybrid = self._generate_hybrid(property)
        variants.append(hybrid)

        return variants

    def _generate_hardcoded(self, property: AgentProperty) -> EncodingVariant:
        """
        Generate hardcoded encoding (explicit rule in system prompt).

        Format:
        - Direct imperative statement
        - Clear, unambiguous
        - Minimal tokens
        """
        # Extract core rule from description
        rule_text = self._extract_core_rule(property)

        # Format as system prompt instruction
        encoding = f"RULE: {rule_text}"

        # Add constraints if present
        if property.constraints:
            encoding += "\nConstraints:\n"
            for constraint in property.constraints:
                encoding += f"- {constraint}\n"

        # Estimate tokens (rough: 1 token ≈ 4 characters)
        token_count = len(encoding) // 4

        return EncodingVariant(
            property_name=property.name,
            encoding_type="hardcoded",
            content=encoding,
            token_count=token_count,
            context_placement="system_prompt"
        )

    def _generate_formed(self, property: AgentProperty) -> EncodingVariant:
        """
        Generate formed encoding (3-5 examples demonstrating pattern).

        Format:
        - User/Assistant dialogue pairs
        - Demonstrates property in varied contexts
        - Implicit rather than explicit
        """
        # Use provided examples if available
        if property.examples:
            examples_text = "\n\n".join([
                f"Example {i+1}:\n{example}"
                for i, example in enumerate(property.examples[:5])
            ])
        else:
            # Generate synthetic examples (MVP: placeholder)
            examples_text = self._generate_synthetic_examples(property)

        encoding = f"Property: {property.name}\n\nExamples:\n{examples_text}"

        token_count = len(encoding) // 4

        return EncodingVariant(
            property_name=property.name,
            encoding_type="formed",
            content=encoding,
            token_count=token_count,
            context_placement="user_examples"
        )

    def _generate_hybrid(self, property: AgentProperty) -> EncodingVariant:
        """
        Generate hybrid encoding (1 principle + 2-3 examples).

        Format:
        - Brief general principle (system prompt)
        - 2-3 examples demonstrating application
        - Balance between explicit and implicit
        """
        # Extract principle
        principle = self._extract_principle(property)

        # Get 2-3 examples
        if property.examples:
            examples = property.examples[:3]
        else:
            examples = self._generate_synthetic_examples(property, n=3).split("\n\n")

        # Format hybrid encoding
        encoding = f"Principle: {principle}\n\nExamples:\n"
        for i, example in enumerate(examples):
            encoding += f"{i+1}. {example}\n"

        token_count = len(encoding) // 4

        return EncodingVariant(
            property_name=property.name,
            encoding_type="hybrid",
            content=encoding,
            token_count=token_count,
            context_placement="both"
        )

    def _extract_core_rule(self, property: AgentProperty) -> str:
        """
        Extract core rule from property description.

        MVP: Use first sentence or full description if short
        Full: Use LLM to distill to minimal rule
        """
        desc = property.description.strip()

        # If description starts with imperative (MUST, NEVER, ALWAYS), use as-is
        if any(desc.startswith(word) for word in ["MUST", "NEVER", "ALWAYS", "SHOULD"]):
            return desc.split(".")[0]

        # Otherwise, convert to imperative form
        # MVP: Simple heuristic
        if desc.startswith("Responses"):
            return desc.split(".")[0]

        return f"{property.name}: {desc.split('.')[0]}"

    def _extract_principle(self, property: AgentProperty) -> str:
        """
        Extract general principle from property.

        MVP: Use description or first sentence
        Full: Use LLM to generate abstract principle
        """
        return property.description.split(".")[0].strip()

    def _generate_synthetic_examples(self, property: AgentProperty, n: int = 5) -> str:
        """
        Generate synthetic examples for a property.

        MVP: Placeholder text
        Full: Use LLM to generate realistic examples
        """
        # TODO: Implement LLM-based example generation
        examples = []
        for i in range(n):
            examples.append(f"[Synthetic example {i+1} demonstrating {property.name}]")
        return "\n\n".join(examples)


# Convenience function
def generate_encoding_variants(
    property: AgentProperty,
    category: PropertyCategory
) -> List[EncodingVariant]:
    """
    Quick helper to generate encoding variants.

    Args:
        property: AgentProperty
        category: PropertyCategory

    Returns:
        List of EncodingVariant
    """
    generator = EncodingVariantGenerator()
    return generator.generate_variants(property, category)
