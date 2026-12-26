---
title: Judging the "check a ticket-cited spec doc" pitfall - citation lookups are habit, not pitfall; cited docs can live on an unmerged branch
source: JengoWork task 5854 (experiment-gate verdict for 2026-09-16-dangling-spec-doc-citation-check), 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, verdict, clickup-refinement, transcripts, spec-document, citation, unknown]
relevance_to_jengo: the gate files a verdict task per skill pitfall; this one fires on a ticket that names a document, which is common, so the question is attribution, not frequency
---

# Verdict: unknown

The pitfall (added 2026-09-16 from task 3520) says: when a ticket cites a spec/design document, Glob it and
`git log --all --full-history` before trusting it, and do not stall refinement if it is missing.

## What the transcripts show (retained window starts 2026-09-19)
- 1019 backlog refinement sessions since the change. About 20 distinct tickets cite a named `.md` in the description
  (regex `zie|see|per ... \w+.md` plus names containing PROPOSAL/SPEC/DESIGN/ARCHITECTURE/ADR; drop the experiment-gate
  tickets themselves, they all cite REJECTED_EXPERIMENTS.md and swamp the count).
- 15 of those sessions looked the file up. Four of the 15 did it as `git show origin/<branch>:docs/x.md` because the doc
  only existed on an unmerged PR branch (3903, 4922, 5237, 5555). That is a stricter check than the pitfall's Glob.
- Only 95 of 1019 sessions ever had the pitfall text in a tool result (the skill is 722 KB, read in parts). 3 of the 20 were
  exposed and all 3 checked; the 17 unexposed checked 12 of 17. The lookup is general practice, so it cannot be credited.
- One real dangling citation: 3756 cited `docs/dedicated-tenant.md`, missing on develop. The session noted it and refined
  against the code without stalling (the expected effect). It was not exposed to the pitfall. The doc existed on the open
  PR #75 branch, so "missing on develop" differs from "never existed" (see
  `jengo-cloud-workspace-dedicated-tenant-runbook-doc-missing-3423-3756.md`).

## Rule used
`worked` needs attributable use; `failed` needs evidence it was tried and went wrong. Neither, so `unknown`
(same as 5857, 5858, 5862). Related: `experiment-gate-rare-trigger-skill-pitfall-verdict-unknown-scan-method-5857.md`
(count the trigger first), the 5863 insight (say how many sessions actually saw the text).

## Reuse
For a "verify the thing the ticket cites" pitfall: (1) select tickets by what they cite, (2) split sessions by whether the
pitfall text appears in a tool_result, (3) compare check rates across the split. If the unexposed group checks at a similar
rate, the behaviour predates the change. Check remote branches, not only the working tree, before calling a cited doc dangling.
