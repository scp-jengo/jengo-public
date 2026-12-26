---
name: taskmanager-local-verification-stale-bin-after-stash-and-wwwroot-build-breaks-factory-tests-4773
description: Two silent local-verification traps in the TaskManager worktree (task 4773): bin/ keeps the stashed-baseline build after `git stash pop`, and building the frontend into gitignored wwwroot then deleting it breaks every WebApplicationFactory test until bin/obj are wiped.
metadata:
  type: feedback
---

# TaskManager: stale bin after stash baseline runs, and the wwwroot manifest trap

Found on task 4773 (reject create-into-Done, PR #254) while proving tests fail without the fix and
doing a Playwright check. Both cost a wasted run; neither raised an error at the moment of the mistake.

## 1. `git stash` + `dotnet test` leaves bin/ built from the STASHED sources

Proving a test fails without the fix (or that failures pre-exist on develop) means
`git stash` -> `dotnet test` -> `git stash pop`. That `dotnet test` REBUILDS from the stashed
(baseline) sources, so after `pop` the checkout is right but `bin/` is not. Two follow-ups then lie:

- `dotnet test --no-build` re-runs the baseline binary (the new tests "fail" for no reason).
- A local API started from `bin/Debug/.../TaskManager.Api.dll` runs baseline code. In 4773 the
  Playwright quick-add into Done *succeeded* in the UI - exactly the bug under repair - and only
  the screenshot (a card sitting in the Done lane) revealed it.

**How to apply:** after every `git stash pop` that follows a build, run a normal `dotnet build` /
`dotnet test` (never `--no-build`) before trusting any result, and sanity-check a browser/API run
with the behaviour the change is supposed to flip. Related: [[dotnet-test-stale-discovery-dll]].

## 2. Building the frontend into `TaskManager.Api/wwwroot` and deleting it breaks the test suite

`npm run build` writes to `../TaskManager.Api/wwwroot` (gitignored). A `dotnet build` while that
folder exists records it in the static-web-assets manifest. Deleting the folder afterwards (to leave
the worktree tidy) makes EVERY `WebApplicationFactory` test fail in milliseconds with
`DirectoryNotFoundException: ...\TaskManager.Api\wwwroot\` from `UseStaticWebAssets`. 77 of 88 tests
failed this way at once, which looks like a real regression but is environmental.

**How to apply:** if you need the UI served locally, either leave `wwwroot` in place until the last
test run, or after deleting it run `rm -rf TaskManager.Api/obj TaskManager.Api/bin
TaskManager.Api.Tests/obj TaskManager.Api.Tests/bin` and rebuild. A wall of sub-10 ms failures with
one shared stack trace is the signature.

## Also confirmed on this run
- A JengoWork `todo` task cannot go straight to `review` (`transition from 'todo' to 'review' is
  not in the allowed transitions`): PUT `busy` first. The review lane's comment gate then wants a
  comment posted BEFORE the status PUT (gate `comment`, missing `['comment']`).
- `GH_TOKEN` from the vault (project <n> cred, fine-grained PAT) works for `<github-org>/taskmanager`
  including `gh pr edit/ready`; the ambient <ambient-account> token cannot even see the repo and
  `gh pr list` returns `[]` silently. See [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]].
