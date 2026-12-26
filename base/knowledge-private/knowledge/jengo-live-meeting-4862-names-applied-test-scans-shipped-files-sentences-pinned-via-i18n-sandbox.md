---
title: jengo-live-meeting 4862 - names and sign-in sentences applied (PR #92): naming test pins sentences through the i18n sandbox, bounce messages need server-side context
source: JengoWork task 4862, <github-org>/jengo-live-meeting PR #92, 2026-10-04
type: pattern
date_integrated: 2026-10-04
tags: [jengo-live-meeting, naming, i18n, auth-messages, test-design]
relevance_to_jengo: any "rename + reword" ticket; shows how to make wording drift fail a test and what a placeholder-filled message needs from the server
---

# 4862 applied

- the owner answered the decision proposal with one word ("approved") = D1-D4 as recommended; the one-pager PDF on the task (`/api/attachments/<id>`) is the source of the five sentences.
- **Test shape that worked** (`test/naming.test.js`): (1) scan shipped files only (server.js, lib, mcp, public, README, CONTRIBUTING, package.json, .env.example; not docs/tests) for old-name regexes; (2) load `public/js/i18n.js` in a `new Function('window','global',src)` sandbox (same trick as i18n-coverage), `setLang(en|nl)`, call `t(key, {domains:'{domains}',...})` and assert equality with the approved sentence, plus a no-internal-words regex; (3) spawn the real server to prove `ADMIN_CONTACT` reaches `/api/auth/providers`.
- **Placeholders need context the bounce does not carry**: `{provider}` required the Google/Apple callbacks to add `&provider=` to refusals (this also fixed the blank provider name seen in 4861); `{domains}` and `{contact}` come from `/api/auth/providers`, so the login page must set the bounce message AFTER that fetch (setting it earlier prints "ending in , or ask"). `t()` replaces every `{name}` occurrence, so sentence 2 with two `{provider}` is fine.
- Several keys carry one sentence (errDomain/errDomainOauth, errIamOnly/errLocalClosed): keep them separate keys but pin all in the test.
- Browser check recipe reused from [[jengo-live-meeting-4861-sign-in-flows-driven-live-invite-code-lost-expired-session-kills-recording-silently]] (stub issuer harness, `REPO` overridden to the new worktree).
- Related: [[jengo-live-meeting-4862-naming-decision-user-visible-surface-wider-than-ticket-file-list-two-messages-only-on-unmerged-pr88]].
