---
name: container-host-selection-5193-refined-the cloud provider-volatility-policy-guard-no-volumes
description: Task 5193 (Jengo Cloud Workspace, board 31) asks for one API-driven container host before Kubernetes/Helm. Refinement facts - the cloud provider repriced twice in 2026, the provisioner policy guard forbids volumes, the app server is a QEMU VM with Docker stopped, and Azure's retail price API shows 0.0 for tiered meters.
metadata:
  type: project
---

# Container host selection (task 5193): what refinement found

Task 5193 was refined on 2026-10-09 from a one-paragraph backlog note into a decision report
plus a small non-production pilot (value 8, effort 5, risk 15, intent_confidence 78).
The facts below shape whoever implements it.

## Facts that are easy to get wrong
- **the cloud provider prices are not stable in 2026.** Third-party sources report a portfolio-wide
  increase on 1 April and a second one on 15 June (AMD shared lines roughly doubled), plus the
  old CPX/CX type names regenerated (see [[jengo-cloud-workspace-the cloud provider-us-region-generation-deprecation-3723]]).
  Any number in a blog post, an old note or this file is a hint, not a quote: pull
  `/v1/server_types` and `/v1/datacenters` live. The cheapest CX/CAX lines were also reported
  hard to order in September 2026.
- **The provisioner policy guard blocks a Compose-with-volumes pilot.** The provisioning
  project's policy guard forbids volumes, load balancers and floating IPs, allowlists old
  server types and caps active servers (the cap was raised once by explicit override). A pilot
  on that project needs an `approvedBy` override or a separate the cloud provider project; local disk on
  the VPS avoids the volume ban but should be said out loud in the cost envelope.
- **The current app server cannot cheaply host Linux containers.** It is a Windows Server VM
  without a running container runtime. Nested virtualisation is unverified, so "just run
  Docker here" is an assumption to test, not a fallback to rely on.
- **Azure Retail Prices API returns 0.0 for tiered meters.** Querying
  `prices.azure.com/api/retail/prices` for Container Apps in westeurope shows Standard vCPU/memory
  active and idle at `0.0` (the free-grant tier), so the real per-second rate sits in a later
  `tierMinimumUnits` row. Filter on tier or the numbers look free. The pricing web page renders
  `$-` placeholders to a scraper for the same reason.
- **Scaleway docs disagree with themselves** on the Serverless Containers memory rate
  (EUR 0.000001 vs 0.000002 per GB-s between the FAQ and the pricing page). Confirm in the console.

## Process notes
- The task arrived with value 8 / effort 3 / intent_confidence 95 already set at creation; the
  refinement overwrote effort and confidence from its own judgment (see the task comment).
- A status PUT was still needed: description+name+value+effort+risk+intent_confidence in one PUT
  left status at `backlog` (consistent with
  `jengowork-refined-auto-advance-blocked-by-extra-score-field-3054`).
