---
title: "Maak nu het uiteindelijke testament" on a legal concept doc - deliver notary-ready text, keep it non-binding
source: task 891 round 5 (JengoWork board 22, Notaris & Testamenten), 2026-09-21
type: pattern
date_integrated: 2026-09-21
tags: [notaris-testamenten, legal-documents, scope-interpretation, diff-pasted-text, attachments]
relevance_to_jengo: any board-22 round (891/892) where the owner asks for the "final"/"definitive" version of a will
---

# "Make the final will" = notary-ready operative text, still explicitly non-binding

## Core Claim

the owner's round-5 comment on task 891 pasted an edited copy of the clean will and said
"maak hiermee nu het uiteindelijke testament". Read literally that asks for a legally final
will. It cannot be one: a Dutch testament exists only as a notarial deed after the notary has
spoken to the testator and tested her free will, and the task's own spec says the document must
never be presented as a binding end advice. The reading that satisfies both: produce the
**definitive text to hand to the notary** (`documenten/testament-lianne-definitief.md/.docx/.pdf`)
and keep the "not legally valid until the deed is passed" statement in its status box and closing
section. Say in the ClickUp comment that this reading was chosen and that removing the box is a
one-line override for the owner - don't silently drop the disclaimer and don't refuse.

## What "definitive" changed vs the earlier versions

- Same section order as the wills of the owner/Sofie (task 892) - only the advice-type content moved.
- Operative clauses instead of proposals: "standaardvoorstel 1/5" became "ieder voor een vijfde
  deel", "standaardvoorstel JA" became an actual exclusion clause, accretion became a written
  clause. Each assumption is listed in an annex marked "not part of the will" so the notary sees
  what [client] still has to confirm.
- Tax commentary and explanatory notes left the will body entirely (annex + pointer to
  `testament-lianne.md` §6); a testament contains no tax advice.
- Name conflicts are not resolved by picking one: the person is named with a red `____` field for
  the registered name, and the official document spelling wins where a document exists (not the
  chat spelling), with the discrepancy flagged in the annex.

## Technique: diff a pasted-back document against the repo version

When the human pastes an edited document into a comment, do not re-read it as a fresh
requirements dump. Diff it against the current repo file (here `testament-lianne-concept-schoon.md`).
The docx-to-text paste adds junk (auto-numbered list glitches like `2.**the owner**`, `[8.de](http://8.de)`,
mojibake `?` for non-ASCII) - ignore all of that. The real delta was four hunks: three residence
places for the children and a reworded accretion clause. Everything else was unchanged, so the
work was small and the risk was in interpretation, not transcription.

## Keep all versions consistent in the same PR

Three versions of the will exist (working, clean, definitive). New facts go into all three in one
PR and all `.docx`/`.pdf` are regenerated, otherwise the working document keeps saying "address
still a placeholder" next to a clean one that has it. Then re-upload every regenerated file to the
task: JengoWork attachments are versioned by file name (`latest.versionNumber` bumped 1 -> 4), so
same-name uploads replace the stale ones - see
`clickup-attachment-predates-later-pr-round-false-regression-891.md` for why stale attachments
matter on this task.

## Operational notes

- Human comment posted after the last merge (PR #14) = fresh round, even though an old
  `[AUTO-BLOCKED]` marker exists: the owner's "continue with the task" (2026-09-09) superseded it
  and real PRs followed.
- Ambient `GH_TOKEN` is the <ambient-account> account and fails loudly on this repo ("Could not
  resolve to a Repository"). Inline `GH_TOKEN` from vault (owner) for `gh`, and the
  `github.com-owner` SSH alias for git push/fetch - see
  `jengowork-board22-notaris-testamenten-document-only-repo.md`.
- Related: `notaris-testamenten-passport-attachment-sourcing-891-round4.md`,
  `markdown-to-docx-python-docx-libreoffice-verify-891.md`.
