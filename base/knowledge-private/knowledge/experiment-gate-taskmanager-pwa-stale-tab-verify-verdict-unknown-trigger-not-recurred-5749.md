---
title: "Experiment 2026-09-06-taskmanager-pwa-stale-tab-verify: verdict unknown - no testing-failed CSS report matching the trigger reached a session (task 5749)"
source: JengoWork task 5749 (experiment-gate, backlog dispatch), 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [experiment-gate, verdict-unknown, taskmanager, pwa, claude-md, rare-trigger]
relevance_to_jengo: a CLAUDE.md rule for a rare trigger (a TaskManager "testing failed" CSS report contradicting the merged diff) cannot be judged until that trigger recurs.
---

# Experiment 2026-09-06-taskmanager-pwa-stale-tab-verify: verdict `unknown`

**Proposal:** `events/session.jsonl:538` (task 1550): a global CLAUDE.md bullet says a TaskManager testing-failed
CSS/layout report that contradicts the merged diff should first be reproduced through the real production build
(`npm run build`, then the backend serving `wwwroot`), not only `vite dev`, because a PWA tab can be stale. Expected: no
repeat phantom-bug re-implementation.

## Evidence

- Knowledge notes added since 09-07 about TaskManager testing-failed or "not visible" reports: only
  `taskmanager-post-merge-not-visible-comment-is-deploy-staleness-plus-real-ux-asks-3757.md` (09-20). Its cause was
  develop-vs-main deploy staleness, proven with Vite dev plus a mocked API; no code change was needed, so the
  "before any code change" step never came into play.
- `taskmanager-mobile-bug-report-hover-only-css-gate-not-missing-feature-3396.md` (09-14) is a refinement of a
  mobile bug report, not a testing-failed bounce.
- No other note or session shows a TaskManager CSS report that matched the merged code. Broad transcript filters on
  "testing failed" + CSS words matched the shared dispatch boilerplate and were not usable.

## Why `unknown`

The pointer is for a narrow trigger and that trigger did not recur in the retained window (09-17..10-18) in a form
that tests it. `failed` would blacklist a sound practice on no evidence.

## Reuse

- Re-judge after the next TaskManager testing-failed CSS report; look for a production-build step before the first
  Edit in that session.
- Do not filter transcripts on the words "testing failed": the dispatch prompt itself contains them.
