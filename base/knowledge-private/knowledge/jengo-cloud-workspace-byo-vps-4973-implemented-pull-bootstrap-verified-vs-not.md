---
title: BYO-VPS (task 4973) - pull-based adopt flow built; what is verified, what is not, and a pre-existing the cloud provider payload overrun
source: JengoWork task 4973, <github-org>/jengo-cloud-workspace PR #97 (2026-10-05)
type: pattern
date_integrated: 2026-10-05
tags: [jengo-cloud-workspace, byo-vps, bootstrap, single-use-token, dedicated-node, selftest]
relevance_to_jengo: Anyone reviewing PR #97, running the clean-VPS acceptance run, or touching the dedicated-node provisioning path starts here.
---

# BYO-VPS execution-plane half (4973)

## Shape
Admin registers (public-IPv4-only A-record via Cloudflare-only `provisioner.py dns-add`, IAM redirect, hashed single-use
expiring token) -> one bootstrap command pinning the script sha256 -> VPS runs `portal/byo/byo-bootstrap.sh`: local preflight,
claim (a single-use-token endpoint on the router, forwarded to the provisioner), DNS-points-here check,
hashed node-image download, existing `setup-node.sh` (no wc.env -> per-host Let's Encrypt). Logic lives in `portal/lib/byo-node.js`.
Placement is `mode: dedicated, driver: byo-vps, workspaceId: byo-<host>`; `url` stays null until the claim so the router never
redirects users to a node that does not exist yet. `deprovision-dedicated` refuses BYO tenants; `byo/deregister` never touches the machine.

## Decisions (override if wrong)
- Script is served by the router from `portal/byo/` (the live portal host only receives `portal/` via deploy-portal.ps1, not `image/`).
- Heartbeat token is issued AT CLAIM (only the hash is stored), so register needs no secret to hand out twice.
- Reconnect doubles as upgrade (`--reclaim` fetches the current artifact config).
- Hostnames are limited to the own dedicated zone; customer-owned domains are out of scope.

## Verified vs not
Verified by machine: 24 unit tests (portal/test/byo-node.test.js), provisioner `selftest-byo` + `selftest-dns`, `bash -n`, uninstall
`--dry-run` (root check stubbed in a temp copy). NOT verified: any real-machine run (apt, caddy, Let's Encrypt, systemd, setup-node.sh on
a BYO host). The acceptance checklist in docs/byo-vps.md needs a throwaway Ubuntu 24.04 VPS from the owner; min spec is provisional.

## Pre-existing finding (not fixed here)
`python provisioner/provisioner.py selftest` is red on clean origin/develop: rendered the cloud provider user_data is 31333B > USER_DATA_MAX 30000B
(the image/ payload grew). That means `provision-dedicated --driver the cloud provider` may currently be refused. New checks therefore live in
`selftest-byo`; `byo-uninstall.sh` is excluded from the cloud-init payload. A follow-up should shrink the payload or move the cloud provider nodes to
the same artifact download the BYO path now uses. Also pre-existing: portal test `budgetAllows: geen budget is fail closed`.

## Traps hit
- A bash heredoc containing Python with backslash escapes turned `\b` into a backspace in a JS regex; write patch scripts with the Write tool.
- Windows Python writes CRLF in text mode: tests that parse generated env files must split on /\r?\n/.
- `gh` default account is wrong for <ci-account>; the vault PAT works.

## Connections
- jengo-cloud-workspace-byo-vps-4973-refined-split-4976-the cloud provider-coupling-traps.md
- jengo-cloud-workspace-service-entitlements-4977-enforcement-map.md
