---
title: JengoMail spam phase 2 (task 4960) - a 30-59 grey band cannot see cold outreach (it scores ~0), and a new "Outreach" folder would be auto-classified as ham unless excluded
source: JengoWork task 4960 (BACKLOG refinement dispatch), <github-org>/jengomail PR #65 (task 4954, still open), refined 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [jengomail, spam, llm, refinement, cost-cap, outreach, learning-contamination, unmerged-predecessor]
relevance_to_jengo: any follow-up that adds an AI layer on top of a deterministic filter, any new mail folder in JengoMail, and any refinement whose named hook point only exists on an unmerged PR branch
---

# Core claims

1. **A grey-band gate cannot catch the thing the ticket most wants caught.** The ticket proposed sending phase 1 scores 30-59 to the LLM and also wanted English cold outreach ("Hi the owner, came across ...") handled. But phase 1 scores that mail near 0 on purpose (real people, authentic domains, no brand mismatch), so a pure score band never sees it. The AI candidate set needs a second predicate: first-time unknown sender (not allow-listed, not own domain, not in `KnownCorrespondents`/`HamDomains`). `SpamContext` has no "seen sender domains" set today, so one more set must be built in `SpamFilterService.BuildContextAsync`.
2. **Any new folder is silently treated as "mail the user keeps".** `BuildContextAsync` adds the sender domain of every message in a folder whose leaf name is not in `NotHamLeafNames` (INBOX, Ruis, Drafts, Trash variants) to `HamDomains`, which gives those domains a phase 1 score discount. An auto-created `Outreach` folder would therefore *reward* cold-outreach senders. It must be added to `NotHamLeafNames`, and it also needs a slot in the frontend `folderSort.ts`.
3. **Spam-folder membership is learning input, not just storage.** `JunkFolder.IsJunkFolder` rows feed `SpamFolderDomainCounts` and `SpamFolderSubjects`, which raise phase 1 scores for those domains/subjects. Moving cold outreach into Spam would teach phase 1 that real recruiters (the calibration set had recruitee-mail.com scoring 0) are spam. That is the concrete reason Outreach is a separate folder, not a preference.
4. **`LlmClient.CompleteAsync` throws away the API `usage` block**, so there is no token or money accounting anywhere. A "cost ceiling" therefore has to be a count cap (messages judged per account per UTC day), with the money figure only an estimate (gpt-4o-mini list prices, order of a cent per hundred messages; not measured).
5. **Ticket doc pointers can name content that only exists on an unmerged branch.** The ticket cited `docs/ARCHITECTURE.md` "Spamfilter (taak 4954)" and `SpamFilterService.ApplyToNewMessagesAsync`; neither exists on `origin/develop` (PR #65 is open) and the base clone's local `develop` was also behind `origin/develop`. The refinement had to read the feature branch via `git show origin/feature/4954-spam-filtering:<path>` and name PR #65 as a HARD PREDECESSOR rather than a `needs input` blocker.

# Decisions made in the refinement (all reversible, all default-off)

- Cost: hard cap 100 judged messages / account / day, configurable.
- Cold outreach: separate `Outreach` folder, never Spam (claims 2 and 3).
- Move vs propose: `off | suggest | move` per account, default off, suggest first; nothing is ever deleted.
- Learning from Report spam / Not spam clicks (ticket item 3) is out of scope: only `SenderListEntries` exist, there is no per-message report log to learn from.

# Operational notes

- The ambient GitHub login on the host could not see the private repo; use a login that has access (never print tokens).
- The refinement skill file is ~719 KB: `Read` refuses it whole. `Grep` the `^#` headings and read small offset windows.
- JengoWork: the description+value+effort+intent_confidence+risk PUT did NOT auto-advance `backlog` -> `refined` (4 score fields rode along); the explicit status PUT was required and worked. Matches [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]].

# Connections

[[jengomail-spam-filter-4954-domain-authentic-brand-impersonation-spam-dmarc-cannot-catch-explainable-score-calibrated-on-real-inbox]] (phase 1 this builds on), [[jengomail-mailbox-processor-proposal-cap-empty-tools-pattern-1733]] (existing AI proposal/policy gate), [[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]] (why an unmerged predecessor is `HARD PREDECESSORS`, not `needs input`).

# Actionable takeaways

- Before gating an AI step on a score band, check where the *target* mail actually scores. If it is outside the band, add an explicit candidate predicate.
- When adding a folder to a mailbox whose scorer learns from folder membership, classify the folder (ham / not-ham / spam) in the same change.
- For a cost ceiling on an LLM wrapper that discards `usage`, cap by count and say the money figure is an estimate.
