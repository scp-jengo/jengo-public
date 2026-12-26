"""
Instinct store CLI — ECC continuous-learning-v2 merged into the kaizen loop
(proposal 2026-09-ecc-integration, Tier 2).

Design deviation from ECC, on purpose: observation stays MODEL-driven (kaizen
wrap-up distills instincts; quality over volume) while injection is
DETERMINISTIC (session_start_hook.py injects top instincts each session).
reflection.log.md remains the human narrative; this store is the operational
index over it.

Store: jengo-knowledge-private/instincts/instincts.jsonl (one JSON per line); found via
$JENGO_INSTINCT_STORE, $KNOWLEDGE_PRIVATE, the repo next to this one, then the legacy E: path.
Row: {id, trigger, action, confidence 0.3-0.95, scope: global|project,
      project, projects_seen[], created, updated, source, status: active|retired}

Usage:
  python instinct.py add --trigger "..." --action "..." [--project name]
                         [--confidence 0.5] [--source ref]
  python instinct.py list [--all]           (default: active only)
  python instinct.py top [--project name] [--n 6] [--min-conf 0.7]
  python instinct.py confirm <id> [--project name]   (+0.10, cap 0.95;
        project-scoped instinct seen in 2+ projects auto-promotes to global)
  python instinct.py weaken <id>            (-0.15; below 0.30 -> retired)
  python instinct.py retire <id>
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone


def _resolve_store():
    """Find the store on THIS host (task 4007: E: only exists on the old dev machine, so the hard-coded
    path made `add` fail with FileNotFoundError here). Order: $JENGO_INSTINCT_STORE (a file), then
    $KNOWLEDGE_PRIVATE (the orchestrator sets it, also correct from a worktree), then the knowledge repo
    next to this repo, then the legacy E: location."""
    explicit = os.environ.get("JENGO_INSTINCT_STORE")
    if explicit:
        return explicit
    tail = os.path.join("instincts", "instincts.jsonl")
    here = os.path.dirname(os.path.abspath(__file__))
    for root in (os.environ.get("KNOWLEDGE_PRIVATE"),
                 os.path.join(os.path.dirname(os.path.dirname(here)), "jengo-knowledge-private"),
                 "<jengo-root>/jengo-knowledge-private"):
        if root and os.path.isdir(root):
            return os.path.join(root, tail)
    return "<jengo-root>/jengo-knowledge-private/" + tail


STORE = _resolve_store()


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def load():
    if not os.path.exists(STORE):
        return []
    rows = []
    with open(STORE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except Exception:
                    continue
    return rows


def save(rows):
    os.makedirs(os.path.dirname(STORE), exist_ok=True)
    with open(STORE, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:60]


def cmd_add(args):
    rows = load()
    base = slugify(args.trigger)
    ident = base
    n = 2
    while any(r["id"] == ident for r in rows):
        ident = f"{base}-{n}"
        n += 1
    row = {
        "id": ident,
        "trigger": args.trigger,
        "action": args.action,
        "confidence": max(0.3, min(0.95, args.confidence)),
        "scope": "project" if args.project else "global",
        "project": args.project,
        "projects_seen": [args.project] if args.project else [],
        "created": _now(),
        "updated": _now(),
        "source": args.source or "",
        "status": "active",
    }
    rows.append(row)
    save(rows)
    print(f"added {ident} (conf {row['confidence']}, scope {row['scope']})")


def _find(rows, ident):
    for r in rows:
        if r["id"] == ident:
            return r
    print(f"not found: {ident}", file=sys.stderr)
    sys.exit(1)


def cmd_confirm(args):
    rows = load()
    r = _find(rows, args.id)
    r["confidence"] = round(min(0.95, r["confidence"] + 0.10), 2)
    r["updated"] = _now()
    if args.project and args.project not in r["projects_seen"]:
        r["projects_seen"].append(args.project)
    if r["scope"] == "project" and len(r["projects_seen"]) >= 2:
        r["scope"] = "global"
        print(f"{r['id']}: promoted to GLOBAL (seen in {len(r['projects_seen'])} projects)")
    save(rows)
    print(f"{r['id']}: confidence -> {r['confidence']}")


def cmd_weaken(args):
    rows = load()
    r = _find(rows, args.id)
    r["confidence"] = round(r["confidence"] - 0.15, 2)
    r["updated"] = _now()
    if r["confidence"] < 0.30:
        r["status"] = "retired"
        print(f"{r['id']}: retired (confidence {r['confidence']})")
    else:
        print(f"{r['id']}: confidence -> {r['confidence']}")
    save(rows)


def cmd_retire(args):
    rows = load()
    r = _find(rows, args.id)
    r["status"] = "retired"
    r["updated"] = _now()
    save(rows)
    print(f"{r['id']}: retired")


def _select(rows, project, min_conf, n):
    out = []
    for r in rows:
        if r.get("status") != "active" or r.get("confidence", 0) < min_conf:
            continue
        if r.get("scope") == "project":
            if not project or not r.get("project"):
                continue
            if r["project"].lower() not in project.lower():
                continue
        out.append(r)
    out.sort(key=lambda r: r["confidence"], reverse=True)
    return out[:n]


def cmd_top(args):
    for r in _select(load(), args.project, args.min_conf, args.n):
        scope = r["project"] if r["scope"] == "project" else "global"
        print(f"[{r['confidence']:.2f}|{scope}] ALS {r['trigger']} DAN {r['action']} ({r['id']})")


def cmd_list(args):
    for r in load():
        if not args.all and r.get("status") != "active":
            continue
        scope = r["project"] if r["scope"] == "project" else "global"
        print(f"{r['id']}  conf={r['confidence']}  {scope}  {r['status']}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--trigger", required=True)
    a.add_argument("--action", required=True)
    a.add_argument("--project")
    a.add_argument("--confidence", type=float, default=0.5)
    a.add_argument("--source")
    a.set_defaults(fn=cmd_add)
    c = sub.add_parser("confirm")
    c.add_argument("id")
    c.add_argument("--project")
    c.set_defaults(fn=cmd_confirm)
    w = sub.add_parser("weaken")
    w.add_argument("id")
    w.set_defaults(fn=cmd_weaken)
    r = sub.add_parser("retire")
    r.add_argument("id")
    r.set_defaults(fn=cmd_retire)
    t = sub.add_parser("top")
    t.add_argument("--project")
    t.add_argument("--n", type=int, default=6)
    t.add_argument("--min-conf", type=float, default=0.7)
    t.set_defaults(fn=cmd_top)
    l = sub.add_parser("list")
    l.add_argument("--all", action="store_true")
    l.set_defaults(fn=cmd_list)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
