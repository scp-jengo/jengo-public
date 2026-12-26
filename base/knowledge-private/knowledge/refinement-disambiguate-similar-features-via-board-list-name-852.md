---
title: Disambiguating "which repo/page" a vague backlog ticket means via board/list name + literal naming
source: JengoWork task 852 refinement session, 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [clickup-refinement, taskmanager, jengo-agi, disambiguation, explore-agent]
relevance_to_jengo: recurring refinement failure mode — vague feature-location tickets can be misrouted to the wrong repo
---

# Disambiguating a vague feature-location ticket via board/list name + literal naming

## Core Claims
1. A vague backlog ticket that names a UI surface by a common noun ("the pipeline page", "the dashboard", "the board") can match more than one structurally-similar surface across different repos in this ecosystem.
2. Two independent signals resolve the ambiguity without asking the owner: (a) which board/list the ticket itself was filed under, and (b) which candidate literally uses the ticket's own vocabulary in its own code/docs.
3. Structural similarity (both are "a kanban board with lanes/columns and counts") is a weaker signal than literal naming — don't let it override an exact-string match.

## Key Concepts
- **Board-as-namespace**: JengoWork boards are organized by product/repo (e.g. list "Jengo AGI" on board 1 = tickets about the jengo-agi orchestration app itself, not about taskmanager/JengoWork even though the ticket was filed IN taskmanager). The board a ticket lives on is itself evidence of which product it's about.
- **Literal-name grep as a tiebreaker**: when a ticket says "the X page", grep every structurally-plausible candidate repo for the literal string "X" (case-insensitive). A repo that has a tab/page/component actually named "Pipeline" beats a repo that merely has an equivalent-shaped Kanban feature never called that.

## Key Relations
- Board/list name (context of where the ticket was filed) + exact-string presence in candidate code → resolves "which repo does this vague ticket mean" without a the owner go-ahead gate.
- This is a NEW, distinct disambiguation channel from the existing "HARD PREDECESSORS" and "needs input" guidance in the refinement skill — it resolves scope location, not sequencing or judgment calls, so it does NOT require moving to `needs input`.

## Architecture / Mechanism
Concretely, on task 852 ("the pipeline page should show a header with the total number of tasks per lane"):
- Candidate A: `<jengo-root>-agi\wwwroot\index.html` — has a tab literally labeled `Pipeline` (line 1617, `label:'Pipeline'`), rendering per-project-per-lane task counts in two tables (ClickUp-sourced + JengoWork-sourced projects).
- Candidate B: `taskmanager/frontend/src/BoardView.tsx` — a real drag-drop Kanban with lanes and existing per-lane count badges, but a full-repo grep for "pipeline" returned zero matches.
- The ticket was filed on JengoWork board 1, list "Jengo AGI" — i.e., the board that collects tickets about the jengo-agi product. Combined with the literal-name match, Candidate A is confirmed as the target with no need to flag an ambiguity to the owner.

## Implications for Jengo
When refining a vague UI-location ticket and an Explore/Search agent turns up 2+ structurally similar candidates:
1. Check the literal vocabulary of the ticket title/description against each candidate's own code/docs (exact string, case-insensitive) before assuming structural similarity implies the match.
2. Check which board/list the ticket lives on — in this ecosystem the board itself frequently identifies the target product/repo, independent of which repo actually hosts the taskmanager instance.
3. Only escalate to `needs input` for a genuine location ambiguity if BOTH signals are inconclusive (candidates tie on literal naming AND the board gives no hint) — don't default to asking the owner just because two repos have similar-shaped features.

## Connections to Existing Knowledge
- Complements `knowledge/refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md` (sequencing ambiguity vs. genuine the owner-judgment-call) — this is a third category: pure location/scope ambiguity, resolvable by evidence rather than either of those two paths.
- Relates to `knowledge/jengowork-testing-status-server-blocked-review-is-ceiling.md` for the JengoWork status-gate mechanics used in this same session.

## Actionable Takeaways
- Add "check board/list name as a disambiguation signal" and "grep candidates for the ticket's own literal vocabulary" to the refinement skill's guidance for vague feature-location tickets, alongside the existing predecessor-chain and the owner-judgment-call guidance.
