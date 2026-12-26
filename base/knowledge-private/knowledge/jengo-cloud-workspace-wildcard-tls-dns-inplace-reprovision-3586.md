---
title: jengo-cloud-workspace — wildcard TLS artifact + DNS-in-place reprovision fixes the LE rate-limit incident
source: JengoWork task 3586 (Node-TLS structureel), PR #74, 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [jengo-cloud-workspace, letsencrypt, rate-limit, dns, tls, provisioner, reprovision]
relevance_to_jengo: repo-specific structural fix, but the underlying shape (a shared
  finite external quota exhausted by repeated ephemeral-VM re-issuance, fixed by moving
  to a stable pre-issued artifact rather than automating the same per-instance request
  faster/differently) generalizes to any provisioning script that talks to a rate-limited
  external API on every fresh boot.
---

# jengo-cloud-workspace: wildcard TLS artifact + DNS-in-place reprovision

## Core Claims

1. The 17-09 incident (test123 ran ~2.5h with no valid TLS cert) was caused by TWO
   independent bugs compounding: (a) `setup-node.sh` had caddy request a fresh
   per-hostname Let's Encrypt certificate on EVERY node boot, so repeated test-cycle
   reprovisions of the same hostname burned through LE's "5 new certs per exact
   identifier set / 168h" limit; (b) the provisioner's `delete` action always deleted the
   Cloudflare A-record (`dns_delete`), even when a same-hostname `create` was about to
   follow immediately — leaving a window where resolvers could cache NXDOMAIN.
2. `dns_create()` already had a PUT-in-place code path (update an existing record instead
   of creating a new one) BEFORE this task — it just never got exercised on a delete+create
   reprovision cycle, because the unconditional `dns_delete()` on delete always removed the
   record the PUT-in-place branch was written to find. The actual fix for the DNS half was
   narrow: add a `keep_dns` flag to `_lifecycle`'s delete path (and a `reprovision` command
   that sets it automatically when the hostname is unchanged), not touching `dns_create` at
   all. **Lesson: a "fix a latent bug in function X" investigation should always check
   whether X already has the right logic and the bug is actually in an adjacent caller that
   short-circuits it before it can run** — grepping for the described symptom's root cause
   directly in the function everyone assumes is broken can miss that the function is fine.
3. Of the task's two explicitly offered TLS options ("cert+key delivered securely" OR
   "per-node DNS-01 issuance"), the artifact-delivery option was chosen over literally
   reproducing the live ops-patch's per-node `acme.sh` DNS-01 approach, because: (a) this
   repo has an explicit, stated hard architectural invariant — "geen secrets/tokens in
   user_data" — that per-node DNS-01 would have violated unless every node also fetched a
   Cloudflare token from vault at boot (adding real complexity: vault-client dependency,
   scoped-token provisioning, a new secret class); (b) the artifact-delivery option reuses
   an EXISTING, already-proven pattern in the same file (`PORTAL_ARTIFACT_URL`/
   `CORE_ARTIFACT_URL`: download + sha256-verify + fail-soft), so the new code is
   structurally identical to code already shipped and load-bearing; (c) it happens to ALSO
   solve the task's third, explicitly-optional item ("preserve cert material across
   reprovisions") for free — a reprovision just re-downloads the same unchanged tarball
   instead of ever calling Let's Encrypt again, whereas per-node DNS-01 would still share
   one combined wildcard-identifier quota across every node doing its own issuance and could
   re-hit the same class of limit under heavy fleet churn.
4. Confirmed a pre-existing, unrelated bug while extending `provisioner.py`'s own
   `selftest` command: two of its `render_node_cloud_init()` calls were missing
   `NODE_MODE`/`SETUP_SCRIPT`, so `provisioner.py selftest` already failed on unmodified
   `develop` before this task touched anything. Fixed as a small adjacent fix in the same
   PR (own DoD didn't ask for it, but it was blocking verification of the actual change and
   was a one-line-per-call, no-risk correction).
5. Verification depth achievable for this class of infra change, with no live paid the cloud provider
   VM available: `bash -n` + `python -m py_compile`/`ast.parse`; a REAL `sed` substitution
   into `Caddyfile.node` (not a Python string-replace stand-in) to prove the exact rendered
   Caddy config is syntactically the right shape; a REAL `tar -czf`/`tar -xzf` round-trip of
   a synthetic `fullchain.pem`+`privkey.pem` bundle to prove the extraction logic; `PyYAML`
   parsing the fully-rendered cloud-init (with real substituted values, not the raw
   `{{...}}` template — the raw template is NOT valid YAML on its own, by design, since
   Jinja-style `{{X}}` at a YAML scalar position parses as an unhashable flow-mapping key;
   that's expected, not a bug, confirmed by reproducing the same parse error against
   unmodified `develop`'s own copy of the template); and a purpose-built new
   `provisioner.py selftest-dns` command stubbing Cloudflare's REST shape locally
   (`http.server.ThreadingHTTPServer`, same technique the repo's own `selftest-policy`
   already uses for the cloud provider) to prove the exact keep-dns/PUT-in-place behavior end to end,
   including a monkeypatch-based check that `op_reprovision`'s own hostname-comparison
   picks `keep_dns` correctly without needing to also stub the the cloud provider driver.

## Architecture / Mechanism

- `setup-node.sh` section 3 (TLS): now tries, in order — (1) `WILDCARD_CERT_URL` +
  `WILDCARD_CERT_SHA256` set → download, sha256-verify, extract `fullchain.pem`+
  `privkey.pem` to `/etc/jengo-node/tls/`, point caddy at them via `tls <cert> <key>`; any
  failure at any step (download, checksum, missing files after extract) logs a WARNING and
  falls through, deliberately fail-SOFT (unlike the portal-artifact's fail-CLOSED `exit 1`)
  since a cert-bundle hiccup should not make an otherwise-fine node unreachable when a
  working fallback exists; (2) fallback — `PUBLIC_HOSTNAME` set, no wildcard bundle →
  caddy's own automatic per-hostname Let's Encrypt (unchanged 3422 behavior); (3) no
  hostname at all → internal self-signed cert on the node's IP (unchanged 3421 behavior).
- `provisioner.py`: `_lifecycle(..., keep_dns=False)` — when `action == "delete"` and
  `keep_dns=True`, skips the `dns_delete()` call entirely (record stays live in
  Cloudflare). New `reprovision <id> ...` command = `_lifecycle(..., "delete",
  keep_dns=(old.public_hostname == new --hostname))` immediately followed by `op_create`
  with the same args — a fresh workspace id is always allocated (reprovision does not
  mutate the old ws record in place, it tombstones it and creates a new one, matching every
  other `create` call's id-allocation convention).

## Implications for Jengo

- When a task frames a fix as "function X should do Y", check whether X already does Y and
  the actual gap is a caller that prevents Y's precondition from ever being true — the fix
  can be much smaller (and much less risky) than rewriting X.
- For any provisioning/boot script with a stated "no secrets in user_data" invariant, prefer
  extending an EXISTING artifact-delivery pattern (download+verify+fail-soft-or-closed) over
  adding a new secret-fetch code path to satisfy a "fetch credential X on the node" request
  — even when the task's own wording offers per-node credential-based issuance as an
  equally-valid option. Reusing an established, already-load-bearing pattern is lower risk
  and often solves an adjacent "consider" item for free.
- Infra/cloud-init changes in a repo with no paid test VM available are NOT unverifiable —
  decompose the change into its independently-provable pieces (shell syntax, template
  rendering to valid YAML, the exact external-tool invocation like `sed`/`tar` run for
  real rather than approximated, and a local stub server for any REST API the code talks
  to) and verify each piece for real. State plainly which piece (the actual live VM boot)
  was NOT reachable, rather than either skipping verification or falsely claiming full
  coverage.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-dedicated-windows-tenant-existing-mode1-infra-3494]] — same repo,
  same lesson (read `docs/` before assuming a gap is unbuilt) applied to the DNS+TLS+IAM
  automation this task modified; that doc's own "one genuinely open piece" (Windows/attach
  nodes have no DNS+TLS equivalent) is UNCHANGED by this task — the wildcard-artifact fix
  is Linux/the cloud provider-`setup-node.sh`-only.
- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — same repo's PR/base-branch
  conventions (develop reconciled from main before branching; retarget-and-merge rule) used
  to open PR #74.
- [[jengo-cloud-workspace-scoped-repo-cloning-plus-scratch-provisioner-verify-3297]] — same
  family of "verify provisioner.py changes without touching live tenant state" technique;
  this task's `selftest-dns` is a concrete new instance of that family, using the same local
  HTTP-stub technique `selftest-policy` already established for the cloud provider.

## Actionable Takeaways

- A future task automating renewal of the wildcard bundle (currently a manual "publish a
  new tarball + pass updated `--wildcard-cert-url/-sha256` on the next create/reprovision"
  step, deliberately left that way this session) should reuse `dns_create`'s already-correct
  PUT-in-place pattern as the model for "update in place, don't delete-then-recreate" when
  designing whatever central artifact-publishing mechanism eventually replaces the manual
  step.
- Before a session actually uses `--wildcard-cert-url` in production for the first time, a
  human/ops step is required: issue the wildcard cert once (e.g. via `acme.sh` DNS-01, same
  as the 17-09 ops-patch), publish the resulting `fullchain.pem`+`privkey.pem` tarball
  somewhere HTTPS-reachable, and note its sha256 for the `create`/`reprovision` call.
