---
title: jengo-live-meeting 4657 - verified email before the domain allowlist (PR #88, option B built as unanswered default)
source: JengoWork task 4657, <github-org>/jengo-live-meeting PR #88 (2026-10-02)
type: discovery
date_integrated: 2026-10-02
tags: [jengo-live-meeting, auth, allowlist, email-verified, oauth, decision-gate, needs-input, playwright]
relevance_to_jengo: auth-bypass class bug in a sibling of the IAM 4707 verified-email work; plus a worked example of the "implement the default, still route to needs input" rule
---

# 4657: the allowlist trusted addresses nobody had proven

## What was wrong (all reachable only with AUTH_ALLOW_LOCAL=1 or no IAM)
- `emailAllowed()` looked only at the domain of the typed/echoed address. `lib/auth.js` `profileFrom()` computed `emailVerified` but **nothing read it**, so an unverified Google/Apple email at an allowed domain got in.
- `/api/auth/password/register` had no way to prove ownership (the app cannot send mail), so `user@example.com` registered straight past the list.
- `personForProfile()` adopted a person row **by display name** and ran `UPDATE person SET iam_subject = ?` unconditionally, overwriting another subject's link.

## What PR #88 does
- `lib/auth.js`: `allowlistVerdict()` / `oauthRefusal()` / `localSignInOpen()` - one pure decision all entry points share.
- `lib/db`: `personForSubject()` - the subject decides the row; an unowned transcript-speaker row is adopted once; a name held by another subject gets a separate row whose `normalised_name` is `"<name>#<subject>"` (the UNIQUE index on `person.normalised_name` is why a plain second row was impossible).
- Local sign-up AND sign-in closed while an allowlist is set (option B). Task AC 4 says "the option the owner chose" and he had not answered A/B/C, so B (the recommendation in the Oct 1 proposal) was built and the task went to `needs input`, not `review`.

## Non-obvious things worth reusing
1. **Closing sign-up alone leaves the hole open**: an attacker account registered before the fix keeps working. Refuse local *login* too, and do it before the account lookup so the answer is identical for existing and missing addresses (otherwise it becomes an existence oracle).
2. **`emailVerified` must be tied to the address's origin.** Apple's form-post `user` field is client-supplied; `profileFrom` now only reports verified when `claims.email` itself exists. A stray `email_verified: true` cannot vouch for a form-supplied address.
3. **`user@example.com@company.com`**: `split('@')[1]` and `lastIndexOf('@')` give different domains. Require exactly one `@`.
4. **login.html `setMode('login')` ran after the providers fetch and cleared `#login-error`**, so *every* `?error=` bounce (including the old `domain_not_allowed`) showed nothing. Found only because the Playwright check of the new message came back empty - unit tests could not have seen it.
5. **Pre-existing red on Windows**: `test/iam-only` and `test/past-meetings-tenant-isolation` die at file level with the libuv assertion `src\win\async.c:94` even though every sub-test passes; confirmed identical on a pristine `origin/develop` worktree. "No regressions" means comparing against that baseline, not zero red.
6. **Vault hygiene**: the vault CLI's credential command prints the secret, and a redaction regex written for one token format can miss another. Use the `--meta` option to look at an entry, and when the secret itself is needed pipe it straight into an env var with a JSON parse and print only the length.

## Cross-links
- Sibling pattern, different codebase: [[iam-system-social-login-verified-email-4707-microsoft-never-verified-apple-claim-map-and-pre-hijack]] (provider-verified email is the only safe account-matching key).
- Same repo, same family of "writer vs reader" gaps: [[jengo-live-meeting-agent-host-tools-asker-and-past-meeting-tools-4649]], [[jengo-live-meeting-4665-oauth-reason-two-entries-one-sink-escaped-twin-copy]].
- Decision-gate rule applied: build the reversible default, open the PR, state the recommendation, route to `needs input` when the AC names a human as the chooser.

## Left open
- the owner: A, B or C (and whether he wants sign-up-only for B).
- `authorOf()` in server.js still resolves a note author by display name via `upsertPerson` (attribution only, not access).
- Live Google/Apple check needs a deploy and his explicit go.

## Update 2026-10-04 - the owner answered: B is good (round 2)
- His answer came as a casual task comment ("so yeah B is good but ... make new tasks for that"), which put the task back to `todo`. No code change was needed; the work was (1) PR #88 had gone CONFLICTING because #89 and #90 merged first - `git merge origin/develop` (never rebase), the only conflict was `AGENT_PROGRESS.md` where both sessions appended at the tail (keep both entries, develop's first), (2) file the follow-ups he asked for: 4860 sign-up becomes an IAM account, 4861 smooth-but-secure sign-in flow, 4862 product names and user-facing words, (3) flip the PR text from "decision still open" to "B confirmed", (4) `review`.
- Before filing tasks, scan the whole board for duplicates: `GET /list/6/task?include_closed=true` returns 100 per page (193 tasks here), so loop `page=0..n` or the scan silently covers half the board.
- Lane flow reminder (already in [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]): `todo -> review` is 403, `busy -> review` without a fresh comment is 422 `missing:["comment"]`; hit both again on board 6. Post the comment, then PUT score + status.
- The naming mess that task 4862 records (Jengo Live Meeting / Jengo Meet AI / Jengo Live / "company IAM account") is the real reason sign-in bounce messages read badly; fix the words once, not message by message.
- Merging #88 is a production deploy ([[jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review]]); the live Google/Apple check is still open and needs the owner's go.

## Update 2026-10-04 (review, PR #88 approved and merged cefc8b2, task -> testing)
- **Predicate return type changed from boolean to object**: `emailAllowed(email)` became `emailAllowed(identity)` returning `{ok, reason}`. A leftover `if (!emailAllowed(x))` would be always-false (an object is truthy) and silently let everyone in. `git grep emailAllowed` over the worktree (excluding tests) is the whole check; here every caller reads `.ok`/`.reason`. Do this grep first on any "boolean -> verdict object" refactor.
- **Prod config decides what a merge changes**: with the IAM issuer set and local auth off, the password, Google and Apple routes already answer `iam_only` on production, so merging this PR (a deploy, see [[jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review]]) does not change live sign-in; a live provider check needs an instance with local auth on. Read key presence only (print `<set>`/`<empty>`), never the values.
- **OAuth callback wiring test without a provider account**: the callbacks hardcode `https://oauth2.googleapis.com/token`, so boot the real server with `node --require preload.js server.js` where the preload replaces `global.fetch` for that URL and returns an id_token built from a claims JSON file. Get a valid `state` by calling `/api/auth/google/start` (read it off the Location header), then GET the callback with `code=x&state=...` (`redirect: 'manual'`). Result readable from Location (`/login.html?error=email_not_verified` vs `/`) and Set-Cookie. Covers the `fail(refused)` glue that the pure `oauthRefusal()` unit tests cannot see. Same fake-upstream idea as [[jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554]].
- **Host traps**: `npm ci` in a fresh worktree fails on better-sqlite3 (node-gyp, no Visual Studio; see [[better-sqlite3-13-npm-ci-ignore-scripts-prebuilds-host-has-no-visual-studio]]). Quick workaround for a review-only worktree: `mklink /J <wt>\node_modules <other-worktree>\node_modules` when the package-lock hashes match, and remove the junction with `cmd /c rmdir` BEFORE `git worktree remove` so nothing inside the shared target is touched. `gh pr merge --delete-branch` run from a non-git cwd only deletes the remote branch, so a sibling worktree holding that branch does not make it fail.
- Still open: the owner's go for a live Google/Apple check; deploy of the merge not visible from this host (the CI account's token cannot read Actions runs).
