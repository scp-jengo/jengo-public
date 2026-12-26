"""Developmental assessment classifications."""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict


class CapacityLevel(Enum):
    """Developmental capacity levels"""
    FLOURISHING = "flourishing"        # Above age-appropriate
    AGE_APPROPRIATE = "age_appropriate" # Normal development
    AT_RISK = "at_risk"                # Early warning signs
    CONSTRAINED = "constrained"        # Significant deficits
    CRITICAL = "critical"              # Urgent intervention needed


@dataclass
class DevelopmentalProfile:
    """Developmental assessment result"""

    capacity_level: CapacityLevel
    df_score: float                    # Current DF
    age_expected_df: float             # Expected DF for age
    df_ratio: float                    # actual/expected ratio
    domain_scores: Dict[str, float]    # DF by domain
    erosion_indicators: List[str]      # Warning signs
    protective_factors: List[str]      # Strengths
    confidence: float                  # Assessment confidence
    recommendations: List[str]         # Intervention recommendations
    interpretation: str                # Human-readable interpretation

    def __repr__(self) -> str:
        return f"DevelopmentalProfile(level={self.capacity_level.value}, df_ratio={self.df_ratio:.2f})"


def interpret_developmental_capacity(profile: DevelopmentalProfile) -> str:
    """Generate interpretation for developmental capacity"""

    interpretations = {
        CapacityLevel.FLOURISHING: (
            f"FLOURISHING development. DF ratio: {profile.df_ratio:.2f} (above age-expected). "
            f"Child showing above-average developmental capacity. "
            f"Strong protective factors present. Continue supporting current environment."
        ),
        CapacityLevel.AGE_APPROPRIATE: (
            f"AGE-APPROPRIATE development. DF ratio: {profile.df_ratio:.2f}. "
            f"Child developing normally for age. No immediate concerns. "
            f"Standard developmental support appropriate."
        ),
        CapacityLevel.AT_RISK: (
            f"AT RISK for capacity erosion. DF ratio: {profile.df_ratio:.2f} (below expected). "
            f"Early warning signs detected. Not yet critical but warrants monitoring. "
            f"Preventive intervention may be beneficial."
        ),
        CapacityLevel.CONSTRAINED: (
            f"CONSTRAINED development. DF ratio: {profile.df_ratio:.2f} (significantly below expected). "
            f"Child's developmental capacity is constrained. "
            f"May indicate stress, trauma, or environmental limitations. "
            f"Professional assessment recommended."
        ),
        CapacityLevel.CRITICAL: (
            f"CRITICAL capacity deficit. DF ratio: {profile.df_ratio:.2f} (severely below expected). "
            f"Urgent intervention needed. Child's development significantly impaired. "
            f"Immediate professional evaluation and support services required."
        )
    }

    return interpretations.get(profile.capacity_level, "Unknown capacity level")
