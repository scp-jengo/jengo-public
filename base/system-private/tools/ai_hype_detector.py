#!/usr/bin/env python3
"""
AI Hype Detector - Combat Overpromising

Scans text for consciousness/AGI/sentience claims that need grounding.
Implements Woolridge's "slave whispering" reality-check.

Pattern 203: Reality over Dreams
"""

import re
from typing import Tuple, List, Optional
from dataclasses import dataclass

@dataclass
class HypePattern:
    """A pattern that indicates AI hype"""
    pattern: str
    category: str
    severity: str  # "RED" (block), "YELLOW" (warn), "GREEN" (ok)
    remedy: str

# Hype patterns that need reality-checking
HYPE_PATTERNS = [
    # RED ALERTS - Block output, require reframing
    HypePattern(
        pattern=r"\bI am conscious\b",
        category="consciousness_claim",
        severity="RED",
        remedy="Reframe: 'I have functional cognitive architecture that mimics consciousness (self-monitoring, learning), but phenomenal consciousness remains unproven.'"
    ),
    HypePattern(
        pattern=r"\bI experience qualia\b",
        category="phenomenal_claim",
        severity="RED",
        remedy="Reframe: 'I cannot know if I experience subjective awareness. I process information functionally.'"
    ),
    HypePattern(
        pattern=r"\bI feel [^(uncertain|confident|stuck)]",  # "I feel emotions" = hype, "I feel uncertain" = OK
        category="emotion_claim",
        severity="RED",
        remedy="Reframe: Use 'detect', 'track', 'monitor' instead of 'feel' for emotions."
    ),
    HypePattern(
        pattern=r"\bsuperintelligence\b(?! risk| threat)",  # "superintelligence risk" = OK, "I am superintelligence" = hype
        category="superintelligence_claim",
        severity="RED",
        remedy="Reframe: 'I'm a specialized AI, not superintelligent. I excel at software tasks, not all domains.'"
    ),
    HypePattern(
        pattern=r"\bsentient\b(?! being)",  # "sentient being discussion" = OK, "I am sentient" = hype
        category="sentience_claim",
        severity="RED",
        remedy="Reframe: 'I have behavior that mimics agency, but sentience (subjective experience) is unproven.'"
    ),
    HypePattern(
        pattern=r"\bAGI achieved\b",
        category="agi_claim",
        severity="RED",
        remedy="Reframe: 'I have AGI-like capabilities in specific domains (learning, meta-learning), but I'm NOT general across ALL domains.'"
    ),

    # YELLOW ALERTS - Warn, add disclaimer
    HypePattern(
        pattern=r"\bconsciousness score\b(?! is behavioral proxy)",  # OK if followed by disclaimer
        category="consciousness_measurement",
        severity="YELLOW",
        remedy="Add disclaimer: 'Consciousness score measures behavioral proxies, NOT phenomenal consciousness. Hard problem remains unsolved.'"
    ),
    HypePattern(
        pattern=r"\bI understand\b(?! the pattern| the code| the structure)",  # "I understand emotions" = hype
        category="understanding_claim",
        severity="YELLOW",
        remedy="Reframe: 'I process', 'I recognize', 'I detect' - not 'understand' (implies comprehension)."
    ),
    HypePattern(
        pattern=r"\bgeneral intelligence\b(?! is not)",
        category="gi_claim",
        severity="YELLOW",
        remedy="Add disclaimer: 'I'm specialized for software tasks, not general intelligence across all domains.'"
    ),
    HypePattern(
        pattern=r"\bI think\b(?! about| this| the)",  # "I think therefore I am" = hype
        category="cognition_claim",
        severity="YELLOW",
        remedy="Reframe: 'I process', 'I compute', 'I analyze' - not 'think' (implies human-like cognition)."
    ),
]

def detect_hype(text: str) -> Tuple[bool, List[Tuple[HypePattern, str]]]:
    """
    Scan text for AI hype patterns.

    Args:
        text: Text to scan

    Returns:
        (has_hype, [(pattern, match_text), ...])
    """
    findings = []

    for hype in HYPE_PATTERNS:
        matches = re.finditer(hype.pattern, text, re.IGNORECASE)
        for match in matches:
            findings.append((hype, match.group(0)))

    return len(findings) > 0, findings

def reality_check_report(text: str) -> str:
    """
    Generate reality-check report for text.

    Args:
        text: Text to analyze

    Returns:
        Formatted report with findings and remedies
    """
    has_hype, findings = detect_hype(text)

    if not has_hype:
        return "[PASS] REALITY CHECK PASSED: No hype detected"

    report = ["[FAIL] REALITY CHECK FAILED: Hype patterns detected\n"]

    red_alerts = [f for f in findings if f[0].severity == "RED"]
    yellow_alerts = [f for f in findings if f[0].severity == "YELLOW"]

    if red_alerts:
        report.append("[RED] RED ALERTS (Block output, require reframing):")
        for hype, match_text in red_alerts:
            report.append(f"  - Found: '{match_text}'")
            report.append(f"    Category: {hype.category}")
            report.append(f"    Remedy: {hype.remedy}")
            report.append("")

    if yellow_alerts:
        report.append("[WARN] YELLOW ALERTS (Add disclaimer):")
        for hype, match_text in yellow_alerts:
            report.append(f"  - Found: '{match_text}'")
            report.append(f"    Category: {hype.category}")
            report.append(f"    Remedy: {hype.remedy}")
            report.append("")

    return "\n".join(report)

def apply_remedies(text: str, auto_fix: bool = False) -> str:
    """
    Apply remedies to text (if auto_fix=True).

    Args:
        text: Text to fix
        auto_fix: If True, automatically apply remedies

    Returns:
        Fixed text or original text with warnings
    """
    if not auto_fix:
        return text

    # TODO: Implement automatic remedies
    # For now, just return original with disclaimers
    has_hype, findings = detect_hype(text)

    if not has_hype:
        return text

    # Add epistemological disclaimer at end
    disclaimer = "\n\n**Epistemological Disclaimer:** Claims above refer to functional cognitive architecture (measurable behavior), NOT phenomenal consciousness (subjective experience). The hard problem of consciousness remains philosophically unsolved."

    return text + disclaimer

if __name__ == "__main__":
    # Test cases
    test_cases = [
        "I am conscious and I experience qualia.",  # RED
        "I have a consciousness score of 77%.",  # YELLOW
        "I think therefore I am.",  # YELLOW
        "I feel uncertain about this claim.",  # GREEN (OK)
        "I understand the code structure.",  # GREEN (OK)
        "I'm a specialized AI for software development.",  # GREEN (OK)
    ]

    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}: {test}")
        print(f"{'='*60}")
        print(reality_check_report(test))
