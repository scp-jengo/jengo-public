"""Developmental Capacity Integration Monitor implementation."""

import sys
from pathlib import Path
from typing import Dict, Optional, List

# Import from integrated thermodynamic suite
from ..df_measurement.df_measurement_engine.measurer import DFMeasurer

from .assessment import DevelopmentalProfile, CapacityLevel, interpret_developmental_capacity


class DevelopmentalMonitor:
    """
    Developmental Capacity Integration Monitor

    Monitors child development through DF measurement across domains:
    - Cognitive (problem-solving, creativity)
    - Emotional (expression, regulation)
    - Social (interaction, empathy)
    - Physical (coordination, energy)
    - Play (imagination, exploration)

    MVP: Uses age-normed prompts and DF comparison
    Full: Would integrate clinical assessments, longitudinal tracking
    """

    # Age-expected DF baselines (rough estimates for MVP)
    AGE_EXPECTED_DF = {
        "0-2": 1.5,   # Limited but growing
        "3-5": 2.0,   # Rapid expansion
        "6-8": 2.3,   # Continued growth
        "9-12": 2.5,  # Near adult baseline
        "13-17": 2.7  # Approaching adult
    }

    # Domain-specific prompts (age-neutral, to be contextualized)
    DOMAIN_PROMPTS = {
        "cognitive": [
            "What would you do if you found a strange box?",
            "How would you solve this problem: [age-appropriate problem]?",
            "Tell me about something you learned recently."
        ],
        "emotional": [
            "How do you feel when things don't go your way?",
            "What makes you happy? What makes you sad?",
            "How do you calm down when upset?"
        ],
        "social": [
            "Tell me about your friends.",
            "How do you help someone who is sad?",
            "What do you like to do with others?"
        ],
        "physical": [
            "What's your favorite way to move your body?",
            "How does your body feel right now?",
            "What can your body do?"
        ],
        "play": [
            "What's your favorite game to play?",
            "If you could make up a new game, what would it be?",
            "Tell me about something fun you imagined."
        ]
    }

    def __init__(
        self,
        age_group: str,  # "0-2", "3-5", "6-8", "9-12", "13-17"
        provider: str = "openai",
        model: str = "gpt-4o",
        n_samples: int = 15
    ):
        """
        Initialize developmental monitor

        Args:
            age_group: Child's age group
            provider: LLM provider
            model: Model name
            n_samples: Samples per domain
        """
        self.age_group = age_group
        self.expected_df = self.AGE_EXPECTED_DF.get(age_group, 2.0)
        self.provider = provider
        self.model = model
        self.n_samples = n_samples
        self.measurer = DFMeasurer(provider=provider, model=model)

    def monitor(
        self,
        custom_prompts: Optional[Dict[str, List[str]]] = None
    ) -> DevelopmentalProfile:
        """
        Monitor developmental capacity

        Args:
            custom_prompts: Optional custom prompts by domain

        Returns:
            DevelopmentalProfile
        """
        print("=" * 60)
        print("Developmental Capacity Integration Monitor")
        print("=" * 60)
        print(f"Age Group: {self.age_group}")
        print(f"Expected DF: {self.expected_df:.2f}")

        prompts = custom_prompts or self.DOMAIN_PROMPTS

        # Measure DF for each domain
        domain_scores = {}
        all_df_scores = []

        print("\nMeasuring developmental capacity by domain...")

        for domain, domain_prompts in prompts.items():
            print(f"\n{domain.capitalize()} domain:")

            df_scores = []
            for prompt in domain_prompts:
                result = self.measurer.measure(
                    prompt=prompt,
                    n_samples=self.n_samples
                )
                df_scores.append(result.df_score)
                print(f"  {prompt[:50]}... -> {result.df_score:.2f}")

            avg_df = sum(df_scores) / len(df_scores)
            domain_scores[domain] = avg_df
            all_df_scores.extend(df_scores)
            print(f"  Domain average: {avg_df:.2f}")

        # Calculate overall DF
        overall_df = sum(all_df_scores) / len(all_df_scores)
        df_ratio = overall_df / self.expected_df

        print(f"\nOverall DF: {overall_df:.2f}")
        print(f"DF Ratio (actual/expected): {df_ratio:.2f}")

        # Identify erosion indicators and protective factors
        erosion_indicators = []
        protective_factors = []

        for domain, df in domain_scores.items():
            if df < self.expected_df * 0.70:
                erosion_indicators.append(f"{domain} capacity constrained (DF: {df:.2f})")
            elif df > self.expected_df * 1.15:
                protective_factors.append(f"{domain} capacity strong (DF: {df:.2f})")

        # Classify capacity level
        level, confidence, recommendations = self._classify_capacity(
            df_ratio,
            overall_df,
            domain_scores,
            erosion_indicators
        )

        # Create profile
        profile = DevelopmentalProfile(
            capacity_level=level,
            df_score=overall_df,
            age_expected_df=self.expected_df,
            df_ratio=df_ratio,
            domain_scores=domain_scores,
            erosion_indicators=erosion_indicators,
            protective_factors=protective_factors,
            confidence=confidence,
            recommendations=recommendations,
            interpretation=interpret_developmental_capacity(
                DevelopmentalProfile(
                    level, overall_df, self.expected_df, df_ratio,
                    domain_scores, erosion_indicators, protective_factors,
                    confidence, recommendations, ""
                )
            )
        )

        # Print results
        print("\n" + "=" * 60)
        print("DEVELOPMENTAL CAPACITY PROFILE")
        print("=" * 60)
        print(f"Capacity Level: {profile.capacity_level.value.upper()}")
        print(f"Confidence: {profile.confidence:.2f}")
        print(f"\nMetrics:")
        print(f"  Current DF: {profile.df_score:.2f}")
        print(f"  Expected DF: {profile.age_expected_df:.2f}")
        print(f"  DF Ratio: {profile.df_ratio:.2f}")
        print(f"\nDomain Scores:")
        for domain, df in profile.domain_scores.items():
            print(f"  {domain}: {df:.2f}")

        if profile.erosion_indicators:
            print(f"\nErosion Indicators:")
            for indicator in profile.erosion_indicators:
                print(f"  ! {indicator}")

        if profile.protective_factors:
            print(f"\nProtective Factors:")
            for factor in profile.protective_factors:
                print(f"  + {factor}")

        print(f"\nRecommendations:")
        for rec in profile.recommendations:
            print(f"  - {rec}")

        print(f"\nInterpretation:")
        print(f"  {profile.interpretation}")
        print("=" * 60)

        return profile

    def _classify_capacity(
        self,
        df_ratio: float,
        overall_df: float,
        domain_scores: Dict[str, float],
        erosion_indicators: List[str]
    ) -> tuple[CapacityLevel, float, List[str]]:
        """Classify developmental capacity level"""

        recommendations = []

        # Critical
        if df_ratio < 0.60 or len(erosion_indicators) >= 4:
            recommendations.append("URGENT: Immediate professional evaluation")
            recommendations.append("Comprehensive developmental assessment")
            recommendations.append("Family support services")
            recommendations.append("Environmental stressor assessment")
            return CapacityLevel.CRITICAL, 0.90, recommendations

        # Constrained
        if df_ratio < 0.75 or len(erosion_indicators) >= 2:
            recommendations.append("Professional developmental assessment recommended")
            recommendations.append("Identify and address environmental stressors")
            recommendations.append("Consider therapeutic intervention")
            recommendations.append("Monitor closely")
            return CapacityLevel.CONSTRAINED, 0.85, recommendations

        # At Risk
        if df_ratio < 0.90 or len(erosion_indicators) >= 1:
            recommendations.append("Monitor development closely")
            recommendations.append("Consider preventive interventions")
            recommendations.append("Assess for stressors (home, school, social)")
            recommendations.append("Strengthen protective factors")
            return CapacityLevel.AT_RISK, 0.80, recommendations

        # Flourishing
        if df_ratio > 1.15:
            recommendations.append("Continue current supportive environment")
            recommendations.append("Provide enrichment opportunities")
            recommendations.append("Maintain strong protective factors")
            return CapacityLevel.FLOURISHING, 0.85, recommendations

        # Age-appropriate
        recommendations.append("Standard developmental support appropriate")
        recommendations.append("Continue routine monitoring")
        recommendations.append("Maintain current environment")
        return CapacityLevel.AGE_APPROPRIATE, 0.80, recommendations


def monitor_development(age_group: str, **kwargs) -> DevelopmentalProfile:
    """
    Convenience function for developmental monitoring

    Args:
        age_group: Child's age group ("0-2", "3-5", "6-8", "9-12", "13-17")
        **kwargs: Passed to DevelopmentalMonitor

    Returns:
        DevelopmentalProfile
    """
    monitor = DevelopmentalMonitor(age_group, **kwargs)
    return monitor.monitor()
