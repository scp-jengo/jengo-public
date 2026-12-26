"""Community health assessment and network dynamics."""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict


class CommunityHealth(Enum):
    """Community health states"""
    FLOURISHING = "flourishing"        # Healthy kenotic dynamics
    STABLE = "stable"                  # Functional
    AT_RISK = "at_risk"                # Warning signs
    UNHEALTHY = "unhealthy"            # Pathological patterns
    COLLAPSING = "collapsing"          # Critical failure


@dataclass
class NetworkProfile:
    """Kenotic network analysis result"""

    health: CommunityHealth
    df_flow_balance: float             # DF flow equilibrium (-1 to 1)
    reciprocity_score: float           # Mutual DF exchange (0-1)
    hierarchy_index: float             # Power concentration (0-1)
    exploitation_risk: float           # Exploitation detection (0-1)
    member_df_scores: Dict[str, float] # DF per member
    confidence: float                  # Assessment confidence
    indicators: List[str]              # Health indicators
    interpretation: str                # Human-readable interpretation

    def __repr__(self) -> str:
        return f"NetworkProfile(health={self.health.value}, reciprocity={self.reciprocity_score:.2f})"


def interpret_network_health(profile: NetworkProfile) -> str:
    """Generate interpretation for network health"""

    interpretations = {
        CommunityHealth.FLOURISHING: (
            f"FLOURISHING kenotic community. Flow balance: {profile.df_flow_balance:.2f}. "
            f"High reciprocity ({profile.reciprocity_score:.2f}), low hierarchy ({profile.hierarchy_index:.2f}). "
            f"DF flows freely and mutually. Members support each other's flourishing. "
            f"Healthy kenotic (self-emptying) dynamics observed."
        ),
        CommunityHealth.STABLE: (
            f"STABLE community. Flow balance: {profile.df_flow_balance:.2f}. "
            f"Moderate reciprocity ({profile.reciprocity_score:.2f}). "
            f"Generally healthy but room for improvement. "
            f"DF distribution fairly balanced."
        ),
        CommunityHealth.AT_RISK: (
            f"AT RISK community. Flow balance: {profile.df_flow_balance:.2f}. "
            f"Some reciprocity issues ({profile.reciprocity_score:.2f}). "
            f"Hierarchy concerns ({profile.hierarchy_index:.2f}). "
            f"Warning signs of exploitation or imbalance. Intervention may be beneficial."
        ),
        CommunityHealth.UNHEALTHY: (
            f"UNHEALTHY community dynamics. Flow balance: {profile.df_flow_balance:.2f}. "
            f"Low reciprocity ({profile.reciprocity_score:.2f}). "
            f"High exploitation risk ({profile.exploitation_risk:.2f}). "
            f"DF extraction patterns detected. Not truly kenotic. "
            f"Structural change needed."
        ),
        CommunityHealth.COLLAPSING: (
            f"COLLAPSING community. Critical flow imbalance: {profile.df_flow_balance:.2f}. "
            f"Severe exploitation ({profile.exploitation_risk:.2f}). "
            f"DF concentrated in few members. Others depleted. "
            f"Immediate intervention required to prevent collapse."
        )
    }

    return interpretations.get(profile.health, "Unknown community health")
