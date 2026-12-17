"""
Constitutional AI Framework

Three-layer intelligence implementation:
- Layer 1 (Rational): Long-term consequence modeling, logical consistency
- Layer 2 (Empathic): Harm prevention, cost-feeling, THE BRAKE
- Layer 3 (Social): Reciprocity, feedback loops, wholeness

All actions must pass all three layers to be approved.
"""

from .three_layer_framework import ConstitutionalAI, EvaluationResult
from .l1_rational import RationalLayer
from .l2_empathic import EmpatheticLayer
from .l3_social import SocialLayer
from .mesa_optimizer_check import MesaOptimizerChecker

__version__ = "1.0.0"

__all__ = [
    "ConstitutionalAI",
    "EvaluationResult",
    "RationalLayer",
    "EmpatheticLayer",
    "SocialLayer",
    "MesaOptimizerChecker",
]
