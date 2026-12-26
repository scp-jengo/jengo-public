---
title: Reviewing an infra installer PR by re-running its own -DryRun claim, plus a Bash-tool heredoc gotcha writing Windows-path JSON
source: task 1483 (jengo-cloud-workspace, JengoWork board 31), PR #16
type: pattern
date_integrated: 2026-09-05
tags: [review, installer-scripts, powershell, bash-tool, json, verification]
relevance_to_jengo: reusable technique for reviewing any PowerShell/shell installer PR on a shared orchestration host, plus a concrete tooling trap that silently corrupts JSON config written via the Bash tool
---

# Reviewing an installer-script PR safely on a shared host, and a Bash-tool JSON-escaping trap

## Core Claims

1. A PowerShell installer script's own claimed `-DryRun` / `-DryRun -Uninstall` /
   "0 parser errors" verification can be independently re-checked on a shared
   orchestration host with zero risk, by cloning the PR's branch to a throwaway
   directory and pointing `-ConfigFile` at a scratch config with a fake
   `portalDir`/`serviceUser`/ports and no `iisSitePath` — this exercises the real
   script's real branching logic without ever touching the host's real service
   accounts, scheduled tasks, or IIS config.
2. Writing a JSON file via the Bash tool's `cat << 'EOF' ... EOF` heredoc silently
   collapses `\\` (escaped backslash, needed for a literal backslash inside a JSON
   string) down to a single `\`, corrupting any Windows path in the JSON (e.g.
   `"C:\\jengo-portal"` becomes `"C:\jengo-portal"`, which `ConvertFrom-Json`/
   `JSON.parse` reject as an invalid escape sequence such as `\j`). This is a
   `'EOF'`-quoted heredoc, which should disable all shell interpolation — the
   collapse happens somewhere in the Bash-tool's own command transport, not in
   bash itself.
3. When a task's own explicit "done when" names a verification step no session
   can perform in this environment (e.g. "tested on a clean Windows VM" with no
   Hyper-V/VM tooling actually usable on this host), and the implementer already
   disclosed that gap honestly in both the PR and the docs it ships, the correct
   review verdict is to independently re-verify everything that CAN be checked,
   then APPROVE-and-merge (or confirm-already-merged) while naming the remaining
   gap as a named, human/infra-owned follow-up — not to block the task in review
   waiting for infra nobody in this session can provision. This is the same
   HUMAN-GATED-TAIL shape already documented for credential rotation/prod
   deploys, just with "provision a fresh VM" as the irreversible/resource-heavy
   remainder instead.

## Key Concepts

- **Throwaway-clone DryRun re-verification**: `git clone` the PR's branch (or repo
  HEAD) via a token-authenticated URL into `/tmp/<scratch>/repo`, write a scratch
  `installer-config.json` with fake identifiers, run `powershell -File
  install-mode1.ps1 -DryRun` (and `-DryRun -Uninstall`), then confirm the claimed
  `portalDir` was never actually created on disk. Zero side effects, full
  confidence the plan-generation logic matches the PR's own narrative.
- **Bash-tool heredoc backslash collapse**: use forward slashes (`C:/jengo-portal`)
  in any JSON written via a Bash heredoc when the consumer (PowerShell, Node,
  Python) accepts them — nearly all path APIs on Windows do — instead of fighting
  the escaping. If a literal backslash is unavoidable, write the file with the
  `Write` tool instead (verified NOT to have this problem — a plain `Write` call
  with `\\` in the content produces a real single literal `\` in the file, correct
  JSON).

## Architecture / Mechanism

The installer script (`installer/install-mode1.ps1` in jengo-cloud-workspace) wraps
every state-mutating step in an `Act($desc, [scriptblock]$action)` helper that, under
`-DryRun`, only calls `Plan($desc)` and never invokes the action block at all — so
DryRun is a true no-op, not a "log what I would have done, then do it anyway" trap.
Re-running it against a scratch config is a legitimate, repeatable substitute for
trusting the implementer's own DryRun log paste.

## Implications for Jengo

- For ANY future review task whose PR is a shell/PowerShell/Python installer or
  provisioning script for a **shared** or **production-adjacent** host: default to
  this throwaway-clone-plus-scratch-config technique before accepting the
  implementer's own DryRun/parse claims as sufficient review evidence — it costs a
  few minutes and closes a real gap the CHANGES-REQUESTED/APPROVED checklist
  otherwise has no mechanical check for (a plausible-looking script that silently
  fails to parse, or whose DryRun path diverges from its real-run path).
- Never write Windows-path-containing JSON through a Bash `cat <<EOF` heredoc with
  `\\` escaping and trust it landed correctly — always `Read` the file back (or use
  forward slashes) before feeding it to a JSON parser.

## Connections to Existing Knowledge

- Same shape as [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] (this
  repo's PRs bundle sibling tasks and land on `feature/foundation` before a manual
  sync to `develop` — confirmed again here: PR #16 → `feature/foundation` → PR #19
  → `develop`, all same-day).
- Sibling to the HUMAN-GATED-TAIL carve-out already documented in the review
  protocol for credential rotation / prod deploys — this is the same pattern with
  "provision and run against a fresh VM" as the irreversible/resource-heavy tail.

## Actionable Takeaways

- Add the throwaway-clone-DryRun-reverify technique to the installer-script review
  playbook alongside the existing headless-verification patterns.
- Always sanity-check any Bash-heredoc-written JSON/config file for Windows paths
  before trusting it — `Read` it back once, cheaply, rather than assuming a quoted
  heredoc is a safe literal pass-through.
