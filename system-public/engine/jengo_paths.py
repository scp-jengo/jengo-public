"""
jengo_paths.py - shared path resolver for Jengo engine hooks.

Resolves the knowledge and identity repo roots without hard-coding a drive
or user-specific path. Used by all engine hooks so they work on any machine
(dev machine, server, CI, etc.).

Priority order for each repo root:
  1. Environment variable  JENGO_KNOWLEDGE_DIR / JENGO_IDENTITY_DIR
     (the older names KNOWLEDGE_PRIVATE / IDENTITY_PRIVATE are still honoured)
  2. A sibling directory of the system repo that contains this engine folder
  3. JENGO_ROOT/<name> when JENGO_ROOT is set

Returns None when no candidate exists - callers must skip gracefully.
Never creates directories; that is the caller's responsibility.
"""
from __future__ import annotations

import os
from pathlib import Path

# This file lives in <system-repo>/engine/jengo_paths.py: its parent is engine/,
# its grandparent is the system repo, and its great-grandparent is the root
# folder that also holds the knowledge and identity repos.
_ENGINE_DIR = Path(__file__).resolve().parent
_SYSTEM_REPO = _ENGINE_DIR.parent
_SIBLING_ROOT = _SYSTEM_REPO.parent

_KNOWLEDGE_NAMES = ("jengo-knowledge", "jengo-knowledge-public", "knowledge")
_IDENTITY_NAMES = ("jengo-identity", "jengo-identity-public", "identity")


def _first_existing(*candidates: Path | str | None) -> Path | None:
    for c in candidates:
        if c is None:
            continue
        p = Path(c)
        if p.exists():
            return p
    return None


def _resolve(env_names: tuple[str, ...], dir_names: tuple[str, ...]) -> Path | None:
    for name in env_names:
        env = os.environ.get(name)
        if env and Path(env).exists():
            return Path(env)
    roots = [_SIBLING_ROOT]
    if os.environ.get("JENGO_ROOT"):
        roots.append(Path(os.environ["JENGO_ROOT"]))
    return _first_existing(*[r / n for r in roots for n in dir_names])


def get_knowledge_private() -> Path | None:
    """Return the knowledge repo root, or None if not found."""
    return _resolve(("JENGO_KNOWLEDGE_DIR", "KNOWLEDGE_PRIVATE"), _KNOWLEDGE_NAMES)


def get_identity_private() -> Path | None:
    """Return the identity repo root, or None if not found."""
    return _resolve(("JENGO_IDENTITY_DIR", "IDENTITY_PRIVATE"), _IDENTITY_NAMES)
