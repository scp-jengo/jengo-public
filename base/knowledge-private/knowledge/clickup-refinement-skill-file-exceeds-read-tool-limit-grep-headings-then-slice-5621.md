# The clickup-refinement skill file is too big for one Read - Grep the headings, then read slices (2026-10-15, task 5621)

The BACKLOG dispatch prompt says "open `skills/clickup-refinement.md` with the Read tool". The file is now ~722 KB / ~48k tokens on Phases 1-4 alone, so:

- A bare `Read` fails (> 256 KB).
- `Read` with `offset`/`limit` of 150 or 315 lines fails too (> 25k tokens): a few table rows and pitfall paragraphs are thousands of characters on ONE line (the repo-mapping table rows run 4-20k characters each).
- `allow_large` is not an answer either; it would still not fit.

What worked (cost ~40k tokens instead of four failed reads plus a retry):

1. `Grep` for `^#{1,3} ` on the file to get the heading map (Phases at lines 34, 96, 161, 180, 191, 244, 316; pitfalls from 324; output contract 876).
2. `Read` slices of at most ~50 lines per call for Phases 1-4. Skip the repo-mapping table (lines 67-86) once the repo is known from the dispatch prompt's board mapping; grep it for your board instead.
3. Do not read the pitfall list front to back; `Grep` it for the one or two pitfall numbers the dispatch prompt names.

Candidate harness fix (not made this session, to avoid a prompt rebuild for a small gain): `AgentCoordinator.BuildBacklogTaskPrompt` should say "Grep the headings first, then Read in slices of <= 50 lines". Longer-term, split the repo-mapping table and pitfalls out of the skill file into their own files so the procedure itself is readable in one call.
