# Experiment 2026-09-09-named-predecessor-id-check: verdict `unknown` - fetches seen, avoided round-trips unobservable

**Task:** 5771 (JengoWork board 1), 2026-10-18. Proposal: `events/session.jsonl:826` (task 3005, commit `f8c6ba5`,
2 lines added to `skills/clickup-refinement.md`): fetch a task ID named in the ticket's own prose live before
drafting a Decision Proposal, to avoid a needs-input round-trip on an already-answered question.

## Findings

- Tool_use scan of the retained transcripts (2026-09-17..10-18, orchestration host): 1031 BACKLOG refinement
  sessions, 240 of them fetched another task's record via `/api/v2/task/<other id>` (e.g. 5109->5108, 4972->4968..4971).
  Consistent with the rule being followed.
- Not proof: the fetches may come from other rules (dedup scans, predecessor chains), the transcripts start after the
  change (no baseline), and an avoided needs-input round-trip leaves no trace anywhere - the expected effect itself
  is unobservable without a counter.

## Why `unknown`

`worked` needs an instance where the fetch changed the outcome; none is recorded. `failed` needs a session that drafted
a Decision Proposal on an already-answered question after the rule existed; none was looked for or found.

## Reuse

- Proposals whose effect is an *avoided* event need a named observable (e.g. a one-line comment marker such as
  `predecessor 1234 checked: <result>`) or the gate lands on `unknown`.
- Scan method: tool_use blocks only, filter out `[experiment-gate]` prompts. Same approach as
  `experiment-gate-integration-test-skill-stub-verdict-unknown-no-skill-telemetry-redirect-target-laptop-only-5773.md`.
