---
title: A security fix that splits a shared config file can silently collide with a hard external byte budget — jengo-cloud-workspace 30KB the cloud provider user_data limit (task 3586 follow-up)
source: JengoWork task 3586 (Node-TLS structureel), PR #74 CHANGES REQUESTED fix, 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [jengo-cloud-workspace, cloud-init, the cloud provider, user-data-limit, security-fix, byte-budget]
relevance_to_jengo: repo-specific limit, but the underlying shape (a correctness/security
  fix that adds structural overhead colliding with a hard external size/quota ceiling
  that a DIFFERENT, less-obvious code path was already using almost all of) generalizes
  to any generated-artifact pipeline with a hard size cap (cloud-init user_data, a
  Lambda/function payload limit, a DNS TXT record, a JWT claim budget).
---

# jengo-cloud-workspace: security fix collides with the 30KB the cloud provider user_data budget

## Core Claims

1. The straightforward fix for [[jengo-cloud-workspace-wildcard-artifact-secret-equivalent-in-world-readable-node-env-3586]]
   (move `WILDCARD_CERT_URL`/`_SHA256` out of world-readable `node.env` into a new
   root-only `0600` cloud-init `write_files` entry) is not just a text edit — it adds a
   new `path:`/`permissions:`/`content: |` YAML stanza, which costs real, uncompressed
   bytes in the final `user_data` sent to the cloud provider (capped at `USER_DATA_MAX = 30000`
   bytes, enforced by `render_node_cloud_init` itself raising `SystemExit`).
2. The render path that actually broke was NOT the one being eyeballed. `provisioner.py
   selftest` renders TWO variants: the "core" mode (small payload, `CORE_ARTIFACT_URL`
   set, excludes `templates/knowledge-starter`) and the "legacy" mode (no core artifact,
   includes the much bigger `knowledge-starter` tree). The legacy variant was already
   sitting at 29839/30000 bytes — 161 bytes of headroom — entirely because of an
   unrelated bulk payload difference, not anything to do with TLS. A verbose Dutch
   review-trail comment (4 lines, ~290 bytes) plus the new stanza's structural overhead
   blew straight through that headroom on the FIRST attempt, even though the "primary"
   core-mode render (26087B baseline) had >3800 bytes of slack and looked completely
   fine in isolation.
3. Fix took three iterations, each verified by literally re-running `selftest` (fast,
   cheap, exact byte count in the failure message) rather than hand-estimating bytes:
   (a) trim the YAML comment from 4 lines to 1; (b) stop duplicating `WILDCARD_CERT_VERSION`
   into the new file when only `URL`/`SHA256` are actually the sensitive bearer-credential
   fields (the review's own text already said VERSION "isn't sensitive on its own" — that
   caveat was the actual license to leave it in `node.env`, not just a throwaway remark);
   (c) shorten the new file's own field names (`WILDCARD_CERT_URL`/`WILDCARD_CERT_SHA256`
   → `WC_URL`/`WC_SHA256`) and its path (`/etc/jengo-node/wildcard-cert.env` →
   `/etc/jengo-node/wc.env`), reassigning to the original long names in a single
   `setup-node.sh` line right after sourcing so every downstream reference in the ~30-line
   TLS block needed zero further edits.
4. The setup-node.sh comment itself mattered more than expected: `image/` (including
   `setup-node.sh`) is bundled into the payload tarball for BOTH render modes, then
   gzip-compressed — but plain natural-language prose compresses far worse than repetitive
   shell syntax, so a 5-line, ~490-byte Dutch comment contributed roughly half its raw size
   even after compression (~290 of the render's ~300-byte total surplus traced there once
   isolated by re-rendering the template text alone with a dummy 1-byte payload substitute).

## Architecture / Mechanism

- `render_node_cloud_init()` (`provisioner/provisioner.py`) does one-shot `{{PARAM}}` string
  substitution into `image/cloud-init.node.tmpl.yaml`, then hard-fails
  (`raise SystemExit`) if `len(rendered.encode()) > USER_DATA_MAX` (30000) — this is a
  real the cloud provider Cloud API constraint, not an internal convention, so it cannot be raised.
- To measure JUST the template's own text overhead (isolating it from the base64 payload
  blob, which is a separate, opaque, already-compressed cost), substitute a 1-character
  stand-in for `PAYLOAD_B64` and re-run the same replace loop standalone — this makes the
  YAML-structure cost trivially visible and fast to iterate on without waiting for the
  real tar+gzip+b64 payload build each time.

## Implications for Jengo

- When a fix to a generated-artifact template (cloud-init, a Lambda zip, any templated
  config with a hard downstream size cap) adds new structure, don't just check the render
  that matches the change's own domain (TLS) or the "obvious"/default render mode — check
  EVERY render variant the project's own test suite already exercises, especially ones
  whose headroom you have no a priori reason to assume is generous. A variant that differs
  only in an unrelated dimension (a bigger bundled template directory) can be the one
  with near-zero slack.
- Prefer measuring over estimating when a byte budget is this tight: re-running the
  project's own `selftest` (or an equivalent fast, exact check) after each trim is far
  faster and more reliable than hand-counting characters across multiple edited files.
- A reviewer's throwaway qualifier ("though it isn't sensitive on its own") can be load-
  bearing scope guidance, not filler — re-reading it turned "duplicate all 3 fields into
  the new file" into "duplicate only the 2 that are actually the bearer credential," which
  by itself recovered a meaningful chunk of the needed byte savings.
- Natural-language comments inside any file that ends up inside a size-capped generated
  artifact (even indirectly, via a compressed payload bundled into that artifact) are not
  free — prefer code-adjacent doc files (`docs/*.md`, which are NOT part of the payload)
  for the full explanation, and keep in-template/in-script comments to one short line
  pointing at the task/review ID for traceability.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-wildcard-artifact-secret-equivalent-in-world-readable-node-env-3586]]
  — the security finding this fix resolves; this doc covers the byte-budget friction
  encountered while shipping that fix, which the original finding doc doesn't mention.
- [[jengo-cloud-workspace-wildcard-tls-dns-inplace-reprovision-3586]] — same task/PR, the
  underlying TLS+DNS mechanism (unaffected by this follow-up; only the credential's
  storage location and field names changed).

## Actionable Takeaways

- Any FUTURE field added to either `node.env` or `wc.env` in this repo should immediately
  re-run `provisioner.py selftest` and check the legacy-mode byte count specifically — it
  is the tight constraint, not the core-mode render most people would eyeball first.
- If `templates/knowledge-starter` ever needs to grow, the legacy-mode 30KB ceiling will
  need active management (trimming `image/` payload files, or retiring the legacy/
  non-core-artifact path entirely) — it is already within a few hundred bytes of the
  the cloud provider hard limit with no changes pending.
