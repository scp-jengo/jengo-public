---
title: jengo-components extraction cluster — seventeenth mode, an isolated business-logic side effect hiding inside an otherwise-generic auth hook (task 700)
date: 2026-08-26
category: clickup-refinement
status: active
---

## What happened

Task 700 ("jengo-components: Extract useAuth+AuthProvider+ProtectedRoute to react/auth")
refined backlog → refined on 2026-08-26. Source: `seo-god/frontend/src/components/Auth/useAuth.tsx`
(AuthProvider + useAuth) and `ProtectedRoute.tsx`, both `production` quality per COMPONENTS.md's
`react/auth` row — and the row was accurate (correct source path, correct quality rating, no
wrong-repo or stale-drive-letter gotcha this time).

## The new coupling mode

Unlike prior modes (DbContext, third-party SDK, process-lifecycle singleton, hardcoded app-data
folder name, i18n helper, obsolete machine topology, shared-state-entangled fields), this file's
only coupling is a single **isolated business-logic side effect embedded inside an otherwise fully
generic module** — a ~13-line `useEffect` block (the "claim pending free-scan result" logic,
keyed off `localStorage.getItem('pendingFreeScanToken')` and posting to
`/api/freescan/${token}/claim`) sitting inside `AuthProvider`, which is otherwise a clean,
backend-agnostic bearer-token/localStorage auth context with zero other SEO-God-specific
dependencies. Every other line of the file is genuinely portable as-is.

**Fix shape:** simplest of all sixteen prior modes — just delete/exclude the one `useEffect`
block from the copied version and say so explicitly in Done-when, rather than either (a) silently
including SEO-God-only logic in a "generic" library component, or (b) generalizing it into a
pluggable callback prop (unnecessary engineering for a single-consumer side effect with no
signal that any other project will ever need it).

## The mismatched-framing recurrence (now 7th+ instance)

Task 700's own description claimed the component "Hooks into dotnet/auth OIDC+Cookie backend."
This is factually wrong — reading the real file shows a plain bearer-token pattern: an axios
request interceptor reads `accessToken` from `localStorage` and sets an `Authorization: Bearer`
header; login/register/logout all hit generic REST endpoints (`/api/auth/login`,
`/api/auth/register`, `/api/auth/me`, `/api/auth/logout`) returning an
`{accessToken, refreshToken, expiresAt, user}` shape. There is no cookie handling anywhere in the
file. `jengo-agi/Program.cs`'s OIDC + Cookie Auth (also cataloged in COMPONENTS.md, under
`dotnet/auth`) is a completely unrelated backend implementation for a different project — nothing
in `useAuth.tsx` talks to it or assumes it exists.

Corrected in the refined Done-when/Technical notes: documented the *actual* REST contract the
component expects (so a consuming project's backend team knows what to build), and stated
explicitly that this is a bearer-token pattern, not cookie/OIDC-based — adapting it for a
cookie-based backend (like jengo-agi's own) would be separate follow-on work, not something this
extraction task does silently.

## Calibration note

Like 684/687/716, this was otherwise a clean-catalog case: COMPONENTS.md's `react/auth` row
already named the right two components with an accurate quality rating, target folder matched the
task's own stated destination with no reconciliation needed, and the repo (`<github-org>/jengo-components`)
already exists with no `react/` folder or PR opened yet — so no HARD PREDECESSOR, no overlap risk.
The only real work in refining this ticket was (1) reading the real file to catch the isolated
business-logic block and (2) catching the false "OIDC+Cookie" claim — both required actually
reading the source, neither would have surfaced from the task description or COMPONENTS.md alone.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — the master cluster doc; this is
  the seventeenth documented coupling/gotcha mode.
- [[jengo-components-extraction-backlog-mismatched-framing-702-703-717]] — the mismatched-framing
  pattern this extends (a task's stated integration/behavior detail can be simply false even when
  the source file and target category are both correctly identified).
- [[jengo-components-extraction-external-sdk-coupling-701]] — closest prior analogue: a small,
  removable foreign dependency embedded in an otherwise-portable component; 701's was a hard
  `import`, 700's is a self-contained side-effect block with no import at all, an even lighter
  version of the same smell.
