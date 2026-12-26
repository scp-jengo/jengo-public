# Portal session stamping (3137) merged as PR #100; the Lango half and the deploy are what is left (task 6229)

**Confirmed:** 2026-10-22, task 6229 (reconciliation review of `feat/3137-portal-stamps-session-chain`, <github-org>/jengo-cloud-workspace PR #100, squash-merged as `e74a8ed`, branch deleted remote + local).

## What shipped
`portal/lib/lango.js` gained `registerLangoSession` (POST `/api/v1/agent-sessions`), `endLangoSession` (DELETE) and `stampSessionStart` (register, then the existing `/decide` session:start). `router.js` (browser flow) and `lib/mcp-backend.js` (MCP facade) call them fire-and-forget after the session is already started. The human is the authenticated portal user (same as `/decide`); the agent subject is the session kind run through `[a-z0-9-]` (never client text); Lango builds the chain itself (`DelegationIssuer`).

## Nothing is live yet - three things must happen before a real stamp exists
1. **Lango side:** the endpoint is <github-org>/lango PR #23 (`feat/3137-observe-migration-and-replay`), still open at merge time. Until it is deployed the portal logs `[lango] session-registratie HTTP 404` once per session and carries on (harness-verified, so merging first was safe).
2. **Issuer allow-list:** Lango only accepts registrations from allow-listed API-key principals. Whether the live portal key's principal has that subject is unconfirmed - a 403 per session is the symptom.
3. **Portal deploy:** portal changes ship by a manual copy step; nothing was deployed by this session.

## Review recipe that settled "can a Lango failure throw into the session path?"
Unit tests that stub `fetch` do not prove this. Two things do: (a) read the async function's own rejection surface, not its callers - un-awaited async calls with no `process.on("unhandledRejection")` crash a Node 24 process, so the question is whether `stampSessionStart` can ever reject (here: every fetch/timeout/non-2xx/`r.json()` is caught, and the one un-guarded sync step `agentSubjectFor(kind)` is safe because server.js normalises `kind` with `KINDS.includes(b.kind) ? b.kind : KINDS[0]`); (b) run the REAL lib + real `buildCallBackend` against a stub HTTP server with scenarios success / 404 / never answers / connection refused / 201 with a malformed body, count `unhandledRejection` + `uncaughtException`, and time how long `callBackend` takes. Result: 0 unhandled, start/stop returned in ~1-60 ms in every scenario, `/decide` still fired after a failed registration. Harness was throwaway (not committed).

## Known gaps, not fixed (follow-ups for whoever deploys)
- A session that exits on its own is never unregistered (the router only sees stops that go through it); the chain keeps resolving until Lango's 30-day `MaxAge`. Fail-safe (a chain only narrows authority) but not tidy.
- A stop within milliseconds of a start can reach Lango before registration finishes (DELETE 404, then registered until `MaxAge`).
- `docs/secrets-vault.md` documents the `/decide` call only, not register/end or the issuer allow-list requirement.
- `test_confidence` was left unset: nothing was exercised on a deployed environment, and the browser path in `router.js` was read + syntax-checked, not run through the real router.

## Related
- Pre-existing red test on develop: `portal/test/budget.test.js:52` (`budgetAllows: geen budget is fail closed`) fails identically on clean develop (portal is 383 tests, 382 pass); not caused by this work.
- The `completion_evidence` / `evidence_unverifiable` 422 on the first `testing` PUT right after the merge cleared on a retry: see [[taskmanager-4822-timed-out-run-unpushed-merge-shared-origin-develop-moves-completion-evidence-github-retry]] (GitHub-reachability/stamp lag, not a real gap).
- GitHub auth for this repo: [[ci-account-github-token-in-vault]] ( fine-grained PAT; the ambient `<ambient-account>` token cannot see the repo).
- The `/decide` half and its Observe-only rule: [[lango-remote-decide-endpoint-no-observe-override-3294]].
