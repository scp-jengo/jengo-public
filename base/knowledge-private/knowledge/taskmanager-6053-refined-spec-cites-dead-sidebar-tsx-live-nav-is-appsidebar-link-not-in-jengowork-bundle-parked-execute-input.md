# TaskManager 6053: refined spec cites dead `Sidebar.tsx`; the "Tasks + ideas" link is not in JengoWork at all

Date: 2026-10-21. Board 3, task 6053 ("Tasks + ideas" navigation link still broken). Dispatch: TODO template at `execute backlog`. Outcome: no code, no PR, comment 31490, task moved to `execute input` (lane 39, an allowed transition of lane 37 `execute backlog`).

## What the refined description claimed
`frontend/src/Sidebar.tsx:388-399` has two nav buttons (Inbox, Approvals) that both call `onSelectView('approvals')` with the same active check, so "one is a copy-paste error that should be Tasks + ideas". Real on disk, still unfixable by editing that file.

## Why the spec was wrong
- `App.tsx:31/579` mounts `AppSidebar`. `Sidebar.tsx` is imported only by `Sidebar.test.tsx` -> dead code. Any edit there is invisible to users and would have produced a green PR for a bug that stays broken.
- Live nav (`AppSidebar.tsx` ~1540-1610): Home, All tasks (`navTasks`), Needs attention, My attention, Epics, Inbox, AI Chat, Calendar, Worklog, Analytics, Teams. Distinct view keys, no duplicate handler, no "ideas" label in `en.ts`/`nl.ts`.
- The deployed bundle (`<internal-url>*.js`, 2.7 MB) contains zero occurrences of "ideas" (case-insensitive). That is the quickest "is this label in the product at all" test: curl the bundle and `grep -c -i`.
- Transcript S2NHMU 13:46-13:47 (via `search_transcript` / `get_transcript`, ids end in `.md`): "als je nu naar de work-omgeving gaat ... Die tasks.plus ideeen. Oh jee, deze doet het nog steeds niet", right after the owner said tokens are invalidated on a password change (13:45) and showed "Ongeldig of verlopen state" (13:43:55). The link lives in a launcher for the work tools (Meet / Work links), outside JengoWork. Not found in iam-system, jengo-web, jengo-live-meeting, `C:\deployed`.
- The screenshot `screenshots/S2NHMU/2026-10-20T11-47-18-011Z.jpg` is not on this host (`jengo-live-meeting/transcripts/screenshots/` has only 6 older meeting folders).

## Reusable checks (do these BEFORE writing code from a refined spec)
1. Is the cited component mounted? `git grep -n "from './<File>'" origin/develop -- frontend/src` and look at what the root (`App.tsx`) renders. A file with only a `.test.tsx` importer is dead.
2. Is the label shipped? grep the live bundle, not just the source (live can differ from develop).
3. For a "link broken" complaint from a call, read the transcript around the timestamp before trusting a spec drafted from a one-line quote.
4. On board 3 a needs-input park from `execute backlog` is `PUT {"status":"execute input"}` after the ask comment (200, no `err`); the server then adds a `[HUMAN-INPUT]` comment saying nobody is assigned (the agent was unassigned). No score write needed, `implementation_confidence` stayed at the human-set 72.

## Related
- Earlier no-source finding for the same task: `taskmanager-6053-tasks-ideas-nav-link-no-source-found-human-scored-and-moved-it-twice-in-two-minutes.md`.
- Dead-file trap class: a refinement agent reading `grep` hits without checking the import graph (same family as the stale-branch PRs that carry already-shipped hunks).

## Update 2026-10-21 (second execute dispatch, after the owner's reply)

the owner answered the screenshot ask with: "i dont know where ideas come from, they are nowhere in jengo work, is this an error maybe? a mistake". The automatic fire retry (task 5524) moved the task from `execute input` back to `execute backlog` and re-dispatched an execute session.

Re-checked before answering: live bundle `index-BIAyaezy.js` has 0 hits for `ideas` (a `\bide[eë]+n` style regex only hits `insideEnd`/`insideStart` from a chart lib - widen the regex and read the hits before trusting a count); `Sidebar.tsx` is still imported only by `Sidebar.test.tsx`; IAM system and the registry have no ideas tile. The one source is meeting S2NHMU 13:47:04 `Die tasks.plus ideeën` - a speech-to-text garble, so the label never existed.

Outcome: no code, no PR. Comment 31564 answers "yes, probably a mistake" with three options (close as mistaken / name the failed launcher tile / separate dead-code cleanup of `Sidebar.tsx`), parked in `execute input` again. Agents cannot move to closed, so closing is the human's one click. Lesson: when a transcript-derived ticket names a UI label, check the label against the live bundle AND the transcript wording before assuming it is a copy-paste bug; the ticket can be a phantom.
