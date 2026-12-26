---
title: A backlog dispatch on a DELIVERED draft with a small human request - execute the request, verify the delivery on origin (not the diverged local clone), rest at needs input; plus python-markdown PDF traps
source: JengoWork task 4975 (Jengo Cloud Workspace, board 31), backlog dispatch on 2026-10-10, session run-886fcd5b0897
type: pattern
date_integrated: 2026-10-10
tags: [jengowork, backlog-dispatch, low-end-blind-spot, needs-input, jengo-knowledge-private, diverged-clone, python-markdown, pdf, playwright, crlf]
relevance_to_jengo: Another instance of the low-end blind spot (status at backlog although the work was delivered and the human has replied), with two reusable details - the delivered files were NOT in the local knowledge clone - and a handful of render traps for markdown-to-PDF documents that reference task numbers like "#3642".
---

# Delivered draft + "attach it as a pdf and store it in jengo knowledge"

## What the dispatch looked like

Task 4975 arrived as a BACKLOG refinement. Live GET: status `backlog` (orderindex 1 < refined 3), full Definition of
Ready already in the description, value/effort/intent_confidence set. The comment thread showed the whole life cycle
(refined on 2026-10-05, "Draft delivered" with D1-D8 owner decisions, tests 28/28) and then the owner's own follow-up on
2026-10-10: "attach it as a pdf to the task and also store it in jengo knowledge". Nothing in the thread needed
refinement; the actionable thing was the owner's sentence.

Same family as `backlog-dispatch-live-content-task-human-reply-execute-not-refine-2213.md`,
`jengowork-backlog-legal-doc-human-comment-actionable-plus-headless-edge-pdf-589.md` and
`backlog-livestatus-guard-mid-decision-branch-950.md`. Handling that worked:

1. Do NOT re-PUT the description (2437 chars, accurate). Re-GET status right before every write.
2. Re-run the task's own How-to-test live (validate data file, unit tests, regenerate, count PDF pages, compare figures
   with the data file) instead of trusting the comment.
3. Do exactly what the human asked (attach + store), covering the ambiguous "it" by attaching the document AND the four
   generated offers.
4. Rest status by what is really outstanding: the deliverable was a decision document with owner decisions D1-D8 still
   open, so `needs input` (branch six of the live-status guard), not `testing` (which would also hit the review_confidence
   gate, see `jengowork-score-gate-review-confidence-required-for-testing-lane-transition-1616.md`).
5. Re-score intent_confidence from this session (65 -> 78: "store it in jengo knowledge" confirmed the dossier as the home
   of the generator, which had been an open assumption) and say so in the single closing comment.

## The delivered work was not in the local clone

`git log -- proposals/2026-09-jengo-cloud-workspace/` in `<jengo-root>\jengo-knowledge-private` showed nothing from
task 4975 and the rate-card files were absent, because that clone is diverged from origin/main (see the local-main
divergence memory note). The commit existed on `origin/main` (1369bd93) and in sibling `kp-*` worktrees. Before concluding
"the work does not exist": `git log origin/main -- <path>` and `git ls-tree -r origin/main -- <path>`. Do the verification
and the new commit in a scratch `--depth 1` clone of origin/main (inline <ci-account> PAT from vault as
`http.extraheader`), push fast-forward, delete the scratch clone.

## markdown -> HTML -> PDF traps hit while rendering the decision doc

- python-markdown does NOT need a space after `#`: a wrapped line that starts with `#3642 (...)` becomes an `<h1>`. Task
  numbers at a line start are common in these docs. Escape in the renderer (`re.sub(r"(?m)^#(\d)", lambda m: "\\#" + m.group(1), text)`),
  do not edit the source document. Check the last page visually; a giant heading is easy to miss in text extraction.
- A house style that colours `strong` dark blue makes `<th><strong>` invisible on a dark header row: add `th strong { color:#fff }`.
  Markdown tables with a bold header row hit this every time.
- Patching a script from a bash heredoc with `s.replace(..., "\1")` (non-raw string) writes a literal control character
  (chr 1); the Edit tool then cannot match the line even though it looks identical. Use a lambda for the replacement or
  edit by line number.
- Python `read_text()` / `write_text()` converts CRLF to LF: a one-line README change showed as 27 changed lines. Use
  `read_bytes()` / `write_bytes()` for edits to files that may be CRLF, and check `git diff --stat` before committing.
- Running `python -m unittest` inside the repo leaves `offers/__pycache__/` untracked; delete it before `git add`.

## Reuse

For a backlog dispatch with delivered work and a fresh short human instruction: verify live, execute the instruction,
rest at the status that matches what is still outstanding, one comment. Check origin, not the diverged local clone, for
the delivered files.
