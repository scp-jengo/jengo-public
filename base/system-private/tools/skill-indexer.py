#!/usr/bin/env python
"""skill-indexer.py -- scans Jengo's skill locations and writes a searchable index.

Jengo's skill files live in up to three places with no single catalog (JengoWork
task 1961). This script scans all three, reads each skill's name/description from
its YAML frontmatter, and writes a flat skills-index.json consumed by the
admin-only "Skills" page in the TaskManager portal (SkillsController.cs /
SkillsView.tsx).

Locations scanned (each skipped silently -- not an error -- if it doesn't exist
on this machine):
  1. jengo-system-private/skills/*.md         -- flat skill files (name.md)
  2. ~/.claude/skills/                         -- machine-level skills (Claude
                                                   Code's own skill directory;
                                                   usually empty/absent)
  3. ~/.claude/plugins/**/SKILL.md             -- plugin-bundled skills

Usage:
    python skill-indexer.py
        Writes skills-index.json next to this script.

    python skill-indexer.py --output PATH
        Writes to a custom path instead -- e.g. to feed the TaskManager admin
        page directly during local dev/testing:
            python skill-indexer.py --output C:/projects/taskmanager/TaskManager.Api/App_Data/skills-index.json
        On the shared dev server, point TaskManager's own `Skills:IndexPath`
        config (appsettings.Local.json, same convention as `Uploads:Root`) at
        wherever this script's output actually lands, so the two never need to
        agree on a hardcoded path.

Re-run manually whenever skills change (new skill added, one deleted/renamed).
There is no scheduler wired up for this yet -- see the ticket's Done-when list.
"""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

SYSTEM_PRIVATE_SKILLS = Path(__file__).resolve().parent.parent / "skills"
HOME = Path.home()
CLAUDE_SKILLS = HOME / ".claude" / "skills"
CLAUDE_PLUGINS = HOME / ".claude" / "plugins"

DEFAULT_OUTPUT = Path(__file__).resolve().parent / "skills-index.json"


def parse_frontmatter(text: str) -> dict:
    """Minimal YAML-frontmatter reader: pulls top-level `key: value` pairs out of
    the leading `---` ... `---` block. Good enough for name/description -- this
    is not a general YAML parser, and multi-line block-scalar values aren't
    handled (none of the skill files in this repo use them for these two keys)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line[:1].isspace() or ":" not in line:
            continue
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def read_skill(path: Path, location: str, name_fallback: str) -> dict:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        text = ""
    fields = parse_frontmatter(text)
    return {
        "name": fields.get("name") or name_fallback,
        "location": location,
        "description": fields.get("description") or "(no description)",
        "path": str(path),
    }


def scan_system_private(skills: list[dict]) -> None:
    if not SYSTEM_PRIVATE_SKILLS.is_dir():
        return
    for md in sorted(SYSTEM_PRIVATE_SKILLS.glob("*.md")):
        skills.append(read_skill(md, "jengo-system-private/skills", md.stem))


def scan_claude_skills(skills: list[dict]) -> None:
    if not CLAUDE_SKILLS.is_dir():
        return
    # Support both a flat *.md convention and a per-skill SKILL.md subdirectory,
    # mirroring the plugin layout -- whichever this machine's ~/.claude/skills
    # ends up using.
    for md in sorted(CLAUDE_SKILLS.glob("*.md")):
        skills.append(read_skill(md, "~/.claude/skills", md.stem))
    for md in sorted(CLAUDE_SKILLS.glob("*/SKILL.md")):
        skills.append(read_skill(md, "~/.claude/skills", md.parent.name))


def scan_plugins(skills: list[dict]) -> None:
    if not CLAUDE_PLUGINS.is_dir():
        return
    for md in sorted(CLAUDE_PLUGINS.glob("**/SKILL.md")):
        skills.append(read_skill(md, "plugins", md.parent.name))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Path to write skills-index.json to")
    args = parser.parse_args()

    skills: list[dict] = []
    scan_system_private(skills)
    scan_claude_skills(skills)
    scan_plugins(skills)

    index = {
        "generatedUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "skills": skills,
    }

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(index, indent=2), encoding="utf-8")

    print(f"Wrote {len(skills)} skill(s) to {output_path}")
    for loc in ("jengo-system-private/skills", "~/.claude/skills", "plugins"):
        count = sum(1 for s in skills if s["location"] == loc)
        print(f"  {loc}: {count}")


if __name__ == "__main__":
    main()
