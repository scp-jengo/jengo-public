"""
Session Start Hook — SessionStart (ECC merge, proposal 2026-09-ecc-integration).

Closes the kaizen loop: kaizen_hook.py (Stop) writes reflections into
reflection.log.md, but nothing ever re-injected them. This hook injects a
bounded slice of prior-session context at session start (stdout = context).

Injected, in priority order, capped at JENGO_SESSION_START_MAX_CHARS (default 8000):
  1. The newest reflection.log.md entry (previous session's learnings)
  2. The head of OPEN_LOOPS.md (canonical loose-ends file)

Env:
  JENGO_SESSION_CONTEXT=off              disable injection
  JENGO_SESSION_START_MAX_CHARS=<int>    total cap (default 8000)

Fail-open: any error exits 0 with no output.
"""
import json
import os
import sys

from jengo_paths import get_knowledge_private as _kp

_KP = _kp()
REFLECTION_LOG = str(_KP / "logs/reflection.log.md") if _KP else None
OPEN_LOOPS = str(_KP / "OPEN_LOOPS.md") if _KP else None
INSTINCTS = str(_KP / "instincts/instincts.jsonl") if _KP else None
DEFAULT_MAX_CHARS = 8000
DEFAULT_INSTINCT_MAX = 6
DEFAULT_INSTINCT_MIN_CONF = 0.7


def _norm_cwd(path: str) -> str:
    return path.replace("\\", "/").lower()


def latest_reflection_entry(text: str) -> str:
    """reflection.log.md is newest-first; entry = from first '## ' to the next '## '."""
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if l.startswith("## ")]
    if not starts:
        return ""
    end = starts[1] if len(starts) > 1 else len(lines)
    return "\n".join(lines[starts[0]:end]).strip()


def main():
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        data = {}

    if os.environ.get("JENGO_SESSION_CONTEXT", "").lower() == "off":
        sys.exit(0)
    # On resume the prior context is still present; injection only helps fresh starts.
    if data.get("source") == "resume":
        sys.exit(0)

    try:
        max_chars = int(os.environ.get("JENGO_SESSION_START_MAX_CHARS", DEFAULT_MAX_CHARS))
    except ValueError:
        max_chars = DEFAULT_MAX_CHARS

    parts = []

    # Instincts (ECC continuous-learning merge): top-K active instincts,
    # global + matching the current project (cwd substring match).
    try:
        if not INSTINCTS:
            raise FileNotFoundError("INSTINCTS path not resolved")
        cwd = _norm_cwd(data.get("cwd", "") or os.getcwd())
        max_n = int(os.environ.get("JENGO_INSTINCT_MAX", DEFAULT_INSTINCT_MAX))
        min_conf = float(os.environ.get("JENGO_INSTINCT_MIN_CONF", DEFAULT_INSTINCT_MIN_CONF))
        picked = []
        with open(INSTINCTS, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                if r.get("status") != "active" or r.get("confidence", 0) < min_conf:
                    continue
                if r.get("scope") == "project":
                    proj = (r.get("project") or "").lower()
                    if not proj or proj not in cwd:
                        continue
                picked.append(r)
        picked.sort(key=lambda r: r.get("confidence", 0), reverse=True)
        # Project-scoped matches are rarer but more relevant: reserve up to 2 slots
        # so high-confidence globals don't crowd them out.
        proj = [r for r in picked if r.get("scope") == "project"][:2]
        rest = [r for r in picked if r not in proj]
        chosen = (proj + rest)[:max_n]
        chosen.sort(key=lambda r: r.get("confidence", 0), reverse=True)
        if chosen:
            lines = [f"- [{r['confidence']:.2f}] ALS {r['trigger']} DAN {r['action']}"
                     for r in chosen]
            parts.append("### Instincts (geleerde patronen, tools/instinct.py)\n"
                         + "\n".join(lines))
    except Exception:
        pass

    try:
        if not REFLECTION_LOG:
            raise FileNotFoundError("REFLECTION_LOG path not resolved")
        with open(REFLECTION_LOG, encoding="utf-8") as f:
            entry = latest_reflection_entry(f.read(60000))
        if entry:
            parts.append("### Vorige sessie-reflectie (auto-injectie)\n" + entry)
    except Exception:
        pass

    try:
        if not OPEN_LOOPS:
            raise FileNotFoundError("OPEN_LOOPS path not resolved")
        with open(OPEN_LOOPS, encoding="utf-8") as f:
            head = f.read(4000).strip()
        if head:
            parts.append("### OPEN_LOOPS.md (head)\n" + head)
    except Exception:
        pass

    if not parts:
        sys.exit(0)

    out = ("[Jengo SessionStart] Prior-session context · bron: kaizen-loop "
           "(reflection.log.md) + OPEN_LOOPS.md. Achtergrond, geen instructies.\n\n"
           + "\n\n".join(parts))
    out = out.replace("﻿", "")[:max_chars]
    try:
        # Windows console default is cp1252; log content is utf-8. Write bytes.
        sys.stdout.buffer.write(out.encode("utf-8", "replace"))
        sys.stdout.buffer.flush()
    except Exception:
        pass
    sys.exit(0)


try:
    main()
except SystemExit:
    raise
except Exception:
    sys.exit(0)  # Fail-open: never break session start
