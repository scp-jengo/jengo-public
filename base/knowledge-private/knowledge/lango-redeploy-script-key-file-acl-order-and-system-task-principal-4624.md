---
title: Lango redeploy script (task 4624) - key file is written before it is locked down, and the ACL it applies omits the account the service runs as
source: JengoWork task 4624 (board 64, Lango), backlog refinement session, 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [lango, deploy-script, acl, secrets, windows, scheduled-task, security-scan]
relevance_to_jengo: Any Windows deploy script that writes a secret then restricts its ACL has the same write-then-lock window; the fix must also keep the service's own account in the ACL or a redeploy can lock the service out
---

# Lango redeploy script: write-then-lock window plus an ACL that forgets SYSTEM

## Core Claims

1. A deploy script that writes a secret to a file with `WriteAllText` and only afterwards runs
   `SetAccessRuleProtection` + `Set-Acl` leaves a write-then-lock window: the new file inherits the
   parent directory's ACL, which may grant a broad local group read access, so any local user could
   read the secret in that window.
2. The ACL the script applied granted ONLY the deploying user, while the service runs as `SYSTEM`
   (check with `Get-ScheduledTask`). A "restrict to current user" fix that copies the script's existing
   ACL logic would keep the bug where a redeploy can lock the service out of its own required startup key.
3. The secret was a plain `[string]` script parameter, and the runbook example converted a SecureString
   back to plaintext (a sibling finding covered a plaintext key file in the same docs).

## Key Concepts

- Simplest fix for the window: create an EMPTY file, `Set-Acl` it (protected, no inherited rules), then
  write the content. An empty file exposes nothing, so no atomic-create-with-security-descriptor is needed.
- `SecureString` only helps if it stays secure until the JSON is built: convert inside a try block and
  `ZeroFreeBSTR` in `finally`. Script-block logging records script text, not variable values, so passing
  `$secure` on the command line does not leak the value.
- Intake pairs: the security scanner opened two tasks from one doc/script pair (4624 script, 4625 runbook)
  that both touch `docs/redeploy-dev-instance.md` lines 26-31. Name the overlap in the spec instead of
  making either a hard predecessor.

## Implications for Jengo

When reviewing a deploy-script ACL change, always compare the ACL it produces against the principal the
service actually runs as (`Get-ScheduledTask ... .Principal.UserId` / `sc qc`) and against the deployed file's
current ACL, not only against the finding text.

## Connections to Existing Knowledge

- `lango-vaultsecretresolver-3208-pr16-contract-verified-plus-deploy-gap.md` (why the key is a hard
  startup requirement), `lango-3296-jengoagi-credential-exposure-live-2026-09-11.md` (prior credential-ACL work).
