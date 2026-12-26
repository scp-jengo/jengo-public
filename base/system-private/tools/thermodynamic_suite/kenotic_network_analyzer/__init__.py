"""
Kenotic Network Analyzer (KNA)

Social dynamics measurement in kenotic (self-emptying) communities.

Analyzes DF flow in relational networks to detect healthy vs pathological dynamics.
"""

from .analyzer import KenoticNetworkAnalyzer, analyze_kenotic_network
from .dynamics import CommunityHealth, NetworkProfile

__all__ = [
    "KenoticNetworkAnalyzer",
    "analyze_kenotic_network",
    "CommunityHealth",
    "NetworkProfile"
]
