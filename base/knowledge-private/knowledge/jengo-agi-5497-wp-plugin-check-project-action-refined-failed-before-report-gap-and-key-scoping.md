---
title: Jengo AGI "Check WordPress plugin" project action (task 5497) - what the status command cannot show, where the key may go, who decides the duplicate branch
source: JengoWork task 5497 (board 1), parent 5144 (board 47), STM PR owner/simple-translation-manager #45, refinement session 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [jengo-agi, wordpress, plugin-check, stm, project-actions, process-management, secrets, refinement]
relevance_to_jengo: any dashboard button that launches a long local job and then shows a result read from files has the same blind spot; the key-scoping rule applies to every scanner that runs third-party code in a sandbox
---

# Check WordPress plugin action (5497): refined spec and the three non-obvious findings

## Core Claims

1. **A status view built on result files cannot show a run that died before writing one.** `scan.php status <slug> --reports-dir=DIR` reads `<reports-dir>/<slug>/<scan time>-<zip prefix>/report.json`. `bin/release-check.php` exits 2 with only stderr when the ZIP build or an early step fails (no PHP 8.5, no MariaDB, git error), so no report exists and `status` keeps printing the previous clean scan. The launching layer (the jengo-agi action) must record its own run (started, finished, exit code, stderr tail) and the UI must show a newer failed run over an older clean scan. Spec: Done-when item "last run's exit code and reason".
2. **Give the Jengo Work key only to the short read-only call.** `tools/wp-plugin-check/src/Proc.php::mergeEnv()` hands the complete parent environment to every child, including the sandbox WordPress that activates and runs the scanned plugin's own code. A key in the environment of `release-check.php` / `scan.php check` is therefore readable by plugin code. The action runs the scan WITHOUT `--board` and key (a dry-run import adds little over the delta and the linked tasks), and sets `JENGOWORK_API_KEY` (from `JengoWork:ApiKey`) only on the `status --board=<id>` child. For STM (own code) the exposure is theoretical; for "any plugin" it is real.
3. **A free-text "command to run" in project config is remote command execution.** Anyone who can edit the project configuration could run anything on the host. Spec: a plugin slug plus a script path that must resolve inside `LocalFolderPath` (default `bin/release-check.php`), started through `php` with an argument list, no shell. Reuse `LocalFolderPath` and `JengoWorkListId`; the live STM project (ListId 901216036563, "Translation Manager WP plugin") already has board 47 but no checkout path, and the git `project-configuration.json` is only a seed.
4. **Detached job rules:** lock file with PID and start time in the reports dir (survives a jengo-agi restart or self-deploy), a timeout (scan about 2 min, full release check about 5), kill the process TREE of the recorded PID because the scan's private MariaDB is a grandchild, never kill by process name (other MariaDB instances run on the host). Pattern to copy: `Services/IamDeployService.cs` (per-project in-progress guard, `RegisterExternalAgentAsync` live log).
5. **The duplicate Python scanner branch is the owner's call, not the implementer's.** `<github-org>/jengo-components` branch `feature/5144-wp-plugin-check-scanner` (commit 6b77415, one commit, no PR) is an earlier scanner. The 5144 session had already recorded "the owner decides whether to close it". The first draft of the 5497 description said "deleted once a diff shows the PHP tool covers it"; fixed afterwards with an additive decision-proposal comment (A delete, recommended / B move the PHP tool into jengo-components), because the task was already `refined` and a description PUT after that is the guarded full-replace.
6. **The ZIP hash is reproducible per commit**, so it is a usable machine check: the ZIP is built by `git archive` with entry times fixed to the last commit touching a shipped path; `--published` only lands in the release record. STM 1.3.2 = `0856487161318e89a63c6152410861d18abd0f47b2cf4f0897fd68d2b89846f3`.

## Host facts (this orchestration host)

PHP 8.5.6 at `C:\Tools\php85\php.exe`, MariaDB 12.3 at `C:\Program Files\MariaDB 12.3\bin`, `WPC_MARIADB_BIN` unset. A service-started jengo-agi may not see the interactive PATH, so both paths must be configurable (`--php=`, `--mariadb-bin=`).

## Predecessor state at refinement time

STM PR #45 (task 5144) open, not draft, mergeable, base master. `tools/wp-plugin-check` and `bin/release-check.php` exist only on the PR branch `feature/5144-wporg-plugin-check` (head 8f5e9f1). Task 5144 itself still lists phase C in its Done-when; 5497 replaces it. The action can be built and unit-tested against a fake script; the live check needs PR #45 merged and a jengo-agi deploy (never deploy without the owner's permission).

## Process lesson (single observation, not yet a rule)

My first knowledge search used a broad alternation pattern with `head_limit 30`; it returned 30 generic "plugin-check" hits and cut off the parent's own session note, which also sat in the memory directory (`stm-wporg-5144-pr45-ready-zip-08564871-clean-scan-c-followup-5497.md`). I found it only at wrap-up. For a follow-up task created by an earlier agent session, search by the parent task ID in FILE NAMES first (`ls knowledge | grep <id>` and the memory dir), because session conclusions such as "the owner decides" live there and not always in the parent's live comment thread.

## Connections

- [[stm-wporg-plugin-check-5144-resume-adopt-evidence-and-four-traps]] (the scanner, the evidence, the traps)
- [[plugin-check-runs-locally-in-throwaway-mariadb-wordpress-sandbox]]
- Refinement skill: Named-predecessor-ID check (fetch the parent live) is necessary but did not surface the "the owner decides" note; the memory/knowledge file name search did.
- jengo-agi pattern note: isolated harness instead of booting a second copy (see CLAUDE.md testing-tools list) applies to verifying this action before deploy.

## Actionable Takeaways

- Implementer: start with the `status`/run-record service and its four unit tests against a fake script; wire the UI last.
- Reviewer: check the key is absent from the scan child's environment and from every command line and log; check that a failed-before-report run renders red even when an older clean scan exists.
- the owner: answer A or B on the Python branch (comment on 5497).
