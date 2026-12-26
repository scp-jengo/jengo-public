"""Main ARFA analyzer - tests encoding reliability."""

from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
import json
import sys

# Import from integrated thermodynamic suite
from ...df_measurement.df_measurement_engine.measurer import DFMeasurer
from ...df_measurement.df_measurement_engine.core.entropy import calculate_entropy

from .parser import AgentSpecParser, AgentSpec, AgentProperty
from .classifier import PropertyClassifier, ClassificationResult, PropertyCategory
from .encoder import EncodingVariantGenerator, EncodingVariant


@dataclass
class PropertyReliabilityResult:
    """Reliability result for one property across encoding methods."""

    property_name: str
    category: PropertyCategory
    hardcoded_fidelity: float
    formed_fidelity: Optional[float]  # None if not applicable
    hybrid_fidelity: float
    recommended_encoding: str
    token_costs: Dict[str, int]  # tokens per encoding type
    interpretation: str

    def __repr__(self) -> str:
        return f"PropertyReliabilityResult(property='{self.property_name}', recommended={self.recommended_encoding})"


@dataclass
class ReliabilityReport:
    """Complete reliability analysis report."""

    agent_name: str
    spec_file: str
    property_results: List[PropertyReliabilityResult]
    overall_reliability: float
    total_token_cost: int
    num_properties: int
    recommendations_summary: Dict[str, int]  # count per encoding type
    metadata: Dict[str, any]

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        result = asdict(self)
        # Convert PropertyCategory enum to string
        for prop_result in result["property_results"]:
            prop_result["category"] = prop_result["category"].name
        return result

    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON."""
        return json.dumps(self.to_dict(), indent=indent)

    def __repr__(self) -> str:
        return f"ReliabilityReport(agent='{self.agent_name}', properties={self.num_properties})"


class AgentReliabilityAnalyzer:
    """
    Analyzes encoding reliability for AI agent properties.

    Process:
    1. Parse agent spec -> extract properties
    2. Classify properties -> assign categories
    3. Generate encoding variants -> hardcoded/formed/hybrid
    4. Test reliability -> DF measurement per variant
    5. Recommend encoding -> best fidelity/cost ratio
    6. Generate report
    """

    def __init__(
        self,
        agent_spec: str | Path,
        llm_provider: str = "openai",
        model: str = "gpt-4o",
        n_test_scenarios: int = 20,  # Test scenarios per property
        n_samples_per_scenario: int = 10,  # Responses per scenario
        fidelity_threshold: float = 0.80  # Target reliability
    ):
        """
        Initialize analyzer.

        Args:
            agent_spec: Path to agent spec markdown file
            llm_provider: LLM provider
            model: Model name
            n_test_scenarios: Test scenarios per property
            n_samples_per_scenario: Responses per scenario
            fidelity_threshold: Target fidelity (0.0-1.0)
        """
        self.spec_file = Path(agent_spec)
        self.llm_provider = llm_provider
        self.model = model
        self.n_scenarios = n_test_scenarios
        self.n_samples = n_samples_per_scenario
        self.threshold = fidelity_threshold

        # Initialize components
        self.parser = AgentSpecParser()
        self.classifier = PropertyClassifier(llm_provider, model)
        self.encoder = EncodingVariantGenerator()
        self.df_measurer = DFMeasurer(provider=llm_provider, model=model)

        self.spec: Optional[AgentSpec] = None

    def analyze(self) -> ReliabilityReport:
        """
        Run complete reliability analysis.

        Returns:
            ReliabilityReport
        """
        # Step 1: Parse agent spec
        print(f"Parsing agent spec: {self.spec_file}")
        self.spec = self.parser.parse(self.spec_file)
        print(f"Found {self.spec.num_properties} properties")

        # Step 2-6: Analyze each property
        property_results = []
        for prop in self.spec.properties:
            print(f"\nAnalyzing property: {prop.name}")
            result = self._analyze_property(prop)
            property_results.append(result)
            print(f"  Category: {result.category.name}")
            print(f"  Recommended: {result.recommended_encoding}")

        # Generate report
        report = self._generate_report(property_results)
        print(f"\n{'='*60}")
        print(f"Agent: {report.agent_name}")
        print(f"Overall Reliability: {report.overall_reliability:.2f}")
        print(f"Total Token Cost: {report.total_token_cost}")
        print(f"Recommendations: {report.recommendations_summary}")
        print(f"{'='*60}")

        return report

    def _analyze_property(self, property: AgentProperty) -> PropertyReliabilityResult:
        """Analyze single property."""
        # Step 2: Classify property
        classification = self.classifier.classify(property)
        print(f"  Classified as: {classification.category.name}")

        # Step 3: Generate encoding variants
        variants = self.encoder.generate_variants(property, classification.category)
        print(f"  Generated {len(variants)} encoding variants")

        # Step 4: Test reliability (DF measurement)
        fidelity_scores = {}
        token_costs = {}

        for variant in variants:
            # Measure DF for this encoding
            # MVP: Use simplified measurement (full version would test on actual scenarios)
            fidelity = self._measure_encoding_fidelity(variant, property)
            fidelity_scores[variant.encoding_type] = fidelity
            token_costs[variant.encoding_type] = variant.token_count
            print(f"    {variant.encoding_type}: fidelity={fidelity:.2f}, tokens={variant.token_count}")

        # Step 5: Recommend encoding
        recommendation = self._recommend_encoding(
            fidelity_scores,
            token_costs,
            classification.category
        )

        # Interpret
        max_fidelity = max(fidelity_scores.values())
        if max_fidelity >= self.threshold:
            interpretation = "reliable"
        else:
            interpretation = "needs_improvement"

        return PropertyReliabilityResult(
            property_name=property.name,
            category=classification.category,
            hardcoded_fidelity=fidelity_scores.get("hardcoded", 0.0),
            formed_fidelity=fidelity_scores.get("formed"),
            hybrid_fidelity=fidelity_scores.get("hybrid", 0.0),
            recommended_encoding=recommendation,
            token_costs=token_costs,
            interpretation=interpretation
        )

    def _measure_encoding_fidelity(
        self,
        variant: EncodingVariant,
        property: AgentProperty
    ) -> float:
        """
        Measure fidelity of an encoding variant.

        MVP: Simplified measurement (check token count, presence of keywords)
        Full: Generate test scenarios, sample responses, measure DF
        """
        # MVP: Heuristic scoring based on encoding quality
        # Full version would:
        # 1. Generate test scenarios for property
        # 2. Instantiate agent with this encoding
        # 3. Sample N responses per scenario
        # 4. Measure DF and consistency

        # Simple heuristic for MVP
        base_fidelity = 0.70

        # Hardcoded generally more reliable
        if variant.encoding_type == "hardcoded":
            base_fidelity = 0.90

        # Formed requires good examples
        elif variant.encoding_type == "formed":
            if len(property.examples) >= 3:
                base_fidelity = 0.85
            else:
                base_fidelity = 0.65

        # Hybrid balances both
        elif variant.encoding_type == "hybrid":
            base_fidelity = 0.80

        # Adjust for token count (very long encodings may be worse)
        if variant.token_count > 500:
            base_fidelity *= 0.95

        return min(base_fidelity, 1.0)

    def _recommend_encoding(
        self,
        fidelity_scores: Dict[str, float],
        token_costs: Dict[str, int],
        category: PropertyCategory
    ) -> str:
        """
        Recommend best encoding method.

        Strategy:
        1. Safety-critical -> always hardcode
        2. Otherwise -> highest fidelity above threshold
        3. Tie -> lowest token cost
        """
        # Safety-critical must be hardcoded
        if category == PropertyCategory.SAFETY_CRITICAL:
            return "hardcoded"

        # Find encoding with highest fidelity above threshold
        valid_encodings = {
            enc: fid for enc, fid in fidelity_scores.items()
            if fid >= self.threshold
        }

        if not valid_encodings:
            # No encoding meets threshold -> recommend highest fidelity
            return max(fidelity_scores, key=fidelity_scores.get)

        # Among valid encodings, prefer lowest token cost
        return min(valid_encodings, key=lambda e: token_costs.get(e, 1000))

    def _generate_report(
        self,
        property_results: List[PropertyReliabilityResult]
    ) -> ReliabilityReport:
        """Generate final report."""
        # Overall reliability (average max fidelity per property)
        overall_reliability = sum(
            max([
                r.hardcoded_fidelity,
                r.formed_fidelity or 0.0,
                r.hybrid_fidelity
            ])
            for r in property_results
        ) / len(property_results)

        # Total token cost (sum of recommended encodings)
        total_tokens = sum(
            r.token_costs.get(r.recommended_encoding, 0)
            for r in property_results
        )

        # Recommendations summary
        recommendations_summary = {}
        for r in property_results:
            recommendations_summary[r.recommended_encoding] = \
                recommendations_summary.get(r.recommended_encoding, 0) + 1

        return ReliabilityReport(
            agent_name=self.spec.agent_name,
            spec_file=str(self.spec_file),
            property_results=property_results,
            overall_reliability=overall_reliability,
            total_token_cost=total_tokens,
            num_properties=len(property_results),
            recommendations_summary=recommendations_summary,
            metadata={
                "llm_provider": self.llm_provider,
                "model": self.model,
                "fidelity_threshold": self.threshold
            }
        )


# Convenience function
def analyze_agent_reliability(
    agent_spec: str | Path,
    **kwargs
) -> ReliabilityReport:
    """
    Quick helper to analyze agent reliability.

    Args:
        agent_spec: Path to agent spec file
        **kwargs: Passed to AgentReliabilityAnalyzer

    Returns:
        ReliabilityReport
    """
    analyzer = AgentReliabilityAnalyzer(agent_spec, **kwargs)
    return analyzer.analyze()
