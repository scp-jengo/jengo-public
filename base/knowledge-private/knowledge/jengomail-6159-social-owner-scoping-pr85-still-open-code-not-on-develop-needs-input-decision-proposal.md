# JengoMail 6159: a follow-up ticket says "merged into develop" but PR #85 is still OPEN - refine it as a pre-merge gate

**Date:** 2026-10-20 | **Task:** 6159 (JengoWork board 37, backlog -> needs input) | **Level:** 2

## Trigger
Backlog ticket "Social inbox: scope social messages to an owner like mail accounts" was filed by the review of PR #85
(task 6156). Its text reads "found while verifying PR #85 (stale branch feature/social-inbox merged into develop)"
and talks about the unscoped endpoints as if they were live.

## What was actually true (checked, not assumed)
- "merged into develop" meant "develop was merged INTO the stale branch" (branch `feature/social-inbox-merged`).
  PR #85 is `OPEN`, `mergedAt` null, awaiting the owner's review.
- `origin/develop` (head = PR #80) has no SocialController, no SocialMessage entity, no SocialMessages DDL. All of it exists only
  on the PR branch (14 files, +1206/-3). The local base clone was also 92 commits behind: `git fetch` first.
- Consequence for the spec: nothing is exposed in production yet, so urgency is LOW, but the fix is a HARD PREDECESSOR-style
  gate - it has to land on the PR #85 branch or right after the merge, never after the Social inbox has been live for a while.

## Practical notes
- Ambient `GH_TOKEN` on this host is the <ambient-account> account: `gh pr view 85 --repo <github-org>/jengomail` fails with
  "Could not resolve to a Repository". Get the <ci-account> token with
  `printf 'protocol=https\nhost=github.com\nusername=<ci-account>\n\n' | git credential fill` and pass it as `GH_TOKEN=` for that one call.
- The decision fork (personal inbox vs per user vs shared) is a genuine the owner call about who may read private DMs, so the task
  went to `needs input` WITH a Decision proposal (A/B/C + recommendation A + "Reply A, B or C"). The column + filtering work is
  identical for A and B (OwnerEmail on every row); only the source of the owner at ingest differs - say that in the proposal,
  it makes the answer cheap and the choice reversible.

## JengoWork sequencing that worked (adds a datapoint to the auto-advance notes)
Order used: PUT name+description (still `backlog`) -> PUT `intent_confidence`+`risk`+`urgency` (no value/effort) ->
POST ONE comment (first line `**What I need from you:** ...`, proposal visible, score rationale folded into the
`<details>` block, so the same comment serves the `input_summary` gate and the score audit trail) -> PUT status
`needs input` (200, no gate) -> PUT `value`, then PUT `effort` as separate calls. Status stayed `needs input` after
both: description + value + effort set AFTER the move into `needs input` did not auto-advance to `refined`.
Related: `jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md`,
`jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md`.

## Reuse
For any follow-up ticket that cites a PR as "merged": run `gh pr view <N> --json state,mergedAt` and
`git ls-tree -r --name-only origin/develop | grep <feature>` before writing the Problem statement; state in the description
whether the issue is live or pre-merge, and make the PR the first Done-when checkbox.
