#!/usr/bin/env python3
"""
Computation Result Caching - Memoization Layer
Implementation of Expert Analysis Recommendation #3

Caches expensive computation results to avoid redundant processing.
Expected Impact: 20-40% reduction in repeated analyses

Usage:
    from computation_cache import cache_result, get_cached_result

    # Check cache
    cached = get_cached_result("expert-analysis", {"situation": "..."})
    if cached:
        return cached

    # Compute and cache
    result = expensive_operation()
    cache_result("expert-analysis", {"situation": "..."}, result)
"""

import os
import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from typing import Any, Optional, Dict

# Configuration
CACHE_DIR = resolve_path("_cache/computation")
DEFAULT_TTL_DAYS = 7  # Cache expires after 7 days
MAX_CACHE_SIZE_MB = 500  # Maximum cache size

# Expensive operations to cache
CACHEABLE_OPERATIONS = {
    'expert-analysis': {'ttl_days': 7, 'enabled': True},
    'kaizen-deep': {'ttl_days': 3, 'enabled': True},
    'integration-testing': {'ttl_days': 1, 'enabled': True},
    'code-generation': {'ttl_days': 7, 'enabled': True},
    'feature-ideas': {'ttl_days': 14, 'enabled': True},
}


class ComputationCache:
    """Simple file-based computation cache with TTL"""

    def __init__(self, cache_dir: Path = CACHE_DIR):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.stats_file = self.cache_dir / "cache_stats.json"
        self._load_stats()

    def _load_stats(self):
        """Load cache statistics"""
        if self.stats_file.exists():
            self.stats = json.loads(self.stats_file.read_text(encoding='utf-8'))
        else:
            self.stats = {
                'hits': 0,
                'misses': 0,
                'writes': 0,
                'evictions': 0,
                'last_cleanup': None
            }

    def _save_stats(self):
        """Save cache statistics"""
        self.stats_file.write_text(json.dumps(self.stats, indent=2), encoding='utf-8')

    def _compute_hash(self, operation: str, params: Dict[str, Any]) -> str:
        """Compute stable hash for operation + parameters"""
        # Sort params for stability
        params_str = json.dumps(params, sort_keys=True)
        combined = f"{operation}:{params_str}"
        return hashlib.sha256(combined.encode('utf-8')).hexdigest()[:16]

    def _get_cache_path(self, operation: str, cache_hash: str) -> Path:
        """Get cache file path"""
        return self.cache_dir / operation / f"{cache_hash}.json"

    def get(self, operation: str, params: Dict[str, Any], force_miss: bool = False) -> Optional[Any]:
        """
        Get cached result if available and not expired

        Args:
            operation: Operation name (e.g., "expert-analysis")
            params: Operation parameters (used for cache key)
            force_miss: Force cache miss (for testing)

        Returns:
            Cached result or None if not found/expired
        """
        if force_miss:
            self.stats['misses'] += 1
            self._save_stats()
            return None

        # Check if operation is cacheable
        if operation not in CACHEABLE_OPERATIONS:
            return None

        if not CACHEABLE_OPERATIONS[operation]['enabled']:
            return None

        cache_hash = self._compute_hash(operation, params)
        cache_path = self._get_cache_path(operation, cache_hash)

        if not cache_path.exists():
            self.stats['misses'] += 1
            self._save_stats()
            return None

        # Load cache entry
        try:
            entry = json.loads(cache_path.read_text(encoding='utf-8'))
        except Exception as e:
            print(f"Warning: Failed to load cache entry {cache_path}: {e}")
            self.stats['misses'] += 1
            self._save_stats()
            return None

        # Check TTL
        cached_at = datetime.fromisoformat(entry['cached_at'])
        ttl_days = CACHEABLE_OPERATIONS[operation]['ttl_days']
        expires_at = cached_at + timedelta(days=ttl_days)

        if datetime.now() > expires_at:
            # Expired - delete
            cache_path.unlink()
            self.stats['misses'] += 1
            self.stats['evictions'] += 1
            self._save_stats()
            return None

        # Cache hit!
        self.stats['hits'] += 1
        self._save_stats()

        return entry['result']

    def set(self, operation: str, params: Dict[str, Any], result: Any):
        """
        Cache computation result

        Args:
            operation: Operation name
            params: Operation parameters
            result: Result to cache (must be JSON-serializable)
        """
        if operation not in CACHEABLE_OPERATIONS:
            return

        if not CACHEABLE_OPERATIONS[operation]['enabled']:
            return

        cache_hash = self._compute_hash(operation, params)
        cache_path = self._get_cache_path(operation, cache_hash)

        # Create directory if needed
        cache_path.parent.mkdir(parents=True, exist_ok=True)

        # Create cache entry
        entry = {
            'operation': operation,
            'params_hash': cache_hash,
            'cached_at': datetime.now().isoformat(),
            'result': result
        }

        try:
            cache_path.write_text(json.dumps(entry, indent=2), encoding='utf-8')
            self.stats['writes'] += 1
            self._save_stats()
        except Exception as e:
            print(f"Warning: Failed to write cache entry {cache_path}: {e}")

    def clear(self, operation: Optional[str] = None):
        """Clear cache for operation (or all if None)"""
        if operation:
            op_dir = self.cache_dir / operation
            if op_dir.exists():
                for cache_file in op_dir.glob("*.json"):
                    cache_file.unlink()
                op_dir.rmdir()
        else:
            for op_dir in self.cache_dir.iterdir():
                if op_dir.is_dir():
                    for cache_file in op_dir.glob("*.json"):
                        cache_file.unlink()
                    op_dir.rmdir()

        self.stats = {
            'hits': 0,
            'misses': 0,
            'writes': 0,
            'evictions': 0,
            'last_cleanup': datetime.now().isoformat()
        }
        self._save_stats()

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = (self.stats['hits'] / total_requests * 100) if total_requests > 0 else 0

        # Calculate cache size
        total_size_bytes = sum(
            f.stat().st_size
            for f in self.cache_dir.rglob("*.json")
        )
        total_size_mb = total_size_bytes / (1024 * 1024)

        # Count entries per operation
        entries_by_op = {}
        for op in CACHEABLE_OPERATIONS:
            op_dir = self.cache_dir / op
            if op_dir.exists():
                entries_by_op[op] = len(list(op_dir.glob("*.json")))
            else:
                entries_by_op[op] = 0

        return {
            'hit_rate': f"{hit_rate:.1f}%",
            'total_requests': total_requests,
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'writes': self.stats['writes'],
            'evictions': self.stats['evictions'],
            'cache_size_mb': f"{total_size_mb:.2f}",
            'entries_by_operation': entries_by_op,
            'last_cleanup': self.stats['last_cleanup']
        }


# Global cache instance
_cache = ComputationCache()


# Convenience functions
def get_cached_result(operation: str, params: Dict[str, Any], force_miss: bool = False) -> Optional[Any]:
    """Get cached computation result"""
    return _cache.get(operation, params, force_miss)


def cache_result(operation: str, params: Dict[str, Any], result: Any):
    """Cache computation result"""
    _cache.set(operation, params, result)


def clear_cache(operation: Optional[str] = None):
    """Clear cache"""
    _cache.clear(operation)


def get_cache_stats() -> Dict[str, Any]:
    """Get cache statistics"""
    return _cache.get_stats()


def main():
    """CLI for cache management"""
    import argparse

    parser = argparse.ArgumentParser(description="Computation Cache Management")
    parser.add_argument("--stats", action="store_true", help="Show cache statistics")
    parser.add_argument("--clear", nargs='?', const='all', help="Clear cache (optionally specify operation)")

    args = parser.parse_args()

    if args.stats:
        stats = get_cache_stats()
        print("Computation Cache Statistics:")
        print(f"  Hit Rate: {stats['hit_rate']}")
        print(f"  Total Requests: {stats['total_requests']}")
        print(f"  Hits: {stats['hits']}")
        print(f"  Misses: {stats['misses']}")
        print(f"  Writes: {stats['writes']}")
        print(f"  Evictions: {stats['evictions']}")
        print(f"  Cache Size: {stats['cache_size_mb']} MB")
        print(f"  Entries by Operation:")
        for op, count in stats['entries_by_operation'].items():
            print(f"    {op}: {count}")

    elif args.clear:
        operation = None if args.clear == 'all' else args.clear
        clear_cache(operation)
        print(f"[OK] Cache cleared{' for ' + operation if operation else ''}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
