---
title: A TODO task whose deliverable is a business document (not code) still follows implement -> verify -> needs-input, just without a worktree/PR
task: JengoWork 1166 (Jengo Cloud Workspace, board 31), 2026-09-09
---

## What happened

Task 1166 asked for a one-page pricing/positioning decision document for Jengo Cloud
Workspace, not a code change. The MECHANICAL GATE (worktree-first, never edit base repos
directly) does not apply here at all — there is no code repo to edit. The correct target
was the project's own canonical dossier directory, already named explicitly in
`jengo-cloud-workspace/docs/ARCHITECTURE.md` §6: `jengo-knowledge-private/proposals/2026-09-jengo-cloud-workspace/`
(a shared repo, not worktree-isolated — same discipline as identity/system-private pushes:
stage only the exact files you created, never `git add -A`, since concurrent sessions leave
unrelated dirty/untracked files in this repo constantly).

## Reusable steps for a similar "produce a decision document" task

1. Check the target repo's own docs for prior work product before writing anything from
   scratch. Here `docs/feasibility.md` already had a sourced compute-cost estimate
   (€4-14/user, matching the task's own DoD numbers exactly) and a prior broader dossier
   PDF (`jengo-workspace-hosting-plan-2026-09-05`) already contained 90% of the needed
   content at a wider scope — writing the new one-pager as a distillation of already-vetted
   numbers, not a re-derivation, kept it internally consistent with the existing dossier.
2. **No Chrome installed on this host** (`generate-pdf.ps1`'s hardcoded Chrome paths under
   `Program Files` all miss) — `python -c "import playwright"` succeeds anyway (same fact
   already documented for browser verification work); `playwright.chromium.launch()` +
   `page.pdf(format="A4", print_background=True)` produces the PDF directly with no Chrome
   install needed. This is the same "transient Playwright already available" fact used for
   UI verification, reused here for PDF *generation* rather than screenshotting.
3. Verify the PDF actually fits the "one-page" requirement before attaching: PyMuPDF
   (`fitz`, confirmed already installed on this host, same tool used for PDF visual
   verification elsewhere) — `doc.page_count` plus a rendered PNG read-back is a two-line
   check that catches an accidental page-2 spillover a raw byte-count can't.
4. **Attaching a PDF directly to a JengoWork task works via
   `POST <internal-url>{taskId}/attachments`** with a
   multipart `file=` field — confirmed live (task 1166, attachment id 720, HTTP 200). This
   is the same native route the [F2.4]/[EVIDENCE GATE] fix (PR #90) already uses
   server-side; it is directly usable by a session too, not just the gate's own internal
   auto-upload call. Useful whenever a task (or a human comment on it) asks to "attach X
   here" instead of linking a PR.
5. Delete scratch generation/verification scripts (`_gen_pdf.py`, `_check_pdf.py`, preview
   PNGs) before the final commit — they exist only to produce evidence for the session, same
   discipline as a throwaway browser-verification harness in a code task.

## Status routing: `needs input`, not `review`/`testing`

The task's own Technical notes read "Beslissing bij the owner en Jo" (decision belongs to
the owner and Jo) — the DESIGN-DECISION GATE / CRITICAL CORRECTION pattern documented for
code-PR tasks (`stalled-design-decision-gate-resolve-with-documented-default-749.md`)
applies identically here even with no PR involved: deliver the recommended default (the
document, with a clearly stated recommended price point) but do not self-approve the
business decision by moving to `review`/`testing`. `needs input` is the right terminal
status so the human sign-off is a distinct, visible event, and `HUMAN_ONLY:` was emitted
since nothing further is agent-doable until the pricing choice is made — the situation
matches the "owner decision" branch of the merged-PR discriminator table even though no PR
exists on this task at all.

## Connections

[[stalled-design-decision-gate-resolve-with-documented-default-749]]
[[headless-verify-pdf-visual-via-console-harness-pymupdf-render-1304]]
