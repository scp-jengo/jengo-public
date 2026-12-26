# Experiment 2026-09-07-openiddict-cng-keyset-headless-verify-pointer: verdict `unknown` - the trigger never occurred

**Task:** 5765 (JengoWork board 1), 2026-10-18. Proposal: `events/session.jsonl:752` (task 1741, commit `f6be856`,
CLAUDE.md pointer to `iam-system-openiddict-cng-keyset-blocks-token-signing-tests-1741.md`): a session on an
OpenIddict repo attempting a real in-process /connect/token round trip finds the pointer before re-diagnosing the
CNG `Keyset does not exist` crash as a code bug.

## Findings

- Tool_use/tool_result scan of 3995 retained transcripts (2026-09-17..10-18): 73 non-gate sessions touched
  OpenIddict or /connect/token (IAM tasks), but 0 contained an actual crash in tool output (CryptographicException /
  `Keyset does not exist` with a crypto stack frame). The 48 sessions with the words in results were file reads and
  greps of docs, not crashes.
- So the situation the pointer exists for did not arise in the window (or the crash was avoided by skipping the
  in-process round trip, as the pointer recommends). The window also starts 10 days after the pointer was added.

## Why `unknown`

`worked` needs a session that hit the crash and recognised it; `failed` needs one that hit it and re-diagnosed it as a
code bug. Neither occurred in the retained transcripts.

## Reuse

- A rare-failure pointer can only be judged when the failure recurs; re-run this scan after the next IAM token-flow
  test task rather than extending the wait. Re-check whether the host still cannot sign (the pointer may go stale
  if the CNG profile issue is fixed).
- Scan method as in `experiment-gate-named-predecessor-id-check-verdict-unknown-fetch-seen-avoided-roundtrip-unobservable-5771.md`;
  require a stack frame, not just the error string, or doc reads count as crashes.
