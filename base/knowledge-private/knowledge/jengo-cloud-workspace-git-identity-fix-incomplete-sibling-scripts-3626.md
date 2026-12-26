---
name: jengo-cloud-workspace-git-identity-fix-incomplete-sibling-scripts-3626
description: Reviewing merged PR #80 (task 3626, git-identity fix for provisioner.js) found the identical unfixed bug in two sibling shell scripts (pool-adduser.sh, setup-node.sh) via a repo-wide grep — fixed in follow-up PR #81
metadata:
  type: project
---

Task 3626 (jengo-cloud-workspace, board 31) is the E2E acceptance task for the
new core+starter basis. Its own PR #80 (merged before review) fixed a real
live bug found during the E2E: `portal/provisioner.js`'s workspace git-init
did `git init -b main && git -c user.name=X -c user.email=Y add -A && git -c
... commit` — the `-c` override only applies to that ONE invocation, so any
LATER commit in `workspace/` without an explicit `-c` (an agent's own
wrap-up-commit ritual, per CLAUDE.md/AGENTS.md) fails with "please tell me
who you are". PR #80 fixed both `provisioner.js` call sites (core-layout and
legacy-template tiers) by switching to a persistent `git config
user.name/user.email` right after `git init`, with a regression test that
isolates `HOME`/`USERPROFILE`+`GIT_CONFIG_NOSYSTEM=1` so it can't pass
against the old broken code by accident.

## What review found: the exact same anti-pattern in two untouched files

A repo-wide grep for the fixed pattern (`git -c user.name`) after reading
PR #80's diff surfaced two more, unfixed call sites:
- `image/pool-adduser.sh:82-83` — pool-node customer onboarding (root script)
- `image/setup-node.sh:219-220` — dedicated-node first-boot cloud-init payload

Both had the identical one-shot `-c user.name=ws -c user.email=ws@local`
sequence. This is the same failure class documented generically as the
"SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG CHECK" in the review protocol: a bug
fixed in one implementation of a shared behavior (Windows admin-provisioner
git-init) recurring verbatim in sibling implementations of the SAME behavior
(Linux pool-node and dedicated-node git-init) that the fixing PR never
touched, because its own scope (Windows E2E test) never exercised those
paths.

## Verification without a live Linux node

Neither script has any test harness in the repo (`portal/package.json`'s
`npm test` only covers `portal/`). Verified the bug class AND the fix live
anyway, since git's identity-resolution behavior is OS-agnostic: reproduced
the exact `-c`-only sequence in a throwaway repo with `HOME`/`GIT_CONFIG_
NOSYSTEM` isolated from this host's own global git identity — second commit
failed with "please tell me who you are", confirming the bug — then
confirmed the persistent-`git config` sequence's second commit succeeds.
`bash -n` on both edited scripts, plus the unrelated `portal npm test`
(121/121, no regression since these files aren't Node-covered).

## Fix + follow-up PR

Applied the identical persistent-`git config` pattern to both scripts,
opened PR #81 off `develop`, merged it (mechanical mirror of an
already-proven fix, low risk, no CI in this repo — see
[[jengo-cloud-workspace-no-ci-pipeline-yet-3524]]). Task 3626 itself moved to
`testing` referencing both PR #80 and #81 in one consolidating comment,
with review_confidence reflecting that the live E2E claims (both engines,
knowledge retention) are self-reported by the implementing session and not
independently re-run by this review pass — the code-level claims (PR #80's
diff, PR #81's fix) WERE independently verified.

## Reusable takeaway

When reviewing a PR whose own fix targets one implementation of a
cross-platform/cross-tier behavior (a Windows admin path vs. Linux
pool/node paths doing conceptually the same git-init), grep the WHOLE repo
for the exact broken pattern before trusting the fix is complete — the fix
author's own session scope (which engine/OS they were actually testing)
is not evidence the other implementations were checked. This generalizes
the existing SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG / TWIN-ENTITY-EDITOR-
ASYMMETRIC-FIX pattern family to shell-script/infra-provisioning code, not
just application controllers.
