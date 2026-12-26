# Watchdog 2986: BuildReviewTaskPrompt had no GH-account pre-check, unlike BuildTodoTaskPrompt

**Task:** JengoWork 2986 (SEO God, Duplicate/Slug-Collision Post Scanner), dispatched as watchdog-2986
after 3 processes stuck at status `review` with zero reviewer verdicts on PR #870.

## What happened

On session start, `gh pr view 870 --repo owner/seo-god` failed immediately with
`GraphQL: Could not resolve to a Repository with the name 'owner/seo-god'` — the
shell's default `GH_TOKEN` env var authenticates as `<ambient-account>`, which has zero
collaborator access to this private repo. `unset GH_TOKEN; gh auth switch --user
owner` fixed it immediately (the <owner-account> keyring token itself is currently
live, unlike earlier 2026-08/09 occurrences documented in
`seo-god-github-cli-tokens-revoked-pr-creation-blocked.md`).

Grepping `AgentCoordinator.cs` (the AGI's prompt-builder) showed `BuildTodoTaskPrompt` has an
extensive, well-tested "GH-ACCOUNT PRE-CHECK" section (item b, ~line 2245) covering exactly
this failure mode — but `BuildReviewTaskPrompt` (~3500 lines, the whole review flow, heavy
`gh pr view/diff/checks/merge` usage) had **zero** mention of `GH_TOKEN`/`gh auth`/account
switching anywhere. A review dispatch on a repo needing a non-default account would hit this
error on its very first `gh` call with no guidance to recover, and could error out/die
silently before ever posting a comment — exactly the failure shape a watchdog gets dispatched
to fix (ProcessCount climbing at status `review` with no visible reviewer verdict).

While independently re-verifying PR #870 (build clean, 1082/1082 + 1000/1000 tests, diff read
against the task's acceptance criteria), a **concurrent** review-dispatch session reviewed and
merged the same PR and moved the task to `testing` with an accurate, evidence-backed comment —
mid-way through my own verification. This is the STEP 1.6b/4.5 live-concurrent-session race,
confirmed in real time: my own tool calls (`dotnet build`/`dotnet test`, several minutes) gave
a second dispatch enough of a window to complete the same review independently. Correctly
stood down per STEP 4.5 rather than posting a duplicate confirmation.

## Root cause vs. actual loop cause

Whether the missing GH-account guidance was the actual cause of this task's specific 3 stuck
`review` processes is **not confirmed** — the successful concurrent session clearly had a
working account context by the time it ran. But the gap itself is real, reproducible, and
would cause exactly this symptom (review agent dies before posting anything) on any
`owner/*` or similarly-scoped repo hit by a review dispatch with an unfavorable
default `GH_TOKEN`. Worth fixing regardless of whether it explains this specific occurrence.

## Fix applied

Added a condensed version of the todo prompt's GH-ACCOUNT PRE-CHECK to `BuildReviewTaskPrompt`
in `jengo-agi/Services/AgentCoordinator.cs`, right before STEP 2's first `gh pr view` call.
Built clean, merged with a concurrent `develop` push, pushed (commit 72878b8). Not deployed —
per hard rule 6 (orchestration deploy needs explicit human permission), this fix lives in
source only until a human redeploys jengo-agi.

## How to apply

Any future review-prompt or watchdog-prompt authoring should treat GH-account handling as a
cross-cutting concern that needs the SAME coverage in every prompt that calls `gh` against a
non-default-account repo — todo, review, and watchdog prompts all hit this identically, but
historically the guidance was added ad hoc to whichever prompt happened to trip the bug first
(todo). Check `BuildWatchdogPrompt` for the same coverage next time this surfaces there too.

See also: [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]] (the underlying
multi-account credential landscape), [[watchdog-live-concurrent-session-detection-before-worktree-edit]]
(the STEP 1.6b race this session also hit).
