# TaskManager 6191: epic boards umbrella - three themes, two owned elsewhere, roadmap is the net-new slice (triaged V8/E8/U3/IC70)

Date: 2026-10-21. Board 3 (Jengo Work), prioritize lane dispatch, meeting 6SS8RT (the owner + a team member, transcript 08:02-08:05 UTC).

## What the ticket asked
Epic board per project; epics move automatically with their sprint sub-tasks; roadmap/timeline view ("next step will be ...") that can be shown to customers. It arrived pre-seeded by the ChatGPT connector as V21/E21/U8/IC75 with no comments and no handler run (`handler-runs` = `[]`).

## Where each theme already lives
| Theme | Owner | State on 2026-10-21 |
|---|---|---|
| Epics follow sub-tasks (in progress / acceptance / done cascade) | task 5674 (execute backlog), PR #557 | draft, 1 file +87 lines = design doc only; derivation NOT built |
| Same, earlier attempt | task 5263 (status `done`, PR #309) | shipped a NOTICE only; `EpicApiTests.AutoCascade_..._butNeverMovesTheParent` locks "never moves the parent" in. Status `done` != auto-move exists |
| Epic board inside a project | task 6190 (schedule backlog) + shipped 5266 (board types) + 5980/6061 (epics-board link, auto-route) | board type exists, Project is still a placement scope only |
| Customer representation | `Epics` table (EH-01), `TenantId`, tenant users can read; portfolio EH-02 (5099) | stage, owner, milestone, progress already shown |
| Roadmap / timeline | nobody | NOT built: `Epic.TargetDateUtc` is a single date, `BoardGanttView.tsx` plots tasks only, no multi-milestone / "next step" list |

## Decision
Scored the net-new slice only: V8 / E8 / U3 / IC70 (old V21/E21/U8/IC75 quoted in the comment so the owner can revert with one edit). U3 because the owner said "at some point we also need a roadmap". IC 70: transcript matches the ticket, but roadmap shape (view over target dates vs own milestone items), customer access (tenant read-only vs share link) and the "automatically moved" vs EH-01 "100% done does not complete an epic" tension are open. Not `prioritize input`: all three are refinement questions with a safe default (5674's reading: epic reaches acceptance by itself, Done stays human).

Mechanics: scores PUT first (stored as sent, 3 and 8 are on the 1,2,3,5,8,13 scale), comment 31249, then `PUT status="prioritize ready"` (200, no err) and the task read `schedule backlog` straight away (auto-advance).

## Reuse
- Before scoring an umbrella meeting ticket, grep develop (`git grep` on `origin/develop`, no checkout) for the entity names and check each sibling's PR state: a sibling `done` can be notice-only, and an `execute backlog` sibling can have a doc-only draft PR.
- Refiner of 6191: scope it as roadmap/timeline + customer read-only view, list 5674 and 6190 as predecessors, reuse `EpicRollupService`, `Epic.TargetDateUtc`, `BoardGanttView` and the tenant read path rather than adding a parallel model.
- Siblings from the same meeting: 6190 (project container, V55/E21/U8/IC70), 6192 (service desk board, prioritize backlog).
