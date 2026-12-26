---
title: A predecessor task's 'testing' status can come from a generic automated health-check comment, not real completion of its own human-only steps
source: JengoWork task 2988 (blocked on 2987), board 31 (Jengo Cloud Workspace)
type: pattern
date_integrated: 2026-09-19
tags: [needs-input, blocked, human-only-task, upstream-dependency, ground-truth-verification, orchestration-host]
relevance_to_jengo: extends codex-remote-desktop-pairing-host-is-self-2987.md — don't trust a predecessor's terminal-looking status without checking what actually produced it
---

# Predecessor 'testing' status was a generic health-check, not proof its human-only step happened

## Core Claims
1. Task 2988 ("Codex Remote: reboot-gedrag testen + autostart via watchdog") was correctly
   `blocked` on predecessor #2987 (human-only Codex Remote desktop-app install + phone
   pairing, see [[codex-remote-desktop-pairing-host-is-self-2987]]). A 2026-09-10 bulk
   triage pass (comment 9622) and a 2026-09-16 unblock pass (comment 13788) both read
   #2987's status field (`testing`) at face value and moved 2988 to `todo` — without
   checking what had actually produced that status.
2. #2987's `testing` status traced back to a single automated comment ("🔍 Automatische
   test (cloud workspace): app is live en reageert correct — Jengo Cloud Workspace: live
   op dev-VPS") posted the same timestamp as the status change. That comment is a generic
   jengo-cloud-workspace **portal** health probe (is the portal reachable), completely
   unrelated to whether the ChatGPT/Codex desktop app was ever installed, logged in, or
   phone-paired on that host. It reads exactly like task-specific confirmation but isn't.
3. Ground truth (this session ran on the exact same host (the dev server),
   per [[dev-server-ip-is-localhost]]) found zero evidence of the app: no
   process, no Program Files/registry-uninstall entry, no Start Menu shortcut, no
   `jengo-codex` Windows user (the isolated account #2987's own plan proposed). The
   human-only steps were never done — #2987 was not actually complete.

## Key Concepts
- **Status-field trust vs. status-origin check**: `status.status == testing` answers "is
  this terminal-looking", not "was the actual Done-when criterion met". For a predecessor
  whose Done-when is a human action (not a PR/merge event), the status can be set by an
  unrelated automated process commenting at the wrong task, or by a triage pass that reads
  the label without reading what set it. Always open the comment whose `date` matches
  `date_updated` and check whether its content actually addresses THIS task's own
  Done-when — not just that some comment exists near the status change.
- This is a variant of PREDECESSOR-NOW-MERGED RE-DIAGNOSIS (in the TODO-dispatch prompt):
  that pattern warns against assuming "unblocked" means "untouched"; this one warns
  against assuming a predecessor's terminal status was earned by real completion at all,
  specifically on human-only tasks with no PR/merge event to verify against.

## Implications for Jengo
- On any task blocked on a predecessor whose Done-when is a human action (login, physical
  pairing, manual sign-off), re-verify the predecessor's actual completion via ground truth
  (host inspection, live check) before trusting its status field — even a `testing`/`done`
  label — whenever the blocking task's own Done-when structurally requires that human step
  to have happened (nothing to reboot-test without a paired session).
- Corrected #2987 back to `needs input` with the ground-truth finding, and re-blocked 2988,
  rather than leaving the stale `testing` label to mislead the next triage pass again.

## Connections to Existing Knowledge
- [[codex-remote-desktop-pairing-host-is-self-2987]] — the original human-only diagnosis.
- [[dev-server-ip-is-localhost]] — this orchestration host is host-01 itself.
- TODO-dispatch prompt's PREDECESSOR-NOW-MERGED RE-DIAGNOSIS and UPSTREAM-DEPENDENCY
  SHORT-CIRCUIT sections — same family of check, generalized to non-code predecessors.

## Actionable Takeaways
- Before trusting a predecessor's `testing`/`done` status as grounds to unblock a
  dependent task, open the comment that actually set it and confirm its content addresses
  the predecessor's own Done-when — a generic automated status-probe comment landing at
  the same timestamp is not evidence.
- For human-only predecessors specifically, ground-truth verification (host inspection,
  live API check) is cheap and decisive — prefer it over re-reading prose.
