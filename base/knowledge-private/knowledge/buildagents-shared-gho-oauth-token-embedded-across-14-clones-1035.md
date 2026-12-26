---
title: A shared GitHub OAuth token embedded in git remotes across many build-agent clones
task: 1035 (refinement session, 2026-08-30)
---

## Finding

Task 1035 was filed narrowly ("a few build-agent clones have a GitHub token embedded in their git remote URL"). A refinement-phase sweep of ALL clones in the build-agent folder (a grep for `url = https://<something>@github` over each clone's `.git/config`) found the identical pattern on every clone checked (14), not just the 3 named ones.

Worse than "one token per repo, leaked, compromises one repo": only a handful of distinct token values covered all the repos across a few separate GitHub identities, so one token was shared by several repos in each group.

A single leaked token therefore grants push access to every repo sharing it, not just the clone it was found in: the blast radius is per-token-group, not per-clone. The `gho_` prefix identifies these as `gh` CLI OAuth device-flow tokens rather than classic PATs (`ghp_`), consistent with someone running `gh auth login` once per identity and the resulting token getting baked into every clone authenticated under that identity, likely via a manual `git remote set-url origin https://$(gh auth token)@github.com/...`-style command rather than a repeatable script.

## What was checked and came back clean

- No provisioning script re-embeds a token into a remote URL: the exposure was a one-off manual step, not a recurring job. This matters: a manual `git remote set-url` fix will NOT get silently reverted by the next scheduled deploy run.
- No SSH-deploy-key or vault-sourced-token precedent existed on the host to model the fix after, so the original ticket's premise ("rotate to the same pattern used elsewhere") did not hold. The follow-up task needs to design the mechanism, not copy one.

## Reusable lesson for refinement sessions

A backlog ticket's own "check whether this also exists elsewhere" ask is worth taking literally and sweeping for, even when the reporter already scoped it to "the ones I happened to spot." Here the true scope was about 4.7x the reported one, and the true risk model (shared tokens spanning identities) was structurally different from what the ticket described (implied one-token-per-repo). Rewriting the title/description to the verified scope, and explicitly correcting the disproven "precedent exists elsewhere" claim in Technical notes, is the right refinement move, not silently keeping the original narrow framing.

Same caution as for any credential cleanup on a shared host: convert one clone at a time, smoketest, do not break everything simultaneously.

## Cross-links

- [[github-multi-account-workflow]] - how multiple `gh` CLI identities are meant to coexist on a host
- [[seo-god-github-cli-all-accounts-revoked-746]] - same `gho_` token class going stale/revoked before
