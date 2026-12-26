---
title: A backlog ticket whose description already reads like a finished spec still needs Phase 2 code verification
source: JengoWork task 721 (jengo-components WhatsApp client extraction), 2026-08-27
type: pattern
date_integrated: 2026-08-27
tags: [clickup-refinement, jengo-components, whatsapp-bridge, phase-2-verification]
relevance_to_jengo: prevents rubber-stamping a plausible-looking backlog description without checking its technical claims against live code
---

# A backlog ticket whose description already reads like a finished spec still needs Phase 2 code verification

## Core Claims

1. Task 721's description was already in full Problem/Solution/Done-when/How-to-test/How-to-review/Technical-notes shape (created 2026-08-25, revised same day after the owner's clarifying comment) but the task had never been moved off `backlog` — a stalled refinement, not a fresh one.
2. A description that already *looks* refined is not evidence its technical claims are correct — it can carry forward an unverified assumption from whoever drafted it.
3. Phase 2 verification caught a real bug: jengo-agi's `WhatsAppService.DownloadMediaAsync(chatJid, messageId)` (`jengo-agi/Services/WhatsAppService.cs:312`) posts `{ChatJid, MessageId}` to the bridge's `/api/wa/downloadMedia` route, but the bridge's actual `DownloadMediaRequest` record (`owner/whatsapp-bridge`, `Backend/WhatsAppBridge.API/Controllers/WhatsAppApiController.cs:880`) takes `MediaUrl`/`MediaKey`/`MimeType`/`SessionId` — a genuine shape mismatch, not a naming quirk. The original ticket text said this method should simply be "ported," which would have carried the bug into the new shared library.
4. The bridge's real request/response contract was not locally cloned anywhere on this machine (checked `/c/projects`, `/e/projects`) — `gh api repos/<owner>/<repo>/contents/<path>` (base64-decode the `.content` field) reads a specific file straight from GitHub without a full clone, which is enough to verify a controller's request DTOs.

## Key Concepts

- **Stalled refinement vs. fresh backlog**: orderindex-based LIVE-STATUS GUARD checks (from the refinement skill) correctly let this proceed as a normal refinement pass even though most of the "refinement work" (drafting) had already visibly happened — the missing step was verification + the status PUT itself.
- **Plausible technical notes are not verified technical notes**: the previous draft's Technical notes section read confidently and cited real files/repos, which made it *more* likely to be trusted without a fresh check, not less.

## Key Relations

- A ticket description already matching the target Definition-of-Ready format → does NOT imply Phase 2 codebase verification can be skipped.
- A method existing in the source-to-be-ported code → does NOT imply that method is currently correct against its own real external dependency's contract.

## Architecture / Mechanism

Verification path used: `jengo-agi/Services/WhatsAppService.cs` (local file, `Read`) cross-checked against `gh api repos/owner/whatsapp-bridge/contents/Backend/WhatsAppBridge.API/Controllers/WhatsAppApiController.cs --jq '.content' | base64 -d` (remote file, no local clone needed) — comparing the two request shapes line-by-line surfaced the mismatch immediately.

## Implications for Jengo

When a refinement task's own draft description already looks complete, still run the codebase-analysis phase before trusting any "ported from X" or "wraps Y's existing route" claim — especially for claims that only external repos (not present in the same repo, not even cloned locally) can confirm. `gh api repos/{owner}/{repo}/contents/{path}` is the right tool when a cited file lives in a repo that isn't checked out locally; don't skip verification just because cloning felt like extra setup.

## Connections to Existing Knowledge

- General family of "refinement description already exists — verify before trusting" pattern documented across the skill's own pitfalls list (e.g. migration-ticket-references-code-that-was-never-built.md, which is the mirror case — code claimed to exist that doesn't — this is the opposite: code exists but its behavior doesn't match what's claimed about it).
- `jengo-components-extraction-cluster-overview` memory (this session's task is part of the wider jengo-components extraction cluster, ~14+ tasks across 5 boards).

## Actionable Takeaways

- Treat "the description already looks refined" as a reason to verify *harder*, not skip verification — a prior pass's confident wording is not proof of correctness.
- For any "port/wrap an existing bridge/third-party API" ticket, pull the real DTO/route definitions via `gh api repos/.../contents/...` when the dependency repo isn't cloned locally, rather than trusting the citing repo's own client code as ground truth for the citied API's contract.
