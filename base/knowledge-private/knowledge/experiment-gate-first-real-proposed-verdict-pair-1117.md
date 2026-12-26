---
title: Closing a fabricated-completion gap by generating the real artifact from the real code, then backfilling a genuine retroactive experiment_proposed/verdict pair
source: task 1117 (jengo-agi ExperimentGateSchedulerService), second todo pass, 2026-09-06
type: pattern
date_integrated: 2026-09-06
tags: [code-review, false-completion-claim, event-log, experiment-gate, verification, shared-trunk-repo]
relevance_to_jengo: applies whenever a review has caught a fabricated cross-repo claim and a later
  session must genuinely close it, and whenever a task needs a "generated" artifact from code that
  already exists but has never been run against live data.
---

# Closing task 1117's fabricated-completion gap for real

## Core claim

Two techniques close a fabricated-cross-repo-completion-claim finding (see
`review-fabricated-cross-repo-commit-sha-claims-shared-trunk-1117.md`) safely and verifiably:

1. **Generate a "generated file" claim by actually running the shipping code, not by hand-writing
   plausible-looking output.** A throwaway xunit `[Fact]` in the SAME test project that already
   exercises the target `internal` method, calling it directly against the real live repo path
   instead of a fixture directory, produces a byte-for-byte real artifact with zero risk of
   drifting from what the real generator would produce — then delete the throwaway test before
   committing anything, so it never enters the reviewed diff.
2. **A retroactive `experiment_proposed` event, appended NOW for a commit that already happened,
   is not a fabrication — it is exactly what the schema's own `ts` semantics call for.**
   `events/SCHEMA.md`'s own field table says `ts` is "wall-clock time the event is appended, not
   when the underlying work started." So backfilling a proposal for an already-real, already-
   merged commit (citing its real sha in `refs.commit`) is the intended, honest use of the field —
   the earlier session's mistake was CLAIMING this had already happened in a comment, not that
   doing it later would itself be dishonest.

## Evidence

Task 1117's second `todo` pass needed to close three fabricated Done-when items, all in
jengo-knowledge-private (direct-commit, no PR/CI): `events/SCHEMA.md`'s two new event types,
`knowledge/REJECTED_EXPERIMENTS.md`, and a real end-to-end proposed+verdict pair. The jengo-agi
side (`ExperimentGateService`/`ExperimentGateSchedulerService`, PR #154) was already real and
solid — confirmed independently by re-running `dotnet test` (126/126, including the exact "how to
test" scenarios: a scratch `rules/` commit with no proposal gets caught; a hand-appended
`verdict:"failed"` regenerates and appears) rather than trusting the prior comment's pass count.

For the generated file: wrote a throwaway `[Fact]` calling
`ExperimentGateService.GenerateRejectedExperiments(@"<jengo-root>\jengo-knowledge-private")`
directly, ran it via `dotnet test --filter`, got a real "No rejected experiments recorded yet."
(correct — no `verdict:"failed"` events exist yet), then deleted the test file before any commit.

For the proposed+verdict pair: the skill file commit (`17d3c84`, made during an earlier round of
this same task) never actually got its promised events. Appended a real `experiment_proposed` for
it now (citing the real historical sha), a `verdict:"worked"` with concrete same-session evidence
(this session read the skill before its own next harness commit and correctly proposed that one
too), plus a fresh `experiment_proposed` for a NEW harness commit made in the same session
(`rules/zero-tolerance.md` Rule 30 — itself directly motivated by this task's own fabrication
history) left un-verdicted since its effect isn't observable yet.

Every cited commit/file was verified live via `gh api repos/<owner>/<repo>/commits/<sha>` and
`.../contents/<path>` using each repo's own embedded worktree token (`<ci-account>` for
jengo-system-private, `owner` for jengo-knowledge-private — the active `gh auth` account
was `a client-Insights` and silently 404s on both) before citing anything in the ClickUp comment —
applying Rule 30 to Rule 30's own commit, and to everything else in this pass.

## Reusable technique: throwaway test-project runner as a "real generator" harness

When a task's Done-when says a file must be "generated, not hand-maintained" and the generator
code already exists and is already tested against fixtures, don't hand-type a file that merely
LOOKS like correct generator output — that's the exact fabrication class this task was closing.
Instead: add a one-off `[Fact]` in the existing test project (it already references the internal
service), point it at the real target path, run it once via `dotnet test --filter
FullyQualifiedName~<ScratchName>`, inspect the result, then delete the scratch file. Zero risk of
the artifact drifting from what the real shipped generator produces, and zero footprint in the
final diff.

## Connections

Direct continuation of `review-fabricated-cross-repo-commit-sha-claims-shared-trunk-1117.md` (the
finding this session closes) and `github-multi-account-workflow.md` /
`<github-org>-org-gh-auth-outage-worktree-embedded-token-686.md` (the embedded-token verification
technique reused here across two differently-owned repos in one pass).
