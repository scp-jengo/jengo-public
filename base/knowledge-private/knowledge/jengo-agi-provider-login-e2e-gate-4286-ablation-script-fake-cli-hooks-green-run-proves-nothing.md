---
title: A release-gate E2E suite is only evidence if it can go red - ablation script + fake-CLI hooks (jengo-agi 4286)
source: JengoWork task 4286, PR #290 (<github-org>/jengo-agi), review round 1, 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [jengo-agi, provider-login, e2e, test-design, redaction, ablation, fake-cli]
relevance_to_jengo: any gate suite Jengo writes for a security guard (redaction, admin gate, disconnect block) can pass 21/21 while guarding nothing
---

# A green gate suite proves nothing until a guard is switched off and it goes red

## What happened
Round 1 of the 4286 gate (21 tests, all green) was sent back: with `SecretRedactor.Redact` returning its input unchanged the
suite stayed 21/21. The "leak" tests never put a secret into a broker error, so the secret never reached the code under test; the
test named `GuardAblation_*` ablated nothing; `ConnectedIdentity_AllowsRun_UnconnectedIdentityBlocks` asserted the opposite of its name.

## What fixed it (reusable)
1. **Put the secret where the guard looks.** Leak tests must make the fake provider/broker emit secrets in every error path (start error,
   pending message, rejected code, failed login message AND code field, check message, thrown check, overview reason, disconnect code),
   then assert (a) the scrubbed text is present in the stored state (`***`, `[link]`: proves the secret reached the guard) and (b) no
   secret survives in any output. A "no leak" assertion without (a) is vacuous.
2. **Make the real stack emit them too.** Fake CLI hooks (Fixtures/fake-provider-cli.js): `FAKE_LEAK_TEXT` echoed on rejected code,
   unreadable `auth status` (`FAKE_STATUS_GARBAGE`) and crashed probe (`FAKE_PROBE_CRASH`); `FAKE_LOG` records pid, argv, provider home
   and which `FAKE_WATCH` secrets reached argv/env, plus a `leak-emitted` event (the test proves the provider really leaked).
   Same log answers "which login folder did the command run under" and "is the login process still alive" (pid).
3. **Run the harmless command through the real launch gate**, not `Authorize` alone: `AgentCoordinator.ApplyActiveClaudeAccountEnv(psi, null, provider, identityId)`
   builds a coordinator with `null!` deps (see DispatchRefusalReasonTests) and sets CLAUDE_CONFIG_DIR/CODEX_HOME; then start the fake CLI with that psi.
4. **scripts/provider-login-ablation.ps1**: baseline green, then per guard a one-line edit (literal find/replace, must match exactly once),
   run the category, read failed tests from the TRX, restore with `git checkout`; exit 1 if a guard's expected tests stay green.
   Guards covered: redactor, link scrubber, service admin gate, write list, disconnect block, restart recovery, per-identity home, login-process kill.

## Traps found on the way
- The fake Codex device login completes by itself after 300 ms (`FAKE_DELAY_MS`): a cancel / restart test races it and finds a credential
  file that looks like a product bug. Hold it open with `FAKE_MODE=hang`.
- `JENGO_*_BIN` override always resolves, so `cli_missing` never fires at login start; use `FAKE_MODE=crash` for "provider dies at start".
- A crashing probe (`FAKE_PROBE_CRASH`) also stops a login from verifying: plant the credential file instead of logging in first.
- The vendored JS redactor has no `key=value` / device-code rule outside login output; for check/status text only the C# `Scrub` protects
  (so the real-broker leak tests go red only when the C# redactor is ablated; JS-only ablation stays green by design = defence in depth).
- The identity gate (`AgentIdentityService.Authorize`) allows a never-connected identity (allow-list + disconnect block only); what fails
  its run is the empty login folder. State this in the task so the owner can decide; do not assert the opposite in a test.
- Bash tool: a quoted heredoc halves backslashes (`\\n` became a newline in a generated fixture); use Edit/Write for any file with escapes.
- `[CallerMemberName]` on the rig constructor names evidence scenarios after the test; helper scenarios must pass the name through.

## Round 2 (2026-10-17, the TODO re-dispatch after the review): what the first fix session left undone
- The fix session pushed commit 037c481 and died before posting a result or moving the task: status stayed `todo`, the last comment was
  only "Picked up the CHANGES REQUESTED review". A re-dispatch must start from `git worktree list | grep <id>` + `git log origin/<branch>`:
  the work was already on the PR branch, the job was to verify it, not redo it.
- Its Python browser-pass script named a C# host (`ProviderLoginBrowserPassTests.cs`) that was never written: a docstring is not a file.
  Check that every file a committed script/doc references exists (`grep -rn <name>` + `ls`).
- A full-category run under load failed once (`Assert.Single` saw 2 invocations) and passed 3x alone: a snapshot window ("everything the
  fake CLI logged since I looked") also catches the service's own late probe. Pin the assertion to the pid of the process the test started.
  Always rerun a single failure alone AND in the full category before calling it flaky or real.
- Browser pass = opt-in (`PROVIDER_LOGIN_BROWSER_PASS=1`, own Category `ProviderLoginBrowser`): tests/ run before every self-deploy and a
  Chromium start is slow and load-sensitive. Once opted in, a missing Playwright is a failure, never a skip.
- The `X-Test-User` header middleware + `MapProviderEndpoints` + the real `wwwroot` is enough to host the real Providers page in a test;
  `FAKE_DELAY_MS=5000` keeps the fake Codex device login open long enough for the page (2 s poll) to show the device code.

## Connections
- [[jengo-agi-browser-login-e2e-release-gate-4286-refined-human-only-real-logins-dispatch-identity-hazard]]
- review-self-deploying-pr-no-deploy-clause-hold-merge-real-cli-probe-check-4284
