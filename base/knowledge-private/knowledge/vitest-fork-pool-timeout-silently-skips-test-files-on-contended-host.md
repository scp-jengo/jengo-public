---
title: Vitest fork-pool worker timeout silently skips whole test files on a contended host
source: task 558 (SEO God, JengoWork board 5), PR #682 review session, 2026-08-21/22
type: pattern
date_integrated: 2026-08-22
tags: [review-verification, vitest, ci, flaky-tests, shared-host-contention]
relevance_to_jengo: this host runs multiple concurrent orchestration sessions; a reviewer
  independently re-running a PR's test suite for verification can get a plausible-looking but
  wrong lower total, and mistake it for a real regression the implementer's own claim didn't
  have — or worse, miss a real crash hiding behind the same error class.
---

# Vitest fork-pool worker timeout silently skips whole test files on a contended host

## Core Claims

1. `npm test -- --run` (vitest's default `pool: 'forks'`, multiple workers) can report
   `[vitest-pool]: Failed to start forks worker for test files <path>` /
   `Timeout waiting for worker to respond` for several test files on a resource-contended
   host, WITHOUT counting those files as failed — they show as a separate `Errors: N` line,
   not `Failed: N`, and the run still exits describing the ones that DID run as "passed".
2. This is a process-fork-startup timeout (worker pool couldn't spin up in time), not a test
   assertion failure — the affected files never ran at all, pass or fail undetermined.
3. Re-running the exact same suite with `--maxWorkers=1` (single worker, no fork-pool
   contention) reliably surfaces the TRUE total, matching whatever count the PR/implementer
   originally claimed.
4. Isolating a single suspect file (`npx vitest run path/to/File.test.tsx`) is a good first
   check but does NOT prove the aggregate count — a file that passes in isolation still needs
   the full-suite total re-confirmed, since the goal is verifying the CLAIMED total, not just
   that the new file works.

## Key Concepts

- **Fork-pool contention**: vitest's default test isolation runs each file (or a batch) in a
  forked child process; spinning up N forks on a host already running other CPU/memory-heavy
  work (concurrent orchestration sessions, `dotnet build`, `dotnet test`, another `npm`
  process) can starve worker startup past vitest's own internal timeout.
- **Silent partial run**: the run's own exit code and "X passed" summary line looks like a
  complete, successful result unless you also read the `Errors: N` count and the per-file
  `[vitest-pool]` stack traces above it.

## Implications for Jengo

- When independently re-verifying a PR's own test-pass claim (mandatory per the review
  protocol's re-derive-don't-inherit discipline), a lower count from the default multi-worker
  run is NOT sufficient evidence of a regression on its own — it could be a symptom of this
  host-contention artifact instead of a real difference from the implementer's own run.
- Before treating any vitest full-suite total as authoritative (either to confirm OR to
  contradict a PR's claim), check for an `Errors:` line separate from `Failed:`. If present,
  re-run with `--maxWorkers=1` (slower, ~70-90s for a mid-size frontend suite, but
  deterministic) before drawing a conclusion either way.
- The inverse risk also matters: a genuine crash in a test file could in principle present with
  a similar-looking pool error if it kills its own worker process hard enough. Don't
  auto-dismiss every `[vitest-pool]` error as environmental — re-running with `--maxWorkers=1`
  resolves the ambiguity either way, since a single-worker run isolates true test failures from
  startup-timeout noise.

## Connections to Existing Knowledge

- Same genre of "the default verification command silently under-reports" trap as
  [[tsc-noemit-root-project-references-silent-noop-869egbcc1]] (a *different* mechanism — root
  tsconfig project-references no-op vs fork-pool worker timeout — but the same review-protocol
  lesson: don't trust a clean-looking summary line from the default invocation without checking
  what it actually covered).
- Surfaced during the same review session as [[seo-god-attribution-widget-558-pr682-review]].

## Actionable Takeaways

- Add `--maxWorkers=1` (or vitest's `--pool=threads --poolOptions.threads.singleThread` where
  supported — NOTE: that specific flag combination was rejected as an unknown CLI option on
  vitest 4.1.5, so `--maxWorkers=1` is the confirmed-working form) to the standard "re-run the
  frontend test suite for review verification" step whenever a multi-file run reports any
  `Errors:` count above zero, before accepting or rejecting a PR's own claimed test-pass count.

## Update 2026-08-28 (task 808, seo-god)

- Confirmed a second, equally effective workaround for a single/small file run (not the full
  suite): `npx vitest run <file> --pool=vmForks`. Same seo-god frontend, same `[vitest-pool]:
  Failed to start forks worker` / `Timeout waiting for worker to respond` signature reproduced
  twice in a row on the default `forks` pool for one specific new test file, while an unrelated
  test file (`ContentScoreCard.test.tsx`) run with `--pool=vmForks` passed cleanly in ~13s —
  confirming the timeout is host-contention-general, not file-specific. Re-running the originally
  failing file with `--pool=vmForks` then passed both its tests. Use `--pool=vmForks` for a quick
  single-file re-verification; keep `--maxWorkers=1` for the full-suite count check the
  Actionable Takeaway above already prescribes.
