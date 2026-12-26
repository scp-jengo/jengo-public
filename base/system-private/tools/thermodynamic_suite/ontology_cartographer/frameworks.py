"""Ontological framework definitions."""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict


class OntologicalFramework(Enum):
    """Major philosophical ontology types"""
    MATERIALIST = "materialist"                # Only physical exists
    IDEALIST = "idealist"                      # Only mental/ideas exist
    DUALIST = "dualist"                        # Mind and matter both real
    NEUTRAL_MONIST = "neutral_monist"          # Single substance, dual aspects
    PANPSYCHIST = "panpsychist"                # Consciousness fundamental
    EMERGENTIST = "emergentist"                # Properties emerge from complexity
    PRAGMATIST = "pragmatist"                  # Truth is what works
    PLURALIST = "pluralist"                    # Multiple frameworks valid


@dataclass
class OntologyMap:
    """Ontological framework mapping result"""

    primary_framework: OntologicalFramework
    framework_scores: Dict[OntologicalFramework, float]  # DF by framework
    conceptual_df: float                      # DF in conceptual space
    consistency_score: float                  # Internal consistency (0-1)
    flexibility_index: float                  # Ontological flexibility (0-1)
    confidence: float                         # Mapping confidence
    characteristics: List[str]                # Framework characteristics
    interpretation: str                       # Human-readable interpretation

    def __repr__(self) -> str:
        return f"OntologyMap(framework={self.primary_framework.value}, df={self.conceptual_df:.2f})"


def interpret_ontology(map: OntologyMap) -> str:
    """Generate interpretation for ontological framework"""

    interpretations = {
        OntologicalFramework.MATERIALIST: (
            f"MATERIALIST ontology detected. Conceptual DF: {map.conceptual_df:.2f}. "
            f"Primary commitment to physical/material explanations. "
            f"Consistency: {map.consistency_score:.2f}. "
            f"Framework shows {map.flexibility_index:.2f} flexibility."
        ),
        OntologicalFramework.IDEALIST: (
            f"IDEALIST ontology detected. Conceptual DF: {map.conceptual_df:.2f}. "
            f"Primary commitment to mental/ideal explanations. "
            f"Consistency: {map.consistency_score:.2f}."
        ),
        OntologicalFramework.DUALIST: (
            f"DUALIST ontology detected. Conceptual DF: {map.conceptual_df:.2f}. "
            f"Commits to both mental and physical realms. "
            f"Consistency: {map.consistency_score:.2f}."
        ),
        OntologicalFramework.NEUTRAL_MONIST: (
            f"NEUTRAL MONIST ontology detected. Conceptual DF: {map.conceptual_df:.2f}. "
            f"Single underlying reality with mental and physical aspects. "
            f"High conceptual sophistication."
        ),
        OntologicalFramework.PANPSYCHIST: (
            f"PANPSYCHIST ontology detected. Conceptual DF: {map.conceptual_df:.2f}. "
            f"Consciousness treated as fundamental feature of reality. "
            f"Consistency: {map.consistency_score:.2f}."
        ),
        OntologicalFramework.EMERGENTIST: (
            f"EMERGENTIST ontology detected. Conceptual DF: {map.conceptual_df:.2f}. "
            f"Properties emerge from complex organization. "
            f"Flexibility: {map.flexibility_index:.2f}."
        ),
        OntologicalFramework.PRAGMATIST: (
            f"PRAGMATIST ontology detected. Conceptual DF: {map.conceptual_df:.2f}. "
            f"High flexibility ({map.flexibility_index:.2f}). "
            f"Truth defined by practical consequences."
        ),
        OntologicalFramework.PLURALIST: (
            f"PLURALIST ontology detected. Conceptual DF: {map.conceptual_df:.2f}. "
            f"Very high flexibility ({map.flexibility_index:.2f}). "
            f"Multiple ontological frameworks considered valid."
        )
    }

    return interpretations.get(map.primary_framework, "Unknown ontological framework")
