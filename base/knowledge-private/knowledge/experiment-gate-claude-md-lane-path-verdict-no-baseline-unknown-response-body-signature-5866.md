---
title: Judging a CLAUDE.md instruction experiment when logs start after the change - no baseline means unknown, and the rejection signature must be the response body
source: JengoWork task 5866 (experiment-gate verdict for 2026-09-30-claude-md-jengowork-lane-path), 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, verdict, claude-md, jengowork, lane-path, agent-logs]
relevance_to_jengo: CLAUDE.md text is injected into every session, so any grep for a rejection phrase also matches the instruction itself; and agent logs only reach back to 2026-10-04, so changes older than that have no before-bucket.
---

# Judging 2026-09-30-claude-md-jengowork-lane-path

1. **Signature = response body, not phrase.** "allowed transition" and "gate: comment" appear in the injected CLAUDE.md in every log (naive scan: ~50% of sessions "rejected", flat). Real rejections: `{"err":"...allowed transition..."}` and `{"gate":"comment"...}` as tool results. Regexes: `\{[\\"]*err[\\"]*\s*:\s*[\\"]*[^}]{0,120}allowed transition`, `\{[\\"]*gate[\\"]*\s*:\s*[\\"]*comment`.
2. **Result (TODO logs 10-04..10-18, sessions with a review PUT):** busy was used first in ~90%; sessions that met an err-transition rejection ran ~28% (10-05..10) -> ~25% (10-12..14) -> ~13% (10-15..18, 0 of 13 on 10-18); comment-gate rejections similar. Declining, but a quarter of sessions still hit it mid-October.
3. **No before-bucket:** the change landed 2026-09-30, logs start 2026-10-04. Verdict `unknown`, not worked/failed. Board mix also varies (not every board is lane-ruled), which the log scan cannot separate.
4. Reuse: for a harness text change older than the log window, say so and use the trend inside the window only as weak evidence.

Related: `experiment-gate-pitfall-227-verdict-count-task-class-in-agent-logs-authored-vs-echoed-text-5867.md`.
