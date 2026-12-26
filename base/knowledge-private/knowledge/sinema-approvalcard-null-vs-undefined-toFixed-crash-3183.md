---
title: sinema ApprovalCard crashes on nullable fields because it checks `!== undefined`, but the backend serializes them as JSON `null`
source: JengoWork task 3183 (sinema, board 27), PR #48
type: pattern
date_integrated: 2026-09-14
tags: [sinema, aspnet-core, system-text-json, typescript, react, gotcha, mirror-of-coachingplatform-416]
relevance_to_jengo: recurring bug class across the whole jengo-agi portfolio — same root cause as coachingplatform-json-omit-null-vs-frontend-strict-null-checks-416.md but the OPPOSITE serialization default, so the OPPOSITE strict check (`!== undefined` instead of `!== null`) is the one that breaks
---

# sinema ApprovalCard crashes on nullable fields because it checks `!== undefined`, but the backend serializes them as JSON `null`

## Core Claims
1. `backend/Sinema.Api/Models/ApprovalRequest.cs` (task 3183, PR #48) declares several
   fields as C# nullable (`double? CostUsd`, `double? BudgetUsd`, `string? Prompt`, ...) so
   a pipeline-stage approval can leave "not applicable" fields genuinely unset instead of
   defaulting to 0/"". Sinema's `Sinema.Api` uses `System.Text.Json`'s DEFAULT behavior (no
   `DefaultIgnoreCondition` configured) — a `null` C# value serializes as an explicit
   `"costUsd": null` key in the JSON response, confirmed live via curl.
2. `frontend/src/approvals/ApprovalCard.tsx` guards every one of these fields with
   `approval.costUsd !== undefined` (6 call sites: lines 75, 90, 96, 104, 122, 163, 205).
   `null !== undefined` is `true` in JS, so every guard passes even when the value is
   `null` — the code then calls `usd(approval.costUsd)` → `null.toFixed(...)` → a real
   `TypeError` thrown during render.
3. React 18+ unmounts the whole subtree above an uncaught render error when there is no
   Error Boundary — confirmed live via Playwright: a gated pipeline reaching its first
   `awaiting-approval` stage renders a **completely blank page** (both the Pipeline tab
   AND the Approvals tab, since both render the same shared `ApprovalCard` for the same
   `/approvals` feed item) instead of the intended rich-context card.
4. `frontend/src/types.ts` declares these fields as `costUsd?: number` (i.e.
   `number | undefined`), not `number | null` — so `tsc --noEmit` stays clean; there is no
   static signal at all, because the fetch call just casts the parsed JSON via
   `json<ApprovalListResponse>(r)` with zero runtime validation, and TypeScript trusts the
   (wrong) declared shape.

## Key Concepts
- **Two independent JSON-nullability defaults, two independent failure modes**: this is
  the mirror image of `coachingplatform-json-omit-null-vs-frontend-strict-null-checks-416.md`.
  There, the backend sets `DefaultIgnoreCondition = WhenWritingNull` (omits the key →
  runtime `undefined`) and the frontend's `!== null` check was the broken one. Here, the
  backend uses the System.Text.Json DEFAULT (keeps the key, value `null`) and the
  frontend's `!== undefined` check is the broken one. Same root cause, opposite direction —
  confirming the general lesson generalizes across the whole portfolio, not just one repo's
  serializer config.
- **`tsc --noEmit` cannot catch this class of bug**, in either direction: nothing in the
  toolchain validates a `fetch().then(r => r.json())` result against its declared
  TypeScript interface at runtime. A clean typecheck plus a clean build only proves the
  code is internally consistent with its own (possibly wrong) type declarations — it
  proves nothing about whether those declarations match what the backend actually sends.

## Implications for Jengo
- When reviewing (or writing) any frontend code that reads a nullable field from a JSON
  API response, ALWAYS use a loose check (`!= null` / `== null`, which catches both `null`
  and `undefined` in one comparison) — never `!== undefined` or `!== null` alone — unless
  you have independently confirmed via a live curl (not just reading the C#/TS source)
  which of the two the backend actually produces for that specific endpoint.
- Before trusting a "tsc clean, build clean" claim on a PR touching nullable API fields,
  do the one cheap check that catches this: curl the live endpoint with the underlying
  value genuinely unset/null and eyeball whether the JSON key is absent or explicitly
  `null` — then check the frontend guard matches that specific shape.
- This is now confirmed on 2 unrelated repos (coachingplatform, sinema) with opposite
  serializer defaults producing the opposite bug — treat "check the field with `!= null`,
  not a strict variant" as a portfolio-wide default habit, not a repo-specific fix.

## Connections to Existing Knowledge
- Mirror image of [[coachingplatform-json-omit-null-vs-frontend-strict-null-checks-416]] —
  read both together; the fix (loose `!= null`) is identical, only the failure direction
  differs.
- Caught the same way the TSC-NOEMIT / new-test-file checks in the review protocol warn
  about generally: a clean automated gate (tsc, build, unit tests) proves the code is
  self-consistent, not that its assumptions about an external contract (the live JSON
  shape) are correct. Only a live round-trip (here: a real Playwright run against a real
  gated pipeline reaching `awaiting-approval`) surfaced the crash — the PR's own claimed
  "live end-to-end verified" pass never actually loaded either the Pipeline tab or the
  Approvals tab in a browser, only exercised the API directly via a script.

## Actionable Takeaways
- Fix applied in review: change all 6 `!== undefined` sites in `ApprovalCard.tsx` to a
  null-safe check, and correct `types.ts`'s declared type for these fields from
  `T | undefined` to `T | null` so a future `tsc` pass has a chance of catching a
  regression here.
- When a PR's own verification claims "live end-to-end" but the evidence described is
  API-script-only (curl/python round trips), that does not cover a pure frontend-rendering
  bug like this one — a UI task's verification gate needs an actual browser render of the
  new/changed component, not just confirmation that the underlying API calls succeed.
