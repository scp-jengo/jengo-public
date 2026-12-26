---
title: Access requests T9 (4064) is blocked on T6; the chain stalls at T5 (someday); T4 is merged even though its task says "testing"
source: task 4064 TODO dispatch, 2026-10-17 (jengo-agi board 1)
type: discovery
date_integrated: 2026-10-17
tags: [vault, access-requests, 3834, predecessor, dependency-chain, passwordmanager, vault-api]
relevance_to_jengo: a sibling session listed T4 as "not merged" from the task status alone; the real blockers are only T5 and T6. Also hands the future implementer a ready map of the three callers.
---

# T9 (#4064) - blocked on T6 (#4061); what is actually unmerged

## Chain, verified on 2026-10-17
| Plan item | Task | Task status | Code state (vault repo, origin/develop) |
|---|---|---|---|
| T3 who-decides resolver (IAM) | 4059 | done | shipped |
| T4 IAM principal link + resolver client | 4060 | testing | **merged**: PR #87, commit 2d8c1c9 |
| T5 membership expiry | 4058 | **someday** | not started |
| T6 request engine | 4061 | **planning backlog** | nothing: no branch, no PR, no error code, no request-status endpoint |
| T9 (this task) | 4064 | todo -> feedback | nothing to build against |

Lesson: for a code task, `testing` means the PR already merged (agents stop at testing). A sibling session wrote "T4: testing (not merged)" on the task and told the owner to wait for it; that was wrong and would have sent him chasing a non-blocker. Check `git log origin/develop --grep <task id or title>` before listing a predecessor as unmerged.

## Why nothing could be built early
T9's own Done-when item 1 is "T6 merged and its request contract confirmed". The callers must key on T6's stable error code ("never on 403 alone": a denied JIT approval and a key without canRead also return 403), and `--wait` needs a requester read-back by request id. Neither exists, so any code now would guess the contract. Per the prose-declared-predecessor rule, an empty `dependencies` array (as here) is no proof of independence, and the independent-looking parts (stderr hint, exit codes) all hang on that error code.

## Hand-off map for the implementer (once T6's contract exists)
- `jengo-system-private/tools/vault-api.py`: add `request-access <service | project [credential]> --level L --reason "..." [--duration-days N] [--wait]` and `request-status <id>`. `--wait` backs off, cap 600s; exit 0 approved / 3 denied / 2 timed out. A refused `get` prints the hint on stderr, stdout empty, exit still 1. An open or recently denied request for the same target is reported, not re-filed.
- `jengo-agi` `Services/VaultConfiguration.cs`: one warning, startup unchanged. Log-only, never auto-file (refinement decision: an unattended restart loop would flood approvers; reply "auto-file" to change it).
- `a client-platform` `scripts/sync-secrets-from-vault.py` (deploy-wordpress.py imports it): print the hint, still exit 1, leave `.secrets.json` untouched.
- 200 and 202 reads must behave exactly as before; no secret in any hint or log. `tools/vault-access` stays untouched.

## Environment traps hit while checking
- `C:\projects\passwordmanager` does not exist. Of the `passwordmanager-*` dirs only `passwordmanager-5513` was a working git checkout when checked; `passwordmanager-4060` was not a repo. For a read-only `git fetch` + `git grep origin/develop`, use whichever one answers `git rev-parse --is-inside-work-tree`.
- The vault repo's remote is `owner/passwordmanager` (SSH alias `github.com-owner`). `gh auth token --user <owner-account>` returned empty and the <ci-account> helper token cannot see it, so `gh pr list --repo owner/passwordmanager` gave `[]` / 401: a false negative. Use git history on the fetched remote, or the vault PAT, instead.
- A TODO dispatch for a task that is hours from being buildable can race a sibling dispatch by seconds; the sibling here posted its blocked comment at 05:36:29 and set `feedback` while this session was still reading. Re-fetch comments and status before posting.

## Unblock path (for the owner)
Promote T5 (#4058) out of `someday`, then T6 (#4061, plan size 13) through development; confirm T6's error code and status endpoint; then re-assign T9.

Related: a client-change-model-transitive-predecessor-chain.md, circular-sibling-task-predecessor-deadlock-869cpkxyh.md
