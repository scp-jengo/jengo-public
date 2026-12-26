---
title: Another confirmed MECHANICAL GATE base-repo-edit occurrence — SEO God task 3401, AlertsPage.tsx
source: JengoWork task 3401 (SEO God board), TODO dispatch session, 2026-09-16
type: discovery
date_integrated: 2026-09-16
tags: [mechanical-gate, worktree-discipline, base-repo-edit, recurring-failure-mode]
relevance_to_jengo: further reinforces [[mechanical-gate-textual-warning-insufficient-2976]]'s conclusion that a purely textual mid-prompt warning has a demonstrated ceiling — this occurrence happened on a session that had already correctly allocated a worktree, opened a draft PR from it, and made several prior correct Edit calls inside it, in the SAME session.
---

# Another confirmed occurrence — the mistake happens even mid-session, after correct worktree usage

## Core Claims

1. Task 3401 (SEO God: robots.txt integrity monitor) required investigating template files
   (`HttpsRedirectCheckerService.cs`, `AiCrawlerChecker.cs`, `AlertsPage.tsx`) via Read/Grep in
   the base repo (`C:/projects/seo-god`), then implementing the change. A worktree
   (`C:/projects/seo-god-3401`) had ALREADY been correctly allocated, self-reported, and used
   for several correct `Write`/`Edit` calls (the new model, the new Background service) earlier
   in the same tool-call sequence — this was not a session that skipped worktree setup
   altogether, unlike most prior occurrences.
2. The violation happened on the LAST file touched in that implementation batch:
   `frontend/src/pages/AlertsPage.tsx`. The immediately preceding tool call was a `Read` of that
   exact file at its BASE REPO path (used for investigation, to see the existing
   `ALERT_TYPE_META` shape) — and the following `Edit` call reused that same base-repo path
   instead of retargeting to the worktree, even though 3-4 correct worktree-targeted Edit/Write
   calls for OTHER files had already happened in the same session.
3. This is a new sub-variant worth naming distinctly from the prior documented shapes
   ([[mechanical-gate-textual-warning-insufficient-2976]]'s "first Edit/Write of the session"
   shape, and [[mechanical-gate-per-repo-not-per-session-1650]]'s "new repo mid-session" shape):
   here the session had the worktree fully "warmed up" and had already proven it knew to use
   it — the miss happened on a specific FILE whose most recent Read happened to be at the base
   path, not on a session-level or repo-level transition at all. The path used by the
   immediately-preceding Read call, not the session's established convention, determined the
   mistake.
4. Caught immediately (before staging, before commit) via the harness's own post-Edit
   system-reminder, which flagged the base-repo file as "changed on disk since you last read
   it" and displayed its new content — this was the first external signal, not self-detection
   from re-reading the MECHANICAL GATE text. Recovered per the documented procedure exactly:
   `git diff -- <file> > <task-stamped patch>`, `git checkout -- <file>` in the base repo,
   `git apply <patch>` in the worktree. Verified `git status --short` clean in the base repo
   immediately after. Zero work lost.

## Implications for Jengo

- Reinforces the existing conclusion that a textual warning has plateaued, with a new data
  point: the mistake is not reliably tied to "session forgot to set up a worktree" or "session
  switched repos" — it can happen per-FILE, keyed off which path a `Read` call happened to use
  moments before the `Edit`, even deep into a session that has already demonstrated correct
  worktree discipline on multiple other files. This narrows the useful shape of any future
  structural fix: a pre-tool-call interceptor would need to check the Edit/Write target path
  itself against the established worktree convention EVERY call, not just gate the session's
  first call or first call per repo — which is in fact what the existing MECHANICAL GATE text
  already asks for ("If the gate is already missed... redo steps 1-3" — re-verifying per call,
  not per session). The gap is that nothing forces the re-verification step to actually run
  before a routine-feeling Edit call on a file whose path was just seen via Read.
- The harness's own "file changed on disk since you last read it" reminder functioned as an
  effective SAFETY NET here (caught the mistake within one tool call, before any further
  damage), even though it did not PREVENT the mistake. That distinction is worth preserving:
  the net worked as designed; only the gate itself (meant to prevent, not just catch) failed.

## Connections to Existing Knowledge

- Sibling occurrence of [[mechanical-gate-textual-warning-insufficient-2976]] and
  [[mechanical-gate-per-repo-not-per-session-1650]] — same root failure class, new trigger
  shape (per-file Read-path anchoring mid-session, not session-start or repo-switch).
- Consistent with those docs' shared takeaway: no further textual warning was added this
  session. The recovery procedure they document worked correctly and quickly here, which is
  itself useful confirmation that the RECOVERY half of the gate is solid even though the
  PREVENTION half keeps missing.

## Actionable Takeaways

- Same as the sibling docs: do not treat "add one more sentence to the gate" as the fix. If a
  structural interceptor is ever built, it should validate on every Edit/Write call
  individually (matching path against the currently-active worktree for that repo), not assume
  session- or repo-level state carries the guarantee forward.
