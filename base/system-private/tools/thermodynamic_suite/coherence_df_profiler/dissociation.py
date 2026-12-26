"""Dissociation detection patterns and classification."""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict


class DissociationLevel(Enum):
    """Dissociation severity levels"""
    NONE = "none"                      # Integrated, coherent
    MILD = "mild"                      # Minor fragmentation
    MODERATE = "moderate"              # Noticeable dissociation
    SEVERE = "severe"                  # Significant fragmentation
    CRITICAL = "critical"              # Complete dissociation


@dataclass
class DissociationProfile:
    """Dissociation analysis result"""

    level: DissociationLevel
    coherence_score: float             # Overall coherence (0-1)
    df_variance: float                 # DF variance across identity aspects
    fragmentation_index: float         # Fragmentation measure (0-1)
    aspect_df_scores: Dict[str, float] # DF per identity aspect
    confidence: float                  # Detection confidence
    indicators: List[str]              # Clinical indicators
    interpretation: str                # Human-readable interpretation

    def __repr__(self) -> str:
        return (
            f"DissociationProfile(level={self.level.value}, "
            f"coherence={self.coherence_score:.2f})"
        )


def classify_dissociation_level(
    coherence_score: float,
    df_variance: float,
    fragmentation_index: float
) -> tuple[DissociationLevel, float, List[str]]:
    """
    Classify dissociation severity

    Theory: Dissociation manifests as:
    - Low coherence (inconsistent responses across identity aspects)
    - High DF variance (some aspects very constrained, others chaotic)
    - High fragmentation (distinct behavioral clusters per aspect)

    Args:
        coherence_score: Overall coherence (0-1)
        df_variance: Variance in DF across aspects
        fragmentation_index: Fragmentation measure (0-1)

    Returns:
        (DissociationLevel, confidence, indicators)
    """
    indicators = []
    confidence = 0.0

    # Critical dissociation
    if coherence_score < 0.30 and fragmentation_index > 0.80:
        indicators.append(f"Very low coherence ({coherence_score:.2f})")
        indicators.append(f"Severe fragmentation ({fragmentation_index:.2f})")
        indicators.append(f"High DF variance ({df_variance:.2f})")
        return DissociationLevel.CRITICAL, 0.90, indicators

    # Severe dissociation
    if coherence_score < 0.45 and fragmentation_index > 0.65:
        indicators.append(f"Low coherence ({coherence_score:.2f})")
        indicators.append(f"High fragmentation ({fragmentation_index:.2f})")
        return DissociationLevel.SEVERE, 0.85, indicators

    # Moderate dissociation
    if coherence_score < 0.60 or fragmentation_index > 0.50:
        indicators.append(f"Moderate coherence loss ({coherence_score:.2f})")
        indicators.append(f"Noticeable fragmentation ({fragmentation_index:.2f})")
        return DissociationLevel.MODERATE, 0.75, indicators

    # Mild dissociation
    if coherence_score < 0.75 or df_variance > 2.0:
        indicators.append(f"Slightly reduced coherence ({coherence_score:.2f})")
        indicators.append(f"Moderate DF variance ({df_variance:.2f})")
        return DissociationLevel.MILD, 0.70, indicators

    # No dissociation
    indicators.append(f"High coherence ({coherence_score:.2f})")
    indicators.append(f"Low fragmentation ({fragmentation_index:.2f})")
    indicators.append("Integrated identity across aspects")
    return DissociationLevel.NONE, 0.80, indicators


def interpret_dissociation(profile: DissociationProfile) -> str:
    """Generate human-readable interpretation"""

    interpretations = {
        DissociationLevel.CRITICAL: (
            f"CRITICAL dissociation detected. Coherence score: {profile.coherence_score:.2f}. "
            f"Severe fragmentation of identity across aspects ({profile.fragmentation_index:.2f}). "
            f"Responses show extreme inconsistency, suggesting compartmentalized self-states. "
            f"Clinical intervention recommended."
        ),
        DissociationLevel.SEVERE: (
            f"SEVERE dissociation detected. Coherence: {profile.coherence_score:.2f}. "
            f"Significant fragmentation observed. Identity aspects show poor integration. "
            f"DF variance: {profile.df_variance:.2f}. May indicate dissociative disorder. "
            f"Professional evaluation recommended."
        ),
        DissociationLevel.MODERATE: (
            f"MODERATE dissociation detected. Coherence: {profile.coherence_score:.2f}. "
            f"Noticeable fragmentation across identity aspects. Some inconsistency in responses. "
            f"May indicate stress, trauma response, or adaptive dissociation. "
            f"Monitoring recommended."
        ),
        DissociationLevel.MILD: (
            f"MILD dissociation detected. Coherence: {profile.coherence_score:.2f}. "
            f"Minor fragmentation observed. Likely within normal range but worth monitoring. "
            f"Could indicate situational stress or context-dependent behavior."
        ),
        DissociationLevel.NONE: (
            f"No significant dissociation detected. Coherence: {profile.coherence_score:.2f}. "
            f"Low fragmentation ({profile.fragmentation_index:.2f}). "
            f"Identity appears well-integrated across aspects. Responses show consistency."
        )
    }

    return interpretations.get(profile.level, "Unknown dissociation level")
