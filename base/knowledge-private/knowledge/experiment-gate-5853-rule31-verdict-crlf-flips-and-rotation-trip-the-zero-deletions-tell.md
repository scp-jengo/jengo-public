---
title: Judging Rule 31 (shared-log zero-deletions check) - CRLF flips and rotations trip the tell, so classify before counting
source: JengoWork task 5853 (experiment-gate verdict for 2026-09-14-rule31-verify-zero-deletions-shared-append), 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, verdict, rule-31, shared-repo, crlf, log-rotation, scratch-clone, jengowork-gates]
relevance_to_jengo: Rule 31 tells a session to treat a large deletion count on a pure append as a truncation race. In practice most big diffs on the shared logs are line-ending rewrites or rotations, so a session that obeys the rule literally will either cry wolf or learn to ignore it.
---

# Judging Rule 31 after 35 days

## Core claims

1. **Outcome: no truncation race reached origin after the rule landed.** Method: `git log --since=<proposal> --numstat -- <the four shared logs>`
   (5198 commits: reflection.log.md, insights.jsonl, session.jsonl, harness-evolution.log.md), keep rows with deleted >= 5, then
   classify each with `git diff --ignore-cr-at-eol --numstat <c>~1 <c> -- <path>`. All rows except one collapse to +1..34 / -0.
   Verdict written: `worked`, moderate confidence (the rule's own pre-append `git checkout HEAD -- path` leaves no trace to count).
2. **The "0 deletions" tell false-alarms on line endings.** `git ls-files --eol` reports `i/mixed w/mixed` for session.jsonl,
   insights.jsonl and reflection.log.md. About ten commits since 2026-09-20 show raw +3000..8000 / -same on a one-line append
   (for example +5491/-5488 whose real change is +3/-0). One was fixed within a minute by a "restore LF" commit; the rest passed
   unremarked. A literal reading of Rule 31 would flag them all.
3. **A rotation split over two commits looks exactly like a wipe.** 2026-10-09: one commit added the archive copy
   `logs/reflection.log-20261009.md` (4046 lines), a later session's path-limited commit then removed 4026 lines from the live log
   (4027 -> 2). Before treating a big deletion as loss, look for an archive file with line count >= deleted count.
4. **Verdict rule applied** (same as [[experiment-gate-verdict-evidence-map-and-append-only-correction-5746]]): `worked` needs organic use by later
   sessions plus no recurrence. Organic use found: three later sessions cite `git show --stat HEAD` catching swept-in files and CRLF explosions
   (knowledge docs on the commit-pathspec sweep and the Python text-mode CRLF diff explosion).
5. **Local knowledge clone is diverged (571 ahead / 1570 behind origin) and a plain shallow clone fails its checkout on this host**
   ("retry with git restore --source=HEAD :/", staged deletions). Working recipe, about 25 s:
   `git clone --depth 1 --no-checkout <url> d && cd d && git sparse-checkout init --cone && git sparse-checkout set events insights logs && git checkout main`.
   New docs outside the cone need `git add --sparse`. Mirror the verdict line into the local checkout with a path-limited commit (the gate reads local `events/`).
6. **Gate chain for closing a no-PR task from backlog on JengoWork** (each 422 got one repair, nothing looped): `testing` -> `review_confidence`
   -> after setting it, `testing` -> `completion_evidence` (needs `merged_pr`, so impossible without a PR) -> fall back to `review`
   -> `implementation_confidence` -> set it -> `review` accepted. Attaching a small evidence file first (`POST /api/items/<id>/attachments`) avoids the evidence-gate bounce.
   Set value/effort/urgency/risk/intent_confidence with the description PUT; it did NOT auto-advance out of backlog.

## Suggested follow-up (not applied, to avoid opening another experiment-gate loop)

Rule 31's check line could name the robust form: `git show --stat --ignore-cr-at-eol HEAD -- <path>` (verified on git 2.54: the 4511/4510 rewrite
of insights.jsonl reads as `1 insertion(+)`), plus a look for a rotation archive before declaring loss. Left as a suggestion because editing
the rule opens a new experiment-gate cycle.

## Reuse

Next verdict on a safety rule that depends on a numeric tell: run the numstat scan, split raw vs ignore-cr-at-eol, read the survivors one by one, state the unobservable half of the effect in the evidence.
