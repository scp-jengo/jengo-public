---
name: legal-platform-admin-portal-3767-platform-admin-role-and-pipe-to-curl-not-gated
description: Legal Platform 3767 (admin portal) refined - platform admin is a role above tenants, AI cost tracking does not exist yet (4 raw OpenAI call sites), Stripe reuses 3771; plus the shell trap that `build | curl --data-binary @-` fires curl even when the builder fails
metadata:
  type: project
---

# Legal Platform 3767 (admin portal): refinement decisions + a `build | curl` gating trap

**Date:** 2026-09-20 - **Task:** 3767 (JengoWork board 70), refined to `refined`, value 21 / effort 21 / intent_confidence 60.
**Related:** [[legal-platform-auth-roles-3762-lango-is-not-an-idp-iam-now-has-consumer]], [[legal-platform-board70-roadmap-repo-state-and-mangled-path-3765]], [[concurrent-agent-tmp-collisions]], [[write-tool-tmp-vs-bash-tmp-divergence]]

## What the code and siblings said

1. The ticket was five Dutch bullets (tenants, users + roles, packages, AI use/cost per tenant, Stripe). On
   `develop` (60eede8) there is nothing to extend: no admin routes, no tenant concept, no Stripe, no usage table.
2. **AI cost tracking does not exist.** `app/main.py` has four raw `oai.chat.completions.create` call sites
   (`stream_gpt`, `call_gpt`, and two inside the legacy `/api/chat` and `/api/genereer-document` handlers). "Cost per
   tenant" therefore means introducing one metered wrapper first, not reading an existing log. Spec'd that way.
3. **Chain:** 3761 (tenants) -> 3762 (roles/IAM login, said "the invite/role UI is 3767") -> 3763 (dossier types) ->
   3765 (templates) and 3771 (Stripe). 3767 sits on top of all of them; named as HARD PREDECESSORS in the first
   Done-when box, not routed to needs-input.
4. **"Platformbeheerder" is not 3762's "admin".** 3762 defines admin as tenant-scoped. The platform owner needs a role
   above tenants. Defaulted (IAM sign-in, separate from tenant roles) and flagged in the confidence comment.
5. "Stripe-abonnement beheren" was scoped to view + change/cancel through the 3771 service, no second integration.
   Per-tenant budget limits were left out of scope.

## Process lessons

- **`python build.py | curl --data-binary @-` is NOT gated by the builder's exit status**, even inside an `&&` chain:
  the pipeline's status is curl's, and curl runs with an empty body. Here the builder rejected an over-cap description
  (2811 > 2485 chars) and curl still fired, the server answered `400 non-empty request body required` and the task
  stayed untouched. That was harmless only because the server rejects an empty body. Safer: build to a task-namespaced
  file, `&&` on the builder's exit code, re-check live status, then `curl --data-binary @file`; or `set -o pipefail`.
  This refines the "prefer direct pipe" advice in `clickup-refinement.md` Phase 4 - the pipe removes the stale-file
  risk but reintroduces this one.
- **The Write tool cannot create scratch files at the drive root** (`EPERM: operation not permitted, mkdir 'C:\'`),
  so a `C:\tmp<id>_x.py` scratch path fails outright. Use a subdirectory of the working dir instead.
- A five-area ticket blows the 2485-char cap quickly (first draft 2811, second 2602). Draft to <= 2300 up front, and
  put the length assert in the builder script (it caught both over-cap drafts before anything was written).

## Reuse

Any "admin portal for a multi-tenant product" ticket: check whether the metering the admin page would display exists
at all before spec'ing a report, and define the platform-owner role explicitly instead of reusing the tenant admin.
