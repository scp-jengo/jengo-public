"""
DF Consciousness Profiler (DCP)

Unified consciousness measurement via DF signatures.

MVP: Simplified version using DF patterns and heuristics.
Full version would integrate EEG data and neural correlates.
"""

from .profiler import ConsciousnessProfiler, profile_consciousness
from .signatures import ConsciousnessSignature, SignatureType

__all__ = [
    "ConsciousnessProfiler",
    "profile_consciousness",
    "ConsciousnessSignature",
    "SignatureType"
]
