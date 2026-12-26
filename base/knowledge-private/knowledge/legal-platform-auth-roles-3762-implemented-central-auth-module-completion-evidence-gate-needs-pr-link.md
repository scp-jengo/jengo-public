# Legal Platform 3762 implemented: one auth module, and two process traps on the way to `review`

**Date:** 2026-10-22 - **Task:** 3762 (board 70), PR <github-org>/legal-platform#2, implementation_confidence 72.
**Related:** [[legal-platform-auth-roles-3762-lango-is-not-an-idp-iam-now-has-consumer]], [[legal-platform-multi-tenant-3761-import-time-globals-path-prefix-and-coachos-fallback-traps]], [[legal-platform-akte-uitleg-5606-prototype-already-on-develop-and-comment-post-mojibake]]

## What was built
`app/auth.py` holds roles (admin / medewerker / client), a permission matrix, bcrypt (SHA-256 pre-hash, legacy SHA-256 verifies and upgrades at login), tenant-bound HS256 JWT cookie with logout revocation, and OIDC code+PKCE against Jengo IAM. `main.py` lost ~50 inline role checks (scripted regex, asserted counts). Default accounts, platform default password and plaintext tenant-config passwords removed; first admin via one-time setup link. 57 pytest tests (the repo had none), plus mutation checks.

## Findings worth reusing
1. **The 3761 predecessor was already in the code** (path-prefix tenancy, per-tenant DB) although the ticket stayed `todo`; the "HARD PREDECESSOR" was satisfied in practice. Check develop, not ticket status.
2. **A passing first run proves little**: 19 SSO tests passed immediately; mutating each check (nonce, state, audience, tenant claim, legacy compare) showed one survivor: the `tnt` claim was masked by the per-tenant database. Fixed with a colliding-user-id test. Defence in depth hides missing checks from ordinary tests.
3. **Bash-tool heredocs halve backslashes** (again): a regex replacement producing a backslash-quote broke seed scripts; use a script file via the Write tool.
4. **`todo` -> `review` is not an allowed transition on board 70**: path is `busy`, then a comment AFTER the move, then `review`. The server also gates `review` on `completion_evidence` (`pr_or_attachment`): register the PR with the MCP `add_github_reference` first (the PR link in a comment is not enough).
5. A first scripted edit cut 440 lines because the end anchor matched a later header; the diffstat (436 deletions) caught it. Assert the size of any slice you cut.
6. With `MSYS_NO_PATHCONV=1` exported, `git -C /c/...` fails; use `C:/...` paths for native git, and do not delete helper scripts in the same chain that may need a rerun.

## Left for a human
Register an IAM client (redirect `<base>/<slug>/sso/callback`), set `JWT_SECRET`, `PLATFORM_PASS`, `IAM_*` on the server, and run one real SSO login.
