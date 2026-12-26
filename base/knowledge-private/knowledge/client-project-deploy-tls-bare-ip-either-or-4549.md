---
title: A deploy-tooling TLS-validation-bypass finding on a bare-IP target needs an either/or spec, not a mandated fix
source: Task 4549 (JengoWork, a client web project), security-scan intake finding
type: discovery
date_integrated: 2026-09-30
tags: [security, refinement, deploy, tls]
relevance_to_jengo: A refinement shape for security-scan findings; the bare-IP/CA-cert practicality reasoning generalizes to any deploy-tooling TLS-bypass finding.
---

# -allowUntrusted / TLS-bypass findings in deploy scripts targeting a bare IP: propose either/or, don't mandate

## Core Claims

1. A scan finding named `-allowUntrusted` passed to `msdeploy.exe` in three deploy scripts (two PowerShell publish
   scripts and a legacy batch file). All three connect to the server's Web Deploy management port by bare IP over Basic
   auth with certificate validation disabled. Confirmed verbatim in all three files.
2. **The bare IP is WHY the bypass exists, not an unrelated fact.** Standard public CAs
   (Let's Encrypt included) don't issue certificates for bare IP addresses - only for hostnames.
   Without a DNS hostname pointed at this server AND a certificate issued for that hostname, the
   MS Deploy management service's TLS handshake can never validate cleanly, so `-allowUntrusted`
   isn't an oversight, it's a load-bearing workaround for a missing prerequisite (DNS + cert),
   not a one-line "remove the flag" fix.
3. Given the finding is scanner-labeled LOW severity, and the real fix requires provisioning DNS + a certificate on a
   specific non-standard admin port across a live production deploy pipeline (execution risk:
   a botched change could break every future deploy, not just this one finding), this is a
   legitimate case for an EITHER/OR Done-when rather than mandating the full infrastructure fix:
   either do the proper DNS+cert fix and drop `-allowUntrusted`, or add an explicit
   comment documenting the accepted-risk decision so a future reader doesn't mistake the flag
   for an oversight. Both are valid ways to close the finding; forcing the heavier option for a
   low-severity, admin-tooling-only (not customer-facing) endpoint would be disproportionate.
4. The server is one this org already operates other services on - worth checking the service registry and
   the vault's production-server entries before assuming DNS/cert provisioning is greenfield work; existing DNS control
   or a wildcard cert for the host may already make option 1 cheaper than it looks in isolation.

## Key Concepts

- A fix shape where an either/or Done-when (rather than a single mandated fix or a needs-input bounce) is the correct
  refinement: the fork is a legitimate LOW-severity cost/benefit engineering call, not a
  judgment-call fork for the owner and not a hard-predecessor chain either.
- General pattern: any `-allowUntrusted`/`InsecureSkipVerify`/
  `ServerCertificateCustomValidationCallback => true`-style TLS bypass in DEPLOY OR OPS TOOLING
  (as opposed to application code serving real users, where a straight mandated fix is appropriate) targeting a bare IP
  has the same root cause and the same two valid resolutions - check for a bare IP before assuming the fix is a
  trivial flag removal.

## Actionable Takeaways

- Before speccing a deploy-tooling TLS-bypass finding, check what the tool connects to: a bare IP
  changes the fix from "just remove the flag" to "needs DNS + a real cert first," and may justify
  an either/or spec instead of a single mandated Done-when, especially at LOW severity.
- Check the service registry and the vault's production-server entries for existing DNS/cert infrastructure on the
  target server before assuming the "proper fix" option is more expensive than it actually is.
