---
title: IAM 4573 - passkey/social 2FA bypass fixed via the shared gate; a "blocked on PAT" diagnosis was the wrong account; DispatchProxy gate-spy test pattern
source: JengoWork task 4573 (board 44, owner/iam-system PR #171), 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [iam-system, 2fa, passkey, social-login, gh-auth, vault, dispatchproxy, test-pattern, pr-142]
relevance_to_jengo: a task was parked `blocked` for a GitHub-token problem that did not exist for its repo; and the cleanest way to prove "nothing mints tokens directly" in a test project without Moq.
---

# Task 4573: 2FA bypass on passkey + social login

**The fix.** `PasskeyController.CompleteAuthentication` called `LoginBypassPasswordAsync`; `SocialAuthService.HandleCallbackAsync` minted tokens with its own copy of
the JWT/refresh code. Both now call `IAuthService.CompletePasswordlessLoginAsync(user)` (the gate MagicLink/OTP already used) and the controllers return
`{ requiresTwoFactor: true, userId, message }` with no cookie/token. SocialAuthService lost its token code, `IClaimsMappingService`, and gained `IAuthService`.
Side effect: a pending social 2FA sign-in no longer stamps `LastLoginAt` (AuthService sets it at completion).

## 1. The "blocked on tooling" diagnosis was the wrong account
A previous session parked the task `blocked`: "<ci-account> PAT (vault cred) returns 401, default gh token can't see the repo". But `iam-system` lives under
**owner**, not <github-org>. The vault PAT (owner) has admin+push; the ambient `GH_TOKEN` (<ambient-account>) is pull-only; git push over the SSH alias
`github.com-owner` also works. A two-minute check un-blocked it: `gh api repos/<owner>/<repo> --jq .permissions` once per candidate token.
**Rule:** when a blocker says "token X is dead", look at the repo's OWNER first and test every known token's `.permissions` before accepting `blocked`; see [[gh-auth-stale-keyring-token-recover-via-existing-worktree-remote-url-695]] and the memory note on vault.

## 2. TOTP depends on open PR #142 - verify composition, do not stack
Develop's `CompletePasswordlessLoginAsync` only gates Email 2FA; #142 (task 4521) adds the TOTP branch to the same method (and is CONFLICTING with develop).
Do not stack on it. Instead: trial-merge it into a throwaway worktree (`git worktree add --detach <path> <branch>` + `git merge --no-commit origin/<pr-branch>`),
patch the compile breaks locally (AuthService gains an `ITotpService` ctor arg), run both test sets plus a real passkey+TOTP probe, then delete the worktree.
Here: only AGENT_PROGRESS.md conflicted, 92/92 tests passed. Record the second-merger follow-ups in the PR body (factory ctor arg, `twoFactorMethod` in the new responses).

## 3. Test pattern: `DispatchProxy` stub that throws on unexpected calls
The test project has no mocking library and `IAuthService`/`ISocialAuthService` are wide. A ~25-line `MethodStub : DispatchProxy` (handlers per method name, records calls,
throws on anything unregistered) stands in for an interface without breaking every time the interface grows. As the *gate* in the passkey/social tests it proves the
entry point calls nothing but `CompletePasswordlessLoginAsync` - re-introducing `LoginBypassPasswordAsync` fails the test immediately. Mutation-check each fix
(put the bypass back, watch 1-6 tests fail) - the suite went red for every one of the four mutations.
A shared `AuthServiceTestFactory` keeps the `AuthService` constructor wiring in one place for the five social test files.

Related: [[iam-system-email-2fa-869e8v0wc-shipped]], [[iam-3162-legacy-totp-email-pin-pr168-in-review-chat-log-unreadable]].
