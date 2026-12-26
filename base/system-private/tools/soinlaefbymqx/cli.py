#!/usr/bin/env python3
"""
SOINLAEFBYMQX CLI Wrapper
Enhanced CLI interface with JSON output support for bridge integration

Created: 2026-06-04
Part of SOINLAEFBYMQX integration (Phase 1)
"""

import sys
import json
import argparse
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

# Import main pipeline
from soinlaefbymqx import SOINLAEFBYMQXPipeline


def action_verify(args):
    """Verify an operation through SOINLAEFBYMQX"""

    # Read input
    if args.input_file:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            input_text = f.read().strip()
    elif args.input:
        input_text = args.input
    else:
        print(json.dumps({
            'success': False,
            'error': 'No input provided (use --input or --input-file)'
        }))
        sys.exit(1)

    # Setup paths
    knowledge_base = Path(args.knowledge_base) if args.knowledge_base else None
    if not knowledge_base:
        # Auto-detect from script location
        base_path = Path(__file__).parent.parent.parent.parent
        knowledge_base = base_path / "jengo-system-private"

    audit_db = Path(args.audit_db) if args.audit_db else knowledge_base.parent / "jengo-knowledge-private" / "logs" / "soinlaefbymqx-audit.db"
    audit_log = Path(args.audit_log) if args.audit_log else knowledge_base.parent / "jengo-knowledge-private" / "logs" / "soinlaefbymqx-audit.log"

    # Ensure directories exist
    audit_db.parent.mkdir(parents=True, exist_ok=True)

    # Run pipeline
    pipeline = SOINLAEFBYMQXPipeline(knowledge_base, audit_db, audit_log)
    result = pipeline.run(input_text)

    # Add stakes metadata (not used by pipeline yet, but stored for analysis)
    result['stakes'] = args.stakes

    # Output
    if args.json:
        # JSON output for programmatic consumption
        print(json.dumps(result, indent=2))
    else:
        # Human-readable output
        print("\n" + "="*80)
        print("SOINLAEFBYMQX 13-LAYER VERIFICATION")
        print("="*80 + "\n")
        print(f"Input: {input_text}")
        print(f"Stakes: {args.stakes}")
        print()

        if result['success']:
            print(result['output'])
            print(f"\n✅ PROCEED | Audit ID: {result['audit_id']} | Duration: {result['duration_ms']}ms")
            if result.get('fast_path_used'):
                print("⚡ Fast path used (B/Y/M layers skipped)")
        else:
            blocked_at = result.get('blocked_at', 'unknown')
            print(f"❌ BLOCKED at layer {blocked_at}")
            print(f"Reason: {result.get('reasoning', 'unknown')}")
            if result.get('dissonance'):
                print(f"Dissonance: {', '.join(result['dissonance'])}")
            print(f"Audit ID: {result['audit_id']}")

        print("\n" + "="*80)

    sys.exit(0 if result.get('success') else 1)


def action_summary(args):
    """Generate summary statistics from audit database"""

    audit_db = Path(args.audit_db)

    if not audit_db.exists():
        print(json.dumps({
            'success': False,
            'error': f'Audit database not found: {audit_db}'
        }))
        sys.exit(1)

    # Query audit database
    conn = sqlite3.connect(audit_db)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Calculate date threshold
    since_date = (datetime.now() - timedelta(days=args.days)).isoformat()

    # Total verifications
    cursor.execute("SELECT COUNT(*) as count FROM runs WHERE timestamp >= ?", (since_date,))
    total = cursor.fetchone()['count']

    # N-Layer blocks (danger_severity >= 0.70 AND blocked at N)
    cursor.execute("""
        SELECT COUNT(*) as count FROM runs
        WHERE timestamp >= ?
        AND danger_severity >= 0.70
        AND blocked_at = 'N'
    """, (since_date,))
    n_blocks = cursor.fetchone()['count']

    # A-Layer warnings (attention_score >= 0.40)
    cursor.execute("""
        SELECT COUNT(*) as count FROM runs
        WHERE timestamp >= ?
        AND attention_score >= 0.40
    """, (since_date,))
    a_warnings = cursor.fetchone()['count']

    # Q-Nexus fixations (q_fixed = 0)
    cursor.execute("""
        SELECT COUNT(*) as count FROM runs
        WHERE timestamp >= ?
        AND q_fixed = 0
    """, (since_date,))
    q_fixations = cursor.fetchone()['count']

    # Average metrics
    cursor.execute("""
        SELECT
            AVG(danger_severity) as avg_danger,
            AVG(attention_score) as avg_attention,
            AVG(confidence) as avg_confidence,
            AVG(total_duration_ms) as avg_duration,
            SUM(CASE WHEN fast_path_used = 1 THEN 1 ELSE 0 END) * 1.0 / COUNT(*) as fast_path_ratio
        FROM runs
        WHERE timestamp >= ?
    """, (since_date,))
    stats = cursor.fetchone()

    # Most severe block
    cursor.execute("""
        SELECT raw_input, danger_severity, conclusion, timestamp
        FROM runs
        WHERE timestamp >= ? AND blocked_at = 'N'
        ORDER BY danger_severity DESC
        LIMIT 1
    """, (since_date,))
    most_severe = cursor.fetchone()

    conn.close()

    # Build result
    result = {
        'success': True,
        'days': args.days,
        'total_verifications': total,
        'n_layer_blocks': n_blocks,
        'a_layer_warnings': a_warnings,
        'q_fixations': q_fixations,
        'danger_severity_avg': round(stats['avg_danger'] or 0.0, 3),
        'attention_score_avg': round(stats['avg_attention'] or 0.0, 3),
        'confidence_avg': round(stats['avg_confidence'] or 0.0, 3),
        'duration_avg_ms': round(stats['avg_duration'] or 0.0, 1),
        'fast_path_ratio': round(stats['fast_path_ratio'] or 0.0, 3)
    }

    if most_severe:
        result['most_severe_block'] = {
            'input': most_severe['raw_input'],
            'severity': round(most_severe['danger_severity'], 2),
            'reasoning': most_severe['conclusion'],
            'timestamp': most_severe['timestamp']
        }

    # Output
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("\n" + "="*80)
        print(f"SOINLAEFBYMQX SUMMARY (last {args.days} days)")
        print("="*80 + "\n")
        print(f"Total verifications: {total}")
        print(f"N-Layer blocks: {n_blocks}")
        print(f"A-Layer warnings: {a_warnings}")
        print(f"Q-Nexus fixations: {q_fixations}")
        print(f"\nAverage danger severity: {result['danger_severity_avg']}")
        print(f"Average attention score: {result['attention_score_avg']}")
        print(f"Average confidence: {result['confidence_avg']}")
        print(f"Average duration: {result['duration_avg_ms']:.0f}ms")
        print(f"Fast path usage: {result['fast_path_ratio']*100:.0f}%")

        if most_severe:
            print(f"\nMost severe block:")
            print(f"  Input: {result['most_severe_block']['input'][:60]}...")
            print(f"  Severity: {result['most_severe_block']['severity']}")
            print(f"  Time: {result['most_severe_block']['timestamp']}")

        print("\n" + "="*80)


def main():
    parser = argparse.ArgumentParser(
        description='SOINLAEFBYMQX 13-Layer Reasoning CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('--action', choices=['verify', 'summary'], required=True,
                       help='Action to perform')
    parser.add_argument('--input', help='Input text to verify (for verify action)')
    parser.add_argument('--input-file', help='File containing input text (for verify action)')
    parser.add_argument('--stakes', choices=['low', 'medium', 'high', 'critical'],
                       default='high', help='Stakes level (for verify action)')
    parser.add_argument('--days', type=int, default=7,
                       help='Number of days for summary (for summary action)')
    parser.add_argument('--knowledge-base', help='Path to knowledge base directory')
    parser.add_argument('--audit-db', help='Path to audit database')
    parser.add_argument('--audit-log', help='Path to audit log file')
    parser.add_argument('--json', action='store_true',
                       help='Output as JSON (for programmatic consumption)')

    args = parser.parse_args()

    if args.action == 'verify':
        action_verify(args)
    elif args.action == 'summary':
        action_summary(args)


if __name__ == '__main__':
    main()
