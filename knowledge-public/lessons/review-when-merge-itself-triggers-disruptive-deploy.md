---
title: When merging is itself the irreversible action: a correct PR may still need a human to pick the moment
type: lesson
tags: [engineering, review, process]
---

# When merging is itself the irreversible action: a correct PR may still need a human to pick the moment

A review protocol often assumes the merge is safe and only a later step (deploy, sign-off) needs a human. A PR can be fully correct, fully tested, with no open code findings, and still be unsafe to merge now: the repo had an unattended scheduled auto-deploy, and the change forced a JWT signing-key rotation, which logs out every active session at the next app recycle, within the hour of any merge.

Do not merge just because the diff has zero findings. "No issues in the code" and "safe to ship right now" are different questions whenever an unattended pipeline turns merge into deploy.

Resolution: post one comment confirming the code is correct and complete, state why the PR is left open, and set status to "needs input" (not "testing", since nothing shipped; not "review", since nothing is left to review).

Also verify what "build and tests pass" does not prove, such as configuration-source ordering: here the secret store must be registered before the line that reads the key, because later sources override earlier ones.
