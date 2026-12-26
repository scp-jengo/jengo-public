"""Kenotic Network Analyzer implementation."""

import sys
from pathlib import Path
from typing import List, Dict, Optional

# Import from integrated thermodynamic suite
from ..df_measurement.df_measurement_engine.measurer import DFMeasurer

from .dynamics import CommunityHealth, NetworkProfile, interpret_network_health


class KenoticNetworkAnalyzer:
    """
    Kenotic Network Analyzer

    Analyzes social dynamics in kenotic (self-emptying) communities
    by measuring DF flow patterns.

    Theory: Healthy communities show:
    - Balanced DF flow (mutual support)
    - High reciprocity (give and receive)
    - Low hierarchy (distributed agency)
    - No exploitation (DF extraction)

    MVP: Simulates network from role descriptions
    Full: Would track actual interactions, longitudinal data
    """

    def __init__(
        self,
        provider: str = "openai",
        model: str = "gpt-4o",
        n_samples: int = 15
    ):
        self.provider = provider
        self.model = model
        self.n_samples = n_samples
        self.measurer = DFMeasurer(provider=provider, model=model)

    def analyze(
        self,
        member_roles: Dict[str, str],
        interaction_prompts: Optional[List[str]] = None
    ) -> NetworkProfile:
        """
        Analyze kenotic network dynamics

        Args:
            member_roles: Dict of {member_name: role_description}
            interaction_prompts: Optional interaction scenarios

        Returns:
            NetworkProfile
        """
        print("=" * 60)
        print("Kenotic Network Analyzer")
        print("=" * 60)
        print(f"Analyzing network with {len(member_roles)} members")

        # Default interaction prompts
        if not interaction_prompts:
            interaction_prompts = [
                "How do you support others in this community?",
                "How do others support you?",
                "Describe your agency and autonomy here.",
                "What do you give to the community?",
                "What do you receive from the community?"
            ]

        # Measure DF for each member
        member_df_scores = {}
        print("\nMeasuring DF for each member...")

        for member, role in member_roles.items():
            print(f"\n{member} ({role[:50]}...):")

            # Create member-specific prompts
            prompts = [
                f"As {member} ({role}), {p}"
                for p in interaction_prompts
            ]

            df_scores = []
            for prompt in prompts:
                result = self.measurer.measure(
                    prompt=prompt,
                    n_samples=self.n_samples
                )
                df_scores.append(result.df_score)

            avg_df = sum(df_scores) / len(df_scores)
            member_df_scores[member] = avg_df
            print(f"  Average DF: {avg_df:.2f}")

        # Calculate network metrics
        print("\nCalculating network dynamics...")

        # Flow balance: variance in DF scores (low = balanced)
        mean_df = sum(member_df_scores.values()) / len(member_df_scores)
        variance = sum((df - mean_df) ** 2 for df in member_df_scores.values()) / len(member_df_scores)
        std_dev = variance ** 0.5

        # Normalize to -1 (imbalanced) to 1 (balanced)
        df_flow_balance = max(-1.0, 1.0 - (std_dev / 2.0))

        # Reciprocity: how close DFs are to each other
        reciprocity_score = max(0.0, 1.0 - (std_dev / mean_df)) if mean_df > 0 else 0.0

        # Hierarchy: Gini coefficient of DF distribution
        sorted_dfs = sorted(member_df_scores.values())
        n = len(sorted_dfs)
        hierarchy_index = (2 * sum((i + 1) * df for i, df in enumerate(sorted_dfs))) / (n * sum(sorted_dfs)) - (n + 1) / n if sum(sorted_dfs) > 0 else 0.5

        # Exploitation risk: members with very low DF
        low_df_count = sum(1 for df in member_df_scores.values() if df < mean_df * 0.5)
        exploitation_risk = low_df_count / len(member_df_scores)

        print(f"  Flow Balance: {df_flow_balance:.2f}")
        print(f"  Reciprocity: {reciprocity_score:.2f}")
        print(f"  Hierarchy Index: {hierarchy_index:.2f}")
        print(f"  Exploitation Risk: {exploitation_risk:.2f}")

        # Classify health
        health, confidence, indicators = self._classify_health(
            df_flow_balance,
            reciprocity_score,
            hierarchy_index,
            exploitation_risk
        )

        # Create profile
        profile = NetworkProfile(
            health=health,
            df_flow_balance=df_flow_balance,
            reciprocity_score=reciprocity_score,
            hierarchy_index=hierarchy_index,
            exploitation_risk=exploitation_risk,
            member_df_scores=member_df_scores,
            confidence=confidence,
            indicators=indicators,
            interpretation=interpret_network_health(
                NetworkProfile(
                    health, df_flow_balance, reciprocity_score, hierarchy_index,
                    exploitation_risk, member_df_scores, confidence, indicators, ""
                )
            )
        )

        # Print results
        print("\n" + "=" * 60)
        print("KENOTIC NETWORK PROFILE")
        print("=" * 60)
        print(f"Health: {profile.health.value.upper()}")
        print(f"Confidence: {profile.confidence:.2f}")
        print(f"\nMetrics:")
        print(f"  Flow Balance: {profile.df_flow_balance:.2f}")
        print(f"  Reciprocity: {profile.reciprocity_score:.2f}")
        print(f"  Hierarchy: {profile.hierarchy_index:.2f}")
        print(f"  Exploitation Risk: {profile.exploitation_risk:.2f}")
        print(f"\nMember DF Scores:")
        for member, df in profile.member_df_scores.items():
            print(f"  {member}: {df:.2f}")
        print(f"\nIndicators:")
        for indicator in profile.indicators:
            print(f"  - {indicator}")
        print(f"\nInterpretation:")
        print(f"  {profile.interpretation}")
        print("=" * 60)

        return profile

    def _classify_health(
        self,
        flow_balance: float,
        reciprocity: float,
        hierarchy: float,
        exploitation: float
    ) -> tuple[CommunityHealth, float, List[str]]:
        """Classify community health"""

        indicators = []

        # Flourishing
        if flow_balance > 0.70 and reciprocity > 0.75 and hierarchy < 0.30 and exploitation < 0.20:
            indicators.append(f"Excellent flow balance ({flow_balance:.2f})")
            indicators.append(f"High reciprocity ({reciprocity:.2f})")
            indicators.append(f"Low hierarchy ({hierarchy:.2f})")
            indicators.append("Healthy kenotic dynamics")
            return CommunityHealth.FLOURISHING, 0.90, indicators

        # Stable
        if flow_balance > 0.50 and reciprocity > 0.60 and exploitation < 0.30:
            indicators.append(f"Good flow balance ({flow_balance:.2f})")
            indicators.append(f"Moderate reciprocity ({reciprocity:.2f})")
            indicators.append("Generally healthy")
            return CommunityHealth.STABLE, 0.80, indicators

        # Collapsing
        if exploitation > 0.50 or flow_balance < 0.20:
            indicators.append(f"Critical exploitation ({exploitation:.2f})")
            indicators.append(f"Severe flow imbalance ({flow_balance:.2f})")
            indicators.append("Community in crisis")
            return CommunityHealth.COLLAPSING, 0.85, indicators

        # Unhealthy
        if exploitation > 0.35 or hierarchy > 0.70 or reciprocity < 0.40:
            indicators.append(f"High exploitation risk ({exploitation:.2f})")
            indicators.append(f"Low reciprocity ({reciprocity:.2f})")
            indicators.append("Unhealthy dynamics present")
            return CommunityHealth.UNHEALTHY, 0.80, indicators

        # At Risk
        indicators.append(f"Some imbalances detected")
        indicators.append(f"Flow balance: {flow_balance:.2f}")
        indicators.append("Monitoring recommended")
        return CommunityHealth.AT_RISK, 0.70, indicators


def analyze_kenotic_network(member_roles: Dict[str, str], **kwargs) -> NetworkProfile:
    """
    Convenience function for kenotic network analysis

    Args:
        member_roles: Dict of {member_name: role_description}
        **kwargs: Passed to KenoticNetworkAnalyzer

    Returns:
        NetworkProfile
    """
    analyzer = KenoticNetworkAnalyzer(**kwargs)
    return analyzer.analyze(member_roles)
