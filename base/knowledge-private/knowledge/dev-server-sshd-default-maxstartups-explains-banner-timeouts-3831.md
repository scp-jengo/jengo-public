---
name: dev-server-sshd-default-maxstartups-explains-banner-timeouts-3831
description: Task 3831 - paramiko "Error reading SSH protocol banner" 30-50% failures on the dev server during the 2026-09-20 disk incident were sshd's default MaxStartups 10:30:100 random-drop (visible in the OpenSSH event log), fed by internet scanners on an open port 22
metadata:
  type: project
---

Refinement of JengoWork task 3831 (board 44, 2026-09-20). The ticket listed three candidate fixes
(MaxStartups/LoginGraceTime, sshd priority, an HTTP ops agent) and asked to investigate. Doing the
investigation live during refinement turned it into a concrete spec (stayed `refined`, no bounce).

**Evidence, all from the box itself :**
- `C:\ProgramData\ssh\sshd_config` is near-default: no MaxStartups, no LoginGraceTime, no PasswordAuthentication line.
  Defaults apply: MaxStartups 10:30:100, LoginGraceTime 120 s.
- The event log `OpenSSH/Operational` (Get-WinEvent) records `drop connection #N from [ip]:port ... past MaxStartups`
  at INFO level. 12 of them between 15:57 and 18:38 on 09-20, always with N = 11-14 pending unauthenticated
  connections. With 10:30:100 the drop probability at N=11..14 is 30.8%..33.1%, i.e. roughly the "30-50% failures" reported.
  The dropped source was mostly the legit admin machine, the same one that logged 269 successful logins.
- Mechanism: under disk I/O pressure the per-connection `sshd.exe -y` pre-auth child starts slowly, half-open
  connections linger up to LoginGraceTime, the client's 8x retry adds more of them, and sshd refuses ~1/3 of new ones
  (client sees EOF / WSAECONNRESET 10054). Internet scanners add to the pending count.
- The SSH port is reachable from the internet and sees constant scanner traffic. The remote-management alternative is
  not reachable from outside, and an "HTTP ops agent" would be new infrastructure.
- The OpenSSH/Operational log is capped at 1 MB (~2335 records = only ~9 h). The incident's earlier hours were already
  rotated out - raise the cap before the next incident.

**Decision taken:** spec = raise MaxStartups (e.g. 40:30:200), LoginGraceTime 30, auto-block repeat offenders with an
allow-list, bigger event log, commit config+script under `jengo-registry-machine/ops/dev-server` (home decided in
[[dev-server-ops-scripts-untracked-c-ops-disk-maintenance-refinement-3832]]). Do NOT disable password auth (paramiko ops
scripts use it) and do NOT lock 22 to one IP (the admin's address is residential). HTTP ops agent left out of scope.

**Reusable lessons**
- A paramiko "banner" error with EOF/10054 is not necessarily a slow banner: check the server log for
  `past MaxStartups` before tuning client `banner_timeout` (which only helps the slow-banner variant, not the refusal variant).
- Windows OpenSSH logs to the `OpenSSH/Operational` event log, not a file (C:\ProgramData\ssh\logs is empty):
  `Get-WinEvent -LogName 'OpenSSH/Operational'` and group messages after masking IPs/ports to see the shape of a day.
- Compute the expected drop probability from the logged N: p = 30 + (N-10)*70/90 percent for 10:30:100 - it corroborates a
  reported failure rate instead of just asserting a cause.

Side finding for the security lens: any internet-facing SSH port takes constant scanner traffic; rate-limiting and
auto-blocking repeat offenders is the proportionate response here.

## Implementation, 2026-09-24 (TODO dispatch, PR <github-org>/jengo-registry-machine#3, task moved to review)

Applied live on the box and committed under `jengo-registry-machine/ops/dev-server/` (README there is the runbook):
`MaxStartups 40:30:200` + `LoginGraceTime 30` (backup `C:\ProgramData\ssh\sshd_config.bak-20260924-031109`), `OpenSSH/Operational`
raised 1 MB -> 64 MB, scheduled task `Jengo-SshAutoBlock` (every 5 min, SYSTEM, runs from `C:\ProgramData\Jengo\ssh-autoblock\`,
firewall rules in group `Jengo SSH auto-block`, one per IP, expiry stored in the rule description).

**Measured before -> after (same box, `Test-SshLoad.py`):** 30 connects/10 parallel + disk stress: 2 banner errors -> 0
(then 150 more connects, 0); 30 unauthenticated connections held 5 s at once: 7 banner errors + 3 logged drops -> 0 + 0.

**Reusable lessons**
- The `past MaxStartups` log line UNDERCOUNTS refusals: the default-test baseline had 2 client-side banner errors
  (WSAECONNABORTED 10053) and zero drop events in the log. Judge a fix by client-side failures, use the log only as corroboration.
- A cheap deterministic repro of the MaxStartups refusal: open N > threshold connections at once, run only the SSH
  handshake (`paramiko.Transport.start_client`, no auth) and hold them 5 s. No disk load needed to see it on a 10:30:100 box.
- Failed-login events carry the attacker-chosen user name in the middle of the message. A parser that takes the first
  `from <ip> port` can be made to block a victim IP (`user "x from <ip-address> port 1 ssh2"`); anchor the regex at the END of the
  line. Also skip `Failed none` (auth-method probe) or every connection counts as an attempt.
- Windows PowerShell 5.1 leaves `$PSScriptRoot` EMPTY inside a `param()` default when run with `-File` (works in the body and in
  PS 7): resolve script-relative defaults in the body. And `'{0}' -f $a, $b + 'Z'` parses as `($a,$b) + 'Z'` (comma binds
  tighter than `+`): precompute the strings.
- Windows firewall: an empty `RemoteAddress` means Any, so a single shared block rule whose IP list empties out would block
  all of port 22. Per-IP rules with the expiry in `Description` avoid both that and a stale state file.
- To lift a scanner block early: `Remove-NetFirewallRule -Name Jengo-SshAutoBlock-<ip>`; to stop the whole thing:
  `Disable-ScheduledTask Jengo-SshAutoBlock`. If SSH to the dev box suddenly fails from a new IP, check that group first.
