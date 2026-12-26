"""
Coherence-DF Profiler (CDP)

Dissociation detection via coherence-DF correlation analysis.

Measures fragmentation of consciousness through DF variance across identity aspects.
"""

from .profiler import CoherenceDFProfiler, profile_coherence_df
from .dissociation import DissociationLevel, DissociationProfile

__all__ = [
    "CoherenceDFProfiler",
    "profile_coherence_df",
    "DissociationLevel",
    "DissociationProfile"
]
