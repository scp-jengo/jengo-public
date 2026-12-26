---
title: Legal concept docs round 4 (task 1164, PR #77) - a review's code range can belong to one deployment path only; lowering a human-set score works
source: todo session on JengoWork task 1164 after review round 3 (CHANGES REQUESTED, 4 findings), 2026-10-22
type: discovery
date_integrated: 2026-10-22
tags: [legal, dpa, jengo-cloud-workspace, review-feedback, provisioner, jengowork-scores, pr-body, crlf]
relevance_to_jengo: Next time a review finding cites a code range as proof for a compliance statement, check which path that range belongs to before the claim goes into a document a lawyer will rely on. Also fixes two small operational unknowns about JengoWork score writes and PR body edits.
---

# Round 4 of the AV + DPA concept (PR #77, version 0.3)

Round 3 of the review (see `jengo-cloud-workspace-legal-concept-docs-round-3-central-stores-on-ionos-chatgpt-connector-terminal-log-1164.md`) asked for four text fixes. All four were right in substance. One needed refining before it went into the DPA.

## 1. A cited range can belong to one deployment path only

The review said "per workspace user the provisioner provisions a vault tenant, a JengoWork tenant and a Gitea org (`portal/provisioner.js:573-627`)". Reading the top of the enclosing function showed that range is inside `provision(job)`, which is the **mode-1 shared Windows host** path (`net user ... /add`, `schtasks`, `C:\Users\<name>`). The same calls are reachable through the admin `integrations-retry` action, which also builds `C:\Users\<user>` paths. the cloud provider dedicated and pool nodes do not call them from this repo: `image/setup-node.sh` only ships the client tools (`jengo_vault.py`, `jengo_tasks.py`) and says the key arrives via the admin provisioning flow or from the customer.

Consequence for the texts: wording is "the provisioner CAN create ..." plus a decision point (7) on which integrations and which node forms are live for pilot customers, not "every workspace gets a vault tenant on IONOS". A claim in a legal draft is only as strong as the narrowest path the cited code covers.

Check before copying a cited range into a document: read the first 30 lines of the enclosing function and grep its callers.

## 2. Hosting facts that took one minute each

- DNS: `python -c "import socket; print(socket.gethostbyname(h))"` (the vault and task hosts and the IAM issuer host each resolve to one provider address).
- Owner: `curl -s "https://rest.db.ripe.net/search.json?query-string=<ip>&type-filter=inetnum&flags=no-filtering"` returns netname/descr/country with no key. Both blocks are IONOS SE, DE.

## 3. Small operational facts

- `docs/legal/*.md` and `AGENT_PROGRESS.md` in jengo-cloud-workspace are CRLF. The Edit tool kept every line CRLF across about 30 multi-line edits (checked: 0 LF-only lines, `git diff --stat` sane). No conversion needed, but check once after the first edit.
- A human-set `implementation_confidence` can be LOWERED by an agent (PUT 62 -> 60 echoed back as 60), it just cannot be raised (task 5447). So an honest lower number lands; a higher one silently stays. Read the echo before quoting the number in a comment.
- `gh pr edit` breaks with the classic PAT missing `read:org`; `gh api -X PATCH repos/<o>/<r>/pulls/<n> -F body=@file` works and `-F body=@file` keeps the Markdown intact.
- PDF attach: `create_attachment_upload` (task_id, filename, size, sha256) then `curl -T file` to the returned URL; the PUT response already says `status: completed` with the attachment id and sha, `finalize_attachment_upload` is optional.
- The review move returned 422 `completion_evidence` / `evidence_unverifiable` ("GitHub could not be reached") even though `get_task_github_refs` showed the PR under `manual_pull_requests`. One retry after 20 s succeeded. Known transient, see `jengowork-agent-review-move-needs-busy-hop-comment-and-manually-linked-pr-evidence-gate-3833.md`.

## Reuse

For the next compliance-text round: list per deployment form which central services it really touches (grep callers, not just the function), resolve and RIPE-look-up every host, and write "can" where the repo cannot prove the configuration.
