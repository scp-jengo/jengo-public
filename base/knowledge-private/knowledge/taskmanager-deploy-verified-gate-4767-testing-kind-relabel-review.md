---
name: taskmanager-deploy-verified-gate-4767-testing-kind-relabel-review
description: Review of TaskManager PR #255 (4767 deploy-verified gate) 2026-10-02 - CHANGES REQUESTED, review_confidence 40; agent relabels testing lane / any lane to testing kind and skips the gate
metadata:
  type: feedback
---

Gate keyed on lane KINDS: `CheckMoveAsync` fires only when target kind = testing and source kind != testing.
PR extended `CheckLaneKindWrite` to protect `deployment` (+ deployment-lane delete, admin-only version URL) but
`testing` is no longer HumanOnly, so agents can PUT a lane's kind freely. Live probes (copy of the PR's own test
class renamed, 2 extra Facts, stale version endpoint): testing lane -> kind none then deployment -> testing = 200;
review lane -> kind testing then review -> testing = 200. Same class as the 4677 lane-config bypass
([[taskmanager-refinement-graph-lane-config-guard-and-duplicate-lane-shadow-4677]]).

Non-blocking: jengo-agi sends approvals to `deployment` whenever the lane exists, but the sweep only covers
boards with a VersionUrl -> lane without URL strands tasks. jengo-agi half (#244) otherwise fine.
Next reviewer: check testing-kind relabel is 403 for agents and stale-version move stays 422.
