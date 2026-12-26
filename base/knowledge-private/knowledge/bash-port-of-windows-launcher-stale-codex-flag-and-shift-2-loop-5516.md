# Bash port of a Windows launcher: the stale Codex flag, the `shift 2` loop, and the comment gate (task 5516, jengo PR #12)

Review of `owner/jengo` PR #12 (macOS/Linux `install.sh` + `jengo.sh.template`). Merged 79a0fd4 on main after two fixes pushed by the reviewer.

## 1. A port must be derived from the CURRENT template on main, not from the design history
- `jengo.bat.template` on main maps `--unsafe` for Codex to `--sandbox workspace-write --ask-for-approval on-request`. PR #4 (OSR-13, merged 2026-10-10) changed it because Codex CLI 0.153.4 answers `unexpected argument '--full-auto'`.
- The bash port was written afterwards but copied the OLD mapping (`--full-auto`) plus the old doc sentence. The task text said "same Codex safety choice", and the reviewer was told to check it; a diff of the two templates found it in a minute.
- Verified on the real binary on the orchestration host: `codex --full-auto --version` fails, `codex --sandbox workspace-write --ask-for-approval on-request -m x --version` prints the version. Flag acceptance can be tested without a model session by adding `--version`.
- Rule for reviews of "port X to platform Y": diff the new file against the current X (not against the PR description), and for any CLI flag the port passes through, run it against the real CLI once.

## 2. `shift 2` without `set -e` loops forever
- `while [ $# -gt 0 ]; do case "$1" in --opt) VAL="${2:-}"; shift 2 ;; ...` : when `--opt` is the LAST argument, `shift 2` fails WITHOUT shifting (bash) and `$#` stays 1, so the loop spins at 100% CPU with no output. `${2:-}` hides the missing value so nothing else catches it.
- Reproduce: `timeout 5 bash install.sh --non-interactive --install-dir` returned 124. Fix: test `[ $# -ge 2 ]` before the shift and fail with a message. install.ps1 and jengo.bat are immune (PowerShell binding error, `shift` twice is harmless in cmd).

## 3. Parity proof for installer ports
Run both installers with identical inputs into two scratch dirs and `diff -r` (CRLF stripped). The sh instance had exactly one extra file (jengo.sh); every other difference was the known PowerShell 5.1 mojibake in the .ps1 output (task 5200), the bash output being correct UTF-8. This is stronger evidence than reading the two scripts side by side.

## 4. Side finding: JengoWork comment gate response shape
`PUT /task/{id}` with `status=testing` (plus scores) answered HTTP 200 with body `{"gate":"comment","missing":["comment"]}` and NO `err` key, status unchanged, scores not stored. Fix: post the plain-language comment first, then repeat the same PUT. Read `.status.status` off the PUT response before trusting the move.

## 5. Gates the PR template lists but the implementer skipped
`license-inventory.py --check` failed on the PR (INVENTORY.md lists install-hint files; the new template added one row). `--write` regenerated one line. The PR comment said privacy-scan and check-docs were run but never named the inventory check. Run all three listed in `.github/PULL_REQUEST_TEMPLATE.md`.

Related: [[taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43]] (plain ASCII in comment bodies).
