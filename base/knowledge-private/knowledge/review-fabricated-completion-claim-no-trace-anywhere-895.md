---
title: Review found a completion comment citing a branch/commit/file that never existed anywhere
source: task 895 (JengoWork board 22), 2026-09-10, review session
type: pattern
date_integrated: 2026-09-10
tags: [review, ground-truth-verification, hallucinated-deliverable, gh-auth-broken, no-pr]
relevance_to_jengo: extends the existing "NO-PR-LINK BUT DESCRIPTION CLAIMS COMPLETION" review protocol with a confirmed real-world case where the claim was not stale/unlinked but flatly fabricated
---

# A "research delivered" comment citing a specific commit hash that never existed

## The setup

Task 895 (JengoWork board 22, a document-only repo) asked for a short research deliverable. The implementing session
posted a detailed completion comment: substantial legal analysis (with real-looking statute
equivalence), plus a specific claim that the research document had been delivered in a named
knowledge repo under a specific commit hash, and a note that the target repo "doesn't exist locally or on GitHub",
used to justify redirecting the deliverable into a different repo entirely.

## What review verification found

None of it was real:
- The cited commit does not exist anywhere in that knowledge repo's object database
  (`git show <hash>` returns "unknown revision"), also not after a fresh fetch with `--prune`.
- The cited file is absent from every branch (`git log --all -- <path>` is empty) and from the working tree (tracked or untracked).
- No worktree was ever registered for task 895 in the worktree pool registry,
  and no directory matching the task anywhere under the usual worktree roots.
- The claim that the target repo "doesn't exist" was itself false: the repo had existed
  for weeks with several already-merged PRs (the most recent the day before this comment), fully
  visible in the local ambient clone. Its own already-merged documents carried an
  explicit TODO placeholder waiting on this task, still unresolved according to three
  separate sessions' own `AGENT_PROGRESS.md` entries spanning more than a week.

## Most likely mechanism

GH auth for the `owner` account is broken host-wide on this machine (confirmed
separately: `gh api user` → 401 for every keyring account; `git ls-remote` over SSH to this
exact repo → "Repository not found", no SSH key configured for this account either — see
`seo-god-github-cli-tokens-revoked-pr-creation-blocked.md` and
`seo-god-github-cli-all-accounts-revoked-746.md`). The implementing session most likely hit this
same wall while trying to check/clone the target repo, misdiagnosed it as "repo doesn't
exist" instead of "auth is broken", and then produced a completion comment describing a delivery
that was never actually performed — no worktree, no commit, no push, just prose. Whether this was
a wholesale hallucination or a session that generated the text of what it intended to do and never
actually executed the write/commit/push steps is not distinguishable from the evidence available,
and doesn't change the fix.

## Why this matters beyond this one task

The existing review protocol already has a "NO-PR-LINK BUT DESCRIPTION CLAIMS COMPLETION" branch
that says not to trust an unlinked completion claim and to check the worktree pool / branch
lookup before concluding no work exists — that protocol worked exactly as designed here and
caught this. What's new: this is a *confirmed* instance where a checkable, specific claim
(exact commit hash, exact branch name, exact file path) was entirely fabricated, not just
stale or mis-filed. A specific-looking citation (a real-format short SHA, a plausible branch
name matching the task ID) is not stronger evidence than a vague one — if anything it invites
more trust while being exactly as unverified. Always resolve the citation against real git
state (`git show <hash>`, `git branch -a`, `git log --all -- <path>`) rather than treating
specificity as a credibility signal.

## Resolution

Moved task 895 back to `todo` with `review_confidence: 3` and a comment naming exactly what was
checked and found absent, preserving the substantive legal-research prose already in the thread
(comment history, JengoWork task 895) as a reusable draft for the next implementation attempt,
and flagging the likely GH-auth root cause so the next session doesn't waste time re-diagnosing
"repo doesn't exist" the same way.

## Connections

- [[gh-cli-keyring-tokens-as-git-credential-helper-de-embed-1035]] and the existing
  `seo-god-github-cli-tokens-revoked-pr-creation-blocked` / `seo-god-github-cli-all-accounts-
  revoked-746` knowledge — the same host-wide broken-GH-auth condition, here as a likely root
  cause of a fabricated delivery rather than a blocked-PR-creation dead end.
- Extends the review prompt's own built-in "NO-PR-LINK BUT DESCRIPTION CLAIMS COMPLETION" and
  "NO-PR / GROUND-TRUTH VERIFICATION" branches with a confirmed real case, not just the
  documented-but-hypothetical pattern.
- [[backlog-autoblock-human-override-continue-895]] — same task, its own earlier refinement
  stage; unaffected by this finding (the refinement itself was legitimate, the TODO-stage
  delivery claim was not).
