---
title: Next.js 16 renamed middleware.ts to proxy.ts: do not flag it as a missing or misnamed file
type: pattern
---

# Next.js 16 renamed middleware.ts to proxy.ts: do not flag it as a missing or misnamed file

Next.js 16 uses `src/proxy.ts` (or root `proxy.ts`) as the convention file for request-level interception and redirects, the role `middleware.ts` had in Next.js 13-15. This is a framework rename, not a project mistake. Verified: with the file at `src/proxy.ts` and no `middleware.ts`, `next build` lists it as `Proxy (Middleware)` and `next start` enforces it (an unauthenticated request to a protected route gets a 307 to the login page).

Review trap: pattern-matching on pre-16 knowledge, or grepping for `middleware.ts` to confirm route protection exists, finds nothing and wrongly concludes protection is missing. Check the pinned `next` version in `package.json` first; for `next >= 16`, look for `proxy.ts`.
