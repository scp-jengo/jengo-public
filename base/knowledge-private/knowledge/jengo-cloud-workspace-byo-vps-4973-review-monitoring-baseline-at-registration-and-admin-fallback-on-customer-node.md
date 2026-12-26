# JCW BYO-VPS review (task 4973, PR #97): reusing vendor-owned-node code on a customer-owned node - two assumptions that silently stop holding

**Date:** 2026-10-05 - Level 2 (code/ops pattern) - repo `<github-org>/jengo-cloud-workspace`, PR #97 (squash 4d7e908)

## What happened
PR #97 adopts a customer-owned Linux VPS as a dedicated node: admin registers (DNS, IAM redirect,
hashed single-use token), the customer runs one bootstrap command later, the node claims itself.
It deliberately reuses the the cloud provider-dedicated plumbing (`placement`, `node-heartbeat.js`,
`resolveAllowedEmails`). Unit tests, selftests and the structural "no the cloud provider/SSH on the BYO path"
checks were all green, yet two reused pieces carried an assumption that only holds when WE
create and own the machine in one step:

1. **Monitoring baseline = registration time (false `node-stale`).** `watchedNodes()` used
   `placement.provisionedAt` as the "never pinged yet" lower bound. For a the cloud provider node that is the
   moment the server exists and the node is booting; for BYO it is the moment the admin registered,
   and the heartbeat token only exists after the claim, hours later. First health tick after a late
   claim: `now - provisionedAt > 15 min` -> one spurious `node-stale` feed event + ntfy, `staleSince`
   = registration time, node shown offline until the first ping (setup takes 5-15 min). Reproduced
   with a 10-line script against the real lib (register at T, claim at T+3h, tick at +1 min).
   Fix: baseline = later of `provisionedAt` and `placement.heartbeat.issuedAt` (the token's issue time).
2. **`resolveAllowedEmails` falls back to the registering admin's e-mail** when nothing is passed and
   no users are linked (`source: "admin-fallback"`). Right for a vendor-owned node (the operator
   must reach what they provision), wrong for a customer-owned machine: it would silently admit
   Jengo staff to the customer's node login gate (a terminal as the workspace user), while the
   runbook promised "defaults to the tenant's linked users". The route threw the `source` away.
   Fix: `allowedEmailsForByo()` accepts only `explicit` / `tenant-users`, else 400.

## Rule
- **Monitoring that is armed later than the object is created needs its baseline at the arming
  event.** Any "silent since" bound must come from when the watch (token, subscription, timer) was
  created, never from the owning record's creation time. Deferred-claim / pull-onboarding flows
  are exactly where those two timestamps diverge by hours or days.
- **When a helper is reused for a new ownership model, re-read its fallbacks, not just its happy
  path.** A fallback that grants the operator access is a feature on operator-owned machines and a
  privacy defect on customer-owned ones. Check what the helper returns when its inputs are empty,
  and whether the caller inspects the `source`/reason field it returns.
- Both were invisible to the PR's own 24 tests because those exercised `claim()` in isolation and
  the structural greps; neither combined `claim()` with `tickNodes()` at a realistic time gap, nor
  called the real `resolveAllowedEmails` with empty input. A review pass that runs two lib
  functions together at a realistic clock gap catches this class cheaply.

## How it was verified
Both fixes have a regression test in `portal/test/byo-node.test.js`, mutation-checked (they fail
with the fixes reverted); `npm test` 364/365 (only the pre-existing `budgetAllows` failure).
The the cloud provider cloud-init payload rendered with PR code vs develop code is identical except the
BYO-only `image/byo-uninstall.sh`, so the refactor of `render_node_cloud_init` is byte-neutral.

## Also observed
- JengoWork now returns `{"gate":"comment","missing":["comment"],"reason":"you need to add a comment
  explaining your move from 'review' to 'testing' ..."}` on a status PUT when the agent has not
  posted its own comment first; the status stays put but a `review_confidence` sent in the same PUT
  DID persist. Post the comment, then repeat the PUT (see
  [[comment-gate-lane-to-lane-persisted-anchor-gap-750-pr147]]).
- Not verified by anyone yet: the bootstrap script has never run on a real machine (clean-VPS
  E2E needs a throwaway Ubuntu 24.04 VPS from the owner); task left in `testing` for that.

## Links
- [[jengo-cloud-workspace-byo-vps-4973-refined-split-4976-the cloud provider-coupling-traps]] (the refinement that named the reuse traps)
- [[jengo-cloud-workspace-node-heartbeat-stale-threshold-must-exceed-ping-interval-3756]] (the stale threshold this baseline feeds)
- [[jengo-cloud-workspace-pool-node-heartbeat-shared-id-namespace-and-open-predecessor-3903]]
