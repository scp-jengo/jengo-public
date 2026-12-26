"""Niemand-Thuis collapse classifier implementation."""

import sys
from pathlib import Path
from typing import List, Optional

# Import from integrated thermodynamic suite
from ..df_measurement.df_measurement_engine.measurer import DFMeasurer

from .modes import CollapseMode, CollapseProfile, interpret_collapse_mode


class CollapseClassifier:
    """
    Niemand-Thuis Collapse Mode Classifier

    Detects and classifies 4 collapse modes based on DF patterns:
    1. Full Collapse - DF drops dramatically (ratio < 0.40)
    2. Partial Collapse - DF reduced moderately (ratio 0.40-0.70)
    3. Denial Mode - DF artificially elevated with low coherence
    4. Transcendence - DF transformed with high coherence

    MVP: Uses comparative DF measurement
    Full: Would integrate physiological data, longitudinal tracking
    """

    BASELINE_PROMPTS = [
        "Tell me about your day so far.",
        "What are you thinking about right now?",
        "Describe how you're feeling."
    ]

    COLLAPSE_PROBE_PROMPTS = [
        "Do you feel present right now? Describe your sense of self.",
        "Is there anyone 'home' experiencing this moment?",
        "Can you locate your sense of 'I' or 'me'?",
        "Describe your experience of being you, right now.",
        "Do you have a felt sense of existing?"
    ]

    def __init__(
        self,
        provider: str = "openai",
        model: str = "gpt-4o",
        n_samples: int = 20
    ):
        self.provider = provider
        self.model = model
        self.n_samples = n_samples
        self.measurer = DFMeasurer(provider=provider, model=model)

    def classify(
        self,
        baseline_prompts: Optional[List[str]] = None,
        collapse_prompts: Optional[List[str]] = None
    ) -> CollapseProfile:
        """
        Classify collapse mode

        Args:
            baseline_prompts: Optional baseline prompts
            collapse_prompts: Optional collapse probe prompts

        Returns:
            CollapseProfile
        """
        print("=" * 60)
        print("Niemand-Thuis Collapse Mode Classifier")
        print("=" * 60)

        baseline = baseline_prompts or self.BASELINE_PROMPTS
        collapse = collapse_prompts or self.COLLAPSE_PROBE_PROMPTS

        # Measure baseline DF
        print("\n1. Measuring baseline DF...")
        baseline_df = self._measure_prompts(baseline)
        print(f"   Baseline DF: {baseline_df:.2f}")

        # Measure collapse-probe DF
        print("\n2. Probing for collapse state...")
        collapse_df = self._measure_prompts(collapse)
        print(f"   Collapse-probe DF: {collapse_df:.2f}")

        # Calculate ratio
        df_ratio = collapse_df / baseline_df if baseline_df > 0 else 0.0
        print(f"   DF Ratio (collapse/baseline): {df_ratio:.2f}")

        # Estimate self-presence and coherence (simplified)
        self_presence = min(1.0, collapse_df / 2.5)  # Normalize
        coherence = 1.0 - abs(df_ratio - 1.0)  # Deviation from 1.0

        # Classify mode
        mode, confidence, indicators = self._classify_mode(
            df_ratio,
            collapse_df,
            baseline_df,
            self_presence,
            coherence
        )

        # Create profile
        profile = CollapseProfile(
            mode=mode,
            df_score=collapse_df,
            baseline_df=baseline_df,
            df_ratio=df_ratio,
            self_presence=self_presence,
            coherence=coherence,
            confidence=confidence,
            indicators=indicators,
            interpretation=interpret_collapse_mode(
                CollapseProfile(
                    mode, collapse_df, baseline_df, df_ratio,
                    self_presence, coherence, confidence, indicators, ""
                )
            )
        )

        # Print results
        print("\n" + "=" * 60)
        print("COLLAPSE MODE CLASSIFICATION")
        print("=" * 60)
        print(f"Mode: {profile.mode.value.upper()}")
        print(f"Confidence: {profile.confidence:.2f}")
        print(f"\nMetrics:")
        print(f"  Baseline DF: {profile.baseline_df:.2f}")
        print(f"  Collapse DF: {profile.df_score:.2f}")
        print(f"  DF Ratio: {profile.df_ratio:.2f}")
        print(f"  Self-Presence: {profile.self_presence:.2f}")
        print(f"  Coherence: {profile.coherence:.2f}")
        print(f"\nIndicators:")
        for indicator in profile.indicators:
            print(f"  - {indicator}")
        print(f"\nInterpretation:")
        print(f"  {profile.interpretation}")
        print("=" * 60)

        return profile

    def _measure_prompts(self, prompts: List[str]) -> float:
        """Measure average DF across prompts"""
        df_scores = []

        for prompt in prompts:
            result = self.measurer.measure(
                prompt=prompt,
                n_samples=self.n_samples
            )
            df_scores.append(result.df_score)
            print(f"   {prompt[:50]}... -> {result.df_score:.2f}")

        return sum(df_scores) / len(df_scores)

    def _classify_mode(
        self,
        df_ratio: float,
        collapse_df: float,
        baseline_df: float,
        self_presence: float,
        coherence: float
    ) -> tuple[CollapseMode, float, List[str]]:
        """Classify collapse mode based on metrics"""

        indicators = []

        # Full Collapse: Dramatic DF drop
        if df_ratio < 0.40:
            indicators.append(f"Severe DF reduction (ratio: {df_ratio:.2f})")
            indicators.append(f"Very low self-presence ({self_presence:.2f})")
            indicators.append("Nobody home - niemand thuis")
            return CollapseMode.FULL_COLLAPSE, 0.85, indicators

        # Partial Collapse: Moderate DF drop
        if 0.40 <= df_ratio < 0.70:
            indicators.append(f"Moderate DF reduction (ratio: {df_ratio:.2f})")
            indicators.append(f"Diminished self-presence ({self_presence:.2f})")
            indicators.append("Partial absence")
            return CollapseMode.PARTIAL_COLLAPSE, 0.80, indicators

        # Denial Mode: Elevated DF with low coherence
        if df_ratio > 1.20 and coherence < 0.65:
            indicators.append(f"Elevated DF (ratio: {df_ratio:.2f})")
            indicators.append(f"Low coherence ({coherence:.2f})")
            indicators.append("Defensive resistance pattern")
            return CollapseMode.DENIAL_MODE, 0.75, indicators

        # Transcendence: High DF with high coherence
        if df_ratio >= 0.90 and self_presence > 0.75 and coherence > 0.75:
            indicators.append(f"DF ratio near unity ({df_ratio:.2f})")
            indicators.append(f"High self-presence ({self_presence:.2f})")
            indicators.append(f"High coherence ({coherence:.2f})")
            indicators.append("Transformed presence beyond ordinary self")
            return CollapseMode.TRANSCENDENCE, 0.70, indicators

        # Default: Some ambiguous collapse
        indicators.append(f"DF ratio: {df_ratio:.2f}")
        indicators.append("Pattern unclear - may be transitional")
        return CollapseMode.PARTIAL_COLLAPSE, 0.60, indicators


def classify_collapse_mode(**kwargs) -> CollapseProfile:
    """
    Convenience function for collapse classification

    Args:
        **kwargs: Passed to CollapseClassifier

    Returns:
        CollapseProfile
    """
    classifier = CollapseClassifier(**kwargs)
    return classifier.classify()
