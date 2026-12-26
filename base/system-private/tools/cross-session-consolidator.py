#!/usr/bin/env python3
"""
Cross-Session Consolidation - Compound Learning

Merges similar learnings across sessions into higher-level principles.
Enables learning to COMPOUND, not just accumulate.
"""

import yaml
import re
from pathlib import Path
from datetime import datetime

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from collections import defaultdict

STATE_DIR = resolve_path("agentidentity/state")
LEARNING_LOG = STATE_DIR / "learning-extraction.yaml"
CONSOLIDATED_LOG = STATE_DIR / "consolidated-principles.yaml"

def load_all_learnings():
    """
    Load all learnings from all sessions.
    """
    with open(LEARNING_LOG, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    learning_history = data.get('learning_history', [])
    current_session = data.get('current_session', {})

    all_learnings = []

    # Historical sessions
    for session in learning_history:
        session_id = session.get('session', 'unknown')
        for learning in session.get('discoveries', []):
            learning['session_id'] = session_id
            all_learnings.append(learning)

    # Current session
    current_session_id = current_session.get('session_id', 'current')
    for learning in current_session.get('learning_events', []):
        learning['session_id'] = current_session_id
        all_learnings.append(learning)

    return all_learnings

def calculate_learning_similarity(learning1, learning2):
    """
    Calculate semantic similarity between two learnings.
    Returns score 0-100.
    """
    principle1 = learning1.get('principle', '').lower()
    principle2 = learning2.get('principle', '').lower()

    # Simple keyword overlap
    words1 = set(re.findall(r'\w+', principle1))
    words2 = set(re.findall(r'\w+', principle2))

    if not words1 or not words2:
        return 0

    # Jaccard similarity
    overlap = len(words1 & words2)
    total = len(words1 | words2)

    score = (overlap / total) * 100 if total > 0 else 0

    # Boost if same domains
    domains1 = set(learning1.get('domains_affected', []))
    domains2 = set(learning2.get('domains_affected', []))
    if domains1 and domains2 and domains1 & domains2:
        score *= 1.2

    return min(round(score, 1), 100)

def find_related_learnings(all_learnings, threshold=30):
    """
    Find clusters of related learnings that can be consolidated.
    """
    clusters = []
    used = set()

    for i, learning1 in enumerate(all_learnings):
        if i in used:
            continue

        cluster = [learning1]
        used.add(i)

        for j, learning2 in enumerate(all_learnings):
            if j in used or i == j:
                continue

            similarity = calculate_learning_similarity(learning1, learning2)
            if similarity >= threshold:
                cluster.append(learning2)
                used.add(j)

        if len(cluster) >= 2:  # Only clusters with 2+ learnings
            clusters.append({
                'learnings': cluster,
                'size': len(cluster),
                'sessions': list(set(l.get('session_id') for l in cluster))
            })

    return clusters

def consolidate_cluster(cluster):
    """
    Consolidate a cluster of related learnings into a higher-level principle.
    """
    learnings = cluster['learnings']

    # Extract all principles
    principles = [l.get('principle', '') for l in learnings]

    # Extract common themes (keywords that appear in multiple principles)
    all_words = []
    for principle in principles:
        words = re.findall(r'\w+', principle.lower())
        all_words.extend(words)

    # Count word frequency
    word_freq = defaultdict(int)
    for word in all_words:
        if len(word) > 3:  # Ignore short words
            word_freq[word] += 1

    # Get most common words
    common_themes = [word for word, freq in sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5] if freq >= 2]

    # Generate consolidated principle
    consolidated_principle = f"Pattern across {cluster['size']} sessions: {', '.join(common_themes)}"

    # Extract all domains
    all_domains = set()
    for learning in learnings:
        all_domains.update(learning.get('domains_affected', []))

    # Extract all evidence
    all_evidence = [l.get('evidence', '') for l in learnings if l.get('evidence')]

    # Calculate consolidated confidence (average)
    confidences = [l.get('confidence', 0.7) for l in learnings if 'confidence' in l]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.7

    return {
        'consolidated_principle': consolidated_principle,
        'specific_instances': principles,
        'instance_count': cluster['size'],
        'sessions': cluster['sessions'],
        'domains': list(all_domains),
        'evidence_examples': all_evidence[:3],  # Top 3 evidence
        'confidence': round(min(avg_confidence * 1.1, 0.95), 2),  # Slight boost for cross-session validation
        'consolidated_at': datetime.now().isoformat()
    }

def generate_consolidation_report():
    """
    Generate cross-session consolidation report.
    """
    print("CROSS-SESSION CONSOLIDATOR - Compound Learning")
    print("=" * 70)

    # Load all learnings
    all_learnings = load_all_learnings()
    print(f"\nTotal learnings across all sessions: {len(all_learnings)}")

    # Find related learnings
    print("\nFinding related learnings to consolidate...")
    clusters = find_related_learnings(all_learnings, threshold=30)

    print(f"[OK] Found {len(clusters)} consolidation opportunities\n")

    if not clusters:
        print("No consolidation opportunities found - learnings are diverse\n")
        return

    # Consolidate clusters
    print("CONSOLIDATED PRINCIPLES:")
    consolidated = []

    for i, cluster in enumerate(clusters, 1):
        print(f"\n  Consolidation #{i}:")
        print(f"    Instances: {cluster['size']} learnings")
        print(f"    Sessions: {', '.join(cluster['sessions'])}")

        consolidated_principle = consolidate_cluster(cluster)
        consolidated.append(consolidated_principle)

        print(f"    Consolidated principle: {consolidated_principle['consolidated_principle']}")
        print(f"    Confidence: {consolidated_principle['confidence']:.1%}")
        print(f"    Domains: {', '.join(consolidated_principle['domains'])}")

        print(f"    Specific instances:")
        for j, instance in enumerate(consolidated_principle['specific_instances'][:3], 1):
            print(f"      {j}. {instance[:80]}...")

    # Save consolidated principles
    report_data = {
        'generated': datetime.now().isoformat(),
        'total_learnings_analyzed': len(all_learnings),
        'consolidations_found': len(clusters),
        'consolidated_principles': consolidated
    }

    with open(CONSOLIDATED_LOG, 'w', encoding='utf-8') as f:
        yaml.dump(report_data, f, default_flow_style=False)

    print(f"\n[VALIDATION] Cross-session consolidation complete - learning compounds, not just accumulates")

    return report_data

if __name__ == '__main__':
    generate_consolidation_report()
