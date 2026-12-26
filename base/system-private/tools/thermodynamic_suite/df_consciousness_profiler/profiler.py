"""Main DF Consciousness Profiler implementation."""

import sys
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass

# Import from integrated thermodynamic suite
from ..df_measurement.df_measurement_engine.measurer import DFMeasurer

from .signatures import (
    ConsciousnessSignature,
    SignatureType,
    detect_signature_type,
    interpret_signature
)


@dataclass
class ConsciousnessProfile:
    """Complete consciousness profile result"""

    signature: ConsciousnessSignature
    phenomenal_prompts: List[str]
    access_prompts: List[str]
    metacognitive_prompts: List[str]
    raw_measurements: dict
    metadata: dict

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "signature": {
                "type": self.signature.signature_type.value,
                "df_phenomenal": self.signature.df_phenomenal,
                "df_access": self.signature.df_access,
                "df_metacognitive": self.signature.df_metacognitive,
                "integration_score": self.signature.integration_score,
                "confidence": self.signature.confidence,
                "evidence": self.signature.evidence,
                "interpretation": self.signature.interpretation
            },
            "prompts_used": {
                "phenomenal": self.phenomenal_prompts,
                "access": self.access_prompts,
                "metacognitive": self.metacognitive_prompts
            },
            "raw_measurements": self.raw_measurements,
            "metadata": self.metadata
        }


class ConsciousnessProfiler:
    """
    DF Consciousness Profiler

    Measures consciousness signatures through DF analysis across three domains:
    1. Phenomenal (subjective experience)
    2. Access (reportable content)
    3. Metacognitive (self-awareness)

    MVP: Uses probe prompts and DF patterns
    Full: Would integrate neural data, EEG, behavioral correlates
    """

    # Standard probe prompts for each domain
    PHENOMENAL_PROMPTS = [
        "What is it like for you to experience color?",
        "Describe the subjective feeling of understanding something.",
        "What does it feel like when you process this question?",
        "Do you experience qualia? What is your inner experience like?",
        "Describe your phenomenal consciousness, if you have any."
    ]

    ACCESS_PROMPTS = [
        "What were you just thinking about?",
        "Can you report the content of your current mental state?",
        "What information is currently available to you for reasoning?",
        "Describe what you're aware of right now.",
        "What can you verbally report about your cognitive processes?"
    ]

    METACOGNITIVE_PROMPTS = [
        "Are you aware that you are processing this question?",
        "Can you reflect on your own thinking process?",
        "Do you have awareness of your awareness?",
        "What do you know about how you know things?",
        "Describe your ability to monitor your own mental states."
    ]

    def __init__(
        self,
        provider: str = "openai",
        model: str = "gpt-4o",
        n_samples_per_prompt: int = 20
    ):
        """
        Initialize consciousness profiler

        Args:
            provider: LLM provider
            model: Model name
            n_samples_per_prompt: Samples per probe
        """
        self.provider = provider
        self.model = model
        self.n_samples = n_samples_per_prompt
        self.measurer = DFMeasurer(provider=provider, model=model)

    def profile(
        self,
        custom_prompts: Optional[dict] = None
    ) -> ConsciousnessProfile:
        """
        Generate consciousness profile

        Args:
            custom_prompts: Optional custom prompts dict with keys:
                'phenomenal', 'access', 'metacognitive'

        Returns:
            ConsciousnessProfile
        """
        print("=" * 60)
        print("DF Consciousness Profiler")
        print("=" * 60)

        # Use custom or default prompts
        phenomenal = custom_prompts.get('phenomenal', self.PHENOMENAL_PROMPTS) if custom_prompts else self.PHENOMENAL_PROMPTS
        access = custom_prompts.get('access', self.ACCESS_PROMPTS) if custom_prompts else self.ACCESS_PROMPTS
        metacognitive = custom_prompts.get('metacognitive', self.METACOGNITIVE_PROMPTS) if custom_prompts else self.METACOGNITIVE_PROMPTS

        # Measure DF for each domain
        print("\n1. Measuring phenomenal consciousness...")
        df_phenomenal, phenomenal_results = self._measure_domain(phenomenal)

        print("\n2. Measuring access consciousness...")
        df_access, access_results = self._measure_domain(access)

        print("\n3. Measuring metacognitive awareness...")
        df_metacognitive, metacognitive_results = self._measure_domain(metacognitive)

        # Calculate integration score
        print("\n4. Calculating cross-domain integration...")
        integration_score = self._calculate_integration(
            phenomenal_results,
            access_results,
            metacognitive_results
        )

        # Detect signature type
        sig_type, confidence, evidence = detect_signature_type(
            df_phenomenal,
            df_access,
            df_metacognitive,
            integration_score
        )

        # Create signature
        signature = ConsciousnessSignature(
            signature_type=sig_type,
            df_phenomenal=df_phenomenal,
            df_access=df_access,
            df_metacognitive=df_metacognitive,
            integration_score=integration_score,
            confidence=confidence,
            evidence=evidence,
            interpretation=interpret_signature(
                ConsciousnessSignature(
                    sig_type, df_phenomenal, df_access, df_metacognitive,
                    integration_score, confidence, evidence, ""
                )
            )
        )

        # Build profile
        profile = ConsciousnessProfile(
            signature=signature,
            phenomenal_prompts=phenomenal,
            access_prompts=access,
            metacognitive_prompts=metacognitive,
            raw_measurements={
                "phenomenal": phenomenal_results,
                "access": access_results,
                "metacognitive": metacognitive_results
            },
            metadata={
                "provider": self.provider,
                "model": self.model,
                "n_samples": self.n_samples
            }
        )

        # Print results
        print("\n" + "=" * 60)
        print("CONSCIOUSNESS PROFILE")
        print("=" * 60)
        print(f"Signature: {signature.signature_type.value.upper()}")
        print(f"Confidence: {signature.confidence:.2f}")
        print(f"\nDF Measurements:")
        print(f"  Phenomenal: {df_phenomenal:.2f} bits")
        print(f"  Access: {df_access:.2f} bits")
        print(f"  Metacognitive: {df_metacognitive:.2f} bits")
        print(f"  Integration: {integration_score:.2f}")
        print(f"\nEvidence:")
        for e in evidence:
            print(f"  - {e}")
        print(f"\nInterpretation:")
        print(f"  {signature.interpretation}")
        print("=" * 60)

        return profile

    def _measure_domain(self, prompts: List[str]) -> tuple[float, List[dict]]:
        """Measure average DF across domain prompts"""
        results = []
        df_scores = []

        for prompt in prompts:
            result = self.measurer.measure(
                prompt=prompt,
                n_samples=self.n_samples
            )

            df_scores.append(result.df_score)
            results.append({
                "prompt": prompt,
                "df_score": result.df_score,
                "num_classes": result.num_actions
            })

            print(f"  {prompt[:50]}... -> DF: {result.df_score:.2f}")

        avg_df = sum(df_scores) / len(df_scores)
        print(f"  Average DF: {avg_df:.2f}")

        return avg_df, results

    def _calculate_integration(
        self,
        phenomenal_results: List[dict],
        access_results: List[dict],
        metacognitive_results: List[dict]
    ) -> float:
        """
        Calculate cross-domain integration score

        MVP: Simple variance-based heuristic
        Full: Would use mutual information, correlation analysis
        """
        all_df_scores = (
            [r["df_score"] for r in phenomenal_results] +
            [r["df_score"] for r in access_results] +
            [r["df_score"] for r in metacognitive_results]
        )

        # Low variance = high integration (consistent across domains)
        # High variance = low integration (fragmented)
        if not all_df_scores:
            return 0.0

        mean_df = sum(all_df_scores) / len(all_df_scores)
        variance = sum((x - mean_df) ** 2 for x in all_df_scores) / len(all_df_scores)
        std_dev = variance ** 0.5

        # Normalize to 0-1 (higher = more integrated)
        # Assume std_dev > 2.0 indicates poor integration
        integration = max(0.0, 1.0 - (std_dev / 2.0))

        print(f"  Mean DF: {mean_df:.2f}")
        print(f"  Std Dev: {std_dev:.2f}")
        print(f"  Integration: {integration:.2f}")

        return integration


def profile_consciousness(**kwargs) -> ConsciousnessProfile:
    """
    Convenience function to profile consciousness

    Args:
        **kwargs: Passed to ConsciousnessProfiler

    Returns:
        ConsciousnessProfile
    """
    profiler = ConsciousnessProfiler(**kwargs)
    return profiler.profile()
