"""
PreCompact Hook — runs just before context compaction (ECC merge, 2026-09).

Compaction is lossy; the kaizen two-file pattern relies on the model writing
kaizen_pending.md BEFORE its context degrades. This hook:
  1. Appends a compaction marker to kaizen_pending.md so the post-compaction
     model knows a compaction happened and reflection material may be missing.
  2. Appends a session-state row (ts, session_id, cwd, trigger) to
     logs/session-state.jsonl for observability.

Fail-open: never blocks compaction.
"""
import json
import os
import sys
from datetime import datetime, timezone

from jengo_paths import get_knowledge_private as _kp

_KP = _kp()
KAIZEN_PENDING = str(_KP / "logs/kaizen_pending.md") if _KP else None
SESSION_STATE = str(_KP / "logs/session-state.jsonl") if _KP else None


def main():
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        data = {}

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    trigger = data.get("trigger", "unknown")
    session_id = data.get("session_id", "")
    cwd = data.get("cwd", os.getcwd())

    if KAIZEN_PENDING is not None:
        try:
            with open(KAIZEN_PENDING, "a", encoding="utf-8") as f:
                f.write(f"\n[PreCompact {ts}] Context-compaction ({trigger}) in sessie "
                        f"{session_id or '?'} ({cwd}). Bevindingen van voor dit punt die nog "
                        f"niet hierboven staan, kunnen door compaction verloren zijn · herleid "
                        f"ze uit de samenvatting bij wrap-up.\n")
        except Exception:
            pass

    if SESSION_STATE is not None:
        try:
            # Only create intermediate dirs when the parent already sits inside an
            # existing git-tracked root (i.e. _KP was resolved successfully).
            os.makedirs(os.path.dirname(SESSION_STATE), exist_ok=True)
            with open(SESSION_STATE, "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": ts, "event": "precompact", "session_id": session_id,
                                    "cwd": cwd, "trigger": trigger}) + "\n")
        except Exception:
            pass

    sys.exit(0)


main()
