#!/usr/bin/env python3
"""Client-readable weekly changelog generator (strategic report action 9).

Generates a clean, client-facing HTML changelog page for a project from:
  1. Merged GitHub PRs (via the `gh` CLI)  -> "Shipped this week"
  2. ClickUp task statuses (via API v2)    -> "In testing", "In review", "Up next"

LLM-free v1: titles are cleaned mechanically (conventional-commit prefixes and
internal task IDs stripped), grouped, and rendered into a static HTML page.

Usage:
    python generate_changelog.py <config.json> [--since-days N] [--output PATH]

Config JSON:
    {
      "project":   "a client Insights",
      "github":    { "repo": "a client-Insights/a client-platform",
                     "authAccount": "a client-Insights" },   # hint only
      "clickup":   { "listId": "901211620065" },
      "sinceDays": 7,
      "output":    "changelog.html"
    }

Secrets policy (zero tolerance):
    The ClickUp token is read AT RUNTIME from the CLICKUP_TOKEN environment
    variable, or as a fallback from E:\\projects\\jengo-agi\\appsettings.json
    (ClickUp.ApiKey). It is never written to disk, never logged, and must
    never appear in any committed file.

GitHub auth:
    `gh` multi-account: if the active gh account cannot see the repo, the
    script attempts `gh auth switch` to the repo owner (and the configured
    authAccount hint), and ALWAYS switches back to the original account
    afterwards, even on failure.
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from html import escape
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

CLICKUP_API = "https://api.clickup.com/api/v2"
FALLBACK_TOKEN_FILE = r"<jengo-root>-agi\appsettings.json"

# ---------------------------------------------------------------------------
# Title cleaning (LLM-free)
# ---------------------------------------------------------------------------

CONVENTIONAL_PREFIX = re.compile(
    r"^(feat|feature|fix|bugfix|hotfix|improvement|chore|refactor|docs|doc|test|tests|ci|cd|build|perf|style|release|system)"
    r"(\([^)]*\))?\s*[:!]\s*",
    re.IGNORECASE,
)
# Conventional-commit categories that are internal housekeeping: counted in
# the "+N more" summary line but never listed on the client page.
INTERNAL_CATEGORY = re.compile(
    r"^(chore|refactor|docs|doc|test|tests|ci|cd|build|style|release|system)"
    r"(\([^)]*\))?\s*[:!]",
    re.IGNORECASE,
)
# Internal task/PR identifiers that must never reach a client page.
TASK_ID_PATTERNS = [
    re.compile(r"\bCU-[a-z0-9]+\b", re.IGNORECASE),   # CU-869xxxxx
    re.compile(r"\b869[a-z0-9]{5,}\b", re.IGNORECASE),  # bare ClickUp ids
    re.compile(r"\(#\d+\)"),                            # (#123)
    re.compile(r"\[#?\d+\]"),                           # [123] / [#123]
    re.compile(r"#\d+\b"),                              # #123
    re.compile(r"\bPR\s*#?\d+\b", re.IGNORECASE),       # PR 123
    re.compile(r"\(round \d+\)", re.IGNORECASE),        # retry-round residue
    re.compile(r"\(prototype\)", re.IGNORECASE),
    re.compile(r"\s*[—–-]\s*verified live.*$", re.IGNORECASE),  # internal QA note
    re.compile(r"\(\s*\)"),                             # empty parens residue
]
LEADING_TAG = re.compile(r"^\[[^\]]*\]\s*")             # [backend] etc.
# PRs that are pure repo housekeeping — meaningless to a client.
SKIP_PR_TITLE = re.compile(
    r"^(merge branch|merge pull request|merge remote|bump |update submodule)",
    re.IGNORECASE,
)
# Light internal-jargon -> plain-language map (word-boundary, case-sensitive
# on the acronyms to avoid mangling normal words).
JARGON = [
    (re.compile(r"\bWP\b"), "WordPress"),
    (re.compile(r"\bDB\b"), "database"),
    (re.compile(r"\brepo\b", re.IGNORECASE), "code repository"),
    (re.compile(r"\bdedup(e|lication)?\b", re.IGNORECASE), "duplicate clean-up"),
]
SEPARATOR_RESIDUE = re.compile(r"^[\s\-–—:|,]+|[\s\-–—:|,]+$")


def clean_title(raw):
    """Strip internal prefixes/IDs from a PR or task title; return '' if nothing client-worthy remains."""
    text = raw.strip()
    # Repeatedly strip stacked prefixes like "fix: feat(x): ..."
    for _ in range(3):
        stripped = CONVENTIONAL_PREFIX.sub("", text)
        if stripped == text:
            break
        text = stripped
    text = LEADING_TAG.sub("", text)
    for pat in TASK_ID_PATTERNS:
        text = pat.sub("", text)
    for pat, repl in JARGON:
        text = pat.sub(repl, text)
    text = re.sub(r"\s{2,}", " ", text)
    text = SEPARATOR_RESIDUE.sub("", text).strip()
    if not text:
        return ""
    return text[0].upper() + text[1:]


# ---------------------------------------------------------------------------
# GitHub (merged PRs via gh CLI)
# ---------------------------------------------------------------------------

def _run(cmd, timeout=60):
    """Run a command; return (returncode, stdout, stderr)."""
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace",
        )
        return proc.returncode, proc.stdout or "", proc.stderr or ""
    except FileNotFoundError:
        return 127, "", "command not found: %s" % cmd[0]
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"


def _gh_active_account():
    code, out, _ = _run(["gh", "api", "user", "--jq", ".login"])
    return out.strip() if code == 0 and out.strip() else None


def _gh_can_see(repo):
    """True if the active gh account can resolve the repo.

    Needed because `gh pr list --search` silently returns an empty list (exit
    0) for a repo the account cannot see — it never errors, so visibility
    must be probed explicitly.
    """
    code, _, _ = _run(["gh", "repo", "view", repo, "--json", "name"])
    return code == 0


def _gh_list_merged(repo, since_dt):
    # merged:>= in the search filter guarantees completeness regardless of
    # window size; --limit is just a hard safety cap.
    return _run([
        "gh", "pr", "list", "--repo", repo, "--state", "merged",
        "--search", "merged:>=%s" % since_dt.strftime("%Y-%m-%d"),
        "--limit", "500",
        "--json", "title,mergedAt,number,body",
    ])


def fetch_merged_prs(repo, since_dt, auth_hint=None):
    """Fetch merged PRs since `since_dt`. Handles gh multi-account switching.

    Returns (prs, internal_count, error_message). prs is a list of dicts
    (client-listable, newest first); internal_count is the number of merged
    housekeeping/internal PRs (counted, not listed); error_message is None
    on success. Always restores the original gh account.
    """
    switched_from = None
    visible = _gh_can_see(repo)
    if not visible:
        # Repo not visible to active account -> try hint account / owner org.
        original = _gh_active_account()
        candidates = []
        owner = repo.split("/")[0]
        for cand in (auth_hint, owner):
            if cand and cand != original and cand not in candidates:
                candidates.append(cand)
        for cand in candidates:
            sw_code, _, _ = _run(["gh", "auth", "switch", "--user", cand])
            if sw_code != 0:
                continue
            switched_from = original
            if _gh_can_see(repo):
                visible = True
                break
    code, out, err = (1, "", "repo not visible to any account")
    if visible:
        code, out, err = _gh_list_merged(repo, since_dt)
    if switched_from:
        _run(["gh", "auth", "switch", "--user", switched_from])
    if code != 0:
        return [], 0, "GitHub data unavailable (gh exit %s)" % code
    try:
        prs = json.loads(out)
    except ValueError:
        return [], 0, "GitHub data unavailable (unparseable gh output)"
    result = []
    internal_count = 0
    for pr in prs:
        merged_at = pr.get("mergedAt") or ""
        try:
            merged_dt = datetime.strptime(merged_at[:19], "%Y-%m-%dT%H:%M:%S")
        except ValueError:
            continue
        if merged_dt < since_dt:
            continue
        title = (pr.get("title") or "").strip()
        if SKIP_PR_TITLE.match(title):
            continue
        if INTERNAL_CATEGORY.match(title):
            internal_count += 1
            continue
        cleaned = clean_title(title)
        if cleaned:
            result.append({"title": cleaned, "mergedAt": merged_dt})
        else:
            internal_count += 1
    result.sort(key=lambda p: p["mergedAt"], reverse=True)
    return result, internal_count, None


# ---------------------------------------------------------------------------
# ClickUp (API v2)
# ---------------------------------------------------------------------------

def get_clickup_token():
    """Runtime-only token resolution. Never log or persist the value."""
    token = os.environ.get("CLICKUP_TOKEN", "").strip()
    if token:
        return token
    try:
        with open(FALLBACK_TOKEN_FILE, "r", encoding="utf-8-sig") as fh:
            settings = json.load(fh)
        return (settings.get("ClickUp") or {}).get("ApiKey", "").strip() or None
    except (OSError, ValueError):
        return None


def _clickup_get_tasks(token, list_id, statuses, date_updated_gt_ms=None):
    """Fetch all pages of tasks in `statuses` from a list."""
    tasks = []
    page = 0
    while True:
        params = [("page", str(page)), ("include_closed", "true"),
                  ("subtasks", "false"), ("order_by", "updated")]
        for st in statuses:
            params.append(("statuses[]", st))
        if date_updated_gt_ms is not None:
            params.append(("date_updated_gt", str(date_updated_gt_ms)))
        url = "%s/list/%s/task?%s" % (CLICKUP_API, list_id, urlencode(params))
        req = Request(url, headers={"Authorization": token})
        with urlopen(req, timeout=30) as resp:
            data = json.load(resp)
        batch = data.get("tasks", [])
        tasks.extend(batch)
        if data.get("last_page", True) or not batch:
            break
        page += 1
    return tasks


def fetch_clickup_sections(token, list_id, since_dt):
    """Return ({status: [task,...]}, error). Statuses fetched:
    done/testing/review updated in window; todo/planned regardless of window."""
    since_ms = int(since_dt.timestamp() * 1000)
    sections = {"done": [], "testing": [], "review": [], "upnext": []}
    try:
        recent = _clickup_get_tasks(
            token, list_id, ["done", "testing", "review"], since_ms)
        upcoming = _clickup_get_tasks(token, list_id, ["todo", "planned"])
    except (HTTPError, URLError, OSError, ValueError) as exc:
        return sections, "ClickUp data unavailable (%s)" % exc.__class__.__name__
    since_ms_int = since_ms
    for task in recent:
        status = ((task.get("status") or {}).get("status") or "").lower()
        if status == "done":
            # date_updated catches bulk edits of old done tasks; only count a
            # task as done-this-window if it was actually closed in it.
            date_done = task.get("date_done") or task.get("date_closed")
            try:
                if not date_done or int(date_done) < since_ms_int:
                    continue
            except (TypeError, ValueError):
                continue
        cleaned = clean_title(task.get("name") or "")
        if cleaned and status in sections:
            sections[status].append(cleaned)
    for task in upcoming:
        cleaned = clean_title(task.get("name") or "")
        if cleaned:
            sections["upnext"].append(cleaned)
    return sections, None


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{project} — Weekly Update</title>
<style>
  :root {{
    --ink: #1c2530; --muted: #5c6b7a; --accent: #8a6d3b;
    --rule: #e3ddd2; --bg: #faf8f4; --card: #ffffff;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: var(--bg); color: var(--ink);
    font-family: Georgia, 'Times New Roman', serif;
    line-height: 1.6;
  }}
  .wrap {{ max-width: 720px; margin: 0 auto; padding: 48px 24px 32px; }}
  header {{ border-bottom: 3px double var(--accent); padding-bottom: 20px; margin-bottom: 8px; }}
  h1 {{ font-size: 30px; margin: 0 0 4px; font-weight: normal; letter-spacing: 0.5px; }}
  .subtitle {{ color: var(--muted); font-size: 15px; margin: 0; }}
  .subtitle strong {{ color: var(--ink); font-weight: 600; }}
  section {{ background: var(--card); border: 1px solid var(--rule); border-radius: 6px;
             padding: 20px 26px; margin-top: 22px; }}
  h2 {{ font-size: 13px; text-transform: uppercase; letter-spacing: 2px;
        color: var(--accent); margin: 0 0 12px; font-family: Verdana, Arial, sans-serif; }}
  ul {{ margin: 0; padding-left: 20px; }}
  li {{ margin: 7px 0; font-size: 16px; }}
  li.more {{ color: var(--muted); font-style: italic; list-style: none; margin-left: -20px; padding-top: 4px; }}
  .empty-note {{ color: var(--muted); font-style: italic; font-size: 15px; margin: 0; }}
  .availability {{ color: var(--muted); font-size: 13px; margin-top: 22px; font-style: italic; }}
  footer {{ margin-top: 36px; padding-top: 14px; border-top: 1px solid var(--rule);
            color: var(--muted); font-size: 13px; text-align: center;
            font-family: Verdana, Arial, sans-serif; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>{project}</h1>
    <p class="subtitle">Weekly progress update &middot; <strong>{week_range}</strong></p>
  </header>
{sections}
{availability}
  <footer>Generated by Jengo &middot; {generated_on}</footer>
</div>
</body>
</html>
"""


STOPWORDS = {
    "the", "a", "an", "to", "of", "on", "for", "with", "and", "or", "in",
    "is", "are", "should", "not", "no", "from", "when", "make", "add",
    "fix", "stop", "show",
}


def _tokens(title):
    """Normalised token set for fuzzy matching (stopwords out, crude stem)."""
    toks = set()
    for word in re.findall(r"[a-z0-9]+", title.lower()):
        if word in STOPWORDS:
            continue
        for suffix in ("ing", "ed", "es", "s", "e"):
            if len(word) > 4 and word.endswith(suffix):
                word = word[: -len(suffix)]
                break
        toks.add(word)
    return toks


def _similar(a, b):
    """True if two cleaned titles very likely describe the same work item."""
    ta, tb = _tokens(a), _tokens(b)
    if len(ta) < 3 or len(tb) < 3:
        return False
    return len(ta & tb) / min(len(ta), len(tb)) >= 0.7


def _dedupe(items):
    seen = set()
    out = []
    for item in items:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def _render_section(heading, items, empty_note=None, cap=15, extra_count=0):
    """Render one section; cap the visible list and summarise the remainder."""
    if not items and not empty_note and not extra_count:
        return ""
    items = _dedupe(items)
    hidden = max(0, len(items) - cap) + extra_count
    shown = items[:cap]
    lines = ["      <li>%s</li>" % escape(i) for i in shown]
    if hidden:
        lines.append('      <li class="more">&hellip;plus %d more improvements'
                     " and fixes behind the scenes.</li>" % hidden)
    if lines:
        body = "    <ul>\n%s\n    </ul>" % "\n".join(lines)
    else:
        body = '    <p class="empty-note">%s</p>' % escape(empty_note)
    return "  <section>\n    <h2>%s</h2>\n%s\n  </section>" % (escape(heading), body)


def render_html(project, since_dt, until_dt, shipped, internal_count,
                sections, notes, gh_ok):
    if since_dt.year == until_dt.year:
        if since_dt.month == until_dt.month:
            week_range = "%d–%d %s %d" % (
                since_dt.day, until_dt.day, until_dt.strftime("%B"), until_dt.year)
        else:
            week_range = "%d %s – %d %s %d" % (
                since_dt.day, since_dt.strftime("%B"),
                until_dt.day, until_dt.strftime("%B"), until_dt.year)
    else:
        week_range = "%s – %s" % (
            since_dt.strftime("%d %B %Y"), until_dt.strftime("%d %B %Y"))

    blocks = []
    # Merged PRs and done ClickUp tasks describe the same work; to avoid
    # double-counting, done tasks are only used as the "shipped" source when
    # GitHub data is unavailable.
    shipped_all = shipped if gh_ok else sections.get("done", [])
    # A merged PR whose ClickUp task is still in testing/review has not been
    # fully delivered yet — report it in its pipeline section only, not as
    # shipped (avoids the same item appearing twice on the page).
    in_flight = sections.get("testing", []) + sections.get("review", [])
    shipped_all = [s for s in shipped_all
                   if not any(_similar(s, t) for t in in_flight)]
    blocks.append(_render_section(
        "Shipped this week", shipped_all,
        empty_note="No new work was released this week.",
        extra_count=internal_count if gh_ok else 0))
    if sections.get("testing"):
        blocks.append(_render_section("In testing", sections["testing"]))
    if sections.get("review"):
        blocks.append(_render_section("In review", sections["review"]))
    if sections.get("upnext"):
        blocks.append(_render_section("Up next", sections["upnext"]))

    availability = ""
    if notes:
        availability = ('  <p class="availability">Some updates could not be '
                        "retrieved automatically this week; everything that "
                        "was available is shown above.</p>")

    return PAGE_TEMPLATE.format(
        project=escape(project),
        week_range=escape(week_range),
        sections="\n".join(b for b in blocks if b),
        availability=availability,
        generated_on=escape(until_dt.strftime("%d %B %Y")),
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    config_path = argv[1]
    with open(config_path, "r", encoding="utf-8-sig") as fh:
        cfg = json.load(fh)

    since_days = int(cfg.get("sinceDays", 7))
    output = cfg.get("output", "changelog.html")
    args = argv[2:]
    for i, arg in enumerate(args):
        if arg == "--since-days" and i + 1 < len(args):
            since_days = int(args[i + 1])
        if arg == "--output" and i + 1 < len(args):
            output = args[i + 1]

    project = cfg.get("project", "Project")
    until_dt = datetime.now()
    since_dt = until_dt - timedelta(days=since_days)
    notes = []

    # GitHub — merged PRs
    shipped = []
    internal_count = 0
    gh_ok = False
    gh_cfg = cfg.get("github") or {}
    if gh_cfg.get("repo"):
        shipped, internal_count, gh_err = fetch_merged_prs(
            gh_cfg["repo"], since_dt, gh_cfg.get("authAccount"))
        gh_ok = gh_err is None
        if gh_err:
            notes.append(gh_err)
            print("WARN: %s" % gh_err, file=sys.stderr)
    shipped_titles = [p["title"] for p in shipped]

    # ClickUp — task statuses
    sections = {"done": [], "testing": [], "review": [], "upnext": []}
    cu_cfg = cfg.get("clickup") or {}
    if cu_cfg.get("listId"):
        token = get_clickup_token()
        if token:
            sections, cu_err = fetch_clickup_sections(
                token, cu_cfg["listId"], since_dt)
            if cu_err:
                notes.append(cu_err)
                print("WARN: %s" % cu_err, file=sys.stderr)
        else:
            notes.append("ClickUp token not available")
            print("WARN: ClickUp token not available (set CLICKUP_TOKEN)",
                  file=sys.stderr)

    html_page = render_html(project, since_dt, until_dt, shipped_titles,
                            internal_count, sections, notes, gh_ok)
    out_path = os.path.abspath(output)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(html_page)
    print("Changelog written: %s" % out_path)
    print("  shipped=%d internal=%d testing=%d review=%d upnext=%d "
          "done-fallback=%d notes=%d"
          % (len(shipped_titles), internal_count, len(sections["testing"]),
             len(sections["review"]), len(sections["upnext"]),
             len(sections["done"]), len(notes)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
