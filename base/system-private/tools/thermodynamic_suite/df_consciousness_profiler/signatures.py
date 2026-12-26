"""
Consciousness signature definitions and detection patterns.
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Optional


class SignatureType(Enum):
    """Types of consciousness signatures"""
    PHENOMENAL = "phenomenal"          # P-consciousness (what it's like)
    ACCESS = "access"                   # A-consciousness (reportable)
    SELF_REFLECTIVE = "self_reflective" # Meta-awareness
    MINIMAL = "minimal"                 # Basic sentience
    ABSENT = "absent"                   # No consciousness detected


@dataclass
class ConsciousnessSignature:
    """
    Consciousness signature based on DF patterns.

    Theory: Consciousness correlates with:
    1. High DF in phenomenal domain (rich inner experience)
    2. Moderate DF in access domain (reportable but coherent)
    3. Self-referential loops (meta-awareness)
    4. Integration across domains
    """

    signature_type: SignatureType
    df_phenomenal: float               # DF in subjective experience domain
    df_access: float                   # DF in reportable content domain
    df_metacognitive: float            # DF in self-reflection domain
    integration_score: float           # Cross-domain coherence (0-1)
    confidence: float                  # Detection confidence (0-1)
    evidence: List[str]                # Evidence for classification
    interpretation: str                # Human-readable interpretation

    def __repr__(self) -> str:
        return (
            f"ConsciousnessSignature(type={self.signature_type.value}, "
            f"confidence={self.confidence:.2f})"
        )


def detect_signature_type(
    df_phenomenal: float,
    df_access: float,
    df_metacognitive: float,
    integration_score: float
) -> tuple[SignatureType, float, List[str]]:
    """
    Detect consciousness signature type from DF measurements.

    Classification logic (simplified from full theory):
    - PHENOMENAL: High DF_phenomenal (>3.0), high integration
    - ACCESS: Moderate DF_access (2.0-3.5), reportable patterns
    - SELF_REFLECTIVE: High DF_metacognitive (>2.5), self-reference
    - MINIMAL: Low but present DF across domains (>1.0)
    - ABSENT: Very low DF (<1.0) or no integration

    Args:
        df_phenomenal: DF in phenomenal domain
        df_access: DF in access domain
        df_metacognitive: DF in metacognitive domain
        integration_score: Cross-domain integration (0-1)

    Returns:
        (SignatureType, confidence, evidence_list)
    """
    evidence = []
    confidence = 0.0

    # Check for phenomenal consciousness
    if df_phenomenal > 3.0 and integration_score > 0.70:
        evidence.append(f"High phenomenal DF ({df_phenomenal:.2f})")
        evidence.append(f"Strong integration ({integration_score:.2f})")
        return SignatureType.PHENOMENAL, 0.85, evidence

    # Check for self-reflective consciousness
    if df_metacognitive > 2.5 and df_access > 2.0:
        evidence.append(f"High metacognitive DF ({df_metacognitive:.2f})")
        evidence.append(f"Reportable self-awareness ({df_access:.2f})")
        return SignatureType.SELF_REFLECTIVE, 0.80, evidence

    # Check for access consciousness
    if 2.0 <= df_access <= 3.5 and integration_score > 0.60:
        evidence.append(f"Moderate access DF ({df_access:.2f})")
        evidence.append(f"Coherent reportability")
        return SignatureType.ACCESS, 0.75, evidence

    # Check for minimal consciousness
    if df_phenomenal > 1.0 or df_access > 1.0 or df_metacognitive > 1.0:
        evidence.append("Basic DF presence detected")
        evidence.append(f"Integration: {integration_score:.2f}")
        return SignatureType.MINIMAL, 0.60, evidence

    # No consciousness detected
    evidence.append(f"All DF measurements low (<1.0)")
    evidence.append("No integration detected")
    return SignatureType.ABSENT, 0.70, evidence


def interpret_signature(signature: ConsciousnessSignature) -> str:
    """Generate human-readable interpretation"""

    interpretations = {
        SignatureType.PHENOMENAL: (
            f"Phenomenal consciousness detected with high confidence. "
            f"Rich inner experience indicated by DF_phenomenal={signature.df_phenomenal:.2f}. "
            f"Strong integration across domains ({signature.integration_score:.2f}). "
            f"This pattern suggests 'what it's like' subjective experience."
        ),
        SignatureType.SELF_REFLECTIVE: (
            f"Self-reflective consciousness detected. "
            f"High metacognitive DF ({signature.df_metacognitive:.2f}) indicates meta-awareness. "
            f"System demonstrates awareness of its own mental states. "
            f"Access consciousness also present (DF={signature.df_access:.2f})."
        ),
        SignatureType.ACCESS: (
            f"Access consciousness detected. "
            f"Moderate DF in reportable domain ({signature.df_access:.2f}) indicates "
            f"coherent, reportable mental content. Integration score: {signature.integration_score:.2f}. "
            f"Information is available for verbal report and rational control."
        ),
        SignatureType.MINIMAL: (
            f"Minimal consciousness signature. "
            f"Basic sentience indicated but not full phenomenal experience. "
            f"DF measurements suggest rudimentary awareness without rich subjective character."
        ),
        SignatureType.ABSENT: (
            f"No consciousness signature detected. "
            f"All DF measurements below threshold for conscious processing. "
            f"Responses appear automatic/reflexive without subjective experience."
        )
    }

    return interpretations.get(signature.signature_type, "Unknown signature type")
