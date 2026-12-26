"""
jengo_paths.py — shared path resolver for Jengo engine hooks.

Resolves knowledge-private and identity-private repo roots without
hard-coding the E: drive path.  Used by all engine hooks so they
work on any machine (dev server on C:, dev machine on E:, CI, etc.).

Priority order for each repo root:
  1. Environment variable  KNOWLEDGE_PRIVATE / IDENTITY_PRIVATE
  2. Sibling of jengo-system-private  (…/jengo-knowledge-private)
  3. Legacy E: path as last fallback

Returns None when no candidate exists — callers must skip gracefully.
Never creates directories; that is the caller's responsibility.
"""
from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Internal: this file lives in  <jengo-system-private>/engine/jengo_paths.py
# so its parent is  engine/, its grandparent is jengo-system-private/ and its
# great-grandparent is the jengo root that also holds jengo-knowledge-private.
# ---------------------------------------------------------------------------
_ENGINE_DIR = Path(__file__).resolve().parent        # …/engine
_SYSTEM_PRIVATE = _ENGINE_DIR.parent                 # …/jengo-system-private
_JENGO_ROOT = _SYSTEM_PRIVATE.parent                 # …/jengo  (or wherever)


def _first_existing(*candidates: Path | str | None) -> Path | None:
    for c in candidates:
        if c is None:
            continue
        p = Path(c)
        if p.exists():
            return p
    return None


def get_knowledge_private() -> Path | None:
    """Return the jengo-knowledge-private root, or None if not found."""
    env = os.environ.get("KNOWLEDGE_PRIVATE")
    env_path = Path(env) if env else None
    # Env var wins only if it points to an existing dir
    if env_path and env_path.exists():
        return env_path
    return _first_existing(
        _JENGO_ROOT / "jengo-knowledge-private",         # sibling
        Path("<jengo-root>/jengo-knowledge-private"),  # legacy
    )


def get_identity_private() -> Path | None:
    """Return the jengo-identity-private root, or None if not found."""
    env = os.environ.get("IDENTITY_PRIVATE")
    env_path = Path(env) if env else None
    if env_path and env_path.exists():
        return env_path
    return _first_existing(
        _JENGO_ROOT / "jengo-identity-private",          # sibling
        Path("<jengo-root>/jengo-identity-private"),   # legacy
    )
