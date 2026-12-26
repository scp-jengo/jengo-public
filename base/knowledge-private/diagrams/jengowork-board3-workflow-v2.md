# JengoWork Board 3 · Task Lifecycle Workflow v2 (canonical)

**Source of truth:** `jengowork-board3-workflow-v2.drawio` (this folder) — the owner-edited version, 19-10-2026, derived from meeting MOVZJE + example file. This document is the textual companion so agents and the knowledge chat can reason about the workflow without parsing drawio XML.

## Generic phase model

Every phase follows the same lane pattern with the same transition rules (behavior is driven by **phase type**, not per-lane special cases):

| Lane color | Meaning |
|---|---|
| **brown** | Human decides what to do from here. No gates; the user moves the task to the next stage at will (e.g. draft, soon, someday). |
| **gray (backlog)** | Monitored and handled by Jengo AGI. Rule-based process per phase, usually spawning a Jev or Claude agent session (or other agent where applicable). |
| **pink (input)** | Human input is needed. The human responds and the task goes back to the backlog. The response can be free text or picking a suggested option (A/B/C). |
| **purple (approval)** | Human approves: Approve or Reject. Reject sends the item back to the backlog (with a feedback popup for text input); Approve sends it to the ready column. |
| **blue (ready)** | The ready column of its phase. The task is automatically moved to the backlog of the next phase. |
| **red (blocked)** | Waiting for a prerequisite that must be completed first. When fulfilled, the task automatically returns to the backlog. |
| **green (final)** | Final state. No longer picked up or moved unless reopened by the admin user. |

Standard transitions per phase: backlog → ready (direct main flow) · backlog → input · input → backlog · backlog → approval · approval → backlog (reject) · approval → ready (approve).

## Phase order

DRAFT → PRIORITIZE → SCHEDULE → REFINE → QUOTE → PLAN → **[SPRINT GATE]** → EXECUTE → REVIEW → TEST → DEPLOY → ACCEPTANCE → done · plus an OBSOLETE path.

1. **DRAFT** — draft (#1004, brown) → draft ready (#1634, blue).
2. **PRIORITIZE** — prioritization backlog (#1682, AUTO) · prioritization input (#1628) · prioritization approval (NEW) · prioritized (#1629). Prioritization sets Value / Effort / Urgency.
3. **SCHEDULE** — schedule backlog (#1635) · schedule input (NEW, replaces #32 needs input) · schedule approval (NEW) · outputs: next (#1630, blue, exit to refine) / soon (#1005, brown, parked) / someday (#34, brown, parked). Parked items promote someday → soon → next.
4. **REFINE** — refinement backlog (NEW, AUTO) · refinement input (NEW) · refinement approval (NEW) · refined (#33).
5. **QUOTE** — quotation backlog (#1631, AUTO) · quotation input (NEW) · quotation approval (#1632) · quotation ready (NEW).
6. **PLAN** — plan backlog (NEW, AUTO) · plan input (NEW, replaces #1683 plan blocked) · plan approval (NEW) · planned (#35, awaiting sprint start) · **blocked** (red). Planning assigns to an unfinished sprint.
7. **SPRINT GATE** — humans assign planned → sprint; on sprint boards the AGI stops here and may not add anything to a started sprint.
8. **EXECUTE** — execute backlog (#37 todo, AUTO) · execute input (#39 feedback; also absorbs #36 blocked) · execute approval / review (#40, AUTO agent code review) · execute ready (NEW, replaces #38 busy as exit) · **blocked** (red).
9. **REVIEW** (separate phase) — review backlog (AUTO) · review input · review ready. Rework goes back to execute backlog.
10. **TEST** — test backlog (#41 testing, AUTO) · test input (NEW: test data / devices / go) · test ready. Test rework goes back to execute backlog. No skipping: testing is mandatory.
11. **DEPLOY** — deploy backlog (#1633 deployment, AUTO proposed) → deployed → acceptance.
12. **ACCEPTANCE** — acceptance (one Approve/accept button, human) → **done** (#43, HUMAN ONLY, green).
13. **OBSOLETE** — accept obsolete (#1576, human) → obsolete (#44, HUMAN ONLY, green). Reachable from refinement backlog / plan backlog (and other phases) via the obsolete route.

Removed/absorbed lanes: busy #38 (transient agent state, not a lane), blocked #36 (→ red blocked lanes / blocker flags), plan blocked #1683 (→ plan input), needs input #32 (→ per-phase input lanes).

## Needs Human Attention screen (spec)

Groups tasks in the 6 column roles. Blue, gray and green columns are collapsed by default and shown at the bottom.

- **First lane: draft.** New items can be added here; a Ready button moves them to draft ready → prioritize backlog → through the whole workflow.
- **Future work lane (collapsed):** two lanes, someday and soon; items have a Ready button sending them to schedule ready → refinement backlog etc.
- **Pink (needs human input) column:** shows all human-input items. A textual request shows a text input; a choice request shows A/B/C buttons. Phase-specific extras are shown too: Value/Effort/Urgency dropdowns in prioritize, someday/soon/next buttons in schedule, unfinished-sprint dropdown in planning.
- **Purple (approval) column:** tasks with their phase and an Approve/Reject button; Reject opens a popup with a text input for feedback.
- **Gray (backlog) column (collapsed):** tasks awaiting AGI pickup; expanding allows performing the action manually (e.g. pick V/E/U, schedule to someday/soon/next).
- **Red (blocked) column (collapsed):** blocked items and why they are blocked.
- **Green column (collapsed):** archival only.

## Provenance

- Meeting MOVZJE 19-10-2026 (the owner & a team member): AGI skipped lanes (scheduled→busy, testing skipped + self-scored) because the workflow was never drawn completely; this model is the fix.
- Example pattern file by the owner: `jengowork-board3-workflow.example-fix.drawio`; AI full proposal v2 edited by the owner into the canonical `jengowork-board3-workflow-v2.drawio`.
