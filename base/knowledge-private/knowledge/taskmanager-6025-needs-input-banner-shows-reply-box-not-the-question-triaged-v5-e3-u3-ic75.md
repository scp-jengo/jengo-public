# TaskManager 6025: "Jengo needs your input" banner shows a reply box, never the question (triaged V5/E3/U3/IC75)

Date: 2026-10-20. Board 3 (Jengo Work), from the owner's meeting A8NAKO. Dispatched with the TODO template at `prioritize backlog`; handled as score-first triage (no worktree, PR or code). Rationale comment 30243 posted before one PUT (`value 5, effort 3, urgency 3, intent_confidence 75, status prioritize ready`); the task hopped to `schedule backlog`, no gate, no hold.

## Finding

The ticket ("needs human input screen: the decision is buried, requires scrolling far down") is explained by the code, not by layout:

- `frontend/src/LaneAwareTaskHeader.tsx` (task 5419, PR #469) renders the human-input banner. Its doc comment promises `"Jengo needs your input" banner + prominent comment + "Submit" CTA`, but the human-input branch renders only the title, a hint and an EMPTY textarea. The agent's question never appears in the banner.
- The question is the agent's `What I need from you:` comment, which sits at the bottom of the comments section of `TaskDetailPanel.tsx` (2.5k lines). `comments` is already in panel state (`useState<TaskCommentInfo[]>`), so no endpoint is needed.
- Transcript A8NAKO 07:45:13-07:45:44: "Here it still says Jengo needs input, and then I need to scroll all the way down ... impossible for me to find the actual comment that has the text that shows what I need to decide".

## Estimate (E3)

Pick the latest agent question (skip `[HUMAN-INPUT]` / `[CONFIDENCE]` system notes, same selection rule 5999 needs), pass it to `LaneAwareTaskHeader`, render markdown with a max height and "show more", EN+NL strings, CSS, vitest. The approval banner ("Your approval is needed") has the same gap and is probably a free extension.

## Overlaps

- 5900 (attention-view detail layout refactor, in soon) item 4 asks for a clickable latest-comment excerpt above the fold. 6025 is the stronger form for input lanes. Schedule together; both touch the TaskDetailPanel header area.
- 5999 (system note displaces the agent question) decides which comment is "the question"; share one helper.
- 5984 (detail view scrolls back to top) is the separate scroll bug from the same minute; not fixed by this.

## Method notes

- Board title scan first (`GET /api/v2/list/3/task?include_closed=true&page=0`) found 5900/5999/5984 as neighbours; handler-runs not queried (a `created-<id>-<hash>` CorrelationId has no run behind it, see the 6017 note).
- Read develop via `git show origin/develop:<path>` (base repo `C:\projects\taskmanager` sits on main, far behind).
- The 72 KB transcript is persisted to a file; `Grep` for scroll/decision/input, then `Read` +-30 lines.

Related: taskmanager-5999-human-input-system-note-displaces-agent-question-on-attention-card-triaged-v5-e5-u3-ic75, taskmanager-6018-details-full-screen-ticket-says-board-side-panel-is-attention-queue-slide-over-triaged-v5-e5-u3-ic72.
