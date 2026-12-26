---
title: Windows Python — cp1252 console can't print Unicode arrows / non-Latin characters
source: SEO God pSEO Velocity refine script 2026-05-10
type: pattern
date_integrated: 2026-05-10
tags: [python, windows, encoding, scripting, automation]
relevance_to_jengo: Python scripts run from PowerShell on Windows default to cp1252 for stdout/stderr. A literal `→`, `–`, `≥`, `λ`, etc. in a `print()` raises UnicodeEncodeError. If the print is inside a try-block, the script reports the API call as FAILED when the call actually succeeded — leading to false-negative dashboards and re-runs that double-write.
---

# Windows Python — Unicode in print() vs JSON-on-the-wire

## The trap, exactly

This script worked but reported every iteration as failed:

```python
try:
    update_task(tid)            # PUT to ClickUp — succeeded, 200 OK
    print(f"  {tid}  refined → todo")   # ← raises UnicodeEncodeError on Windows
    ok += 1
except Exception as exc:
    print(f"  {tid}  FAILED: {exc}")    # cp1252 CAN print this since "→" isn't here
    fail += 1
```

`PUT` returned 200 OK. The HTTP body was parsed without issue. Then `print` tried to emit `→` (U+2192) to stdout. Windows PowerShell's default stdout encoding is **cp1252** (Windows-1252) which has no codepoint for `→`. `print` raised `UnicodeEncodeError: 'charmap' codec can't encode character '→'`. The exception was caught by the bare `except` and reported as a task failure.

Result: 18/18 tasks reported as FAILED. 18/18 were actually fully updated. A naive re-run would have double-written everything.

## Why JSON-on-the-wire is fine

`json.dumps(body)` defaults to `ensure_ascii=True`. Any non-ASCII character is escaped to `\uXXXX` before the bytes leave Python. So you can put `→` or `≥` or `é` inside a `description` field, send it to ClickUp/GitHub/wherever, and the wire bytes are pure ASCII. The remote server receives `→` and renders the arrow.

The trap is **only** in `print()` to a Windows console.

## Fixes, ranked by preference

### 1. Don't put non-ASCII in print() statements

The cheapest fix: use `->`, `>=`, `--`, etc. in operator-facing log lines. Save the typographically-correct characters for files and HTTP bodies where they actually render.

```python
print(f"  {tid}  refined -> todo")     # always works
```

### 2. Set `PYTHONIOENCODING=utf-8` before running

```powershell
> $env:PYTHONIOENCODING = "utf-8"
> python script.py
```

Or one-shot:

```powershell
> $env:PYTHONIOENCODING="utf-8"; python script.py
```

This makes `sys.stdout.encoding == "utf-8"` and `print("→")` works. Caveat: the *terminal* still needs to be UTF-8 to render correctly (Windows Terminal does; legacy `cmd.exe` may show garbled boxes). The print won't *crash* either way.

### 3. Reconfigure stdout in the script itself

```python
import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
```

Pythonic and self-contained. Add to the top of any script that mixes Windows + non-ASCII. Requires Python 3.7+.

### 4. Use `str.encode(errors="replace")` as a safety net for unknown input

If you're echoing data you didn't author (e.g. printing an API response body that might contain emoji), wrap the print in a fallback:

```python
def safe_print(s: str) -> None:
    try:
        print(s)
    except UnicodeEncodeError:
        print(s.encode("ascii", "replace").decode("ascii"))
```

Use sparingly — it hides character information.

## How to spot this failure mode in the wild

Symptoms:
- A batch script reports every iteration as FAILED, but the side-effects (DB rows, API state) all look correct on inspection.
- The error message is `'charmap' codec can't encode character '\uXXXX' in position N` — note `charmap`, not `utf-8`.
- Switching from `python script.py` to running the same code in WSL or on macOS makes it work.
- Tracebacks point to `print` / `sys.stdout.write` lines, not to the actual logic.

Diagnose in 10 seconds:

```powershell
> python -c "import sys; print(sys.stdout.encoding)"
# cp1252  ← bad
# utf-8   ← good
```

## Generalisation: the Windows console is a separate substrate

This is a specific instance of a broader rule that catches agents writing Windows automation: **the byte boundary inside Python is UTF-8, but the byte boundary at stdout/stderr/file-default is cp1252 unless you say otherwise**. The same trap applies to:

- `Out-File` / `Set-Content` in PowerShell (defaults to UTF-16 LE with BOM — see Bash tool description in agent prompt).
- `open(path, "w").write(non_ascii)` defaults to the platform locale encoding.
- `subprocess.run(..., capture_output=True).stdout.decode()` — `decode()` defaults to UTF-8, which usually works, but the *child* process may have written cp1252 if it's a Windows native tool.

When in doubt, be explicit: `open(path, "w", encoding="utf-8")`, `subprocess.run(..., text=True, encoding="utf-8", errors="replace")`, `sys.stdout.reconfigure(encoding="utf-8")`.

## Second, more dangerous variant: `curl -d @file` sends the FILE's bytes, not `json.dumps()`'s

Line 32 above says JSON-on-the-wire is safe because `json.dumps(body)` defaults to
`ensure_ascii=True`. That is only true when you pass the resulting **string** straight
to the HTTP client (`requests.post(json=body)`, or `curl -d "$(python -c '...')"`).
It is **not** true for the very common two-step pattern this session's own prompt
recommends (stamp the body to a task-ID-named file, then `curl -d @file`):

```python
# LOOKS safe (ensure_ascii=False keeps the em-dash readable in the JSON file) —
# but open(path, "w") with NO encoding= uses the Windows platform default (cp1252),
# not UTF-8:
json.dump({"comment_text": "New key — nl/de/fr/ar/zh seeded"}, open(path, "w"), ensure_ascii=False)
```
```bash
curl -d @path.json https://api.clickup.com/api/v2/task/<id>/comment   # ships RAW file bytes
```

`open(path, "w")` wrote the em-dash (U+2014) as the single cp1252 byte `0x97` — not the
3-byte UTF-8 sequence `E2 80 94`. `curl -d @file` uploads the file's raw bytes verbatim,
labelled (by the `Content-Type: application/json` header) as UTF-8. The receiving API
gets an invalid UTF-8 byte sequence at that position. **No exception fires anywhere in
this pipeline** — `json.dump()` succeeds, `open().write()` succeeds, `curl` returns
`200 OK` with a well-formed response whose `comment-parent`/`id` correctly names your
target task (the checks this session's own prompt already recommends both pass). The
receiving server silently substitutes U+FFFD (�) for the bad byte(s) and stores the
corrupted string. The only way to catch it is to re-fetch the posted text afterward and
read it as a human would, not just check that the POST "succeeded" by status code.

Confirmed 2026-08-28, a client Insights task 869er3f4g: a ClickUp comment posting em-dashes
via exactly this pattern landed with `�` in place of both `—` characters; caught only
because the PRE-POST RACE RE-CHECK step (already mandatory for an unrelated reason —
detecting a concurrent session) happened to re-fetch and print the comment text, at which
point the replacement characters were visible. Fixed by `DELETE
/api/v2/comment/<id>` + repost with `json.dump(..., ensure_ascii=True)` (ASCII-escapes
every non-ASCII character to `\uXXXX` before the file is ever written, so the file's own
bytes are pure ASCII regardless of what encoding `open()` used).

**Rule: for any `curl -d @file` (or `-d @-` piped) call, always build the file with
`json.dump(obj, fh, ensure_ascii=True)` — never `ensure_ascii=False` — no exceptions.**
This is stricter than "use `encoding='utf-8'` in `open()`" (which also fixes it, but is
easy to forget on a throwaway `open(path, 'w')` one-liner and produces no error if
omitted); `ensure_ascii=True` makes the fix independent of how the file gets opened.

## Cross-reference

- Source incident: `jengo-knowledge-private/logs/reflection.log.md` 2026-05-10 entry on pSEO Velocity ClickUp script; second incident 2026-08-28 (task 869er3f4g, corrupted em-dashes in a live ClickUp comment).
- Adjacent: `clickup-api-v2-gotchas-and-seogod-map.md` discusses the JSON-on-the-wire side; this file handles the stdout side AND (as of 2026-08-28) the file-write-then-curl side.
- Related Windows-specific quirks already documented: `write-tool-tmp-vs-bash-tmp-divergence.md`.
