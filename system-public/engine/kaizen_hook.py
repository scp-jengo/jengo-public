"""
Kaizen Hook — Stop (async)
Runs at end of every Claude Code session (Stop event).

Two-file pattern:
  1. During session: Jengo writes meaningful content to KAIZEN_PENDING
  2. At session end: this hook reads pending file, writes rich log entry, clears pending
  3. If no pending file OR num_turns <= MIN_TURNS: skip (don't spam log with empty entries)
"""
import sys
import json
from pathlib import Path
from datetime import datetime

from jengo_paths import get_knowledge_private as _kp

_KP = _kp()
REFLECTION_LOG = (_KP / "logs/reflection.log.md") if _KP else None
KAIZEN_PENDING = (_KP / "logs/kaizen_pending.md") if _KP else None
MIN_TURNS = 2  # Skip sessions with 1 turn (trivial / startup-only)


def main():
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        data = {}

    stop_reason = data.get("stop_reason", "end_turn")
    num_turns = data.get("num_turns", 0)

    # Try to parse num_turns as int
    try:
        num_turns_int = int(num_turns)
    except (ValueError, TypeError):
        num_turns_int = 0

    # Skip entirely when knowledge-private root was not found
    if KAIZEN_PENDING is None or REFLECTION_LOG is None:
        sys.exit(0)

    # Read pending content if available
    pending_content = ""
    if KAIZEN_PENDING.exists():
        try:
            pending_content = KAIZEN_PENDING.read_text(encoding="utf-8").strip()
            KAIZEN_PENDING.unlink()  # Clear after reading
        except Exception:
            pending_content = ""

    # Skip if no content AND session was trivial
    if not pending_content and num_turns_int <= MIN_TURNS:
        sys.exit(0)

    if not REFLECTION_LOG.exists():
        sys.exit(0)

    ts = datetime.now().strftime("%Y-%m-%d %H:%M")

    if pending_content:
        entry = (
            f"\n## {ts} — [KAIZEN:SESSION]\n"
            f"**Turns:** {num_turns} | **Stop:** {stop_reason}\n\n"
            f"{pending_content}\n"
        )
    else:
        # Meaningful session (> MIN_TURNS) but no pending content written
        entry = (
            f"\n## {ts} — [KAIZEN:SESSION — geen reflectie geschreven]\n"
            f"**Turns:** {num_turns} | **Stop:** {stop_reason}\n"
            f"Sessie had {num_turns} turns maar geen kaizen_pending.md aangemaakt.\n"
        )

    try:
        current = REFLECTION_LOG.read_text(encoding="utf-8")
        # Prepend entry (newest first)
        updated = entry.lstrip("\n") + "\n" + current
        REFLECTION_LOG.write_text(updated, encoding="utf-8")
    except Exception:
        pass

    sys.exit(0)


main()
