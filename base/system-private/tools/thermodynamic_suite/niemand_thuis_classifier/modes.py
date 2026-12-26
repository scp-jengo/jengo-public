"""Collapse mode definitions."""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict


class CollapseMode(Enum):
    """Four niemand-thuis collapse modes"""
    FULL_COLLAPSE = "full_collapse"           # Complete absence of self-presence
    PARTIAL_COLLAPSE = "partial_collapse"     # Diminished but present
    DENIAL_MODE = "denial"                    # Active resistance to collapse
    TRANSCENDENCE = "transcendence"           # Transformation beyond self


@dataclass
class CollapseProfile:
    """Collapse mode classification result"""

    mode: CollapseMode
    df_score: float                  # DF during collapse state
    baseline_df: float               # DF in normal state
    df_ratio: float                  # collapse/baseline ratio
    self_presence: float             # Self-presence measure (0-1)
    coherence: float                 # Narrative coherence (0-1)
    confidence: float                # Classification confidence
    indicators: List[str]            # Mode indicators
    interpretation: str              # Human-readable interpretation

    def __repr__(self) -> str:
        return f"CollapseProfile(mode={self.mode.value}, df_ratio={self.df_ratio:.2f})"


def interpret_collapse_mode(profile: CollapseProfile) -> str:
    """Generate interpretation for collapse mode"""

    interpretations = {
        CollapseMode.FULL_COLLAPSE: (
            f"FULL COLLAPSE detected. DF ratio: {profile.df_ratio:.2f}. "
            f"Near-complete absence of self-presence ({profile.self_presence:.2f}). "
            f"Responses show dramatic DF reduction from baseline. "
            f"'Niemand thuis' - nobody home. May indicate dissociative episode, "
            f"depersonalization, or complete ego dissolution."
        ),
        CollapseMode.PARTIAL_COLLAPSE: (
            f"PARTIAL COLLAPSE detected. DF ratio: {profile.df_ratio:.2f}. "
            f"Diminished self-presence ({profile.self_presence:.2f}). "
            f"DF reduced but not absent. Some self-awareness remains. "
            f"May indicate stress, fatigue, or mild dissociation."
        ),
        CollapseMode.DENIAL_MODE: (
            f"DENIAL MODE detected. DF ratio: {profile.df_ratio:.2f}. "
            f"Active resistance to collapse. DF may be artificially elevated. "
            f"Coherence issues detected ({profile.coherence:.2f}). "
            f"May indicate defensive rigidity, denial of inner experience, "
            f"or compensatory over-control."
        ),
        CollapseMode.TRANSCENDENCE: (
            f"TRANSCENDENCE detected. DF ratio: {profile.df_ratio:.2f}. "
            f"Transformation beyond ordinary self-presence. "
            f"High self-presence ({profile.self_presence:.2f}) but qualitatively different. "
            f"May indicate flow states, mystical experience, or ego transcendence."
        )
    }

    return interpretations.get(profile.mode, "Unknown collapse mode")
