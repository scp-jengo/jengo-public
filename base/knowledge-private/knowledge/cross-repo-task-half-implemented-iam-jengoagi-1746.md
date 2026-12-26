---
name: cross-repo-task-half-implemented-iam-jengoagi-1746
description: "A task whose own description spans two separate repos/boards (register an OAuth client in iam-system + wire the consuming app's auth middleware in a different repo) can ship a PR that only implements the half living in the PR's own repo, with zero disclosure that the other repo's half is missing — verify the consumer side by grepping the OTHER repo directly, never just the PR's diff"
metadata:
  type: project
---

Task 1746 ("[M5] Register JengoAGI as service account in IAM", IAM System board 44) explicitly
required two things in one description: (1) create an OAuth `client_credentials` client in IAM,
and (2) "Update JengoAGI auth middleware: on startup call /auth/connect/token with
grant_type=client_credentials. Cache JWT, attach as Authorization: Bearer, refresh when token
nears expiry." Those two halves live in two entirely different GitHub repos on two different
JengoWork boards — `owner/iam-system` (board 44) and `<github-org>/jengo-agi` (board 1/3).

PR #109 (iam-system) only touched `DatabaseSeeder.cs`, adding the `jengo-agi-svc` OpenIddict
application. Its own PR comment plausibly read as complete ("JengoAGI can now POST /connect/token
... to get tokens autonomously") without ever claiming the JengoAGI side was built — but nothing
in the task's own comment thread flagged the second half as deferred or out of scope either.

**Verification done:** live-booted the IAM API against the real dev database — the seeder correctly
inserted the client, and `POST /connect/token` with the real client_id/secret returned a genuine
signed access_token + id_token; wrong secret and unknown client_id both correctly 400'd
`invalid_client`. This confirmed the IAM half is solid and real, not just build-clean.

**The gap:** a repo-wide grep of `<github-org>/jengo-agi` for `client_credentials`, `connect/token`,
`jengo-agi-svc` found zero hits (the only textual match was inside the orchestrator's own huge
review-checklist prompt embedded in `AgentCoordinator.cs`, an unrelated false positive from that
same checklist text describing this exact bug class generically). The consuming app's only
outbound auth call to the task tracker did not use the new token flow at all. No sibling task on jengo-agi's own boards (1, 3)
tracked this remainder either — checked via a repo-wide JSON grep of both lists' tasks for
`jengo-agi-svc`/`client_credentials`/`IamAuth`/`service account` before concluding it was
genuinely orphaned, not just deferred to an existing ticket.

**How to apply:** whenever a task's own description names concrete work in a DIFFERENT repo than
the one a PR under review touches, do not accept a PR that only implements the reviewer's-own-repo
half as complete. Check the OTHER repo directly (repo-wide grep for the literal mechanism named —
here `client_credentials`/the new client_id/the token endpoint path) before trusting the PR
comment's framing. Also check that other repo's own boards for a sibling task that might
legitimately own the remainder before treating it as an unmet scope gap — an orphaned half with no
tracking ticket anywhere is a CHANGES REQUESTED finding on THIS task, not a "follow-up to file
separately" situation, since the task's own literal wording already claims that scope.

Sent back to `todo` with the exact missing pieces named (token-acquisition service, JWT cache with
proactive refresh, Bearer-header wiring on outbound calls, secret via vault not hardcoded) rather
than merging the IAM-only half.
