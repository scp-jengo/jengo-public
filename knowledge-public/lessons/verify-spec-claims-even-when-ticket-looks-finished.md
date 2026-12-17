---
title: A ticket that already reads like a finished spec still needs its technical claims verified in code
type: lesson
tags: [engineering, review, process]
---

# A ticket that already reads like a finished spec still needs its technical claims verified in code

A backlog ticket had a complete Problem/Solution/Done-when/Technical-notes structure but had stalled. Its description said a client method should simply be "ported" to a shared library. Checking the method against the real external contract showed a genuine request-shape mismatch: the client posted `{chatJid, messageId}` while the server's request type expected media URL, key, mime type and session id. Porting it as written would have carried the bug into the shared library.

Lessons:
- A confident, well-formatted description is not evidence that its claims are correct; it may carry an unverified assumption forward.
- "The method exists in the source" does not mean it is correct against the real dependency's contract.
- When the dependency lives in a repo that is not checked out, read the specific file without cloning: `gh api repos/<owner>/<repo>/contents/<path> --jq .content | base64 -d`.

Treat "looks refined" as a reason to verify harder.
