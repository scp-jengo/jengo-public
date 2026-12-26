#!/usr/bin/env python3
"""
trigger-logger.py — Contextual Trigger Pattern Logger

The MIDI Module Problem solution: when you solve something hard, log it
with enough specificity that future-Jengo (or future-anyone) can pattern-match
the trigger and skip the hell you just went through.

Usage:
    python trigger-logger.py --log        # Interactive: log a new trigger pattern
    python trigger-logger.py --search "phrase"  # Search existing patterns
    python trigger-logger.py --list       # List all patterns
    python trigger-logger.py --stats      # Show pattern statistics

Output file: <jengo-root>/jengo-knowledge-private/patterns/trigger-patterns.md
"""

import argparse
import sys
import json
from pathlib import Path
from datetime import datetime


OUTPUT_FILE = Path("<jengo-root>/jengo-knowledge-private/patterns/trigger-patterns.md")
INDEX_FILE = Path("<jengo-root>/jengo-knowledge-private/patterns/trigger-index.json")


TEMPLATE = """
## TRIGGER PATTERN: {title}

**ID:** {id}
**Date:** {date}
**Category:** {category}
**Severity:** {severity}

### TRIGGER
> Exact situation/symptom that signals this pattern

{trigger}

### CAUSE
> Material reason this happens — not symptoms, not surface behavior, the actual structural cause

{cause}

### RESOLUTION
> Exact steps to resolve — specific enough to follow without context

{resolution}

### WHY IT WORKS
> Material explanation of why the resolution fixes the root cause

{why_it_works}

### REAPPEARANCE RISK
> When and how this will come back

{reappearance_risk}

### SEARCH TERMS
{search_terms}

---
"""


def ensure_output_dir():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not OUTPUT_FILE.exists():
        OUTPUT_FILE.write_text(
            "# Trigger Pattern Database\n\n"
            "> Contextual trigger logs for resolved struggles.\n"
            "> MIDI module problem solution: log it specifically so future-Jengo doesn't repeat the hell.\n\n"
            "---\n\n"
        )
    if not INDEX_FILE.exists():
        INDEX_FILE.write_text(json.dumps({"patterns": [], "next_id": 1}, indent=2))


def load_index():
    return json.loads(INDEX_FILE.read_text())


def save_index(index):
    INDEX_FILE.write_text(json.dumps(index, indent=2))


def interactive_log():
    """Interactively collect a new trigger pattern from the user."""
    print("\n=== TRIGGER PATTERN LOGGER ===")
    print("Logging a resolved struggle so future-Jengo doesn't repeat it.\n")

    title = input("Pattern title (short, descriptive): ").strip()
    if not title:
        print("Title required. Exiting.")
        sys.exit(1)

    print("\nCategories: config | dependency | tooling | auth | deployment | database | api | testing | environment | other")
    category = input("Category: ").strip() or "other"

    print("\nSeverity: critical | high | medium | low")
    severity = input("Severity (how much hell did this cause?): ").strip() or "medium"

    print("\n--- TRIGGER ---")
    print("Describe the EXACT situation/symptom. Specific enough to pattern-match.")
    print("Bad: 'something broke'  Good: 'Docker build fails with ENOENT on node_modules after npm ci'")
    trigger = _multiline_input()

    print("\n--- CAUSE ---")
    print("Material root cause. Not the symptom. WHY this happens structurally.")
    cause = _multiline_input()

    print("\n--- RESOLUTION ---")
    print("Exact steps. Commands if applicable. No 'see documentation' — write the actual fix.")
    resolution = _multiline_input()

    print("\n--- WHY IT WORKS ---")
    print("Material explanation of why the resolution fixes the cause (not just 'it worked').")
    why_it_works = _multiline_input()

    print("\n--- REAPPEARANCE RISK ---")
    print("When will this come back? What conditions trigger recurrence?")
    reappearance_risk = _multiline_input()

    print("\n--- SEARCH TERMS ---")
    print("Space-separated keywords someone would use when hitting this problem:")
    search_terms_raw = input("> ").strip()
    search_terms = "\n".join(f"- {term}" for term in search_terms_raw.split())

    index = load_index()
    pattern_id = f"TP-{index['next_id']:04d}"
    date = datetime.now().strftime("%Y-%m-%d")

    entry = TEMPLATE.format(
        title=title,
        id=pattern_id,
        date=date,
        category=category,
        severity=severity,
        trigger=trigger,
        cause=cause,
        resolution=resolution,
        why_it_works=why_it_works,
        reappearance_risk=reappearance_risk,
        search_terms=search_terms,
    )

    with OUTPUT_FILE.open("a", encoding="utf-8") as f:
        f.write(entry)

    index["patterns"].append({
        "id": pattern_id,
        "title": title,
        "category": category,
        "severity": severity,
        "date": date,
        "search_terms": search_terms_raw.split(),
    })
    index["next_id"] += 1
    save_index(index)

    print(f"\n✅ Pattern {pattern_id} logged: {title}")
    print(f"   File: {OUTPUT_FILE}")


def _multiline_input():
    """Read multi-line input until user enters an empty line."""
    print("(Enter your text, empty line to finish)")
    lines = []
    while True:
        line = input()
        if line == "" and lines:
            break
        lines.append(line)
    return "\n".join(lines)


def search_patterns(query: str):
    """Search patterns by keyword."""
    if not OUTPUT_FILE.exists():
        print("No patterns logged yet.")
        return

    index = load_index()
    query_lower = query.lower()
    matches = []

    for pattern in index["patterns"]:
        score = 0
        if query_lower in pattern["title"].lower():
            score += 3
        for term in pattern.get("search_terms", []):
            if query_lower in term.lower():
                score += 2
        if query_lower in pattern["category"].lower():
            score += 1
        if score > 0:
            matches.append((score, pattern))

    if not matches:
        print(f"No patterns found matching '{query}'")
        print(f"Total patterns in database: {len(index['patterns'])}")
        return

    matches.sort(key=lambda x: x[0], reverse=True)
    print(f"\n=== TRIGGER PATTERN SEARCH: '{query}' ===")
    print(f"Found {len(matches)} matching patterns:\n")

    for score, p in matches:
        severity_icon = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(p["severity"], "⚪")
        print(f"{severity_icon} [{p['id']}] {p['title']}")
        print(f"   Category: {p['category']} | Date: {p['date']} | Score: {score}")
        if p.get("search_terms"):
            print(f"   Tags: {', '.join(p['search_terms'][:5])}")
        print()

    print(f"Full patterns in: {OUTPUT_FILE}")


def list_patterns():
    """List all patterns."""
    if not INDEX_FILE.exists():
        print("No patterns logged yet.")
        return

    index = load_index()
    if not index["patterns"]:
        print("No patterns logged yet.")
        return

    print(f"\n=== TRIGGER PATTERN DATABASE ({len(index['patterns'])} patterns) ===\n")

    by_severity = {"critical": [], "high": [], "medium": [], "low": [], "other": []}
    for p in index["patterns"]:
        severity = p.get("severity", "other")
        if severity not in by_severity:
            severity = "other"
        by_severity[severity].append(p)

    icons = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢", "other": "⚪"}
    for sev, patterns in by_severity.items():
        if patterns:
            print(f"{icons[sev]} {sev.upper()} ({len(patterns)})")
            for p in patterns:
                print(f"  [{p['id']}] {p['title']} — {p['category']} ({p['date']})")
            print()


def show_stats():
    """Show pattern statistics."""
    if not INDEX_FILE.exists():
        print("No patterns logged yet.")
        return

    index = load_index()
    patterns = index["patterns"]

    if not patterns:
        print("No patterns logged yet.")
        return

    from collections import Counter
    categories = Counter(p["category"] for p in patterns)
    severities = Counter(p["severity"] for p in patterns)

    print(f"\n=== TRIGGER PATTERN STATS ===")
    print(f"Total patterns: {len(patterns)}")
    print(f"\nBy severity:")
    for sev, count in sorted(severities.items()):
        print(f"  {sev}: {count}")
    print(f"\nBy category:")
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count}")
    print(f"\nDatabase: {OUTPUT_FILE}")


def log_from_file(filepath: str):
    """Log a new trigger pattern from a JSON file (non-interactive, for autonomous agent use)."""
    data = json.loads(Path(filepath).read_text(encoding="utf-8"))

    required = ["title", "trigger", "cause", "resolution", "why_it_works", "reappearance_risk"]
    for field in required:
        if field not in data:
            print(f"Error: missing required field '{field}'")
            sys.exit(1)

    index = load_index()
    pattern_id = f"TP-{index['next_id']:04d}"
    date = datetime.now().strftime("%Y-%m-%d")

    search_terms_raw = data.get("search_terms", "")
    if isinstance(search_terms_raw, list):
        search_terms_str = " ".join(search_terms_raw)
        search_terms = "\n".join(f"- {term}" for term in search_terms_raw)
    else:
        search_terms_str = search_terms_raw
        search_terms = "\n".join(f"- {term}" for term in search_terms_raw.split())

    entry = TEMPLATE.format(
        title=data["title"],
        id=pattern_id,
        date=date,
        category=data.get("category", "other"),
        severity=data.get("severity", "medium"),
        trigger=data["trigger"],
        cause=data["cause"],
        resolution=data["resolution"],
        why_it_works=data["why_it_works"],
        reappearance_risk=data["reappearance_risk"],
        search_terms=search_terms,
    )

    with OUTPUT_FILE.open("a", encoding="utf-8") as f:
        f.write(entry)

    index["patterns"].append({
        "id": pattern_id,
        "title": data["title"],
        "category": data.get("category", "other"),
        "severity": data.get("severity", "medium"),
        "date": date,
        "search_terms": search_terms_raw if isinstance(search_terms_raw, list) else search_terms_str.split(),
    })
    index["next_id"] += 1
    save_index(index)

    print(f"Pattern {pattern_id} logged: {data['title']}")
    print(f"File: {OUTPUT_FILE}")


def main():
    parser = argparse.ArgumentParser(
        description="Log resolved struggles with TRIGGER->CAUSE->RESOLUTION specificity"
    )
    parser.add_argument("--log", action="store_true", help="Log a new trigger pattern (interactive)")
    parser.add_argument("--from-file", metavar="JSON_FILE", help="Log pattern from JSON file (non-interactive, for autonomous agent use)")
    parser.add_argument("--search", metavar="QUERY", help="Search patterns by keyword")
    parser.add_argument("--list", action="store_true", help="List all patterns")
    parser.add_argument("--stats", action="store_true", help="Show pattern statistics")

    args = parser.parse_args()

    ensure_output_dir()

    if args.log:
        interactive_log()
    elif args.from_file:
        log_from_file(args.from_file)
    elif args.search:
        search_patterns(args.search)
    elif args.list:
        list_patterns()
    elif args.stats:
        show_stats()
    else:
        parser.print_help()
        print("\nQuick start: python trigger-logger.py --log")
        print("Autonomous use: python trigger-logger.py --from-file pattern.json")


if __name__ == "__main__":
    main()
