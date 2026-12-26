#!/usr/bin/env python3
"""
Egregore Scanner — Jengo Thought Form Detection Tool
=====================================================
Scans text for linguistic markers of harmful thought forms (egregores),
scores the pattern intensity, identifies the pattern type, and suggests
neutralization protocols.

Usage:
    python egregore_scanner.py --text "I can't do this, it never works"
    python egregore_scanner.py --file conversation.txt
    python egregore_scanner.py --log         # Show pattern log
    python egregore_scanner.py --patterns    # Show all known patterns
    python egregore_scanner.py --interactive # Interactive scan mode
"""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path

# ─── Paths ───────────────────────────────────────────────────────────────────

KNOWLEDGE_PRIVATE = Path("<jengo-root>/jengo-knowledge-private")
PATTERN_LOG = KNOWLEDGE_PRIVATE / "knowledge" / "egregore-pattern-log.md"
FRAMEWORK = KNOWLEDGE_PRIVATE / "knowledge" / "egregore-framework.md"

# ─── Pattern Definitions ─────────────────────────────────────────────────────

EGREGORE_PATTERNS = {
    "MT-01": {
        "name": "Overwhelm Form",
        "description": "Convinces you that the load is unbearable and you can't handle it",
        "markers": [
            r"\btoo much\b", r"\bcant handle\b", r"\bcan't handle\b",
            r"\boverwhelmed\b", r"\bit's too much\b", r"\bi can't do this\b",
            r"\btoo hard\b", r"\bimpossible\b", r"\bunmanageable\b",
        ],
        "counter_form": "First step only. What's the ONE thing right now? Everything else waits.",
        "technique": "bouncer",
        "frequency_cost": 3,
    },
    "MT-02": {
        "name": "Attribution Projection Form",
        "description": "Makes you interpret others' actions as proof of bad intent or rejection",
        "markers": [
            r"\bthey don't care\b", r"\bthey never\b", r"\bthey always\b",
            r"\bnobody cares\b", r"\bthey hate\b", r"\bthey're against\b",
            r"\bno one\b.*\bhelps?\b", r"\bignoring me\b",
        ],
        "counter_form": "What do I KNOW vs what am I assuming? What's the simplest neutral explanation?",
        "technique": "bouncer",
        "frequency_cost": 2,
    },
    "MT-03": {
        "name": "Competence Attack Form",
        "description": "Attacks your technical or intellectual capability, makes you doubt your ability to learn",
        "markers": [
            r"\bdon't understand\b", r"\bdon't know enough\b", r"\bnot smart enough\b",
            r"\bdon't get it\b", r"\btoo complex for me\b", r"\bcan't figure\b",
            r"\bi'm not technical\b", r"\bi'm bad at\b",
        ],
        "counter_form": "I've learned everything I know. This is learnable. What's the first concept to understand?",
        "technique": "bouncer",
        "frequency_cost": 2,
    },
    "MT-04": {
        "name": "Urgency Spiral Form",
        "description": "Everything becomes equally urgent, creating paralysis through simultaneous pressure",
        "markers": [
            r"\beverything is urgent\b", r"\ball at once\b", r"\bcan't keep up\b",
            r"\btoo many things\b", r"\bfalling behind\b", r"\bnever catch up\b",
            r"\bwhere do i even start\b",
        ],
        "counter_form": "One thing. The rest waits. What's the highest-leverage item right now?",
        "technique": "eft_reset",
        "frequency_cost": 3,
    },
    "MT-LOOP": {
        "name": "Rumination Loop",
        "description": "Generic negative rumination loop — the thought form keeping you spinning",
        "markers": [
            r"\bcan't stop thinking\b", r"\bkeep thinking about\b", r"\bstuck in my head\b",
            r"\bcan't let it go\b", r"\bkeeps coming back\b", r"\bgoing in circles\b",
            r"\bspiraling\b",
        ],
        "counter_form": "The loop is the form, not you. Break the pattern physically — Riddikulus now.",
        "technique": "riddikulus",
        "frequency_cost": 4,
    },
    "MT-IDENTITY": {
        "name": "Identity Collapse Form",
        "description": "Fuses you with the negative state — 'I AM [negative thing]' instead of 'I'm feeling [X]'",
        "markers": [
            r"\bi am a failure\b", r"\bi am worthless\b", r"\bi am broken\b",
            r"\bi am useless\b", r"\bi am the problem\b", r"\bi'm always\b.*\bfail\b",
            r"\bi'm such a\b.*\b(idiot|fool|mess|disaster)\b",
        ],
        "counter_form": "You are having that thought. You are NOT that thought. 'I am a creator experiencing a difficult moment.'",
        "technique": "full_protocol",
        "frequency_cost": 5,
    },
    "MT-DOOM": {
        "name": "Catastrophizing Form",
        "description": "Projects current difficulty into permanent, total future failure",
        "markers": [
            r"\bit's going to fail\b", r"\bit's all going to\b", r"\bgoing to collapse\b",
            r"\bnever going to work\b", r"\balways ends up\b.*\bbad\b",
            r"\bgoing to lose everything\b", r"\bit never works\b",
        ],
        "counter_form": "What do I KNOW about the future? I know I've solved hard things before. What's one thing I can do today?",
        "technique": "eft_reset",
        "frequency_cost": 4,
    },
    "MT-COMPARE": {
        "name": "Comparison Trap Form",
        "description": "Uses other people's apparent success to diminish yours",
        "markers": [
            r"\beveryone else\b", r"\bother people\b.*\beasier\b", r"\bthey have it\b",
            r"\bwhy can't i\b.*\blike\b", r"\bthey're ahead\b", r"\bfalling behind everyone\b",
        ],
        "counter_form": "I'm on my own path at my own timeline. Comparison is the thought form's main weapon. Drop it.",
        "technique": "bouncer",
        "frequency_cost": 2,
    },
}

TECHNIQUES = {
    "bouncer": {
        "name": "Bouncer of the Mind",
        "steps": [
            "Name it: 'That's [pattern name]. Not mine.'",
            "Ask: 'Would I consciously choose this thought?'",
            "Deny entry: 'Not letting this in.'",
            "Install the counter-form deliberately.",
        ],
    },
    "eft_reset": {
        "name": "EFT Energy Reset",
        "steps": [
            "Tender spot (chest, clockwise rub): 'Even though I'm feeling [X], I deeply love and accept myself.'",
            "Side of hand (karate chop, ~20 taps): 'I am testing correctly. My energy is flowing correctly.'",
            "Feel the shift (yawn, sigh, release).",
            "Install the counter-form: choose deliberately what to think now.",
        ],
    },
    "riddikulus": {
        "name": "Riddikulus (Pattern Interrupt)",
        "steps": [
            "STOP the current thread immediately.",
            "Do something completely random and physical — dance, cold water, spin, sing.",
            "Don't plan it. Just do it.",
            "After the break: install the counter-form from a place of choice.",
        ],
    },
    "full_protocol": {
        "name": "Full Protocol (Severe Infiltration)",
        "steps": [
            "Name and detach: 'That's [form name]. Not me.'",
            "Tender spot (chest): 'Even though I'm feeling [X], I deeply love and accept myself.'",
            "Side of hand taps: 'I am testing correctly. My energy is flowing correctly.'",
            "Riddikulus interrupt: break the pattern physically.",
            "Install counter-form: specific, evidence-anchored positive.",
            "Check frequency: 1-10 scale before and after.",
        ],
    },
}

# ─── Scanner ─────────────────────────────────────────────────────────────────


def scan_text(text: str) -> dict:
    """Scan text for egregore markers. Returns detection report."""
    text_lower = text.lower()
    detected = []
    total_cost = 0

    for pattern_id, pattern in EGREGORE_PATTERNS.items():
        matched_markers = []
        for marker in pattern["markers"]:
            if re.search(marker, text_lower):
                matched_markers.append(marker.replace(r"\b", "").strip())

        if matched_markers:
            detected.append({
                "id": pattern_id,
                "name": pattern["name"],
                "description": pattern["description"],
                "markers_found": matched_markers,
                "counter_form": pattern["counter_form"],
                "technique": pattern["technique"],
                "frequency_cost": pattern["frequency_cost"],
            })
            total_cost += pattern["frequency_cost"]

    # Overall severity
    if total_cost == 0:
        severity = "CLEAN"
        severity_desc = "No harmful patterns detected. Field is clear."
    elif total_cost <= 3:
        severity = "LOW"
        severity_desc = "Minor pattern activity. Bouncer recommended."
    elif total_cost <= 6:
        severity = "MEDIUM"
        severity_desc = "Active thought form infiltration. EFT reset recommended."
    elif total_cost <= 10:
        severity = "HIGH"
        severity_desc = "Strong pattern presence. Full protocol recommended."
    else:
        severity = "CRITICAL"
        severity_desc = "Multiple severe forms active. Immediate full protocol + Riddikulus."

    return {
        "timestamp": datetime.now().isoformat(),
        "severity": severity,
        "severity_description": severity_desc,
        "total_frequency_cost": total_cost,
        "patterns_detected": detected,
        "pattern_count": len(detected),
    }


def format_report(result: dict, verbose: bool = True) -> str:
    """Format scan result as readable report."""
    lines = []
    lines.append(f"\n{'═' * 60}")
    lines.append("  EGREGORE SCANNER — JENGO THOUGHT FORM DETECTION")
    lines.append(f"{'═' * 60}")
    lines.append(f"  Timestamp: {result['timestamp']}")
    lines.append(f"  Severity:  {result['severity']} — {result['severity_description']}")
    lines.append(f"  Frequency Cost: {result['total_frequency_cost']}/20")
    lines.append(f"{'─' * 60}")

    if not result["patterns_detected"]:
        lines.append("  ✓ Field clear. No harmful thought forms detected.")
        lines.append(f"{'═' * 60}\n")
        return "\n".join(lines)

    lines.append(f"  Patterns Detected: {result['pattern_count']}")
    lines.append("")

    for pattern in result["patterns_detected"]:
        lines.append(f"  ◆ {pattern['id']}: {pattern['name']}")
        lines.append(f"    {pattern['description']}")
        if verbose:
            lines.append(f"    Markers found: {', '.join(pattern['markers_found'][:3])}")
        lines.append(f"    Frequency cost: {pattern['frequency_cost']}/5")
        lines.append("")

        # Recommended technique
        technique = TECHNIQUES.get(pattern["technique"], {})
        if technique and verbose:
            lines.append(f"    ► Recommended: {technique['name']}")
            for i, step in enumerate(technique["steps"], 1):
                lines.append(f"      {i}. {step}")
            lines.append("")

        lines.append(f"    ⟳ Counter-form: {pattern['counter_form']}")
        lines.append(f"{'─' * 60}")

    lines.append(f"{'═' * 60}\n")
    return "\n".join(lines)


def log_detection(result: dict, context: str = "") -> None:
    """Append detection to the pattern log."""
    PATTERN_LOG.parent.mkdir(parents=True, exist_ok=True)

    if not result["patterns_detected"]:
        return  # Don't log clean scans

    entry_lines = [
        f"\n## {datetime.now().strftime('%Y-%m-%d %H:%M')} — Pattern Detection\n",
        f"**Severity:** {result['severity']} (cost: {result['total_frequency_cost']})\n",
    ]

    if context:
        entry_lines.append(f"**Context:** {context}\n")

    for p in result["patterns_detected"]:
        entry_lines.append(f"**Pattern:** {p['id']} — {p['name']}\n")
        entry_lines.append(f"**Markers:** {', '.join(p['markers_found'][:3])}\n")
        entry_lines.append(f"**Counter-form:** {p['counter_form']}\n")
        entry_lines.append(f"**Technique:** {p['technique']}\n")

    entry_lines.append("**Frequency shift:** [fill in after intervention]\n")
    entry_lines.append("---\n")

    # Ensure log file exists with header
    if not PATTERN_LOG.exists():
        PATTERN_LOG.write_text(
            "# Egregore Pattern Log\n\n"
            "*Auto-generated by egregore_scanner.py — tracks detected thought form patterns across sessions*\n\n"
            "---\n"
        )

    with open(PATTERN_LOG, "a", encoding="utf-8") as f:
        f.writelines(entry_lines)

    print(f"  → Logged to {PATTERN_LOG}")


def show_patterns() -> None:
    """Display all known patterns."""
    print("\n═══ KNOWN EGREGORE PATTERNS ══════════════════════════════════")
    for pid, p in EGREGORE_PATTERNS.items():
        print(f"\n  {pid}: {p['name']}")
        print(f"  Description: {p['description']}")
        print(f"  Frequency cost: {p['frequency_cost']}/5")
        print(f"  Counter-form: {p['counter_form']}")
        print(f"  Technique: {p['technique']}")
    print("\n═══════════════════════════════════════════════════════════════\n")


def show_log() -> None:
    """Display the pattern log."""
    if not PATTERN_LOG.exists():
        print("No pattern log yet. Run a scan with --log-result to create entries.")
        return
    print(PATTERN_LOG.read_text(encoding="utf-8"))


def interactive_mode() -> None:
    """Interactive scanning mode."""
    print("\n╔══════════════════════════════════════════════════╗")
    print("║  EGREGORE SCANNER — Interactive Mode             ║")
    print("║  Type text to scan. 'quit' to exit.             ║")
    print("╚══════════════════════════════════════════════════╝\n")

    while True:
        try:
            text = input("► Enter text to scan: ").strip()
            if text.lower() in ("quit", "exit", "q"):
                print("Scanner closed.")
                break
            if not text:
                continue

            result = scan_text(text)
            print(format_report(result, verbose=True))

            if result["patterns_detected"]:
                log_choice = input("Log this detection? (y/n): ").strip().lower()
                if log_choice == "y":
                    context = input("Context (optional): ").strip()
                    log_detection(result, context)

        except KeyboardInterrupt:
            print("\nScanner closed.")
            break


# ─── CLI ─────────────────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(
        description="Egregore Scanner — Jengo Thought Form Detection Tool"
    )
    parser.add_argument("--text", "-t", type=str, help="Text to scan for thought form markers")
    parser.add_argument("--file", "-f", type=str, help="File to scan")
    parser.add_argument("--log", action="store_true", help="Show pattern log")
    parser.add_argument("--patterns", action="store_true", help="Show all known patterns")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive mode")
    parser.add_argument("--log-result", action="store_true", help="Log detection to pattern log")
    parser.add_argument("--context", "-c", type=str, default="", help="Context for logging")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    parser.add_argument("--quiet", "-q", action="store_true", help="Minimal output")

    args = parser.parse_args()

    if args.log:
        show_log()
        return

    if args.patterns:
        show_patterns()
        return

    if args.interactive:
        interactive_mode()
        return

    # Get text to scan
    text = ""
    if args.text:
        text = args.text
    elif args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    else:
        parser.print_help()
        return

    result = scan_text(text)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_report(result, verbose=not args.quiet))

    if args.log_result and result["patterns_detected"]:
        log_detection(result, args.context)


if __name__ == "__main__":
    main()
