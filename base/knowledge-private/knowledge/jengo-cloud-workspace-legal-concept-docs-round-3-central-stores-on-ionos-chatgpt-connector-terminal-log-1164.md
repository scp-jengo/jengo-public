---
title: Legal concept docs (AV + DPA) round 3 - customer data on central services outside the named sub-processor, plus two stale "we store nothing" sources
source: Independent review of <github-org>/jengo-cloud-workspace PR #77, JengoWork task 1164, 2026-10-22
type: discovery
date_integrated: 2026-10-22
tags: [jengo-cloud-workspace, dpa, avg, review, sub-processor, data-location, stale-audit]
relevance_to_jengo: A DPA concept is only as good as its inventory of where customer data lives; the repo's own architecture docs and security audits are older than the code, so the inventory has to be rebuilt from the provisioning code and from DNS.
---

# Round 3 of the AV + DPA concept review (task 1164, PR #77, head 4e4937a)

Round 1 (4 findings) and round 2 (self-audit of every absolute sentence) are in
`jengo-cloud-workspace-legal-concept-docs-absolute-never-claims-vs-headless-vault-key-and-unenforced-eu-location-1164.md`
and `jengo-cloud-workspace-legal-concept-docs-round-2-audit-every-absolute-claim-pool-nodes-share-compute-deletion-partly-manual-1164.md`.
Round 3 went one layer wider: not "what does Jengo promise", but "where does customer content actually live and who hosts it".

## Core claims (all verified against the repo, files in the PR comment)

1. **Per workspace user the provisioner can create three central, Jengo-run stores for customer content**: a vault tenant (`portal/provisioner.js:573-593`, `docs/secrets-vault.md:71-97`), a JengoWork tenant with a start board (`:595-613`, `docs/secrets-vault.md:99-113`) and, when `CFG.gitServer` is set, a Gitea org with a knowledge repo (`:615-627`, `docs/git-server.md:13-14`, "centraal, een server"). All three are opt-in per config, so the repo cannot say whether they are on for pilot customers.
2. **Those stores are not on the cloud provider.** `<vault-host>` and `tasks.a client project.com` resolve to <server-ip> (RIPE netname de-ber-ionos-cloud-txl, IONOS SE, DE). The IAM login, provisioner, router and heartbeat endpoint run on the dev-VPS <dev-server-ip> (RIPE: IONOS SE, DE). The drafts said "the cloud provider is the only sub-processor" and described a Workspace as a the cloud provider machine in one of two forms. A third live form exists (mode-1 shared Windows host, `docs/tenant-isolation.md:53-65`).
3. **Deprovision leaves the central data standing** (`docs/secrets-vault.md:94-97,111-113`, `docs/git-server.md:32-34`), so DPA art. 8.3 (destroy after 30 days) was only half-flagged: the TBD named pool-node archives and nothing else.
4. **The ChatGPT connector is a different path from the one the drafts describe.** `docs/chatgpt-app.md:39-55,69-73`: ChatGPT calls Jengo's router at `/mcp`; `send_instruction` writes ChatGPT's text into the session, `get_session_output` returns session output to ChatGPT. Jengo's router carries session content to and from OpenAI, and the doc calls it an internal single-user tool. The README cited it as "customers may connect ChatGPT" and the DPA says requests never pass through Jengo.
5. **`docs/credential-audit.md:40-42` ("scrollback in memory only, never written to disk") is stale.** `portal/session-host.js:55` appends every PTY chunk to `<id>.log` on the node, readable via `GET /api/sessions/:id/log` (`portal/server.js:1210-1222`). The DPA's "interactive sessions: Jengo stores nothing" and "no view" lean on that audit.

## Method that found it (reusable)

- Do not trust the architecture doc's component diagram for "where is customer data". Grep the provisioning code for every outbound call made per customer (`grep -n "provision.*Workspace\|fetch(" portal/provisioner.js`), then resolve each target hostname and look the IP up in RIPE (`https://rest.db.ripe.net/search.json?query-string=<ip>&type-filter=inetnum&flags=no-filtering`). The hosting provider falls out in one call and is the thing a sub-processor list needs.
- For every cited audit/security doc, find the code path that would contradict it (here: where the session host writes), not just whether the cited line numbers still exist.
- A claim that holds for one path (Codex CLI in the session talks straight to OpenAI) can be false for a sibling path with the same vendor (ChatGPT connector through the router). List every integration per vendor before writing "X does not pass requests on".

## Process notes

- `review_confidence` cannot be raised by an agent above a human-set value (task 5447). The previous reviewer's 45 had become the cap, so the PUT for 50 returned 200 with an `err` body; PUT 45 and say so in the comment.
- Verdict CHANGES REQUESTED again (4 findings, all additive text). The PR comment lists what was checked and found fine, so a fourth review round does not have to redo it.

## Connections

- [[jengo-cloud-workspace-legal-concept-docs-absolute-never-claims-vs-headless-vault-key-and-unenforced-eu-location-1164]]
- [[jengo-cloud-workspace-legal-concept-docs-round-2-audit-every-absolute-claim-pool-nodes-share-compute-deletion-partly-manual-1164]]
- `jengo-cloud-workspace-chatgpt-connector-three-prereqs-identity-email-and-router-vault-key-4798.md`

## Actionable takeaways

- Next implementation session: add the central stores + IONOS to Bijlage 1/2/3, add the mode-1 host to decision point 6, extend art. 8.3, fix the ChatGPT sentence, reword "stores nothing / no view", then regenerate the PDF as v0.3.
- Open question for the owner/jurist: is IONOS a sub-processor under the DPA or only Jengo's own hosting for controller data; are the vault/JengoWork/Gitea integrations switched on for pilot customers.
