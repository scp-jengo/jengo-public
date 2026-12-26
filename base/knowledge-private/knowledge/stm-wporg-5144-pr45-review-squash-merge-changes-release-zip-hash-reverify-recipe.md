---
title: STM 5144 review - a squash merge changes the "reproducible" release ZIP hash; independent re-verification recipe for scanner/tooling PRs
source: task 5144 review session run-9864306fbafd (owner/simple-translation-manager PR #45, merged c343dbf)
type: discovery
date_integrated: 2026-10-13
tags: [simple-translation-manager, plugin-check, release-zip, reproducible-build, squash-merge, review]
relevance_to_jengo: Any evidence that quotes an artifact hash (scan, signature, release record) goes stale the moment the PR is squash-merged; the review has to re-state which hash is authoritative.
---

# What happened

PR #45 (task 5144) built the release ZIP of STM from the commit tree with `git archive --mtime=<last commit that touched a shipped path>` so that docs/test-only commits do not change the bytes. The evidence (`docs/wporg/final-08564871/`, `SUBMISSION-GATE.md`) quotes the hash of the ZIP built from the PR branch: `08564871...`.

After the squash merge, master (c343dbf) builds ZIP `51b4acae...`. Every one of the 56 entries has byte-identical content (checked by hashing each entry); only the entry timestamps differ, because the squash commit is the newest commit that touches shipped paths. The tree of master equals the tree of the PR head.

# Rule

- A fixed-mtime `git archive` is stable across commits that do not touch shipped paths, NOT across a squash merge of the commit that last touched them. The merge commit's own date becomes the entry mtime.
- So evidence that names a ZIP hash is valid for the pre-merge branch and must be re-stated after merge: rebuild from master, compare the entries by content (`zipfile` + sha256 per entry), and re-run the scan on the new hash. For STM this is one command: `php bin/release-check.php --commit=origin/master` (about 4 minutes; scan 0/0 and lifecycle 280/280 on master c343dbf).
- Compare ZIPs by entry content, not by file hash, before claiming "same release".
- A cheaper design would pin the mtime to a constant (for example the `--published` date) so the hash survives merges; not done in PR #45, a possible follow-up.

# Independent re-verification recipe for a scanner/tooling PR (used in this review)

1. Read the task thread, then fresh worktree detached at the PR head (never the implementer's worktree).
2. Build the ZIP from the head commit with the PR's own tool and compare the hash with the evidence (same hash proves the evidence matches the commit).
3. Run the one-command check yourself (`bin/release-check.php`), not just read the saved report: scan complete, canary verified, installed files identical to the ZIP, lifecycle all passed.
4. Audit suppressions mechanically (count, sniff named, reason present, no `ignoreFile`, no ruleset exclusion) and read the code behind the security-relevant ones (SQL fragments built from `prepare()` output, nonce, output escaping).
5. Run phpunit, jest, the project phpcs ruleset and `php -l`.
6. For an importer into the task board: dry-run against the live scratch board (read only): clean scan -> Review candidates, saved baseline -> groups/`--max-new`.
7. After the merge: rebuild from master and rescan (see above).

# Side findings

- `owner/simple-translation-manager` DOES have a `develop` branch now (stale, one orphan Pods commit from PR #40); master is still the trunk and the owner merges there (PR #42, #44). The older note "no develop branch" is outdated; the BASE-BRANCH GATE must not be applied mechanically here: retargeting to develop would pull the unreviewed Pods commit into the scanned ZIP.
- A JengoWork status PUT can be refused by the comment gate with a body `{"gate":"comment","missing":["comment"]}` (no `err` key, no `status`): post the verdict comment first, then PUT status + scores.
- The vault PAT is the working merge route for owner repos (admin+push); run `gh pr merge --match-head-commit <sha>` from a non-git directory.

Related: [[stm-wporg-plugin-check-5144-resume-adopt-evidence-and-four-traps]], [[branch-reconciliation-scan-false-positive-squash-merge-3172]], [[comment-gate-lane-to-lane-persisted-anchor-gap-750-pr147]].
