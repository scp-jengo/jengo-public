---
title: JengoMail 5479 "Mark as spam" - the feature already ships (task 4954, live), but it is icon-only and a report is a silent no-op on every account whose spam filter is off
source: JengoWork task 5479 (BACKLOG refinement dispatch), meeting ZVGUDK 2026-10-13, <github-org>/jengomail origin/develop + live bundle, refined 2026-10-13
type: pattern
date_integrated: 2026-10-13
tags: [jengomail, spam, refinement, meeting-extracted-ticket, discoverability, default-off, feedback-loop, already-shipped]
relevance_to_jengo: any ticket extracted from a live meeting that says "there is no option to X" (the speaker may simply not have found it), and any feedback button whose effect is gated by a per-account setting that defaults to off
---

# Core claims

1. **The ticket asked for something that already exists and is live.** `SpamReportMenu.tsx` (toolbar of the open message: "Report spam", or "Not spam" inside a Spam/Junk folder, scope address or domain) + `SpamController` `/report` and `/not-spam` shipped with task 4954 (PR #65) and the AI layer with 4960 (PR #66). Proof it is live, not just merged: `<internal-url>` returned commit `02a421f`, `git merge-base --is-ancestor 90b61d9 02a421f` succeeded, and the live JS bundle contained `/spam/report`, `/spam/not-spam`, "Report spam", "Spam melden", "Geen spam". A merge to develop alone proves nothing here (no CI, deploy is manual).
2. **Why the owner still said "there's no option".** (a) The button is an icon-only shield, no text, and needs an opened message. (b) More importantly, `SpamFilterPolicy` is `off` for every account except user@example.com (seeded once in `Program.cs`). With policy off `ApplyToNewMessagesAsync` returns immediately (`IsActive` false), so a report moves exactly one message and stores a block entry nothing consults for new mail. His test mailbox (a team member@) had the filter off, so even a found-and-clicked button could not do what he asked ("in future messages like this, you should also consider that this kind of messages are spam").
3. **"Similar messages" learning is borrowed from folder membership, not stored.** `BuildContextAsync` derives `SpamFolderSubjects` / `SpamFolderDomainCounts` live from cached mail in Junk folders. Empty the Spam folder (or let it age out of the cache) and the learning is gone; only the explicit block/allow entry survives. A durable per-report feedback record is the missing piece (4960 had already named "no per-message report log" as out of scope).
4. **Meeting transcript was the decisive source.** The ticket's one-line summary lost the context; `search_transcript "spam"` plus `get_transcript` showed he was looking at the JengoMail Spam view ("sender address may be spoofed" banner) when he said it. Read the transcript before trusting a meeting-extracted "missing feature".

# What the refinement did

Re-scoped the ticket to the three real gaps (visible text label; one-click "turn on the filter for this account" offer at the first report; durable report log feeding the same scorer signals) instead of specifying a feature that exists. intent_confidence 70: unclear whether he clicked the shield and saw nothing happen, or never saw it. The enable-offer is an agent design choice (explicit click, nothing deleted), recorded as such in the ticket comment.

# Operational notes

- The ambient local clone of jengomail was 85 commits behind `origin/develop`; all reading was done via `git show origin/develop:<path>` after `git fetch`.
- `jengo-knowledge-private` local clone is diverged (ahead 505 / behind 823, dirty); this note was pushed from a scratch clone of the remote, same as earlier sessions.
- The JengoWork task URL slug is NOT usable in `/api/v2/task/{id}`; use the numeric id (5479). A slug returns an empty body and a JSON decode error.

# Connections

[[jengomail-spam-filter-4954-domain-authentic-brand-impersonation-spam-dmarc-cannot-catch-explainable-score-calibrated-on-real-inbox]] (the shipped feature), [[jengomail-spam-phase2-4960-refined-cold-outreach-scores-zero-grey-band-cannot-see-it-new-folder-is-auto-ham]] (learning from reports named out of scope), [[reverse-engineer-api-from-minified-bundle-no-source-869efqmgu]] (bundle grep as proof of what is live), [[jengowork-5279-twin-of-5304-already-built-pr308-merged-not-live-feedback]] (same family: ticket for already-built work).

# Actionable takeaways

- For "no way to do X" tickets from meetings: check `origin/develop`, the live `/api/version` commit and the live bundle strings BEFORE writing a build spec; then read the transcript to see which screen the speaker was on.
- For any feedback/training control, check what setting gates its effect and what that setting's default is. A button that stores a preference nothing reads is invisible failure.
- Learning that is derived from folder contents is not durable; store the feedback event.
