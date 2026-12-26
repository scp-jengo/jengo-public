# IAM service-account rollout (M-series): the consuming app has no JWT-bearer path yet + CI-account GitHub PAT fix

## Context
JengoWork task 1746 ([M5] Register JengoAGI as service account in IAM) asked to (a) seed a client_credentials OAuth client for the orchestrator in IAM and (b) add orchestrator middleware to fetch/cache/refresh a token and attach it as `Authorization: Bearer`. Part (a) shipped earlier as an iam-system PR, reviewed "solid" but blocked because part (b) was missing. This session added part (b) (an `IamServiceAccountAuthService` in jengo-agi) and merged the IAM PR.

## Structural finding: the consuming app cannot validate IAM-issued JWTs yet
The task manager wired up exactly two auth schemes: an OIDC cookie session for interactive human logins, and a prefix-keyed API-key handler for agents. Its own authorization doc comment says API-key principals are local service accounts, deliberately separate from IAM-federated roles. There was no JWT-bearer scheme anywhere.

Consequence: a service pointed at IAM (this task's literal ask, "attach as Authorization: Bearer") cannot actually replace the static API key against that app: the header would be sent but nothing on the receiving end knows how to validate it; it would silently authenticate as nothing. Swapping the header without a receiving JWT-bearer scheme first would break live task polling for the whole orchestrator, for zero gain.

**Filed as its own task** on the consuming app's board: add a JWT-bearer scheme mapped to the same access level the agent API key already grants. Only after that lands should the orchestrator switch over.

**Established pattern** (confirmed via the sibling M-series tasks): every "register X as IAM service account" task should split into (1) seed the IAM OAuth client + build the CLIENT-side token-fetch middleware in the calling app, and (2) a SEPARATE task on the CONSUMING app's own board to add the SERVER-side JWT validation. Don't fold (2) into (1): (2) belongs to a different repo/board and a different reviewer context. If a task description folds both into one ask, still split the actual implementation and file (2) separately once you discover the consuming side isn't ready; see [[deferred-scope-follow-up-must-be-filed-not-just-promised]] (the general rule this instantiates).

## Operational lesson: a seeder's dev-fallback secret must not be what the live instance runs on
The seeder created the service client with a hardcoded development fallback secret when no configured secret was present (and threw in non-Development environments). A shared instance accepting that fallback means it is running in a development configuration. The PR's own checklist item ("in production set the client secret") was still unchecked. The calling service's credential was deliberately seeded with the SAME fallback value so auth worked in the meantime; because the seeder has no update-in-place path, changing only one side (IAM's config OR the vault secret) breaks auth for the already-seeded client. Whoever rotates the production secret must update both sides in the same change, and the dev-fallback must be retired.

## Correction to earlier note: the CI-account GitHub PAT now WORKS
An earlier note (see [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]]) recorded this credential as also dead for the organisation's repos. As of this session it is live: it authenticated as the CI account and created the PR. The credential's own vault notes recorded a recent refresh. The local gh-CLI keyring accounts and the worktrees' embedded origin-URL tokens were dead; only the refreshed vault credential worked. **Check the vault credential's own `notes`/`updatedAt` field for a rotation date before trusting an "also dead" note from an older memory entry**: a credential can be fixed without every downstream memory note being updated.

## How to apply
- Before wiring an IAM-issued Bearer token into any existing outbound call, confirm the RECEIVING side actually has a JWT-bearer auth scheme configured (grep its startup for `AddJwtBearer`/`Authority`). If missing, build the client-side capability standalone (testable, verified against live IAM) and file the receiving-side work as its own task rather than wiring a header nothing will validate.
- For any org-repo GitHub operation that fails with dead keyring/embedded tokens, try the vault entry FIRST (fetch it live, don't trust a cached "also dead" verdict) before falling back to the SSH-push + `needs input` workaround.
- git push over a dead HTTPS embedded-token remote can be replaced entirely with the org's SSH host alias (already configured in `~/.ssh/config`), confirmed working end-to-end even while every `gh` HTTPS path was dead.
