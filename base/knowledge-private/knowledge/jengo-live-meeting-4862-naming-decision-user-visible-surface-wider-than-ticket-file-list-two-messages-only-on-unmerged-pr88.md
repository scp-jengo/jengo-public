---
title: jengo-live-meeting 4862 - naming/wording ticket: the user-visible surface is wider than the ticket's file list, and two of five messages exist only on an unmerged PR
source: JengoWork task 4862 (backlog refinement, board 6), 2026-10-04
type: pattern
date_integrated: 2026-10-04
tags: [jengo-live-meeting, naming, i18n, auth-messages, decision-proposal, needs-input, refinement, git-bash]
relevance_to_jengo: any "pick one name / rewrite the words" ticket; the file list in the ticket undercounts, and the evidence for the real name sits outside the repo
---

# 4862: product names and sign-in wording (decision proposal, not a spec)

## Situation
the owner asked (task 4657, round 2) what the products are called and what users are told about accounts and sign-in. The ticket lists three files (`public/index.html`, `public/login.html`, `public/js/i18n.js`) and says "the owner confirms". Refined to a decision proposal (D1-D4, A/B/C, recommendation) and moved to `needs input` with a one-page PDF (names + 5 sentences, EN and NL).

## Reusable findings
1. **The ticket's file list is the 60% case.** `git grep -c` of every name variant over `origin/develop` found user-visible hits outside the three files: the sign-in button label comes from the provider registry (`lib/auth.js` `name: 'Jengo IAM'`), the account page (`pages.js` `providerName`), the integrations list (`server.js`), two comments the app writes onto users' JengoWork tasks (`server.js` "Meeting-update via ..."), the calendar platform label (`lib/google-calendar.js` `jengo: 'Jengo Live'`), the favicon `aria-label`, plus header comments in `mcp/*` and `lib/chatgpt-connector.js`. A "no old name comes back" test written against only the three files would have passed while the login button still said "Jengo IAM".
2. **Evidence for which name is already real lives outside the repo.** This session's own connected-MCP list shows the Claude connector as "Jengo Meet"; the board, task titles and the transcript front matter (`projects: ['Jengo Meet']` in tests) say the same. The in-app strings (most visible: "Jengo Meet AI") were the outlier. Check connector names and board names before recommending a name.
3. **A name-ban test must scan shipped files only.** `test/jengo-runs.test.js` uses "Jengo Live Meeting" as the name of a real JengoWork board in a fixture; that is data, not user text.
4. **Messages can exist only on an in-flight branch.** `git diff origin/develop...origin/feat/4657-verified-email-allowlist -- public/js/i18n.js | grep '"auth\.'` showed `auth.errEmailUnverified` and `auth.errLocalClosed` exist only on PR #88's branch -> PR #88 is a hard predecessor of the wording work. "Session expired" has no message at all (the client silently redirects to `api/auth/login`); adding the key now would orphan it, so wiring stays with the sign-in-flow task (4861).
5. **Contact placeholder.** "Ask the administrator" is only fixable by naming a person or mailbox; proposed a setting (`ADMIN_CONTACT`, fallback "the person who invited you") rather than hard-coding a name. Messages use `{domains}` (allowed email domains) instead of a company name so tenants see their own domain.

## Host traps hit
- `gh pr view 88 --repo <github-org>/jengo-live-meeting` fails here (ambient token belongs to another account). Use `git fetch origin` + `git merge-base --is-ancestor origin/feat/<branch> origin/develop` for merge state.
- Git Bash mangles `git show origin/develop:.env.example` into `origin\develop;.env.example`. Use `MSYS_NO_PATHCONV=1` and `git show "origin/develop:./.env.example"`.
- The local clone sits on `master` while the real base is `origin/develop`; read everything via `origin/develop`.
- The refinement skill file is now 718.8KB; see [[clickup-refinement-skill-file-oversized-embedded-fixes-silently-missed]] (update below).

## Procedure that worked (JengoWork needs-input)
PUT name+description alone (no value/effort, so it cannot auto-advance) -> POST decision-proposal comment -> POST one-page PDF to `/api/items/{id}/attachments` (re-GET lists it) -> PUT `needs input` (200, no gate) -> separate PUT of value/effort/intent_confidence/risk -> re-GET shows status still `needs input` -> score-rationale comment.

## Cross-links
[[jengo-live-meeting-4657-verified-email-allowlist-pr88-default-b-built-unanswered-abc-needs-input]], [[jengo-live-meeting-orphaned-i18n-key-reveals-unwired-feature-4355]], [[needs-input-human-override-requests-decision-options-not-rediagnosis]]

## Left open
the owner: D1-D4 (reply OK or slot+letter). Renaming the JengoWork board and Claude connector (if D1 is not "Jengo Meet") is outside the repo.
