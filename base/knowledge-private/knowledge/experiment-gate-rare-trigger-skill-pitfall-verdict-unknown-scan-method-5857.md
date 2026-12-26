---
title: Judging a refinement-skill pitfall whose trigger is rare - count the trigger first, then say unknown
source: JengoWork task 5857 (experiment-gate verdict for 2026-09-18-clickup-refinement-pitfall-224-conditional-decision), 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, verdict, clickup-refinement, transcripts, session-jsonl, pitfall-224]
relevance_to_jengo: the experiment gate files a verdict task for every harness change, including skill pitfalls that only fire on a specific kind of ticket. Whether the change "worked" depends on how often that ticket kind even occurred, and that count is cheap to get from the session transcripts.
---

# Verdict for refinement pitfall #224 (conditional human answers): unknown

## What was judged
Pitfall 224 (added 2026-09-18 from task 3606) says: when a human answers a "Decide: A or B" ticket
conditionally ("do B if X holds"), verify X in the live code the same session and refine for the
supported branch, instead of a second `needs input` round-trip.

## Method that worked
1. Backlog-refinement sessions are identifiable from the first user message: it contains
   `BACKLOG status` and `requires refinement`. Transcripts live in
   `~/.claude/projects/C--jengo-projects/*.jsonl` (4039 files, 30-day retention, so the whole window since
   2026-09-18 is covered). Walk `assistant` `text` blocks only; tool results and the injected skill text
   contain "pitfall 224" in every session and would match everything.
2. Pass 1 - did any session cite the pitfall or describe a conditional answer? 1017 backlog sessions, 0 real hits
   (one hit was this session, one was an unrelated "PR #224").
3. Pass 2 - did any session resolve a human answer to an earlier fork? 15 did. Reading the quoted answers:
   4857 "b", 5603 "C", 5466 "A", 5240 "A", 5033 A/B/C, 5196 "A you can do this", 5180 "you can do both steps",
   5176 "keep both", 5035 "B but later". All flat picks. The answer text of 4687 and 5012 could not be recovered.
4. The tool_result comment payloads did not parse with a simple `comment_text` JSON walk, so the human
   comment text itself was read from the assistant's own quotes. Treat that as a limit of the evidence.

## Verdict rule used
`unknown`: the pitfall's trigger (a conditional answer) never showed up in 1017 sessions, so the expected effect
could neither happen nor fail. It is not `worked` (no organic use) and not `failed` (no evidence it was tried and
went wrong). The one earlier hit that justified it (3606) is the origin session itself.

## Reuse
For a skill-pitfall experiment: count how many sessions met the trigger before judging the effect. A trigger rate
near zero means `unknown`, and the pitfall can stay in the skill at no cost. Related:
`experiment-gate-verdict-evidence-map-and-append-only-correction-5746.md`,
the originating ticket.

## Closing the task (no-code experiment-gate task -> `testing`)
The `testing` PUT hit two gates in order: 422 `review_confidence` (set it honestly, 75, retry), then 422 `completion_evidence`
("needs a merged PR carrying the task id, or for a task with no code an attached evidence file"). A comment does not count.
Attach a small evidence file (`POST /api/items/{id}/attachments`, multipart `file=`; the verdict line plus the scan output)
and the third PUT lands. Do it right after the verdict push instead of discovering the gates one 422 at a time.
