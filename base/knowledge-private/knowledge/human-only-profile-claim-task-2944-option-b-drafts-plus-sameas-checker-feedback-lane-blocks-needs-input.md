---
title: Human-only profile-claim task (2944) - deliver option B drafts plus a sameAs checker, no PR; a sibling's `feedback` move can lock out `needs input`
source: JengoWork task 2944 (board 1, LinkedIn/Crunchbase/directories for 4 domains), TODO dispatch 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [sameAs, linkedin, crunchbase, human-only, bot-walls, concurrent-dispatch, status-transitions, shared-clone]
relevance_to_jengo: any "claim external profiles" ticket has a human-only account half and a machine-checkable sameAs half; knowing the split, and that status lanes can block the final move, saves a round trip
---

# Profile-claim tasks: the agent part is copy + a checker, and the lane may refuse `needs input`

## Core Claims

1. **the owner moved 2944 planned -> todo without answering the A/B/C proposal.** The reversible default (option B, prepare the
   copy) is the right reading: nothing is published, it turns account creation into a paste job. Delivered as an attachment
   on the task (`POST /api/items/{id}/attachments`, read back via GET) plus
   `drafts/2026-10-17-2944-external-profile-copy.md`, every sentence taken from the live homepages, `[YOU FILL IN]` where
   there is no source (founding year, size). No PR: a sameAs array cannot honestly hold URLs that do not exist yet.
2. **Presence cannot be machine-checked off-site, only on-site.** LinkedIn answers 999 even for the owner's real profile,
   Crunchbase and Clutch answer 403. So `tools/check-sameas-profiles.py` checks the part a crawler sees (JSON-LD sameAs,
   classifies `/company/`, `/organization/`, agency-directory URLs, `--expect <url>` exits 1 when missing). Baseline
   2026-10-17: 0 company-profile URLs on all four domains; sameAs holds only the founder's identity and cross-links.
3. **Look for the contradictions the copy would cement.** a client project.com says "done-for-you agentic AI team" in the H1 and
   schema but "coaching community" in the meta description; a client project.com still uses the unverified LinkedIn slug
   ([[ownernl-linkedin-positioning-4134-human-profile-draft-only-websearch-strips-names]]). Ask first, then write.
4. **A concurrent dispatch posted a Dutch blocker-only comment 43 s after the move and set `feedback`.** From `feedback`
   the server refused `needs input` (HTTP 403, "transition ... not in the allowed transitions configured for this lane").
   Re-fetch status AND comments right before posting (the pre-post race re-check did catch it) and plan the final move from
   the live status; a comment that leads with `**What I need from you:**` still works under `feedback`.
5. **Shared-clone hazard:** `git pull --rebase --autostash` in the diverged jengo-knowledge-private clone stashed other
   sessions' uncommitted work and failed to restore it. Recovery and the rule are in memory note
   `feedback-shared-knowledge-clone-head-moves-check-log-before-reset-keep`; push from a fresh `--depth 1` clone.

## How to apply
- Next profile-claim ticket: run the checker first for the baseline, reuse the copy file as the template, ask the legal-form
  and positioning questions up front, and expect the wiring route per domain from [[organization-sameas-no-fabrication-founder-identity-fallback-962]]
  and [[a client project-com-sameas-founder-fallback-plus-yoast-ui-automation-964]].
- Related: [[saas-comparison-directory-listing-is-human-only-business-account-action-767-768-911]].
