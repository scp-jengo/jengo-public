# OSR-04 (task 4929): privacy gates - history scan fails on main, semantic ledger never attests

Repo owner/jengo, PR #10, worktree <jengo-root>-dist-4929 (resumed a stale uncommitted WIP, last write 5 h old,
after three identical status checks; the scanner and semantic-review.py were already coherent, docs/test/commit were missing).

## What matters
- A clean working-tree scan proves nothing about history. `privacy-scan.py --history` (all refs) on the OSR repo FAILS:
  17 blockers / 9 review items. The baseline's FIRST commit carries the maintainers' drive paths, so publication needs a
  clean-tree repository or a history rewrite (OSR-16), not just a tree fix. Open PR branches add test credentials and paths.
- Uncertain is never public, enforced by construction: link hosts not in privacy-allowed-hosts.txt are `review` severity
  (scan fails); a file is reviewed only while a ledger entry matches its CURRENT content hash; --record needs --attest and
  refuses a file the scanner still flags; --release needs a human reviewer. The ledger stays EMPTY until a person reads
  files: an agent must not attest 125 files it did not read.
- Planted test values must be assembled from parts, or the scanner flags its own test file. A generic-assignment rule needs
  16+ chars, so a 15-char planted secret silently passes (cost one test iteration).
- Generated reports that quote findings (CLEAN_ENV_RESULTS.md) must mask the very pattern the gate scans for, or the
  gate fails on its own evidence.

Related: [[osr-08-4933-installer-git-isolation-resume-of-dead-run-and-lane-transition-todo-busy-review]],
[[osr-03-4928-review-<github-org>-jengo-name-is-taken-transfer-not-trivial-verify-deliverable-on-github]].
