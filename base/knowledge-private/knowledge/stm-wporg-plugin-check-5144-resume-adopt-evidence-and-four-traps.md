---
title: STM WordPress.org readiness (task 5144) - adopting a killed session, what the scan proves, four traps
source: JengoWork task 5144 (board 47), PR owner/simple-translation-manager #45, session 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [wordpress, plugin-check, stm, release-gate, orchestration, php-parser, jengowork-api]
relevance_to_jengo: a reusable official Plugin Check scanner and one-command release check now exist; the adoption pattern and the traps below apply to any large PR resumed after a killed session
---

# STM WordPress.org readiness (5144): adopt, verify, scope

## Core Claims

1. The official WordPress Plugin Check (static + runtime) runs on this host in a throwaway WordPress with its own MariaDB (`php tools/wp-plugin-check/scan.php check <zip> --reports-dir=DIR`). STM 1.3.2 release ZIP `08564871...46f3` scans 0 errors / 0 warnings, runtime checks proven by a canary, installed files byte-identical to the ZIP. A rescan on a ZIP rebuilt at the final HEAD gave the same hash and result.
2. `php bin/release-check.php` is the single entry point for PR checks, release checks and the future Jengo action: build ZIP of a commit, `check` that ZIP, `lifecycle` (install/update/uninstall/REST) on the same ZIP; exit 0 only if all pass and the hashes agree. A skipped lifecycle step is never "ok".
3. "Clean" here means: no global suppression, 184 per-statement `phpcs:ignore`/`disable` comments each with a written reason. It is not an approval by the WordPress.org team; the human gate is `docs/wporg/SUBMISSION-GATE.md`.
4. Phase C (dashboard action in jengo-agi) is deliberately a follow-up: task 5497 on board 1.

## The four traps

1. **A killed session leaves its best work uncommitted and unreported.** The previous run worked ~6 hours, pushed code commits, but its final scan evidence, gate doc and a test were untracked and no ClickUp comment existed after the first two. Adoption order that worked: mtime + repeated `git status --short` over several minutes (a live session keeps changing files; 3 checks with nothing new = dead) -> run the full test suite -> commit and push the evidence immediately -> only then verify independently. Evidence can be committed after the scan because commits that touch only docs/tests/tools/bin do not change the shipped ZIP bytes (the release builder is an allowlist with entry times fixed to the last commit touching a shipped path); rebuild the ZIP at the final HEAD and compare the hash.
2. **The same task can compete with itself across repos.** An earlier run of 5144 (run-84266b5ba2fa) had pushed a Python scanner to `<github-org>/jengo-components` (branch `feature/5144-wp-plugin-check-scanner`, no PR) while a later run built the PHP one in STM. Step 0's per-repo PR search cannot see this; `ls /c/projects | grep <taskId>` for sibling worktree folders does. Pick the one with the evidence (PHP) and flag the other for closing; do not keep two.
3. **PHP-Parser's `createForVersion('7.4')` is lenient.** It still parses nullsafe `?->`, union types, constructor promotion and named arguments; only `match` was rejected in a probe. It is not a PHP 7.4 syntax gate. Use an AST visitor that lists PHP 8+ nodes (`bin/php-floor.php`), with a planted example of each feature as a positive control. The control caught a real bug: `static` as a return type is a `Name` node, not an `Identifier`. And `throw` as a plain statement is `Stmt\Expression(Throw_)` in PhpParser 5, so only a `Throw_` outside a statement is a PHP 8 throw expression.
4. **The JengoWork importer meets real boards.** Status sets differ per board: scratch board 90 has no `backlog`, so the default intake status fails with HTTP 400 "status 'backlog' does not exist on this list" (the importer stops cleanly; pass `--status=draft`). `--max-new` defers groups, and the next identical run creates the remainder, which looks like duplicates but is not (5 unchanged + 3 new). The saved real baseline (492 findings) is 145 root-cause groups plus suppression problems: never import it into the live STM board, its findings are fixed; prove the wire behaviour with a small synthetic report on a scratch board (create, identical re-import = 0 writes, vanished = one Review-candidate comment, repeat = none).

## Where things are

- Evidence: `docs/wporg/final-08564871/` (report.json, raw output, lifecycle.md), baseline `docs/wporg/baseline-9c1f4a49/`.
- Tool docs: `tools/wp-plugin-check/README.md`; PHP floor: `bin/php-floor.php`; supported versions table in the gate doc (only WP 7.1.3 / PHP 8.5.6 were run; PHP 7.4 and WP 6.0 are static evidence only).
- Related: [[plugin-check-runs-locally-in-throwaway-mariadb-wordpress-sandbox]] (memory), `knowledge/worktree-pending-diff-prior-session.md`, `knowledge/multi-repo-task-requires-filesystem-wide-worktree-fanout.md`.

## Actionable Takeaways

- Before trusting "abandoned", check the other repos' `*-<taskId>` worktrees and branches, not just the task's own repo.
- After adopting dead work, commit the evidence first, verify second.
- Never use a parser's target-version flag as a compatibility proof without a positive control.
