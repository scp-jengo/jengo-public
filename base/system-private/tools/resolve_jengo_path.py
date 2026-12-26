#!/usr/bin/env python3
"""
Jengo Path Resolver - Python Edition
Maps legacy C:/scripts paths to jengo repository paths

Usage:
    from resolve_jengo_path import resolve_path

    # Resolve a legacy path
    new_path = resolve_path("C:/scripts/agentidentity/state/consciousness.json")

    # Get a jengo module path
    identity_path = resolve_path("identity_private")
"""

import json
from pathlib import Path
from typing import Union, Optional

# Path to JENGO_PATHS.json (relative to this script)
PATHS_JSON = Path(__file__).parent.parent.parent / "jengo-registry-machine" / "JENGO_PATHS.json"


class PathResolver:
    """Singleton path resolver for Jengo"""

    _instance = None
    _paths = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_paths()
        return cls._instance

    def _load_paths(self):
        """Load JENGO_PATHS.json"""
        if not PATHS_JSON.exists():
            raise FileNotFoundError(f"JENGO_PATHS.json not found at {PATHS_JSON}")

        with open(PATHS_JSON, 'r', encoding='utf-8') as f:
            self._paths = json.load(f)

    def resolve(self, path: Union[str, Path]) -> Path:
        """
        Resolve a path to its jengo equivalent

        Args:
            path: Legacy C:/scripts path, module name, or key file name

        Returns:
            Resolved Path object

        Raises:
            ValueError: If path cannot be resolved
        """
        path_str = str(path).replace('\\', '/')

        # Check legacy file mappings first (exact match)
        if 'legacy_file_mappings' in self._paths:
            if path_str in self._paths['legacy_file_mappings']:
                resolved = self._paths['legacy_file_mappings'][path_str]
                if resolved == "SECURITY_REVIEW_REQUIRED":
                    raise ValueError(f"Path {path_str} requires security review before use")
                return Path(resolved)

        # Check key files
        if path_str in self._paths.get('key_files', {}):
            return Path(self._paths['key_files'][path_str])

        # Check modules
        if path_str in self._paths.get('modules', {}):
            return Path(self._paths['modules'][path_str])

        # Check logical path mappings (for relative paths like "agentidentity/state")
        if 'logical_path_mappings' in self._paths:
            if path_str in self._paths['logical_path_mappings']:
                return Path(self._paths['logical_path_mappings'][path_str])

            # Try partial match for logical paths (e.g., "agentidentity/state/file.json")
            for logical_path, real_path in sorted(self._paths['logical_path_mappings'].items(), key=lambda x: len(x[0]), reverse=True):
                if path_str.startswith(logical_path + '/'):
                    suffix = path_str[len(logical_path)+1:]
                    return Path(real_path) / suffix

        # Try partial path matching (for paths within directories)
        for legacy_path, new_path in self._paths.get('legacy_file_mappings', {}).items():
            if new_path == "SECURITY_REVIEW_REQUIRED":
                continue
            if path_str.startswith(legacy_path):
                # Replace the legacy prefix with the new path
                suffix = path_str[len(legacy_path):].lstrip('/')
                if suffix:
                    return Path(new_path) / suffix
                else:
                    return Path(new_path)

        # No mapping found
        raise ValueError(f"Cannot resolve path: {path_str}. No mapping found in JENGO_PATHS.json")

    def get_module(self, module_name: str) -> Path:
        """Get a jengo module path by name"""
        if module_name not in self._paths.get('modules', {}):
            raise ValueError(f"Unknown module: {module_name}")
        return Path(self._paths['modules'][module_name])

    def get_key_file(self, file_key: str) -> Path:
        """Get a key file path by key"""
        if file_key not in self._paths.get('key_files', {}):
            raise ValueError(f"Unknown key file: {file_key}")
        return Path(self._paths['key_files'][file_key])


# Global singleton instance
_resolver = PathResolver()


def resolve_path(path: Union[str, Path]) -> Path:
    """
    Convenience function to resolve a path

    Args:
        path: Legacy path, module name, or key file name

    Returns:
        Resolved Path object
    """
    return _resolver.resolve(path)


def get_module(module_name: str) -> Path:
    """Convenience function to get a module path"""
    return _resolver.get_module(module_name)


def get_key_file(file_key: str) -> Path:
    """Convenience function to get a key file path"""
    return _resolver.get_key_file(file_key)


if __name__ == "__main__":
    # Test the resolver
    print("=" * 80)
    print("JENGO PATH RESOLVER - PYTHON")
    print("=" * 80)
    print()

    test_paths = [
        "C:/scripts/agentidentity/state/consciousness.json",
        "C:/scripts/_machine/reflection.log.md",
        "C:/scripts/tools/vault.ps1",
        "identity_private",
        "core_identity",
    ]

    for test_path in test_paths:
        try:
            resolved = resolve_path(test_path)
            print(f"[OK] {test_path}")
            print(f"  -> {resolved}")
            print(f"  Exists: {resolved.exists()}")
        except ValueError as e:
            print(f"[X] {test_path}")
            print(f"  Error: {e}")
        print()

    print("=" * 80)
