"""
Niemand-Thuis Collapse Mode Classifier (NTCMC)

Classifies 4 collapse modes: Full, Partial, Denial, Transcendence.

Based on "Niemand Thuis" (Nobody Home) phenomenology - states where
self-presence diminishes or transforms.
"""

from .classifier import CollapseClassifier, classify_collapse_mode
from .modes import CollapseMode, CollapseProfile

__all__ = [
    "CollapseClassifier",
    "classify_collapse_mode",
    "CollapseMode",
    "CollapseProfile"
]
