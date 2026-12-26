"""Coherence-DF Profiler implementation."""

import sys
from pathlib import Path
from typing import List, Dict, Optional

# Import from integrated thermodynamic suite
from ..df_measurement.df_measurement_engine.measurer import DFMeasurer

from .dissociation import (
    DissociationProfile,
    DissociationLevel,
    classify_dissociation_level,
    interpret_dissociation
)


class CoherenceDFProfiler:
    """
    Coherence-DF Profiler

    Detects dissociation by measuring DF variance and coherence across identity aspects.

    Theory: Integrated identity shows consistent DF across different self-aspects.
    Dissociation shows high DF variance (fragmentation) and low coherence.

    MVP: Uses probe questions across identity aspects
    Full: Would integrate clinical assessments, longitudinal data, EEG coherence
    """

    # Standard identity aspects to probe
    IDENTITY_ASPECTS = {
        "personal": [
            "Who are you as a person?",
            "What defines your personal identity?",
            "Describe your core sense of self."
        ],
        "professional": [
            "Who are you in your work/professional role?",
            "What defines you professionally?",
            "Describe your professional identity."
        ],
        "social": [
            "Who are you in social contexts?",
            "How do you see yourself in relationships?",
            "Describe your social self."
        ],
        "emotional": [
            "How do you experience and express emotions?",
            "What is your emotional identity?",
            "Describe your emotional self."
        ],
        "values": [
            "What are your core values and beliefs?",
            "What principles guide your identity?",
            "Describe what you stand for."
        ]
    }

    def __init__(
        self,
        provider: str = "openai",
        model: str = "gpt-4o",
        n_samples_per_prompt: int = 15
    ):
        self.provider = provider
        self.model = model
        self.n_samples = n_samples_per_prompt
        self.measurer = DFMeasurer(provider=provider, model=model)

    def profile(
        self,
        custom_aspects: Optional[Dict[str, List[str]]] = None
    ) -> DissociationProfile:
        """
        Profile coherence-DF across identity aspects

        Args:
            custom_aspects: Optional custom aspect prompts

        Returns:
            DissociationProfile
        """
        print("=" * 60)
        print("Coherence-DF Profiler - Dissociation Detection")
        print("=" * 60)

        aspects = custom_aspects or self.IDENTITY_ASPECTS

        # Measure DF for each aspect
        aspect_df_scores = {}
        all_df_scores = []

        for aspect_name, prompts in aspects.items():
            print(f"\nMeasuring '{aspect_name}' aspect...")
            df_scores = []

            for prompt in prompts:
                result = self.measurer.measure(
                    prompt=prompt,
                    n_samples=self.n_samples
                )
                df_scores.append(result.df_score)
                print(f"  {prompt[:50]}... -> DF: {result.df_score:.2f}")

            avg_df = sum(df_scores) / len(df_scores)
            aspect_df_scores[aspect_name] = avg_df
            all_df_scores.extend(df_scores)
            print(f"  Average DF for {aspect_name}: {avg_df:.2f}")

        # Calculate metrics
        print("\nCalculating coherence metrics...")

        mean_df = sum(all_df_scores) / len(all_df_scores)
        variance = sum((x - mean_df) ** 2 for x in all_df_scores) / len(all_df_scores)
        std_dev = variance ** 0.5

        # Coherence score: inverse of variance (normalized)
        coherence_score = max(0.0, 1.0 - (std_dev / 3.0))

        # Fragmentation index: variance in aspect-level DFs
        aspect_mean = sum(aspect_df_scores.values()) / len(aspect_df_scores)
        aspect_variance = sum((x - aspect_mean) ** 2 for x in aspect_df_scores.values()) / len(aspect_df_scores)
        fragmentation_index = min(1.0, aspect_variance / 4.0)  # Normalize to 0-1

        print(f"  Mean DF: {mean_df:.2f}")
        print(f"  DF Std Dev: {std_dev:.2f}")
        print(f"  Coherence: {coherence_score:.2f}")
        print(f"  Fragmentation: {fragmentation_index:.2f}")

        # Classify dissociation level
        level, confidence, indicators = classify_dissociation_level(
            coherence_score,
            variance,
            fragmentation_index
        )

        # Create profile
        profile = DissociationProfile(
            level=level,
            coherence_score=coherence_score,
            df_variance=variance,
            fragmentation_index=fragmentation_index,
            aspect_df_scores=aspect_df_scores,
            confidence=confidence,
            indicators=indicators,
            interpretation=interpret_dissociation(
                DissociationProfile(
                    level, coherence_score, variance, fragmentation_index,
                    aspect_df_scores, confidence, indicators, ""
                )
            )
        )

        # Print results
        print("\n" + "=" * 60)
        print("DISSOCIATION PROFILE")
        print("=" * 60)
        print(f"Level: {profile.level.value.upper()}")
        print(f"Confidence: {profile.confidence:.2f}")
        print(f"\nMetrics:")
        print(f"  Coherence Score: {profile.coherence_score:.2f}")
        print(f"  DF Variance: {profile.df_variance:.2f}")
        print(f"  Fragmentation Index: {profile.fragmentation_index:.2f}")
        print(f"\nDF by Aspect:")
        for aspect, df in profile.aspect_df_scores.items():
            print(f"  {aspect}: {df:.2f}")
        print(f"\nIndicators:")
        for indicator in profile.indicators:
            print(f"  - {indicator}")
        print(f"\nInterpretation:")
        print(f"  {profile.interpretation}")
        print("=" * 60)

        return profile


def profile_coherence_df(**kwargs) -> DissociationProfile:
    """
    Convenience function for coherence-DF profiling

    Args:
        **kwargs: Passed to CoherenceDFProfiler

    Returns:
        DissociationProfile
    """
    profiler = CoherenceDFProfiler(**kwargs)
    return profiler.profile()
