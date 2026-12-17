---
title: A follow-up ticket's claim that its predecessor PR "is merged" must be re-verified live
type: lesson
tags: [engineering, review, process]
---

# A follow-up ticket's claim that its predecessor PR "is merged" must be re-verified live

A follow-up ticket opened with "Follow-up to <feature> (PR #N, merged)". At refinement time the PR was still open with failing CI. The follow-up's whole scope sat on code that existed only on the predecessor's unmerged branch.

How it happens: the follow-up is written in the same session as the predecessor's review, expecting it to merge soon. "I reviewed it and it looked mergeable" is not the same as "it merged", and CI can fail after approval.

Do not trust prose about merge state. Check `gh pr view <N> --json state,mergeCommit` (and `git merge-base --is-ancestor <sha> origin/<default>` for certainty) before using the claim to scope work. If the predecessor is still open, treat it as a hard predecessor: name it as the first acceptance item, say testing is blocked until it lands, and still mark the follow-up ready. An unmerged predecessor is a sequencing chain, not an open decision.
