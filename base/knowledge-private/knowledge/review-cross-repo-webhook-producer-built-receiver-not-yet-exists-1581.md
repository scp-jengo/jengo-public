---
title: A PR can correctly build and test a webhook PRODUCER call to a sibling system's endpoint that doesn't exist yet on that sibling — the implementer's own "same pattern as X" claim needs a live grep of the sibling repo, not just a code read of this one
source: JengoWork task 1581 (passwordmanager), PR #67
type: review-checklist-addition
date_integrated: 2026-09-05
tags: [cross-repo, webhook, review, deferral-target, taskmanager, passwordmanager]
relevance_to_jengo: general — any task whose acceptance criteria span two repos (a producer in repo A, a consumer/receiver in repo B), especially when the implementer's own comment describes the new call as "same pattern as an existing one"
---

# "Same pattern as the existing notify call" does not mean the new endpoint exists on the other side

## Core Claim

When a task's acceptance criteria require a notification/webhook to reach a DIFFERENT
repo/system than the one the PR under review touches, and the PR's own comment justifies the
new call by analogy to an EXISTING, already-working call ("same X-Notify-Token pattern as
creation"), that analogy is a claim about SHAPE (headers, auth token, fire-and-forget
fault-tolerance), not about the RECEIVING ENDPOINT ACTUALLY EXISTING. A new call to a new path
(`POST {url}/api/approvals/decided`) can be structurally identical to an existing, working call
to a DIFFERENT path on the same host (`POST {url}/api/approvals/notify`) while the new path has
no route registered anywhere in the sibling repo at all — the sibling repo simply hasn't been
built yet to receive it.

This is invisible to every check that stays inside the PR's own repo: the sender-side code
builds, its own unit tests (which mock/capture the HTTP call, never make a real one) pass, and
the implementer's own verification claim ("fires the decision webhook ... same pattern as
creation") reads as complete because it correctly describes what THIS repo now does. It is also
easy to miss as a reviewer for the same reason — nothing in the diff or its own comment names
the sibling repo's file, so there is no natural place a repo-scoped review would look.

## Detection

Whenever a PR's own justification for a new outbound call is "same pattern/endpoint-family as
an existing one," identify the ACTUAL literal path of both the existing and the new call, then
grep the SIBLING repo (if locally available) for the new path specifically — not just the
existing one that's already known to work:

```bash
grep -rn "api/approvals" <sibling-repo>/**/Controllers/*.cs
```

A hit for the old path and zero hits for the new path confirms the receiver doesn't exist yet.

## Disposition

This is not a reason to block the PR under review (ORTHOGONAL-DEFERRED-DECISION shape: the
diff's own repo-scoped tests are correct and complete, and the missing piece lives entirely in
a different repo the PR can't reasonably be expected to touch). It IS a reason to name the gap
explicitly in the merge/consolidating comment, since otherwise the task's own headline
acceptance criterion ("a waiting consumer resumes immediately") silently stays unmet with no
tracked follow-up — the implementer's own disclosed follow-ups can miss this exact gap if they
were reasoning from "I added the call, it's the same pattern as before" rather than checking
the sibling repo.

Confirmed 2026-09-05, task 1581 / PR #67 (owner/passwordmanager): the PR added
`NotifyDecisionAsync` posting to `{JengoWorkUrl}/api/approvals/decided` on approve/deny,
correctly modeled on the existing (working) `NotifyOwnerAsync` → `{url}/api/approvals/notify`
call on request creation. `grep`ing the sibling `taskmanager` repo's
`TaskManager.Api/Controllers/ApprovalsController.cs` found the `notify` route
(`[HttpPost("notify")]`) but no `decided` route at all — the new webhook currently 404s
silently (caught, logged, non-blocking) every time it fires. The task's own follow-ups comment
correctly named the (separate-repo) `jengo_vault.py` resumable-wait piece as future work but
never mentioned this — likely because reasoning stayed inside the passwordmanager repo, where
the new call genuinely does look complete.

## Reuse

For any cross-repo notification/webhook task, before approving: (1) identify the literal new
endpoint path, (2) if the receiving repo is locally available, grep it directly for that path,
(3) if it's missing, name it as an explicit follow-up in the merge comment (ideally recommending
a small dedicated task) rather than assuming the implementer's "same pattern" framing already
covers it.
