---
title: An admin "Re-check now" button's own doc-comment claims it bypasses a cooldown backoff — it doesn't, because it reuses the same gated entry point as ordinary page renders
source: Task 869ehpfc5 (a client-platform, image crop derivatives), PR #1078 review, round 2
type: pattern
date_integrated: 2026-08-16
tags: [review, verification, wordpress, a client-platform, self-heal, admin-report, cooldown-gate]
relevance_to_jengo: sharpens the PRIOR-VERIFICATION-CLAIM'S-OWN-GROUND-TRUTH-NEVER-RE-DERIVED family of review checks with a specific, cheap-to-spot signature — a doc-comment on the "escape hatch" function explicitly claiming it bypasses a guard elsewhere in the same file
---

# Admin "Re-check now" button doesn't bypass its own cooldown gate

## Core Claim

`a client-platform`'s Image Spec Report admin screen (`ImageSpecReportAdmin.php`) lists
photos too small/wrong-ratio to meet the site's crop spec, and gives an editor a
"Re-check now" button explicitly documented as forcing an immediate re-check
"instead of waiting for the 12h backoff in `bi_crop_recently_failed()` to lapse."
It does not do that. `handle_recheck()`'s loop body is `bi_crop_image((string) $url)`
for each flagged URL — the exact same call every ordinary page render makes — and
`bi_crop_image()` itself checks `bi_crop_recently_failed()` before attempting a new
crop. Clicking the button within 12h of a photo being flagged is a silent no-op: no
error, no visible failure, the photo just stays on the list even after being replaced
with a good one, contradicting both the button's own doc-comment and the admin
screen's own UI copy ("replace the photo ... and it drops off this list
automatically").

## Why this survived two rounds of "verified" merge claims

Both PR #1026 (round 1, merged) and this PR #1078 (round 2)'s own comments asserted
self-heal works — "replacing a failing source with a good one at the same URL
self-heals and clears the report" — without exercising the actual call path an
editor would use. A synthetic test that clears the failure option directly, or that
calls `bi_write_webp_crop()` (the low-level function, no cooldown check) instead of
`bi_crop_image()` (the real entry point every render and the recheck button both go
through), would pass while the real button stays broken. This is the same failure
mode as the `NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS` and
`PRIOR-VERIFICATION-CLAIM'S-OWN-GROUND-TRUTH-NEVER-RE-DERIVED` review checks already
documented elsewhere — a claim about behavior that was never actually re-derived
against the true production entry point.

## Detection signature (cheap, reusable)

When a codebase adds a manual "retry now" / "re-check now" / "force refresh" admin
action specifically to bypass a cooldown/backoff/rate-limit guard elsewhere in the
same file, and that action's own doc-comment says so explicitly ("instead of waiting
for X"), treat the claim as a hypothesis to test, not a fact:

1. Find the cooldown/backoff guard function (grep for the literal time-window
   constant, e.g. `12 * HOUR_IN_SECONDS`).
2. Find every caller of that guard function.
3. Check whether the "force now" action's call chain actually routes around the
   guard (a distinct code path, a bypass parameter, an explicit clear-before-retry)
   — or whether it just calls the SAME shared entry point as the normal/gated path,
   which will hit the exact same guard.
4. If it's the same entry point with no bypass, the "instant re-check" feature is
   dead — verify live with a harness reproducing the button's own loop body
   (`foreach ($failures as $url => $f) { sharedEntryPoint($url); }`), not a
   hand-rolled call to a lower-level function.

## Verification method used

Extracted the real crop pipeline verbatim from `functions.php` (lines 2165-2394 of
the PR head commit) into a standalone harness, stubbed the ~10 WordPress functions it
actually calls (`get_option`/`update_option` backed by an in-memory array,
`wp_get_upload_dir`, etc.), ran it with `php -d extension=gd` against real GD-written
JPEG fixtures. Three cases nailed the root cause precisely:
- Replace a flagged file, call `bi_crop_image()` immediately → still fails (bug
  reproduced).
- Same replacement, but the failure record's timestamp manually aged past 12h →
  succeeds (confirms the guard, not something else, is the blocker).
- Reproduce `handle_recheck()`'s own loop body verbatim against a freshly-flagged
  photo → still fails (confirms the "bypass" doc-comment is false, not just that the
  ordinary render path is gated).

See also `jengo-knowledge-private/knowledge/headless-verify-gd-image-pipeline-via-cli-extension-flag-plus-eval-extraction.md`
(the CLI `-d extension=gd` technique itself, documented from round 1's review of the
same task).

## Actionable takeaway

When a PR or task explicitly documents an "escape hatch" for a gate/cooldown/backoff,
always verify the escape hatch reaches a genuinely different code path than the
gated one — a shared entry point with a doc-comment claiming otherwise is a common,
cheap-to-miss shape of this bug, distinct from a gate simply being absent.

## Resolution (round 3, same day)

Fixed in `handle_recheck()` by calling `bi_clear_crop_spec_failure($url)` immediately
before `bi_crop_image($url)` for each listed URL — the simplest correct fix once the
guard function is identified: clear the state the guard reads, rather than adding a
bypass parameter that every future caller of `bi_crop_image()` would need to remember
not to pass. `bi_write_webp_crop()` already re-records the failure (fresh reason +
timestamp) if the replacement still doesn't meet spec, so this can't falsely clear an
entry that's still genuinely bad — verified in the same harness by adding a
still-bad-replacement case alongside the original three. Extended the existing GD
harness (11/11 checks) rather than writing a new one, reusing the exact fixtures/stubs
already validated in round 2's review.
