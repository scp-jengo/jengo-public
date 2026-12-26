---
title: A clean auto-merge of develop can leave develop's brand-new docs and error hints asserting the exact invariant your PR changes (jengo-live-meeting 3929, PR #54)
source: task 3929 (PR <github-org>/jengo-live-meeting#54), conflict round 2026-09-25
type: pattern
date_integrated: 2026-09-25
tags: [merge-conflict, semantic-conflict, docs, jengo-live-meeting, api-keys, invariant]
relevance_to_jengo: "conflicts with develop, rebase, no content changes" reviews read as mechanical, but the conflict markers only show where two sides touched the same lines; they say nothing about prose a sibling merged elsewhere that is now false
---

# The pattern

PR #54 made API keys able to carry an opt-in `meetings` write scope and made a live meeting's transcript readable
through REST. The review bounce said "conflicts in lib/api-keys.js, deploy_update.py, AGENT_PROGRESS.md; no content
changes requested". Those three were resolved in minutes (combine both export lists, keep all manifest entries, keep
both progress entries).

But develop had meanwhile gained (PR #49, task 4000) a whole README section "Using the meeting tool from an agent"
plus an `unrecognised()` error hint in `lib/api-keys.js`, and those sentences were written for the world BEFORE
this PR:

- "Keys ... are **read-only**"
- "their live transcript is WebSocket-only, so read it after the meeting ends"
- "A key has no write scope; adding one would need a separate, explicitly approved change"
- the 401 hint "keys are read-only"

None of these lines conflicted (git merged them cleanly, they sit in regions this PR never touched), and no test
asserted them, so CI stayed green. They were simply false the moment the merge commit existed, and they would have
been the first thing a user reading the merged README hit.

# How to apply

After resolving the textual conflicts and BEFORE committing the merge, take the invariant your PR changes and grep the
files develop added or changed since your branch point for its words:

    git diff <old-merge-base> origin/develop --stat            # what develop touched
    git grep -n -i "read-only\|websocket-only\|no write scope" -- README.md docs lib server.js

Fix each hit in the same merge commit (say so in the message) rather than in a later PR: the prose is part of what
this PR now makes true or false. Do the same for error strings, since tests on the OTHER side often only match a
regex fragment of them (here `/not a meeting-tool api key/` and `/read-only/`), so wording that stays compatible with
those fragments can be edited safely, while the fragment itself must survive.

# Also seen this round (recurrence, not new)

`test/calendar-endpoints.test.js` (3554) and `test/folders-api.test.js` (3553) both hard-code port 3981 on develop.
`node --test` runs files in parallel, so the first full run on the merged tree failed 4 calendar tests with 401s and
the rerun was clean. Same class as review-sibling-test-files-hardcode-same-port-collide-only-after-merge-4000.md;
still unfixed on develop at 2026-09-25. Do not read a burst of 401s in an unrelated test file as a regression from your
branch: check the ports first, then rerun.

# Related

- jengo-live-meeting-4014-merge-taking-develop-side-drops-branch-env-wiring-and-fast-test-poller-flake.md (semantic
  conflict hidden in a config file; this one is the prose analogue)
- jengo-live-meeting-mcp-control-3929-opt-in-key-scope-fake-openai-base-url-and-8dot3-tmpdir-libuv-crash.md
