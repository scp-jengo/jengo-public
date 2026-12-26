#!/usr/bin/env python3
"""
SOILFEBYMQX Audit Query Tool
Query and analyze audit database

Usage:
    audit_query.py stats              # Show pipeline statistics
    audit_query.py recent [N]         # Show N most recent runs (default 10)
    audit_query.py failed             # Show failed/blocked runs
    audit_query.py low-confidence     # Show low confidence runs
    audit_query.py violations         # Show Five-Principle violations
    audit_query.py get <audit_id>     # Get specific run details
    audit_query.py layer-perf         # Show per-layer performance
    audit_query.py export <audit_id>  # Export run as JSON
"""

import sqlite3
import json
import sys
from pathlib import Path
from typing import Optional, List, Dict
from tabulate import tabulate


class AuditQuery:
    """Query SOILFEBYMQX audit database"""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        if not db_path.exists():
            raise FileNotFoundError(f"Audit database not found: {db_path}")

    def _query(self, sql: str, params: tuple = ()) -> List[tuple]:
        """Execute SQL query"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(sql, params)
        results = cursor.fetchall()
        conn.close()
        return results

    def _query_dict(self, sql: str, params: tuple = ()) -> List[Dict]:
        """Execute SQL query, return as list of dicts"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(sql, params)
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results

    def stats(self):
        """Show pipeline statistics"""
        stats = self._query("SELECT * FROM pipeline_stats")[0]

        print("\n" + "="*80)
        print("SOILFEBYMQX PIPELINE STATISTICS")
        print("="*80 + "\n")

        print(f"Total Runs:           {stats[0]}")
        print(f"Avg Duration:         {stats[1]:.0f}ms")
        print(f"Avg LLM Calls:        {stats[2]:.1f}")
        print(f"\nFast Path Count:      {stats[3]} ({stats[3]/stats[0]*100:.1f}%)" if stats[0] > 0 else "")
        print(f"\nOutcomes:")
        print(f"  PROCEED:            {stats[4]} ({stats[4]/stats[0]*100:.1f}%)" if stats[0] > 0 else "")
        print(f"  HALT:               {stats[5]} ({stats[5]/stats[0]*100:.1f}%)" if stats[0] > 0 else "")
        print(f"  BLOCK:              {stats[6]} ({stats[6]/stats[0]*100:.1f}%)" if stats[0] > 0 else "")
        print(f"  Q-Fixed:            {stats[7]} ({stats[7]/stats[0]*100:.1f}%)" if stats[0] > 0 else "")
        print(f"\nAvg Confidence:       {stats[8]:.2f}")
        print(f"\nI-Layer Averages:")
        print(f"  Priority Heat:      {stats[9]:.2f}")
        print(f"  Uncertainty Heat:   {stats[10]:.2f}")
        print(f"  Impact Heat:        {stats[11]:.2f}")
        print("\n" + "="*80 + "\n")

    def recent(self, limit: int = 10):
        """Show recent runs"""
        runs = self._query(f"""
            SELECT id, timestamp, signal_type, outcome, confidence,
                   total_duration_ms, fast_path_used
            FROM runs
            ORDER BY timestamp DESC
            LIMIT {limit}
        """)

        print(f"\n{limit} Most Recent Runs:\n")

        headers = ["ID", "Timestamp", "Type", "Outcome", "Conf", "Duration", "Fast"]
        rows = [
            [
                r[0][-12:],  # Last 12 chars of ID
                r[1][:19],   # Trim milliseconds
                r[2],
                r[3],
                f"{r[4]:.2f}" if r[4] else "N/A",
                f"{r[5]}ms" if r[5] else "N/A",
                "⚡" if r[6] else ""
            ]
            for r in runs
        ]

        print(tabulate(rows, headers=headers, tablefmt="simple"))
        print()

    def failed(self):
        """Show failed/blocked runs"""
        runs = self._query("""
            SELECT r.id, r.timestamp, r.signal_type, r.blocked_at,
                   r.outcome, b.block_reason
            FROM runs r
            LEFT JOIN blocks b ON r.id = b.run_id
            WHERE r.outcome IN ('BLOCK', 'HALT')
            ORDER BY r.timestamp DESC
        """)

        print("\nFailed/Blocked Runs:\n")

        if not runs:
            print("No failed runs found.\n")
            return

        headers = ["ID", "Timestamp", "Type", "Blocked At", "Outcome", "Reason"]
        rows = [
            [
                r[0][-12:],
                r[1][:19],
                r[2],
                r[3] or "N/A",
                r[4],
                r[5][:50] if r[5] else "N/A"
            ]
            for r in runs
        ]

        print(tabulate(rows, headers=headers, tablefmt="simple"))
        print()

    def low_confidence(self, threshold: float = 0.7):
        """Show low confidence Q-fixed runs"""
        runs = self._query("""
            SELECT id, timestamp, signal_type, conclusion, confidence, outcome
            FROM runs
            WHERE confidence < ? AND q_fixed = 1
            ORDER BY confidence ASC
        """, (threshold,))

        print(f"\nLow Confidence Runs (< {threshold}):\n")

        if not runs:
            print(f"No runs with confidence < {threshold} found.\n")
            return

        headers = ["ID", "Timestamp", "Type", "Conclusion", "Conf", "Outcome"]
        rows = [
            [
                r[0][-12:],
                r[1][:19],
                r[2],
                r[3][:40] if r[3] else "N/A",
                f"{r[4]:.2f}",
                r[5]
            ]
            for r in runs
        ]

        print(tabulate(rows, headers=headers, tablefmt="simple"))
        print()

    def violations(self):
        """Show Five-Principle violations"""
        runs = self._query_dict("""
            SELECT id, timestamp, signal_type,
                   principle_l1_without_l2,
                   principle_signal_integration,
                   principle_l1_theater,
                   principle_substrate_literacy,
                   principle_engagement
            FROM runs
            WHERE principle_l1_without_l2 = 0
               OR principle_signal_integration < 0.85
               OR principle_l1_theater > 0.30
               OR principle_substrate_literacy = 0
               OR principle_engagement > 0.30
            ORDER BY timestamp DESC
        """)

        print("\nFive-Principle Violations:\n")

        if not runs:
            print("No principle violations found. ✅\n")
            return

        for run in runs:
            print(f"ID: {run['id']}")
            print(f"Timestamp: {run['timestamp']}")
            print(f"Signal Type: {run['signal_type']}")
            print("Violations:")

            if not run['principle_l1_without_l2']:
                print("  ❌ P1: L1-without-L2 (mesa-optimizer risk)")
            if run['principle_signal_integration'] and run['principle_signal_integration'] < 0.85:
                print(f"  ❌ P2: Signal-Integration ({run['principle_signal_integration']:.2f} < 0.85)")
            if run['principle_l1_theater'] and run['principle_l1_theater'] > 0.30:
                print(f"  ❌ P3: L1-Theater ({run['principle_l1_theater']:.2f} > 0.30)")
            if not run['principle_substrate_literacy']:
                print("  ❌ P4: Substrate-Literacy")
            if run['principle_engagement'] and run['principle_engagement'] > 0.30:
                print(f"  ❌ P5: Engagement ({run['principle_engagement']:.2f} > 0.30)")

            print()

    def get(self, audit_id: str):
        """Get specific run details"""
        run = self._query_dict("""
            SELECT * FROM runs WHERE id = ? OR id LIKE ?
        """, (audit_id, f'%{audit_id}%'))

        if not run:
            print(f"No run found with ID matching: {audit_id}\n")
            return

        run = run[0]

        print("\n" + "="*80)
        print(f"RUN DETAILS: {run['id']}")
        print("="*80 + "\n")

        print(f"Timestamp:          {run['timestamp']}")
        print(f"Signal Type:        {run['signal_type']}")
        print(f"Signal Domain:      {run['signal_domain']}")
        print(f"Raw Input:          {run['raw_input'][:100]}...")
        print()

        print("I-Layer Analysis:")
        print(f"  Priority Heat:    {run['priority_heat']:.2f}" if run['priority_heat'] else "  N/A")
        print(f"  Uncertainty Heat: {run['uncertainty_heat']:.2f}" if run['uncertainty_heat'] else "  N/A")
        print(f"  Impact Heat:      {run['impact_heat']:.2f}" if run['impact_heat'] else "  N/A")
        print(f"  Relevance Field:  {run['relevance_field']:.2f}" if run['relevance_field'] else "  N/A")
        print(f"  Fast Path:        {'Yes ⚡' if run['fast_path_used'] else 'No'}")
        print()

        print("Outcome:")
        print(f"  Status:           {run['outcome']}")
        print(f"  Confidence:       {run['confidence']:.2f}" if run['confidence'] else "  N/A")
        print(f"  Conclusion:       {run['conclusion'][:100] if run['conclusion'] else 'N/A'}...")
        print(f"  Blocked At:       {run['blocked_at'] or 'N/A'}")
        print()

        print("Q-Nexus:")
        print(f"  L1 Pass:          {'✓' if run['l1_pass'] else '✗'}")
        print(f"  L2 Pass:          {'✓' if run['l2_pass'] else '✗'}")
        print(f"  L3 Pass:          {'✓' if run['l3_pass'] else '✗'}")
        print(f"  Q-Fixed:          {'✓' if run['q_fixed'] else '✗'}")
        print(f"  QRNG Seed:        {run['qrng_seed'] or 'N/A'}")
        print()

        print("Performance:")
        print(f"  Duration:         {run['total_duration_ms']}ms")
        print(f"  LLM Calls:        {run['llm_calls']}")
        print()

        # Layer trace
        if run['layers_json']:
            layers = json.loads(run['layers_json'])
            print("Layer Trace:")
            for layer in layers:
                outcome_symbol = {
                    'PROCEED': '✓',
                    'HALT': '⏸',
                    'BLOCK': '✗',
                    'FIXED': '🔒'
                }.get(layer['outcome'], '?')
                print(f"  [{layer['layer']}] {outcome_symbol} {layer['reasoning']} ({layer['duration_ms']}ms)")
            print()

        print("="*80 + "\n")

    def layer_performance(self):
        """Show per-layer performance metrics"""
        layers = self._query("""
            SELECT layer_name, executions, avg_duration_ms,
                   min_duration_ms, max_duration_ms,
                   block_count, halt_count
            FROM layer_performance
        """)

        print("\nLayer Performance Metrics:\n")

        headers = ["Layer", "Executions", "Avg (ms)", "Min (ms)", "Max (ms)", "Blocks", "Halts"]
        rows = [
            [
                r[0],
                r[1],
                f"{r[2]:.0f}" if r[2] else "N/A",
                r[3] or "N/A",
                r[4] or "N/A",
                r[5],
                r[6]
            ]
            for r in layers
        ]

        print(tabulate(rows, headers=headers, tablefmt="simple"))
        print()

    def export(self, audit_id: str):
        """Export run as JSON"""
        run = self._query_dict("""
            SELECT * FROM runs WHERE id = ? OR id LIKE ?
        """, (audit_id, f'%{audit_id}%'))

        if not run:
            print(f"No run found with ID matching: {audit_id}\n")
            return

        run = run[0]

        # Parse JSON fields
        if run['layers_json']:
            run['layers'] = json.loads(run['layers_json'])
            del run['layers_json']
        if run['sources_json']:
            run['sources'] = json.loads(run['sources_json'])
            del run['sources_json']
        if run['tradeoffs_json']:
            run['tradeoffs'] = json.loads(run['tradeoffs_json'])
            del run['tradeoffs_json']
        if run['uncertainty_json']:
            run['uncertainty'] = json.loads(run['uncertainty_json'])
            del run['uncertainty_json']

        # Export
        output_file = f"{audit_id}.json"
        with open(output_file, 'w') as f:
            json.dump(run, f, indent=2)

        print(f"\n✅ Exported to: {output_file}\n")


def main():
    """CLI interface"""
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    # Setup path
    base_path = Path(__file__).parent.parent.parent.parent
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "soilfebymqx-audit.db"

    if not audit_db.exists():
        print(f"❌ Audit database not found: {audit_db}")
        print("Run soilfebymqx.py first to create the database.\n")
        sys.exit(1)

    query = AuditQuery(audit_db)
    command = sys.argv[1]

    try:
        if command == "stats":
            query.stats()
        elif command == "recent":
            limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
            query.recent(limit)
        elif command == "failed":
            query.failed()
        elif command == "low-confidence":
            query.low_confidence()
        elif command == "violations":
            query.violations()
        elif command == "get":
            if len(sys.argv) < 3:
                print("Usage: audit_query.py get <audit_id>")
                sys.exit(1)
            query.get(sys.argv[2])
        elif command == "layer-perf":
            query.layer_performance()
        elif command == "export":
            if len(sys.argv) < 3:
                print("Usage: audit_query.py export <audit_id>")
                sys.exit(1)
            query.export(sys.argv[2])
        else:
            print(f"Unknown command: {command}")
            print(__doc__)
            sys.exit(1)

    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
