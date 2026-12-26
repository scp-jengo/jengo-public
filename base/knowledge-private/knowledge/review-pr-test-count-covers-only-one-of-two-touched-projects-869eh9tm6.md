# PR test-count claim can be 100% true and still cover only one of two touched test projects

Confirmed 2026-08-12, task 869eh9tm6 / PR #948 (a client-platform, scope /changes and
/timeline/changes stats to own changes for plain Users).

## Pattern

A PR that touches controllers in TWO separate projects (here: `ChangesController` in
`a client.Services.Core` and `TimelineController` in `a client.Services.Extraction`) can
have its own body state an accurate, verifiable claim — "3 new tests, suite 91/91" — that
is entirely true and still describes only ONE of the two projects it modified. The other
project's fix ships with zero new test coverage, and a reviewer who takes "tests green"
at face value (or even independently re-runs exactly the suite the PR names) never notices,
because the claim itself never lied — it just never claimed to cover the second file.

This is a narrower variant of the existing NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS
check (which catches a new test file that doesn't build/pass) — here the new test file
exists, builds, and passes; it simply doesn't exist for the *second* controller the diff
also changed.

## Detection

Whenever a diff spans more than one test project (grep the PR's file list for distinct
`*.Tests`/`*.Test` project roots), check that the PR's own claimed test names/counts
include at least one test per touched project. A touched controller with zero grep hits
for its own method name in its project's test directory is the tell.

## What to do about it

Don't block on this alone if the underlying logic is simple and can be verified quickly.
Write a small throwaway test (own file, own class, added to the actually-untested
project) exercising exactly the new branch (here: role == "User" scopes by
`Change.CreatedBy`, other roles/anonymous stay global), run it, confirm it passes, then
delete it before finishing the review — this gives real evidence instead of static
code-reading confidence, without requiring the PR to be reopened for a one-line test
addition. Only escalate to CHANGES REQUESTED if the throwaway test reveals the logic is
actually wrong.

## Reuse

Any task that fixes/adds parallel behavior across sibling controllers living in different
`.csproj` test projects (a common shape in this repo: Core vs Extraction vs Integration)
is a candidate for this check — verify coverage per project, not just per PR-stated count.
