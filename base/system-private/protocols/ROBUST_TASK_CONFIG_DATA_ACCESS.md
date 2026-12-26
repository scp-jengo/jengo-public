# Robust Task/Config Data Access & Graceful Degradation

**Status:** ACTIVE — applies to Phase 1 ("Read & Understand" / "Fetch + resolve repo") of every ClickUp task and every session-startup config read.
**Origin:** ClickUp task 869duzfag (2026-07-18), consolidating 869duzfar (file-search accuracy), 869duzf9f (backlog-data fallback), and 869duyz40 (missing-config-file fallback). Root incident: Phase 1 repeatedly stalled searching for `backlog`/`todo` JSON files that don't exist under those names, and dead-ended on `README.md`'s reference to `workflows/clickup-workflow.md` — a file that has never existed in this repo (see pitfall example below).

## The trap

Phase 1 work (finding the task/config data needed before real work can start) fails in a specific, recurring shape: a document says a file exists at path X, X isn't there, and the agent either (a) burns multiple wasted search calls guessing filename variants, or (b) stops and reports a dead end instead of resolving it. Both are avoidable — the data usually exists, just not where the stale reference says, or not in the shape a rigid search expects.


## 1. Flexible file search — don't dead-end on one filename guess

A single `Glob`/`Grep` for the exact literal name a doc or task description used ("backlog.json", "clickup-workflow.md") frequently misses because the real file uses a different name, extension, or casing, or lives one directory over. Before concluding "no matches":

- Expand the search to **synonym families**, not one literal string: `backlog|todo|tasks?|worklist` for task data; `config|settings|workflow|conventions` for config docs. Use `Grep` with an alternation pattern (`-i` case-insensitive) across the *content*, not just filenames — a doc titled `clickup-definition-of-ready.md` can be the file a task description called "clickup-workflow.md".
- Try both a filename glob (`**/*backlog*`, `**/*todo*`) AND a content grep (the referencing doc may use a name the file was renamed away from — content grep for a distinctive phrase from the reference survives renames).
- Check the **actual directory listing** (`ls`/`Glob` on the parent dir) before writing off a whole category as absent — a stale doc's file list is not the same evidence as an empty directory.
- **Log the miss once, don't retry variants forever.** Two to three targeted attempts (literal name, synonym family, directory listing) is enough to conclude "genuinely absent, falling back" — see §2. Don't burn 10+ search calls iterating spelling guesses; that's the "verspilde search-calls" (wasted search calls) failure mode this protocol exists to stop.

## 2. Fallback when structured backlog/todo data is missing

If no structured backlog/todo file exists after §1's search, do not block. Extract the equivalent information from whichever alternative source is actually authoritative for that project:

1. **Task-management API is the source of truth, not a fallback of last resort.** For any Jengo-adjacent project, ClickUp (via the REST API, `team_id=9012956001`) already holds the real backlog/todo state — a local `backlog.json` was never going to be more current than it. Query the list directly (`GET /list/<id>/task`) instead of searching for a file that was likely never the real source.
2. **Code comments as a last-resort signal**, only when no task-management system applies (e.g. auditing a third-party or throwaway repo with no ClickUp board): grep `TODO|FIXME|HACK|XXX` across source files. Treat each hit as an unconfirmed candidate item, not a verified backlog entry — surface it for human triage rather than acting on it unilaterally.
3. **README/CHANGELOG "Roadmap" or "Backlog" sections** are a secondary fallback between 1 and 2 — check these before falling all the way back to code-comment mining.
4. State which source you used in your output (API / code comments / README) so a reviewer can judge confidence — silently treating a code-comment scrape as equivalent to a real backlog entry is the failure mode this rule prevents.

## 3. Validate data completeness before acting on it

Before treating fetched/parsed data as usable, scan it for placeholder corruption:

- **`[object Object]`** (or `undefined`, `null`, empty-string fields where content was expected) in a JSON response or a rendered value means a serialization bug produced the string, not real data — do not proceed as if the field is populated. Common cause: a JS `toString()` on an object instead of `JSON.stringify`, or a template interpolating an unresolved promise.
- When this happens: re-fetch with corrected parsing/serialization (e.g. re-request the raw JSON endpoint instead of a pre-rendered HTML view), or fall back per §2. Never write a comment, description, or code change that quotes a `[object Object]`-style placeholder as if it were real content.
- This check applies to ClickUp API responses too: a `comment_text` or `description` field containing literal `[object Object]` means an upstream integration (webhook, bot) posted malformed data — flag it rather than treating it as the task's real content.

## 4. Missing config file — search alternate locations before dead-ending

When a document references a config file that isn't at the stated path (the README.md example above), work through this order before reporting a dead end:

1. **List the actual directory** the reference points at (`workflows/`, `protocols/`, `rules/`) and look for the closest-matching real file by topic, not name — a rename or consolidation is more common than genuine absence.
2. **Check tier siblings.** Jengo's 3-tier system (`jengo-system-public` / `jengo-system-private` / `jengo-system-machine`, and the private/machine split repeated across identity, knowledge, world, registry) means a config can live in a sibling tier repo under the same relative path. Check `{SYSTEM_MACHINE}`, `{SYSTEM_PUBLIC}` equivalents before concluding it's missing everywhere.
3. **Check the registry** (`jengo-registry-machine`) for a redirect or mapping entry — some config locations are indirected through a machine-specific table rather than a fixed path.
4. **If genuinely absent everywhere:** don't block. Note the stale reference (ideally fix it, as this PR does for README.md), use the closest functional equivalent that *does* exist, and proceed — a missing optional config file is a documentation bug, not a hard stop, unless the task explicitly requires that exact file's contents to proceed safely.

## 5. Local base clone staleness — a false "feature doesn't exist" trap for source code, not just config

Sections 1-4 cover documents/config referencing a file that isn't where expected. A related but
distinct trap applies when investigating whether a task's described CODE (a component, a
condition, a function) already exists: a `grep`/`wc -l` miss on the local base clone can mean the
clone is simply behind `origin/<branch>`, not that the code is genuinely absent or the task's
notes are wrong.

- **Treat a task's cited line numbers or code snippets as a freshness check.** If a task's
  "Technical notes" say `~regel 716` and the local file is only 500 lines, or names an identifier
  that doesn't exist anywhere in the file/tree, that is a strong, specific signal — check clone
  freshness (`git fetch origin <branch> && git status`) BEFORE concluding the notes are stale or
  the feature was never built.
- **This is silent when the clone is only behind, not diverged.** `git status` reports "can be
  fast-forwarded", not a conflict — `git log`/`grep` inside the stale clone look completely
  normal, just outdated. There is no error to notice; the only tell is an external ground truth
  (the task's own notes, a sibling PR reference) contradicting what the clone shows.
- Confirmed on task 869ecwc0e (seo-god): the local clone was 20 commits behind `origin/develop`,
  missing the exact PR the task's technical notes described. `git pull --ff-only` resolved it in
  one step once checked. Full narrative:
  `jengo-knowledge-private/knowledge/todo-task-technical-notes-line-numbers-mismatch-stale-local-base-clone.md`.
- **Cheap default:** if the base clone hasn't been fetched yet this session, run
  `git fetch origin <default-branch>` before grepping for expected code, not after a grep-miss
  raises suspicion — the fetch is cheap regardless of outcome.

## 6. Cited file lives in a repo with no local clone — go to `gh api contents`, not local search

Sections 1-5 assume the repo in question is checked out somewhere on this machine. When a task
cites a path inside a repo the registry (`PROJECT_MASTER_MAP.md`) already marks as GitHub-only on
this machine (e.g. TaskManager/JengoWork — no `E:` drive exists here at all), a local
`Grep`/`Glob` for that filename is wasted effort before it even starts, and a search rooted at
`C:\projects` (or any broad multi-repo path) can time out (~20s) well before covering enough
ground to prove absence either way — a timeout is not evidence the file doesn't exist.

Instead:
1. `unset GH_TOKEN; gh auth switch --user <owner-account>` (a stale `GH_TOKEN` env var silently
   overrides the switched account on this host — recurring trap, see
   `taskmanager-github-repo-exists-<github-org>-869e-task39.md`).
2. Walk the tree with `gh api repos/{owner}/{repo}/contents/{path}` starting from repo root,
   descending into the directory that looks likeliest by name, until the file is found.
3. Pull the raw content with `gh api repos/{owner}/{repo}/contents/{path} --jq '.content' | base64 -d`.

Confirmed: `<github-org>/taskmanager`'s `docs/verify-gate-design.md` (cited by JengoWork task 4)
found in 2 `gh api` calls (root, then `docs/`) after a 20s timeout on local `Grep` across
`C:\projects` and again across the narrower `<jengo-root>\jengo-system-private`. Full
pattern: `jengo-knowledge-private/knowledge/refinement-github-only-repo-doc-lookup-via-gh-api-contents.md`.

## 7. Auto-assembled "KNOWN PROJECT CONTEXT" can name the wrong repo entirely — not just a stale path within the right one

Sections 1-6 assume the named repo is correct and only the path within it is wrong. A distinct,
more expensive-to-miss failure: the dispatch prompt's auto-assembled per-board project-context
header (repo URL, local path, tracker) is populated from a board→repo lookup table with no
per-project verification (`jengo-agi-no-per-project-context-cache-single-dispatch-hook-788`) — it
can point at a real, existing, plausible repo that is simply the WRONG one for this specific
task, while the task's own file-path citation is completely correct for a DIFFERENT repo.

- **Signal:** a task's cited file/path doesn't exist anywhere in the auto-assembled header's
  named repo, even after confirming the local clone is fresh (§5) and the name isn't a rename
  (§1-4).
- **Fix:** run a filesystem-wide filename search across the whole projects root —
  `find /c/projects -maxdepth 4 -iname "<CitedFileName>"` — before assuming staleness or a
  rename. This is cheap and decisive: it either returns zero hits (genuinely absent, escalate on
  different grounds) or returns the real repo directly.
- Once found, re-derive default branch, GitHub owner, worktree-naming convention, and
  gh-account/credential from THAT repo, not the auto-assembled header — and say so plainly in the
  eventual PR/ClickUp comment, since a human reviewer will otherwise be confused by the mismatch.
- Confirmed: JengoWork task 3670 (board 3, labeled "TaskManager"/`<github-org>/taskmanager`) —
  the task's own cited path only existed in the unrelated `owner/iam-system`. See
  `jengo-knowledge-private/knowledge/jengowork-taskmanager-board3-actually-iam-system-repo-3670.md`.

## Linked
- `README.md` (fixed alongside this protocol — the concrete example this protocol was written from)
- `skills/clickup-refinement.md` Phase 1 (list→repo resolution already applies a version of §4's fallback order; this protocol generalizes it)
- `protocols/LIVE_DATA_VERIFICATION_PROTOCOL.md` (same "resolve, don't guess, the path" discipline, applied to live app data instead of static config/task files)
- `protocols/PROJECT-CONTEXT-LOADING.md` (PROJECT_MASTER_MAP as the canonical project-path index — check it before a fresh filesystem search)
- CLAUDE.md "Key protocols" table
