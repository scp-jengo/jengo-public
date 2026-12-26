---
title: Next.js 16 renamed middleware.ts to proxy.ts — do not flag it as a missing/misnamed file
source: task 714 (jengo-components, nextjs-app starter, PR #29 review)
type: pattern
date_integrated: 2026-09-05
tags: [nextjs, framework-behavior, code-review, jengo-components]
relevance_to_jengo: jengo-components' new starters/nextjs-app/ template (and every future
  project scaffolded from it) ships its route-protection gate as src/proxy.ts, not the
  src/middleware.ts name a reviewer unfamiliar with Next.js 16 would expect to see.
---

# Next.js 16 renamed `middleware.ts` to `proxy.ts`

## Core Claim

Next.js 16 (confirmed on 16.3.4, the version pinned in jengo-components'
`starters/nextjs-app/package.json`) uses `src/proxy.ts` (or root `proxy.ts`) as the
convention-based file for request-level interception/redirect logic — the same role
`middleware.ts` played in Next.js 13-15. This is a genuine framework rename, not a
project-specific choice or a mistake. Live-verified in this session: with the file at
`src/proxy.ts` and no `middleware.ts` anywhere in the tree, `next build` compiles it as
`ƒ Proxy (Middleware)` in the route table, and `next start` actually enforces it — an
unauthenticated `GET /dashboard` correctly 307-redirects to `/login?next=...`.

## Why this matters for review

A reviewer pattern-matching against pre-16 Next.js knowledge (or against `grep`-ing a repo
for `middleware.ts` to confirm route protection exists) will not find one in a Next.js 16
project and could wrongly conclude the protection is missing, or flag the filename as a
typo/mistake. Check the pinned `next` version in `package.json` before assuming
`middleware.ts` is the correct/only valid name — for `next >= 16`, `proxy.ts` is correct
and expected.

## Connections

- jengo-components `starters/nextjs-app/` (task 714) is the first place this convention
  landed in the Jengo ecosystem's own code; any future starter/project built on a Next.js
  16+ base will use the same `proxy.ts` name.

## Actionable takeaway

When reviewing or scaffolding a Next.js 16+ project, look for `proxy.ts`, not
`middleware.ts`, as the request-interception/route-protection file. Don't flag its absence
as a gap without first checking the `next` version.
