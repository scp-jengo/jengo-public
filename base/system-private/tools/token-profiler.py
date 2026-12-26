#!/usr/bin/env python3
"""
Token Usage Profiler
Implementation of Expert Analysis Recommendation #4 (Measurement)

Profiles token consumption across operations to identify optimization targets.
"Measure before optimizing" - Donald Knuth

Usage:
    from token_profiler import log_token_usage, get_usage_stats

    # Log token usage
    log_token_usage("expert-analysis", input_tokens=1500, output_tokens=8000)

    # Get statistics
    stats = get_usage_stats()
"""

import json
from pathlib import Path
from datetime import datetime

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from typing import Dict, List, Optional

# Configuration
LOG_DIR = resolve_path("_cache/token-profiling")
LOG_FILE = LOG_DIR / "token_usage.jsonl"  # JSON Lines format


class TokenProfiler:
    """Profile token consumption across operations"""

    def __init__(self, log_file: Path = LOG_FILE):
        self.log_file = log_file
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

    def log(self, operation: str, input_tokens: int, output_tokens: int, metadata: Optional[Dict] = None):
        """
        Log token usage for an operation

        Args:
            operation: Operation name (e.g., "expert-analysis", "code-generation")
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            metadata: Optional metadata (e.g., {"query": "...", "result_count": 5})
        """
        entry = {
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'total_tokens': input_tokens + output_tokens,
            'metadata': metadata or {}
        }

        # Append to JSONL file
        with self.log_file.open('a', encoding='utf-8') as f:
            f.write(json.dumps(entry) + '\n')

    def get_entries(self, operation: Optional[str] = None, limit: Optional[int] = None) -> List[Dict]:
        """
        Get logged entries

        Args:
            operation: Filter by operation (None = all)
            limit: Maximum entries to return (None = all)

        Returns:
            List of log entries
        """
        if not self.log_file.exists():
            return []

        entries = []
        with self.log_file.open('r', encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                entry = json.loads(line)

                if operation and entry['operation'] != operation:
                    continue

                entries.append(entry)

                if limit and len(entries) >= limit:
                    break

        return entries

    def get_stats(self) -> Dict:
        """
        Get token usage statistics

        Returns:
            Statistics dictionary with per-operation breakdown
        """
        entries = self.get_entries()

        if not entries:
            return {
                'total_entries': 0,
                'total_tokens': 0,
                'by_operation': {}
            }

        # Aggregate by operation
        by_operation = {}
        total_tokens = 0

        for entry in entries:
            op = entry['operation']
            tokens = entry['total_tokens']

            if op not in by_operation:
                by_operation[op] = {
                    'count': 0,
                    'total_tokens': 0,
                    'input_tokens': 0,
                    'output_tokens': 0,
                    'avg_tokens': 0
                }

            by_operation[op]['count'] += 1
            by_operation[op]['total_tokens'] += tokens
            by_operation[op]['input_tokens'] += entry['input_tokens']
            by_operation[op]['output_tokens'] += entry['output_tokens']

            total_tokens += tokens

        # Calculate averages
        for op in by_operation:
            count = by_operation[op]['count']
            by_operation[op]['avg_tokens'] = by_operation[op]['total_tokens'] / count

        # Sort by total tokens (descending)
        by_operation = dict(sorted(
            by_operation.items(),
            key=lambda x: x[1]['total_tokens'],
            reverse=True
        ))

        return {
            'total_entries': len(entries),
            'total_tokens': total_tokens,
            'by_operation': by_operation
        }

    def clear(self):
        """Clear all logged data"""
        if self.log_file.exists():
            self.log_file.unlink()


# Global profiler instance
_profiler = TokenProfiler()


# Convenience functions
def log_token_usage(operation: str, input_tokens: int, output_tokens: int, metadata: Optional[Dict] = None):
    """Log token usage"""
    _profiler.log(operation, input_tokens, output_tokens, metadata)


def get_usage_stats() -> Dict:
    """Get token usage statistics"""
    return _profiler.get_stats()


def get_usage_entries(operation: Optional[str] = None, limit: Optional[int] = None) -> List[Dict]:
    """Get logged entries"""
    return _profiler.get_entries(operation, limit)


def clear_usage_logs():
    """Clear all logs"""
    _profiler.clear()


def main():
    """CLI for token profiling"""
    import argparse

    parser = argparse.ArgumentParser(description="Token Usage Profiler")
    parser.add_argument("--stats", action="store_true", help="Show token usage statistics")
    parser.add_argument("--operation", help="Filter by operation")
    parser.add_argument("--clear", action="store_true", help="Clear all logs")

    args = parser.parse_args()

    if args.clear:
        clear_usage_logs()
        print("[OK] Token usage logs cleared")
        return

    if args.stats:
        stats = get_usage_stats()

        print("Token Usage Statistics")
        print("=" * 60)
        print(f"Total Entries: {stats['total_entries']}")
        print(f"Total Tokens: {stats['total_tokens']:,}")
        print()

        if stats['by_operation']:
            print("By Operation:")
            print(f"{'Operation':<30} {'Count':<8} {'Total Tokens':<15} {'Avg Tokens':<12}")
            print("-" * 60)

            for op, data in stats['by_operation'].items():
                print(f"{op:<30} {data['count']:<8} {data['total_tokens']:,<15} {data['avg_tokens']:,.0f}")

        return

    parser.print_help()


if __name__ == "__main__":
    main()
