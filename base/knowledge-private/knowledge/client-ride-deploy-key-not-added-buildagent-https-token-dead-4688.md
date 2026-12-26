# Deploy key task (4688): key exists on host, NOT yet registered on the git host; build-agent HTTPS token already dead

**Date:** 2026-10-02 | **Task:** JengoWork 4688 (Maa Ride / a client) | **Repo:** owned by an external collaborator's account

## What was found
- A keypair for the build agent exists on the dev VPS and matches the public key given in the task.
- Read-only proof it is not yet registered as a deploy key: run `git ls-remote` over SSH with that key (`IdentitiesOnly`, `BatchMode`). `Permission denied (publickey)` means not registered; a registered deploy key returns the ref list. This is a safe, non-mutating "has the human done it yet" probe.
- Two clones had two different embedded HTTPS access tokens: one was already revoked/expired (401, clone behind origin), the other still fetched. So "revoke the leaked token" and "build agent can fetch" are NOT the same thing: check each clone's remote before assuming the build agent is healthy.
- No agent credential had admin on the repo, so adding the deploy key is a step for the repo owner. Never use a leaked token to add a key.

## Handling
- Human-gated task whose first acceptance criterion is a human action: verify live (probe above), post ONE consolidating comment, move to `needs input`.
- Pre-stage the follow-up: add an SSH host alias for the key; once the owner confirms, switch the clone's remote to the SSH alias, fetch, verify, and only then have the old token revoked.

Related: [[git-fetch-two-refs-fetch-head-is-first-ref]], SSH host-alias pattern per account.
