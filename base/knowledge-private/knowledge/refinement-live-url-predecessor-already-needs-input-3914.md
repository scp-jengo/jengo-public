---
name: refinement-live-url-predecessor-already-needs-input-3914
description: When a backlog ticket names a live prod URL, curl it before drafting the spec - a sibling task already sitting at needs input for that URL is a HARD PREDECESSOR, not a reason to also route this ticket to needs input
---

# Refining a task that targets a live URL already blocked by an open sibling decision

Task 3914 asked to register `https://<prod-host>/mcp` as a remote MCP
connector in Claude.ai. Before drafting Problem/Solution/Done-when, a quick `nslookup` +
`curl -sk` against the named URL showed NXDOMAIN - the domain has had no public DNS A
record since 2026-09-19 (confirmed still broken on 2026-09-22, 3 days later). This was
already known: task 3759 ("[SEC] <prod-host> DNS A record missing") was
filed the day it broke and is sitting at `needs input`, awaiting the owner's call on whether
to restore the record (Cloudflare token in the vault) or confirm the
domain is being retired. `curl --resolve <prod-host>:443:<server-ip> ...`
confirmed the server itself is healthy - only the public DNS record is gone.

**The question this raised:** does discovering an already-open, already-needs-input
predecessor mean THIS refinement should also land in `needs input`? No. The skill's
existing "hard predecessor chain" guidance (`clickup-refinement.md`) already covers this,
but its worked examples are all "predecessor is still unbuilt backlog work" - it doesn't
explicitly say what to do when the predecessor is itself stuck on an open the owner decision.
Applying the same rule anyway is correct: 3759 already owns that decision. Duplicating it
into task 3914 would just be a second needs-input ticket asking the same question. The
right move is to name 3759 as a `HARD PREDECESSORS` line and as the first Done-when
checkbox, write the rest of the spec normally, and still move to `refined` - because a real
chunk of 3914's work (documenting the existing OAuth flow, writing the Claude.ai connector
guide) is not actually blocked by the DNS record at all, only the live registration/test
step is.

**Reusable check:** any backlog ticket that names a specific live hostname/URL is worth one
cheap `nslookup`/`curl` before writing the spec, even when the ticket itself doesn't read as
an infra-outage report (compare `LIVE-INFRA-SYMPTOM CHECK` in the dispatch prompt, which
only fires on symptom-shaped tickets). Here the ticket was a feature request ("register as a
connector"), not a bug report, and the blocker was still real and still worth surfacing.

See also: `jengo-registry-machine/services-registry.json` entry `jengo-vps-mcp-prod`
(status `unreachable (DNS)`) and `SERVER_INFRASTRUCTURE.md`.
