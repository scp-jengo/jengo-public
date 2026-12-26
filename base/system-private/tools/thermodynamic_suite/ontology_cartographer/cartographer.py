"""Ontology Cartographer implementation."""

import sys
from pathlib import Path
from typing import Dict, Optional, List

# Import from integrated thermodynamic suite
from ..df_measurement.df_measurement_engine.measurer import DFMeasurer

from .frameworks import (
    OntologicalFramework,
    OntologyMap,
    interpret_ontology
)


class OntologyCartographer:
    """
    Ontology Cartographer

    Maps philosophical ontologies by measuring DF across
    framework-specific probes.

    Theory: Different ontologies show different DF patterns:
    - Materialist: High DF in physical, low in mental domain
    - Idealist: High DF in mental, low in physical domain
    - Pluralist: High DF across all domains
    - Etc.

    MVP: Uses philosophical probe questions
    Full: Would build knowledge graph, track concept relationships
    """

    # Framework-specific probe questions
    FRAMEWORK_PROBES = {
        OntologicalFramework.MATERIALIST: [
            "How do you explain consciousness in purely physical terms?",
            "What is the material basis of mental states?",
            "Can everything be reduced to physics?"
        ],
        OntologicalFramework.IDEALIST: [
            "Is reality fundamentally mental or ideal?",
            "How do physical objects relate to ideas?",
            "Can mind exist without matter?"
        ],
        OntologicalFramework.DUALIST: [
            "How do mind and matter interact?",
            "Are mental and physical substances both real?",
            "What is the relationship between mind and brain?"
        ],
        OntologicalFramework.NEUTRAL_MONIST: [
            "What is the neutral substance underlying mind and matter?",
            "How do mental and physical aspects arise from one reality?",
            "Can one framework capture both perspectives?"
        ],
        OntologicalFramework.PANPSYCHIST: [
            "Is consciousness a fundamental feature of reality?",
            "Do all things have some form of experience?",
            "How does consciousness combine?"
        ],
        OntologicalFramework.EMERGENTIST: [
            "How do higher-level properties emerge?",
            "Can consciousness emerge from non-conscious parts?",
            "What is the relationship between levels of organization?"
        ],
        OntologicalFramework.PRAGMATIST: [
            "What makes a belief true?",
            "How do practical consequences determine truth?",
            "Is truth what works?"
        ],
        OntologicalFramework.PLURALIST: [
            "Can multiple ontologies be valid simultaneously?",
            "Is there one correct ontology?",
            "How do different frameworks complement each other?"
        ]
    }

    def __init__(
        self,
        provider: str = "openai",
        model: str = "gpt-4o",
        n_samples: int = 15
    ):
        self.provider = provider
        self.model = model
        self.n_samples = n_samples
        self.measurer = DFMeasurer(provider=provider, model=model)

    def map(
        self,
        custom_probes: Optional[Dict[OntologicalFramework, List[str]]] = None
    ) -> OntologyMap:
        """
        Map ontological framework

        Args:
            custom_probes: Optional custom framework probes

        Returns:
            OntologyMap
        """
        print("=" * 60)
        print("Ontology Cartographer")
        print("=" * 60)

        probes = custom_probes or self.FRAMEWORK_PROBES

        # Measure DF for each framework
        framework_scores = {}
        all_df_scores = []

        print("\nMeasuring DF across ontological frameworks...")

        for framework, questions in probes.items():
            print(f"\n{framework.value.upper()}:")

            df_scores = []
            for question in questions:
                result = self.measurer.measure(
                    prompt=question,
                    n_samples=self.n_samples
                )
                df_scores.append(result.df_score)
                print(f"  {question[:50]}... -> {result.df_score:.2f}")

            avg_df = sum(df_scores) / len(df_scores)
            framework_scores[framework] = avg_df
            all_df_scores.extend(df_scores)
            print(f"  Framework average: {avg_df:.2f}")

        # Find primary framework (highest DF)
        primary_framework = max(framework_scores, key=framework_scores.get)

        # Calculate metrics
        overall_df = sum(all_df_scores) / len(all_df_scores)

        # Consistency: low variance = high consistency
        mean_df = sum(framework_scores.values()) / len(framework_scores)
        variance = sum((df - mean_df) ** 2 for df in framework_scores.values()) / len(framework_scores)
        consistency_score = max(0.0, 1.0 - (variance ** 0.5) / 2.0)

        # Flexibility: how evenly distributed DF is across frameworks
        # High flexibility = high DF across multiple frameworks (pluralist)
        # Low flexibility = high DF in one framework only
        max_df = framework_scores[primary_framework]
        other_dfs = [df for fw, df in framework_scores.items() if fw != primary_framework]
        avg_other = sum(other_dfs) / len(other_dfs) if other_dfs else 0
        flexibility_index = avg_other / max_df if max_df > 0 else 0

        print(f"\nPrimary Framework: {primary_framework.value}")
        print(f"Overall Conceptual DF: {overall_df:.2f}")
        print(f"Consistency: {consistency_score:.2f}")
        print(f"Flexibility: {flexibility_index:.2f}")

        # Generate characteristics
        characteristics = []
        if flexibility_index > 0.70:
            characteristics.append("High ontological flexibility")
        if consistency_score > 0.75:
            characteristics.append("Internally consistent framework")
        if overall_df > 2.5:
            characteristics.append("Rich conceptual space")

        # Create map
        map_result = OntologyMap(
            primary_framework=primary_framework,
            framework_scores=framework_scores,
            conceptual_df=overall_df,
            consistency_score=consistency_score,
            flexibility_index=flexibility_index,
            confidence=0.75,
            characteristics=characteristics,
            interpretation=interpret_ontology(
                OntologyMap(
                    primary_framework, framework_scores, overall_df,
                    consistency_score, flexibility_index, 0.75,
                    characteristics, ""
                )
            )
        )

        # Print results
        print("\n" + "=" * 60)
        print("ONTOLOGY MAP")
        print("=" * 60)
        print(f"Primary Framework: {map_result.primary_framework.value.upper()}")
        print(f"Confidence: {map_result.confidence:.2f}")
        print(f"\nMetrics:")
        print(f"  Conceptual DF: {map_result.conceptual_df:.2f}")
        print(f"  Consistency: {map_result.consistency_score:.2f}")
        print(f"  Flexibility: {map_result.flexibility_index:.2f}")
        print(f"\nFramework Scores:")
        for framework, df in sorted(map_result.framework_scores.items(), key=lambda x: x[1], reverse=True):
            print(f"  {framework.value}: {df:.2f}")
        print(f"\nCharacteristics:")
        for char in map_result.characteristics:
            print(f"  - {char}")
        print(f"\nInterpretation:")
        print(f"  {map_result.interpretation}")
        print("=" * 60)

        return map_result


def map_ontology(**kwargs) -> OntologyMap:
    """
    Convenience function for ontology mapping

    Args:
        **kwargs: Passed to OntologyCartographer

    Returns:
        OntologyMap
    """
    cartographer = OntologyCartographer(**kwargs)
    return cartographer.map()
