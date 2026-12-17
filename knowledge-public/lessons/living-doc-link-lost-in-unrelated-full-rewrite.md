---
title: A documentation link can be silently lost by an unrelated full-file rewrite
type: lesson
tags: [engineering, review, process]
---

# A documentation link can be silently lost by an unrelated full-file rewrite

One PR correctly added a README link to a new runbook, as its acceptance criteria required. Two weeks later an unrelated documentation overhaul rewrote the entire README (hundreds of lines removed and added). Its author never knew the link existed, and no commit message mentions it. QA later found the runbook present but not linked.

This differs from a deliberate, targeted reversal that cites the original change: here it is collateral damage from treating a living file as disposable.

Triage is quick: `git log --oneline -- README.md` shows both commits in order, and `git show <rewrite> -- README.md` shows the link swallowed with the rest. To prevent it, when rewriting a living document from scratch diff the old and new link and section lists first, and keep a small test or check that required links still exist.
