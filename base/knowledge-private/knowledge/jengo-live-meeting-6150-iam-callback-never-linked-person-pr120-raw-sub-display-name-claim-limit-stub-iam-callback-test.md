---
title: jengo-live-meeting 6150 - the IAM callback never linked person.iam_subject (PR 120); raw sub, display-name claim limit, stub-IAM callback test
source: task 6150 (board 3, execute backlog -> review backlog), PR <github-org>/jengo-live-meeting#120, 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [jengo-live-meeting, iam, attendance, person, testing, worktree, board-3]
relevance_to_jengo: a green suite hid a production-only gap because the test faked the one step production never did; the same session shows how to test an OIDC callback offline and how a malformed `git worktree add` fails quietly
---

# 6150 - IAM callback never linked person.iam_subject

## Core Claims

1. On a live (IAM-only) Jengo Meet, `/api/auth/callback` was the only sign-in path (local, Google, Apple are off) and it built the session without calling `personForProfile`, the only writer of `person.iam_subject`. So `GET /api/attendance` (PR #118) found nobody: live had 0 of 27 people linked, 82 IAM sign-ins in the log. The testing run on task 6150 found it; PR #120 fixes it.
2. The linking key is the RAW IAM `sub`, not `authProviders.profileFrom('iam', claims).subject`, which is the compound `iam:<sub>` that Google/Apple use. Jengo Work's `MeetAttendanceClient` sends its own `User.Subject` (the bare sub) and `/api/attendance` compares `user.sub` with the requested subject. Using `profileFrom` would have linked everybody under a key nobody ever asks for.
3. A failed link must not block sign-in: `personForProfile` swallows errors and returns null; the callback also skips linking when `sub` is missing/`'unknown'` or there is no name (an empty name would otherwise blank `display_name` of an already-linked row).
4. The remaining limit is by design of `personForSubject`: it claims an existing person row BY DISPLAY NAME. The name in a meeting is whatever the browser remembered (`localStorage.jengoLiveName`), falling back to the IAM name only when empty. Someone called "the owner" in meetings but "the owner" in IAM gets a new empty row, so attendance stays empty. A read-only count on live (e-mail local part as stand-in for the IAM name; the log holds no names; no person row has an e-mail) matched 2 of 6 signed-in identities. A robust fix is a separate change: bind the participant to the session subject at WebSocket join.

## Test pattern worth reusing (offline OIDC callback)

`test/iam-person-link.test.js`: spawn `server.js` with `IAM_ISSUER=http://<ip-address>:<stub>`; the stub is a `node:http` server answering `POST /connect/token` with `{id_token: "<b64url hdr>.<b64url claims>.sig"}` chosen by the `code` form field (the server only decodes the payload, no signature check). Drive `GET /api/auth/login` (302, read `state` from Location) then `GET /api/auth/callback?code=..&state=..` with `redirect:'manual'`, read `Set-Cookie: jm_session`, decode the payload for `personId`, read the scratch DB with `better-sqlite3` readonly. The same cookie then mints an API key and calls `/api/attendance`. All 6 tests fail on develop's `server.js` and pass with the fix (run the old file in place and restore it: `cp` the fixed copy aside first).

## Lessons

- A test that sets up the precondition by a raw `UPDATE` (attendance-api.test.js linked the owner directly) proves the query, not the pipeline that fills it. When the feature depends on data written elsewhere, make one test produce the data through the real entry point.
- Do the live read-only count (aggregate only) before approving a "reads X" endpoint: `SELECT COUNT(*) ... WHERE iam_subject IS NOT NULL` would have exposed this at PR #118 review time.
- `git worktree add -b <branch> origin/develop` without the PATH argument is accepted: git takes `origin/develop` as the path and creates a worktree at `<cwd>/origin/develop` on the current HEAD (here master), with a new branch. Recovery in the base repo: `git worktree remove --force origin/develop`, `git branch -D <branch>`, `git worktree prune`, then `rmdir` the leftover `origin` dir (non-recursive). The correct form is `git worktree add -b <branch> <path> origin/develop`; verify with `git -C <path> log --oneline -1` that HEAD is the develop tip.
- Board 3 finish move confirmed again from `execute backlog`: one `PUT {"implementation_confidence":78,"status":"execute ready"}` returned 200 and the body already said `review backlog`.

## Connections to Existing Knowledge

- `jengo-live-meeting-pr-review-stale-base-node-modules-npm-ci-ignore-scripts-libuv-teardown-false-fails-6150.md` (worktree setup, libuv baseline: this session saw the same file-level crashes on api-no-store, iam-only, past-meetings-tenant-isolation, and `e2e-isolation` red once because a draft test briefly writes `draft-race-*` into `./transcripts`).
- `taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted.md` (board-3 lane moves).
- Testing-lane write-up of this same task (previous session, test_confidence 35): the failure that created this work.

## Actionable Takeaways

1. After PR #120 merges and deploys: sign in through IAM, run the Worklog Meet sync with the real read key and check that person's meetings appear. People link on their NEXT sign-in (sessions last 8 h).
2. If people stay unlinked on live, the cause is the display-name claim, not the callback: compare the name the person uses in meetings with their IAM name before changing code.
