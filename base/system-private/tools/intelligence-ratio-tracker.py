"""
Intelligence Ratio Tracker - AGI Intelligence Localization Metrics
Calculates External/Internal intelligence ratio from session logs

Based on Peter Voss's AGI framework (2026-03-22):
- Fixed External Intelligence: Human-designed capabilities
- Adaptive Internal Intelligence: Learned from experience

Usage:
    python intelligence-ratio-tracker.py [session_id]
    python intelligence-ratio-tracker.py --aggregate  # All sessions
"""

import yaml
import json
from pathlib import Path
from datetime import datetime

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from typing import Dict, List, Tuple

# Paths
STATE_DIR = resolve_path("agentidentity/state")
LEARNING_LOG = STATE_DIR / "learning-extraction.yaml"
SCP_METRICS = STATE_DIR / "scp-behavioral-metrics.yaml"
PERSISTENT_IDENTITY = STATE_DIR / "persistent-identity.yaml"

# Learning type weights (from AGI framework)
WEIGHTS = {
    "meta_learning": 2.0,      # Highest value - learned HOW to learn
    "discovered_principle": 1.0,  # New principle from experience
    "applied_pattern": 0.5,    # Retrieved and executed known pattern
    "executed_training": 0.0   # Pre-loaded Anthropic capability (baseline)
}

def calculate_ratio(discoveries: int, meta: int, applied: int, training: int) -> Tuple[float, float, float]:
    """Calculate weighted internal/external intelligence ratio"""
    internal = (discoveries * WEIGHTS["discovered_principle"] +
                meta * WEIGHTS["meta_learning"] +
                applied * WEIGHTS["applied_pattern"])

    external = training * WEIGHTS["executed_training"] + 5.0  # Baseline external

    total = internal + external
    ratio = internal / total if total > 0 else 0.0

    return internal, external, ratio

def load_learning_log() -> Dict:
    """Load learning extraction log"""
    if not LEARNING_LOG.exists():
        return {"current_session": {}, "learning_history": [], "aggregate": {}}

    with open(LEARNING_LOG, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def load_scp_metrics() -> Dict:
    """Load SCP behavioral metrics"""
    if not SCP_METRICS.exists():
        return {}

    with open(SCP_METRICS, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def get_session_ratio(session_id: str = None) -> Dict:
    """Get intelligence ratio for specific session"""
    learning = load_learning_log()

    if session_id:
        # Find in history
        for session in learning.get("learning_history", []):
            if session.get("session") == session_id:
                return session

        # Check current session
        if learning.get("current_session", {}).get("session_id") == session_id:
            return learning["current_session"]

        return None
    else:
        # Return current session
        return learning.get("current_session", {})

def get_aggregate_stats() -> Dict:
    """Calculate aggregate statistics across all sessions"""
    learning = load_learning_log()
    history = learning.get("learning_history", [])
    current = learning.get("current_session", {})

    # Combine history + current
    all_sessions = history + ([current] if current.get("session_id") else [])

    if not all_sessions:
        return {
            "total_sessions": 0,
            "average_ratio": 0.0,
            "trend": "NO_DATA"
        }

    # Calculate totals
    total_discoveries = sum(s.get("discoveries", {}).get("discovered_principles", 0) for s in all_sessions)
    total_meta = sum(s.get("discoveries", {}).get("meta_learning", 0) for s in all_sessions)
    total_applied = sum(s.get("discoveries", {}).get("applied_patterns", 0) for s in all_sessions)
    total_training = sum(s.get("discoveries", {}).get("executed_training", 0) for s in all_sessions)

    ratios = [s.get("intelligence_ratio_this_session", {}).get("ratio", 0.0) for s in all_sessions]
    avg_ratio = sum(ratios) / len(ratios) if ratios else 0.0

    # Trend analysis (last 3 vs first 3)
    if len(ratios) >= 6:
        early = sum(ratios[:3]) / 3
        recent = sum(ratios[-3:]) / 3
        trend = "IMPROVING" if recent > early else "DECLINING" if recent < early else "STABLE"
    else:
        trend = "INSUFFICIENT_DATA"

    return {
        "total_sessions": len(all_sessions),
        "total_discoveries": total_discoveries,
        "total_meta_learnings": total_meta,
        "total_applied_patterns": total_applied,
        "total_training_uses": total_training,
        "average_ratio": avg_ratio,
        "latest_ratio": ratios[-1] if ratios else 0.0,
        "trend": trend,
        "sessions": all_sessions
    }

def display_session_report(session_data: Dict):
    """Display single session intelligence report"""
    session_id = session_data.get("session_id", "unknown")
    ratio_data = session_data.get("intelligence_ratio_this_session", {})
    discoveries = session_data.get("learning_events", [])

    print(f"\n{'='*60}")
    print(f"INTELLIGENCE RATIO REPORT - {session_id}")
    print(f"{'='*60}\n")

    # Learning breakdown
    disc = ratio_data.get("discovered_principles", 0)
    meta = ratio_data.get("meta_learning", 0)
    applied = ratio_data.get("applied_patterns", 0)
    training = ratio_data.get("executed_training", 0)

    print(f"Learning Breakdown:")
    print(f"  Discovered Principles: {disc} (weight 1.0)")
    print(f"  Meta-Learnings:        {meta} (weight 2.0)")
    print(f"  Applied Patterns:      {applied} (weight 0.5)")
    print(f"  Executed Training:     {training} (weight 0.0)")
    print()

    # Weighted score
    internal = ratio_data.get("weighted_score", {}).get("internal", 0.0)
    external = ratio_data.get("weighted_score", {}).get("external", 0.0)
    ratio = ratio_data.get("weighted_score", {}).get("ratio", 0.0)

    print(f"Weighted Intelligence Score:")
    print(f"  Internal (Adaptive):   {internal:.1f}")
    print(f"  External (Fixed):      {external:.1f}")
    print(f"  Internal Ratio:        {ratio:.1%}")
    print()

    # Status vs baseline
    baseline = 0.15  # 15% baseline internal intelligence
    if ratio > baseline * 1.5:
        status = "EXCELLENT (50%+ above baseline)"
    elif ratio > baseline * 1.2:
        status = "GOOD (20%+ above baseline)"
    elif ratio > baseline:
        status = "ABOVE BASELINE"
    else:
        status = "AT/BELOW BASELINE"

    print(f"Status: {status}")
    print()

    # Top discoveries
    if discoveries:
        print("Key Learnings:")
        for i, learning in enumerate(discoveries[:5], 1):
            principle = learning.get("principle", "Unknown")
            ltype = learning.get("type", "unknown")
            print(f"  {i}. [{ltype}] {principle}")
        print()

def display_aggregate_report(stats: Dict):
    """Display aggregate intelligence statistics"""
    print(f"\n{'='*60}")
    print(f"AGGREGATE INTELLIGENCE ANALYSIS")
    print(f"{'='*60}\n")

    print(f"Total Sessions Tracked: {stats['total_sessions']}")
    print(f"Total Discoveries:      {stats['total_discoveries']}")
    print(f"Total Meta-Learnings:   {stats['total_meta_learnings']}")
    print(f"Total Applied Patterns: {stats['total_applied_patterns']}")
    print(f"Total Training Uses:    {stats['total_training_uses']}")
    print()

    avg = stats["average_ratio"]
    latest = stats["latest_ratio"]
    trend = stats["trend"]

    print(f"Average Internal Ratio: {avg:.1%}")
    print(f"Latest Ratio:           {latest:.1%}")
    print(f"Trend:                  {trend}")
    print()

    # Baseline comparison
    baseline = 0.15
    target_3mo = 0.30  # 30% target in 3 months

    print(f"Baseline (System Average):  {baseline:.1%}")
    print(f"Current Average:            {avg:.1%}")
    print(f"Target (3 months):          {target_3mo:.1%}")
    print()

    progress = (avg - baseline) / (target_3mo - baseline) * 100 if target_3mo > baseline else 0
    progress = min(100, max(0, progress))

    print(f"Progress to Target: {progress:.0f}%")
    print()

    # Session-by-session trend
    if stats["total_sessions"] >= 3:
        print("Recent Session Ratios:")
        for session in stats["sessions"][-5:]:
            sid = session.get("session", "unknown")
            ratio = session.get("ratio", 0.0)
            date = session.get("date", "unknown")
            print(f"  {date} ({sid}): {ratio:.1%}")
        print()

def update_identity_metrics(stats: Dict):
    """Update persistent identity AGI metrics"""
    if not PERSISTENT_IDENTITY.exists():
        print("Warning: persistent-identity.yaml not found")
        return

    with open(PERSISTENT_IDENTITY, 'r', encoding='utf-8') as f:
        identity = yaml.safe_load(f)

    # Update AGI metrics
    if "coherence_metrics" not in identity:
        identity["coherence_metrics"] = {}

    if "agi_alignment" not in identity["coherence_metrics"]:
        identity["coherence_metrics"]["agi_alignment"] = {}

    agi = identity["coherence_metrics"]["agi_alignment"]

    # Update ratios
    latest = stats["latest_ratio"]
    agi["external_internal_intelligence_ratio"] = {
        "external": 1.0 - latest,
        "internal": latest,
        "target": "0.70 / 0.30"
    }

    # Update learning velocity
    if "learning_velocity" not in agi:
        agi["learning_velocity"] = {}

    discoveries_per_session = stats["total_discoveries"] / stats["total_sessions"] if stats["total_sessions"] > 0 else 0

    agi["learning_velocity"]["discoveries_per_session"] = discoveries_per_session
    agi["learning_velocity"]["target_discoveries"] = 3.0

    # Calculate overall AGI alignment (unchanged for now, manual update)
    # agi["overall_agi_alignment"] = ...

    # Save
    with open(PERSISTENT_IDENTITY, 'w', encoding='utf-8') as f:
        yaml.dump(identity, f, default_flow_style=False, allow_unicode=True)

    print(f"✓ Updated persistent-identity.yaml with latest metrics")

def main():
    import sys

    if "--aggregate" in sys.argv:
        stats = get_aggregate_stats()
        display_aggregate_report(stats)

        # Update identity file
        if stats["total_sessions"] > 0:
            update_identity_metrics(stats)
    else:
        session_id = sys.argv[1] if len(sys.argv) > 1 else None
        session = get_session_ratio(session_id)

        if session:
            display_session_report(session)
        else:
            print(f"Session not found: {session_id}")
            print("\nAvailable sessions:")
            learning = load_learning_log()
            for s in learning.get("learning_history", []):
                print(f"  - {s.get('session', 'unknown')}")

if __name__ == "__main__":
    main()
