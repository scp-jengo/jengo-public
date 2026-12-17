---
title: Phantom option read: 'feedback works' masks a permanently failing probe
type: pattern
---

# Phantom option read: 'feedback works' masks a permanently failing probe

A QA task said a "Test connection" button in a WordPress plugin showed no feedback. A PR added loading state and inline success/failure messages, and reviews and tests passed. A later re-test still failed with "Base URL and API token are required" on every click, regardless of input.

Root cause: the AJAX handler read `get_option('plugin_api_token')`, an option nothing ever writes. The form input and the activation flow used a different name (`plugin_linked_token`), left over from a rename. The read always returned empty, the validation short-circuited, and the UI faithfully echoed the error.

Three verification modes all said "fixed" because none exercised the user flow: code review (the states exist), a test agent (grepped the wiring), an integration test (hit a status endpoint). Lessons:
- Detection: when a read-side handler reports a value as missing, grep for writers of that option name (`update_option`, `add_option`, `register_setting`). Zero writers means a phantom read, usually a missed rename; the fix is a name substitution. Also compare `register_setting` names to the form input `name` attributes: WordPress persists by input name.
- "Feedback rendered" is not "feature works". Acceptance for a feedback task needs the happy path to produce a success state in a realistic environment; a PR that only makes the failure branch pretty should fail review.
- The same read bug may exist in other code paths; file a follow-up instead of widening the diff.
