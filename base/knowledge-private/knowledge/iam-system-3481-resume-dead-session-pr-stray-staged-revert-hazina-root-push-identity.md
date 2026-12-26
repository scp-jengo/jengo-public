---
title: Resuming a dead session's iam-system PR - stray staged revert, HAZINA_ROOT build, and which identity can push
source: JengoWork task 3481 (IAM board 44), continuation session 2026-09-25
type: pattern
date_integrated: 2026-09-25
tags: [iam-system, worktree, git, hazina, gh-auth, resume, openiddict]
relevance_to_jengo: Any later iam-system task hits the same three walls (dirty resumed worktree, build needs a Hazina checkout, push identity) in the first ten minutes.
---

# Resuming a dead session's iam-system PR

## Core Claims

1. **A resumed worktree can hold a staged change that is the OPPOSITE of the branch tip.** Task 3481's worktree
   showed `M  AuthorizationController.cs` with `394 insertions, 430 deletions` (a whole-file rewrite, CRLF over an LF
   blob). `git diff --cached -w --ignore-cr-at-eol` showed it was purely the removal of the hardening the branch had
   already committed: the leftover of a "seen failing before its fix" check that was never restored. It is not
   unfinished work. Save it (`git diff --cached > C:/temp/<task>_stray.patch`), then `git checkout HEAD -- <file>`.
   A plain `git diff` hides this because the CRLF noise dominates; always add `-w --ignore-cr-at-eol` first.
   Same family: [[taskmanager-worktree-crlf-vs-lf-index-makes-diff-vs-branch-lie-and-suite-flake-baseline-3714]].
2. **iam-system does not build after 3911 without a Hazina checkout that contains PR #318.** `Directory.Build.props`
   resolves `HazinaRoot` to `..\hazina\` (`C:\projects\hazina`), whose base clone was behind `origin/develop`. Symptom:
   `CS0246: type or namespace 'Hazina' could not be found` in `ApiKeyService.cs` / `EfApiKeyStore.cs`. Fix without
   touching the shared base clone: `git fetch origin develop` there, `git worktree add --detach C:/projects/hazina-<task>
   origin/develop`, then `HAZINA_ROOT="C:/projects/hazina-<task>/" dotnet build|test ...` (trailing slash required).
   Remove the worktree afterwards. See [[hazina-apikey-middleware-iam-has-90pct-already-3911]].
3. **Push and PR identity for `owner/iam-system`:** the ambient `GH_TOKEN` (<ambient-account>) reads but 403s on
   push; the `github.com-<github-org>` SSH alias also 403s (<github-org> is not a collaborator here); the
   `github.com-owner` SSH alias pushes fine. For PR writes use `GH_TOKEN=<vault PAT>` inline (never printed):
   `gh pr ready N` works and `gh api -X PATCH repos/.../pulls/N -F body=@<file>` edits the body.
4. **Reopening a `done` task on another board is allowed for an agent** (`PUT status=planned` on TaskManager board 3,
   task 3231, no `err` body). `planned` does not get dispatched, so it is the safe "reopened, wait for the prerequisite"
   state; `todo` would re-dispatch it before its blocker (an IAM deploy) exists and loop.

## Implications for Jengo

- Before trusting a resumed worktree's `git status`, diff staged-vs-HEAD with whitespace/CR ignored and classify it
  (revert leftover vs real WIP) before deciding to ship or discard.
- When the DoD's tail is a deploy of an SSO service (restarts login for every app, cert-purge incident 4024,
  develop carrying unrelated DB migrations from 3911), route to `review` with the prerequisites written into the PR body;
  do not deploy on your own. See [[iam-deploy-robocopy-mir-purges-pfx-certs-no-rollback-4024]].

## Connections

[[iam-jengo-agi-svc-access-tokens-are-jwe-blocks-local-jwt-bearer-validation-3231]] (the blocker this task removes),
[[iam-openiddict-introspection-only-presenter-or-audience-3481-granting-permission-alone-is-not-enough]] (why B).
