---
title: jengo-live-meeting - keeping the invite code (#CODE) through sign-in, and the cheap review probes that proved it (task 4872, PR #100)
source: JengoWork board 6 task 4872 review, jengo-live-meeting PR #100 (74831b9), 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [jengo-live-meeting, sign-in, redirect, fragment, review, merge-tree, 4872]
relevance_to_jengo: any redirect-through-login fix; any review of a PR that has sibling PRs touching the same lines
---

# Why the code was lost, and where it can still be lost

- A signed-out `GET /` is a server 302 to `login.html` (server.js auth gate). A 302 whose Location has no fragment keeps the
  browser's `#CODE`. A JS `window.location.href = 'login'` (logout, index.html) does NOT keep it. So the login page can read
  `location.hash`, but every later hop has to carry the code itself.
- The fix (PR #100): login.html reads `^#([A-Z0-9]{6})$`, appends `?code=` to the IAM/Google/Apple start links, and
  `goHome()` (password form + already-signed-in) goes to `./#CODE`. Server: `inviteCode()` re-validates, Google/Apple keep it
  in the one-time `oauthStates` entry (callback URL cannot choose the target), IAM puts `prefix + '/#CODE'` in the existing
  `returnUrl` slot. A free-form `returnUrl` still wins (the ChatGPT connector uses it) - deliberate.
- Still dropped, by design of this task: provider-refusal bounces (`login.html?error=...`, tasks 4873/4879) and the
  expired-session path in `index.html` `init()` (task 4874).

# Review probes worth repeating for any "redirect target" fix

1. The spec's stub (`tests/fixtures/stub-provider-fetch.js`, preloaded via `NODE_OPTIONS=--require`) also lets a plain Node
   script drive start -> callback with `fetch(..., {redirect:'manual'})` and read the Location header. Use it to cover what the
   spec does not: `APP_PATH=/meeting`, tampering (`returnUrl=//evil`, extra params on the callback), replayed state, a Google
   state spent on the Apple callback, lowercase code, two `code=` values.
2. Prove the new spec can fail: copy only the spec + fixture into a throwaway worktree of `origin/develop` and run it
   (here 5 of 11 failed, the 6 "bad code" cases passed - exactly the claimed split). Remove the copies before removing the worktree.
3. Predict sibling-PR conflicts without checking anything out:
   `git merge-tree --write-tree --name-only HEAD origin/<sibling>`; print the conflicted file from the resulting tree
   (`git show <tree>:server.js | awk '/<<<<<<</,/>>>>>>>/'`) to see whether it is mechanical. Here: AGENT_PROGRESS.md always,
   server.js with #95 and #101 (adjacent lines), login.html clean.

# Transient red to not misread

Right after a full Playwright run in the same worktree, one full unit run showed a 4th red test
(`e2e-isolation: the real transcripts directory holds no test meetings`) beside the 3 known libuv files; it passes alone and
a second full unit run was identical to develop (730/736). Re-run before blaming the PR. Worktree `node_modules` junction
and removal: see [[jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review]] (Update 2026-10-05).

# Hold rule that applied

Merge to develop deploys; the task said "ask first". Approved on the PR, not merged, task moved `review -> feedback`
(needs the agent's own comment first), review_confidence 88 / test_confidence 80.
