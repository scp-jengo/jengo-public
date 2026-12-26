---
title: JengoKnowledge Context Registry UI (task 4868) refined - a UI slice behind an unbuilt API, plus two traps a headless verification of any user-scoped JK page hits
source: JengoWork task 4868 (backlog refinement), <github-org>/jengo-knowledge origin/develop fa7b1f2
type: pattern
date_integrated: 2026-10-04
tags: [jengoknowledge, refinement, context-registry, frontend, oidcsub, headless-verify, ui-slice]
relevance_to_jengo: whoever implements 4866 (the API) or 4868 (the page) needs these facts; the same two traps apply to any future user-scoped JK feature verified headlessly
---

# Core Claims

1. **Shape of the refinement.** 4868 is slice F (the UI) of the AI Context Registry epic. Its hard
   predecessor 4866 was only `refined` on 2026-10-04: no code, no branch, no PR, so the REST contract
   the page calls does not exist yet. Handled as a predecessor chain, not a `needs input`: the spec is
   functional (what a person can do on the page), the first Done-when box names 4866 as merged,
   How-to-test says end-to-end testing is blocked until it lands, and Technical notes say "add the
   smallest additive endpoint if 4866 lacks one this page needs". Refined to value 13 / effort 8 /
   risk 15 / intent_confidence 68. Four readings were mine and are flagged in the comment: stale or
   broken = never verified, unverified for 30 days, or API-reported broken (no connector health
   checks exist before 4867/4869); My Context is read-only; reject keeps a rejected row so adapters do
   not re-propose it; one /context page plus a header link.
2. **Locally registered JK users have no `OidcSub`.** `User.OidcSub` is nullable and only the OIDC
   login path in `AuthController` sets it (two hits in the whole API project: the lookup and the
   create). `POST /api/auth/register` never does. 4866 keys registry identity on `User.OidcSub`, so
   the throwaway admin from the 4397 headless recipe can come back `no_user_context` from every
   `/api/context/*` call even though it is a perfectly valid session. For a scratch-DB run, set an
   OidcSub on that user directly (`UPDATE Users SET OidcSub = ...`) or have 4866 fall back to the user id
   for session callers. The page itself must show `no_user_context` as a plain explanation, not an error.
3. **The JK frontend has no test runner.** `frontend/package.json` has no vitest, jest or playwright.
   Machine checks available: `npm run build` (tsc -b + vite build), `npx tsc -p tsconfig.app.json
   --noEmit` (a bare `tsc --noEmit` is a silent no-op, see the 4397 note), `npm run lint` (oxlint), and
   a scripted headless Playwright run per the 4397 recipe. Conventions a new page follows: inline
   styles, `Layout` wrapper, `useQuery`/`useMutation` (see `ApiKeysPage.tsx`), calls through the axios
   `client` in `api.ts` (baseURL `/api`, token from localStorage `jk_session`, 401 redirects to
   /login), header links are inline-styled `Link` buttons in `components/Layout.tsx`.
4. **Size lesson, second confirmation.** The description cap is 2485 counting CRLF (`len + newline
   count`). I drafted at 3274 and needed five trim passes, the same cost the 4866 note already warned
   about. What actually saved characters: one-sentence Solution (do not list the page sections in both
   Solution and Done-when), merging two Done-when bullets, one-line How-to-review.

# Implications for Jengo

- Before refining any JK ticket that consumes a user identity: check how the scratch/test user gets
  that identity. If it comes from OIDC only, a headless verification plan that relies on the register
  endpoint will fail in a confusing way (an empty-looking registry, not an auth error).
- A UI ticket behind an unbuilt API stays `refined` with the predecessor as the first Done-when box;
  do not invent endpoint names in the spec. Say the contract is whatever the predecessor merges.

# Connections to Existing Knowledge

- [[jengoknowledge-context-registry-4866-refined-phase1-mcp-bridge-forces-project-slug]] - the API this
  page calls; its identity fact (OidcSub + km_ keys, no_user_context) is what makes trap 2 bite.
- [[jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397]] - the recipe whose
  register-then-inject-token step needs the OidcSub adjustment above.
- [[jengoknowledge-ai-tool-only-capability-no-ui-pattern-4570]] - why this UI is its own ticket.
