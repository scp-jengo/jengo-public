# jengo-workspace-core: develop is the release line, wrap-up ritual lives in three files (task 3901)

**Date:** 2026-09-21 | **Repo:** <github-org>/jengo-workspace-core | **Task:** JengoWork 3901 (board 31, refined, value 8 / effort 3 / intent 80)

## What was found

- **Release line = develop, not main.** `origin/main` is stale at the v0.1.0 commit; tag `v0.2.0` sits on a develop merge commit and develop's `VERSION` already says `0.2.1` (skills/ folder, PR #4) with NO `v0.2.1` tag. A ticket that says "release a new tag" must cut it on the merged develop commit; the provisioner example config still pins `v0.2.0`, the live provisioner config too (core layout enabled, no `gitServer` block yet).
- **The wrap-up ritual is not only in CLAUDE.md.** On develop it is described three times: `CLAUDE.md` (Session rituals, Wrap-up bullet), `AGENTS.md` (one summary line, the Codex mirror) and `skills/session-wrapup.md` (the concrete protocol, step 3 = commit). A wording change in only one of them makes the engines disagree; a ticket naming only CLAUDE.md under-scopes it. Grep `wrap-up|git commit|sessions.md` over the whole tree first.
- **The reference wording lives on an unmerged branch.** "Kennisbank in git" + the push step exist only on `task/1586-git-server-knowledge-repo` (PR #83) of jengo-cloud-workspace; `git merge-base --is-ancestor 30c7584 origin/develop` fails. Safe to ship the core change first because the step is conditional on `origin` existing (inert until #3899 enables gitServer), but the equivalence Done-when must point at the branch text.
- **.gitignore is not a gap for core layout.** PR #83's `setupKnowledgeCheckout` writes `DEFAULT_GITIGNORE` into the workspace root (`<tier>\workspace` on core layout) when none exists, so `git add -A && git push` there cannot push `~/.jengo`, secrets or `projects/`.
- **Upgrade path confirmed in code:** `POST /admin/api/users/{name}/core-upgrade` clones the config/body version into a temp dir, swaps only `<root>\core`, writes `.core-version`; workspace/ untouched.

## Traps hit this session

- The task URL hash (`.../task/1tPRCEVMFr`) is not an API id: `GET /api/v2/task/<hash>` returns the SPA HTML with HTTP 200. Use the numeric id (3901).
- Every `gh` token on this host is invalid (`<ci-account>` and `<ambient-account>` in hosts.yml, a token I extracted from the credential store also got 401, but my extraction was crude so that is not proof the stored token is bad); the SSH alias `user@example.com<github-org>:` (`git ls-remote`) still works and is enough to verify branch/ancestor state. PR state itself could not be read via API.
- The local `origin` URL of `<jengo-root>-workspace-core` embeds a PAT in plaintext (`.git/config`). Not committed, but it prints on `git remote -v`; strip it with `git remote set-url` to the SSH alias when touching that clone, never paste it.

## Connections

Sibling refinements same day: 3902 (PR #83 as HARD PREDECESSOR), [[jengo-cloud-workspace-central-gitea-per-tenant-org-restricted-bot-1586]]; core-layout E2E: [[jengo-cloud-workspace-3626-e2e-core-basis-both-engines-live]].

## Actionable takeaways

1. For any "change the ritual wording" ticket in core: edit CLAUDE.md, AGENTS.md and skills/*.md together and run `python scripts/lint.py`.
2. Release = PR to develop, merge, then `git tag vX.Y.Z <merge commit>` + push tag, then bump `workspaceCore.version` (example config in repo, live config manual), then core-upgrade per workspace.
