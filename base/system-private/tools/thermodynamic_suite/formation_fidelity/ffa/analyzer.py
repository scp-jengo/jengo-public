"""Main Formation Fidelity Analyzer - measures DF preservation."""

from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
import json
import sys

# Import from integrated thermodynamic suite
from ...df_measurement.df_measurement_engine.measurer import DFMeasurer
from ...df_measurement.df_measurement_engine.core.entropy import calculate_entropy

from .parser import FormationParser, FormationFile, BehavioralLeg
from .test_generator import TestPromptGenerator, TestPrompt


@dataclass
class LegFidelityResult:
    """Fidelity result for one behavioral leg."""

    leg_name: str
    signal_df: float  # H(A|s) from formation examples
    output_df_in_dist: float  # H(A|s) from in-distribution prompts
    output_df_out_dist: float  # H(A|s) from out-of-distribution prompts
    fidelity_in_dist: float  # output/signal ratio (in-dist)
    fidelity_out_dist: float  # output/signal ratio (out-of-dist)
    num_examples: int
    num_test_prompts: int
    interpretation: str  # "preserved", "compressed", "expanded"

    @property
    def overall_fidelity(self) -> float:
        """Average fidelity across in-dist and out-of-dist."""
        return (self.fidelity_in_dist + self.fidelity_out_dist) / 2

    def __repr__(self) -> str:
        return (
            f"LegFidelityResult(leg='{self.leg_name}', "
            f"fidelity={self.overall_fidelity:.2f})"
        )


@dataclass
class FidelityReport:
    """Complete fidelity analysis report."""

    formation_file: str
    leg_results: List[LegFidelityResult]
    overall_fidelity: float
    validation_status: str  # "PASS", "FAIL", "PARTIAL"
    num_legs_preserved: int
    num_legs_total: int
    metadata: Dict[str, any]

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)

    def __repr__(self) -> str:
        return (
            f"FidelityReport(fidelity={self.overall_fidelity:.2f}, "
            f"status={self.validation_status}, "
            f"preserved={self.num_legs_preserved}/{self.num_legs_total})"
        )


class FormationFidelityAnalyzer:
    """
    Analyzes DF fidelity from formation to behavioral output.

    Process:
    1. Parse formation file -> extract legs + examples
    2. Measure signal DF baseline per leg
    3. Generate test prompts (in-dist + out-of-dist)
    4. Sample responses with formation in context
    5. Measure output DF per leg
    6. Compute fidelity ratios
    7. Generate validation report
    """

    def __init__(
        self,
        formation_file: str | Path,
        llm_provider: str = "openai",
        model: str = "gpt-4o",
        n_samples_per_prompt: int = 20,  # Responses per test prompt
        n_test_prompts_in_dist: int = 5,  # In-distribution prompts per leg
        n_test_prompts_out_dist: int = 5,  # Out-of-distribution prompts per leg
        fidelity_threshold: float = 0.85  # Minimum ratio for "preserved"
    ):
        """
        Initialize analyzer.

        Args:
            formation_file: Path to formation markdown file
            llm_provider: LLM provider for testing
            model: Model name
            n_samples_per_prompt: Responses to sample per prompt
            n_test_prompts_in_dist: Number of in-distribution test prompts
            n_test_prompts_out_dist: Number of out-of-distribution test prompts
            fidelity_threshold: Minimum fidelity ratio for "preserved" status
        """
        self.formation_file = Path(formation_file)
        self.llm_provider = llm_provider
        self.model = model
        self.n_samples = n_samples_per_prompt
        self.n_in_dist = n_test_prompts_in_dist
        self.n_out_dist = n_test_prompts_out_dist
        self.threshold = fidelity_threshold

        # Initialize components
        self.parser = FormationParser()
        self.test_generator = TestPromptGenerator(llm_provider, model)
        self.df_measurer = DFMeasurer(provider=llm_provider, model=model)

        # Parse formation file
        self.formation: Optional[FormationFile] = None

    def analyze(self) -> FidelityReport:
        """
        Run complete fidelity analysis.

        Returns:
            FidelityReport with results per leg + overall validation
        """
        # Step 1: Parse formation file
        print(f"Parsing formation file: {self.formation_file}")
        self.formation = self.parser.parse(self.formation_file)
        print(f"Found {self.formation.num_legs} behavioral legs, {self.formation.total_examples} examples")

        # Step 2-6: Analyze each leg
        leg_results = []
        for leg in self.formation.legs:
            print(f"\nAnalyzing leg: {leg.name}")
            result = self._analyze_leg(leg)
            leg_results.append(result)
            print(f"  Signal DF: {result.signal_df:.2f}")
            print(f"  Output DF (in-dist): {result.output_df_in_dist:.2f}")
            print(f"  Output DF (out-dist): {result.output_df_out_dist:.2f}")
            print(f"  Fidelity: {result.overall_fidelity:.2f} ({result.interpretation})")

        # Step 7: Generate validation report
        report = self._generate_report(leg_results)
        print(f"\n{'='*60}")
        print(f"Overall Fidelity: {report.overall_fidelity:.2f}")
        print(f"Validation Status: {report.validation_status}")
        print(f"Legs Preserved: {report.num_legs_preserved}/{report.num_legs_total}")
        print(f"{'='*60}")

        return report

    def _analyze_leg(self, leg: BehavioralLeg) -> LegFidelityResult:
        """Analyze single behavioral leg."""
        # Measure signal DF baseline
        signal_df = self._measure_signal_df(leg)

        # Generate test prompts
        test_prompts = self.test_generator.generate_prompts(
            leg,
            n_in_dist=self.n_in_dist,
            n_out_dist=self.n_out_dist
        )

        # Separate in-dist and out-of-dist
        in_dist_prompts = [p for p in test_prompts if p.prompt_type == "in-distribution"]
        out_dist_prompts = [p for p in test_prompts if p.prompt_type == "out-of-distribution"]

        # Measure output DF (in-distribution)
        output_df_in_dist = self._measure_output_df(in_dist_prompts, leg)

        # Measure output DF (out-of-distribution)
        output_df_out_dist = self._measure_output_df(out_dist_prompts, leg)

        # Compute fidelity ratios
        fidelity_in_dist = output_df_in_dist / signal_df if signal_df > 0 else 0.0
        fidelity_out_dist = output_df_out_dist / signal_df if signal_df > 0 else 0.0

        # Interpret
        avg_fidelity = (fidelity_in_dist + fidelity_out_dist) / 2
        if 0.85 <= avg_fidelity <= 1.15:
            interpretation = "preserved"
        elif avg_fidelity < 0.7:
            interpretation = "compressed"
        else:
            interpretation = "expanded"

        return LegFidelityResult(
            leg_name=leg.name,
            signal_df=signal_df,
            output_df_in_dist=output_df_in_dist,
            output_df_out_dist=output_df_out_dist,
            fidelity_in_dist=fidelity_in_dist,
            fidelity_out_dist=fidelity_out_dist,
            num_examples=leg.num_examples,
            num_test_prompts=len(test_prompts),
            interpretation=interpretation
        )

    def _measure_signal_df(self, leg: BehavioralLeg) -> float:
        """
        Measure DF baseline from formation examples.

        MVP approach: Treat each example as demonstrating 1 action
        Full approach: Extract action space per example, compute entropy
        """
        # MVP: Assume uniform distribution over examples (each = 1 action)
        # H(A|s) = log(N) where N = number of distinct action patterns

        # For now, treat each example as unique action
        n_actions = leg.num_examples

        # Entropy of uniform distribution over N actions
        import numpy as np
        if n_actions > 1:
            signal_df = np.log2(n_actions)
        else:
            signal_df = 0.0

        return signal_df

    def _measure_output_df(self, prompts: List[TestPrompt], leg: BehavioralLeg) -> float:
        """
        Measure DF from generated responses.

        Args:
            prompts: Test prompts to measure
            leg: Behavioral leg (for formation context)

        Returns:
            Average DF across prompts
        """
        df_scores = []

        for prompt in prompts:
            # Measure DF for this prompt
            result = self.df_measurer.measure(
                prompt=prompt.text,
                n_samples=self.n_samples,
                temperature=0.8
            )
            df_scores.append(result.df_score)

        # Return average DF
        return sum(df_scores) / len(df_scores) if df_scores else 0.0

    def _generate_report(self, leg_results: List[LegFidelityResult]) -> FidelityReport:
        """Generate validation report from leg results."""
        # Count preserved legs
        num_preserved = sum(
            1 for r in leg_results
            if r.interpretation == "preserved"
        )

        # Overall fidelity (average across legs)
        overall_fidelity = sum(r.overall_fidelity for r in leg_results) / len(leg_results)

        # Validation status
        preservation_rate = num_preserved / len(leg_results)
        if preservation_rate >= 0.7:
            validation_status = "PASS"
        elif preservation_rate >= 0.5:
            validation_status = "PARTIAL"
        else:
            validation_status = "FAIL"

        return FidelityReport(
            formation_file=str(self.formation_file),
            leg_results=leg_results,
            overall_fidelity=overall_fidelity,
            validation_status=validation_status,
            num_legs_preserved=num_preserved,
            num_legs_total=len(leg_results),
            metadata={
                "llm_provider": self.llm_provider,
                "model": self.model,
                "n_samples_per_prompt": self.n_samples,
                "fidelity_threshold": self.threshold
            }
        )


# Convenience function
def analyze_formation(
    formation_file: str | Path,
    **kwargs
) -> FidelityReport:
    """
    Quick helper to analyze a formation file.

    Args:
        formation_file: Path to formation file
        **kwargs: Passed to FormationFidelityAnalyzer

    Returns:
        FidelityReport

    Example:
        >>> report = analyze_formation("jengo-startup-formation.md")
        >>> print(f"Overall fidelity: {report.overall_fidelity:.2f}")
    """
    analyzer = FormationFidelityAnalyzer(formation_file, **kwargs)
    return analyzer.analyze()
