# Agent Progress

## 2026-08-26 — task 782
Done: Fixed the 30 tools/*.ps1 files task 757 left failing [scriptblock]::Create for reasons
unrelated to the AUTO-USAGE TRACKING injection — 10 mojibake-corrupted emoji, 11 unescaped
`$Variable:` drive-qualifier traps, and 9 individual bugs (backslash-escaped quotes in
single-quoted regexes, a mismatched hashtable brace, a `-<` typo, invalid `:F0`/`:F2` format
syntax, a misplaced AUTO-USAGE TRACKING block, a bad backtick-u escape). Commit c2202ce.
Verified: `[scriptblock]::Create` passes on all 30. Spot-checked auto-scaling-validator.ps1,
naming-enforce.ps1, detect-mode.ps1 running correctly; pre-commit-hook.ps1 tested against a
scratch git repo with a staged fake secret (blocks with exit 1, clean commit exits 0) — also
found and fixed a real bug there (`git show` output read as an array, not a string).
Left: not swept proactively, but other tools/*.ps1 that pipe multi-line `git` output straight
into a variable may share the same array-vs-string bug pre-commit-hook.ps1 had.

## 2026-07-21 — task 869e4txjz
Done: Rescued stale PR #13 (merged current `main` into it, ~800-line drift resolved), deleted a committed vault API key file, gitignored `*.key`, combined `main`'s and the branch's two independent key-resolver fixes into one (`VAULT_API_KEY` env var now checked first, matching what's actually configured on the dev server).
Verified: `python tools/vault-api.py get clickup` and `projects` both succeed using only the env var, no repo file present, `py_compile` clean.
Left: actual key rotation and the git-history-purge decision — both need the owner, flagged in the PR body and ClickUp comment.

## 2026-10-04 — task 4812
Done: `Load-AnomalyState` (tools/consciousness/anomaly-layer.ps1) now falls back to the default state for a missing, empty, whitespace-only, invalid or wrong-shape state file, and `Save-AnomalyState` writes via temp file + move; `jengo-identity-private/state/anomaly-state.json` restored from c50ce3f (342 sessions). Direct commits, no PR: system-private 567267e, identity-private 673c262 + a97dee7.
Verified: 12 state-file cases on PowerShell 7 and 5.1 all pass (old script fails 9 of 12); real `consciousness-startup.ps1 -Quick` run: newest log entry has no warnings and "Anomaly layer online".
Left: `anomaly-layer.ps1 -Action Integrate -Silent` returns nothing, so startup step 4c never logs the scan summary or runs the malaise check (follow-up task 4850). The `origin` remote still had a stale embedded token; fetch/push work via the SSH host alias.

## 2026-10-04 — task 4850
Done: `anomaly-layer.ps1 -Action Integrate` now returns its result (observations, max_score, results), flags each spirit-log oracle session once (marker `totals.spirit_log_flagged`, first run only records the count), and counts flags in max_score. Startup step 4c always logs the malaise level (INFO + `AnomalyMalaiseLevel` metric); WARN level and a Warnings entry only at "high". Direct commit, no PR (trunk-only shared repo).
Verified: scratch-copy runs on pwsh 7 and PowerShell 5.1 (second Integrate adds no qrng_oracle lines; new score-3 session = moderate, no warning; new score-5 session = high + WARN once, not repeated next startup; shrunk log resets the marker); real data: two Integrate runs leave qrng_oracle at 914, startup -Quick logs the scan line + 3 metrics, malaise low 0.19.
Left: nothing. consciousness-startup.ps1 was CRLF in the working tree but LF in HEAD; committed as LF like HEAD.

## 2026-10-05 — task 4994
Done: added `tools/find-secret-literal.py` — report-only sweep that finds files holding a vault credential's literal (raw, JSON- and repr-escaped, UTF-8 and UTF-16), never printing the secret; its docstring carries the vault-lookup replacement snippet (vault). Direct commit, no PR (trunk-only shared repo).
Verified: 5 fake-secret cases pass (escape variants, UTF-16, depth limit, clean dir, short-secret refusal, no leak in output); real run with vault over this host's loose-script locations: 0 hits. The task's `E:\projects\iam_*.py` do not exist on this host (C: only), so they were NOT edited.
Left: someone with access to the machine that has `E:\projects` runs `python find-secret-literal.py 6 50 E:\projects:0` and replaces each hit with the vault lookup; the owner decides on rotating the password afterwards.

## 2026-10-13 - task 5368
Done: scrubbed plaintext credentials from 30 files in tools/ and docs/ (mail, SSH, ClickUp, dev-setup, sample defaults) with env-or-vault lookups (tools/secret-lookup.*), taught the pre-commit hook the pk_ and pm_ formats plus labelled passwords, repointed hook-repos.txt at this host.
Verified: node/py/PowerShell syntax checks clean, hook self-test passes, lookup helpers return a set value and fail loudly when unset; rewritten scripts not run against live services.
Left: rotating the live values and revoking vault keys (humans), purging git history (the owner), scrubbing the knowledge-private files and the tier repos.

## 2026-10-13 - task 5368 (review)
Done: reviewed the 5 credential-scrub PRs; resolved the knowledge-private conflict with main, updated the hook README (pk_/pm_/labelled detectors, whole-file scan caveat, 27 assertions).
Verified: hook self-test 27/27; PR tips of all 4 repos hold none of the 12 recoverable inventory values (hash-matched in memory); pk_/pm_ hits 0; lookup helpers run (env, unset, vault).
Left: rotations, vault-key revocation, history-purge decision (humans).

## 2026-10-17 - task 4007
Done: protocols/TOOL_TIER_PROMOTION.md (3 tiers, promotion rules, Tier 3 minimum, deploy never exposed), tools/validate-tool-registry.py, tools/review-precheck.ps1 (first Tier 2 code-review script), instinct.py store lookup fixed (hard-coded E: path made `add` fail on this host); registry file is jengo-registry-machine PR #6. PR #23.
Verified: 46 unit tests pass (validator 26; precheck 16 on pwsh 7 and PowerShell 5.1 against a fake gh; instinct 4); validator exits 0 on the real registry and 1 on scratch copies (deploy exposed, deploy endpoint, Tier 3 without auth, broken script path); --online: both gateway routes answer 401 JSON, health 200; precheck on merged PR #21 matches `gh api` (state, head SHA, base, merged_at).
Left: engine/session_start_hook.py still reads the instinct store from E: (nothing injected on this host); wiring the precheck into BuildReviewTaskPrompt (out of scope); CI status needs a token with checks scope (the git-credential token gets 403, so ci.state is "unknown").
