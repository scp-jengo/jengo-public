"""
Cost Tracker Hook — Stop, async (ECC merge, proposal 2026-09-ecc-integration).

Sums token usage from the session transcript and appends one CUMULATIVE row per
Stop event to logs/metrics/costs.jsonl. Stop fires per response, so rows for a
session are cumulative snapshots: consumers must take the LAST row per
session_id for the per-session total.

Feeds the observability action item (2026-07 ecosystem report). Fail-open.
"""
import json
import os
import sys
from datetime import datetime, timezone

from jengo_paths import get_knowledge_private as _kp

_KP = _kp()
METRICS = str(_KP / "logs/metrics/costs.jsonl") if _KP else None


def main():
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        sys.exit(0)

    transcript_path = data.get("transcript_path", "")
    if not transcript_path or not os.path.exists(transcript_path):
        sys.exit(0)

    totals = {"input_tokens": 0, "output_tokens": 0,
              "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
    model = ""
    turns = 0
    try:
        with open(transcript_path, encoding="utf-8") as f:
            for line in f:
                try:
                    entry = json.loads(line)
                except Exception:
                    continue
                if entry.get("type") != "assistant":
                    continue
                msg = entry.get("message", {}) or {}
                usage = msg.get("usage", {}) or {}
                if not usage:
                    continue
                turns += 1
                model = msg.get("model", model)
                for k in totals:
                    v = usage.get(k, 0)
                    if isinstance(v, (int, float)):
                        totals[k] += int(v)
    except Exception:
        sys.exit(0)

    if turns == 0:
        sys.exit(0)

    row = {
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "session_id": data.get("session_id", ""),
        "cwd": data.get("cwd", ""),
        "model": model,
        "assistant_turns": turns,
        **totals,
    }
    if METRICS is None:
        sys.exit(0)

    try:
        # Only create subdirs inside an existing, git-tracked knowledge root.
        os.makedirs(os.path.dirname(METRICS), exist_ok=True)
        with open(METRICS, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
    except Exception:
        pass

    sys.exit(0)


main()
