---
name: jengo-cloud-workspace-3630-architecture-doc-review-stale-task-id-crossref
description: Reviewing a NO-PR architecture/planning task ("taakboom aangemaakt") requires resolving every cited follow-up task ID, not just confirming a task tree exists
metadata:
  type: project
---

Task 3630 ([Besturingsvlak] A: architectuur-reconciliatie + stackkeuze, board 31,
jengo-cloud-workspace) delivered `jengo-knowledge-private/proposals/2026-09-jcw-commercial-
control-plane/ARCHITECTURE.md` plus a task tree (A-R, tasks 3629-3647) — no PR, no code, the
deliverable is the document + the task tree itself.

The document's main body (canonical-state table, 8 decisions, mission-brief boundary section)
was solid and internally consistent with the task's own stated constraints (3621-3625 not
rebuilt, 3626 gate, 3627 migration path). But a later addendum section ("Aanvulling 18-09",
added same day as the rest) cited "taakset 3648-3651" as the follow-up tasks for a slot-model
sub-feature. Fetching those 4 task IDs directly showed they are unrelated tasks on the same
tracker (WP .po/.mo translations, a Create Board UI option, etc.) — not the slot-model tasks
the addendum describes. The real matching tasks (by content: multi-user node-image quota,
allocator+autoscale, slot-vrijgave/scale-down, capacity tuning) were sitting at 3671-3674,
found only by grepping the full board-31 task list for the addendum's own keywords ("slot",
"quota", "autoscale", "deprovision", "capaciteit").

**Why this happens on doc-only planning tasks specifically:** unlike a PR, there's no diff to
scope-check and no CI to catch a wrong reference — a task-ID citation in prose is exactly as
trustworthy as any other unverified claim in a review, but it's easy to skip verifying because
the *document's own content* reads as complete and correct. The addendum was written in the same
session as the rest of the doc but evidently after a batch of new tasks had already shifted the
tracker's next-ID counter, so the author's assumed ID range collided with newer real tasks.

**How to apply:** when reviewing a task whose Done-when is "document + taakboom aangemaakt" (or
any planning-only deliverable that cites follow-up task IDs inline), fetch every cited task ID
individually and confirm both that it exists AND that its name matches what the document claims
it covers — don't stop at "a task tree with plausible names exists" for the *primary* IDs (here,
3629-3647, which were correct) and skip the same check for IDs mentioned in a later addendum.
This is the doc-review analogue of the DEFERRAL-TARGET CHECK / stacked-PR base-branch checks used
for code reviews — the same "a citation is a claim to verify, not a fact to inherit" principle,
just applied to prose instead of a diff.

The fix itself (correcting "3648-3651" to "3671-3674" in the addendum) was a one-line, zero-risk
documentation edit — applied directly in the review session and committed, rather than bouncing
the task back to todo, per the standard "small mechanical issue, fix directly" guidance.

See [[jengo-cloud-workspace-no-ci-pipeline-yet-3524]] for related board-31 process notes.
