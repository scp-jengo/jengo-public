---
title: TaskManager 4968 slice 2 (notice inbox UI) - drive an admin-only screen as a named person with a key header, reseed per run, and a card/badge class clash only a screenshot sees
source: JengoWork task 4968 (<github-org>/taskmanager PR #285), 2026-10-07
type: pattern
date_integrated: 2026-10-07
tags: [taskmanager, playwright, scratch-instance, api-key, css, verification, abandoned-wip, lane-gates]
relevance_to_jengo: Extends the 4966 scratch-instance recipe with the one trick that lets a single browser run cover both a role-holder's view and an approver's view, and records two traps (consumed test state, shared class names) that green unit tests cannot catch.
---

# What was new in this session

## 1. One browser run, two people: `extra_http_headers` with a personal API key
The dev-login cookie human is NOT admin ([[taskmanager-scratch-instance-dev-human-is-non-admin-seed-agent-key-and-users-via-sqlite-4966]]),
so an approver-only panel (here the held list, `GET /api/routing/held` = 403 for the cookie user) never renders.
Fix without touching code or config: seed a person plus an `ApiKeys` row straight into the scratch SQLite, then open
a Playwright context with `extra_http_headers={"Authorization": "tm_..."}`. Every SPA fetch then authenticates through the
API-key handler; `IamAuthorization.IsAdmin` is true for any key (it tests `IsAgent(ctx)`, the transport), while the key's
`User` row decides who "me" is. So Anna (a non-agent person with a role) sees HER notices AND the admin-only list in the same
session; the cookie context (the dev human) shows the non-approver view, and there the UI must stay quiet on the 403 (no routing
error banner). `index.html` and assets need no auth, so the header on the whole context is fine.
Note the front-end `isAdmin` is `iamRoles.includes('admin') || !iamRoles.length`: a person with no IAM roles looks like an admin
to the UI, so any admin-only fetch must tolerate a 403 (remember it and stop polling it).

## 2. A browser run consumes its own test state - reseed, do not re-run
Mark read, release and reject change the data the script asserts on ("starts unread", "held list has 2"). Re-running the script
on the same DB failed on exactly those lines and looked like product bugs. Make the chain reproducible: kill the scratch PID,
delete `scratch.db*`, start the DLL, dev-login once (creates user 1), then seed -> HTTP scenarios -> browser. Same rule for the
HTTP scenario script (dedupe makes a second run behave differently).

## 3. Selector facts for this app
- The sidebar "Inbox" entry is a `<button>` whose accessible text includes the badge ("Inbox 3"): `get_by_role("button", name=re.compile(r"^Inbox"))`.
  An ancestor-of-text XPath timed out.
- At 390px the sidebar is a sheet behind a "Toggle Sidebar" button and it covers the page: open it, click Inbox, press Escape, THEN screenshot
  (the first 390px screenshot only showed the open sheet and proved nothing about the content).
- A notice whose source link is `https://...` opens a new tab (`window.open`, noopener). Stub the host with `context.route("https://example.test/**", ...fulfill)`
  or `popup.url` is `chrome-error://chromewebdata/`.

## 4. The class-name clash that vitest cannot see
The card got `routing-kind-fyi` (a modifier) while the small badge inside it used the same name for its grey background, so FYI
cards rendered grey and Action cards white. jsdom does not load App.css, 15/15 component tests stayed green; it showed up on the
desktop screenshot and was confirmed with `getComputedStyle(...).backgroundColor`. Rule: modifier classes on a container use a
different prefix (`routing-card-fyi`) than the child badge classes (`routing-kind-fyi`).

## 5. Verify an inherited claim with a mutation, not a re-read
The adopted progress entry said "fallback test fails with the fallback removed". Replaced the one `if` with `return own;`, ran
the routing tests: 2 fail (the fallback test and the held-list recipients test), restored byte-identical (`cmp` against a backup).
Same entry's vitest count was off by one (352 vs 353) - re-run counts, as in the 4966 note.

## 6. Lane gates behaved exactly as in the 4789 note
The dispatch left the task at `todo`. `PUT status=busy` first, one comment AFTER it, then one PUT with
`implementation_confidence` + `review` landed with no 422 ([[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]).

## Connections
[[taskmanager-review-4968-pr283-routing-core-merged-crlf-flip-check-then-act-dedupe-race-ui-slice-left-to-todo]],
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]],
[[live-concurrent-worktree-detection-via-repeated-diff-growth]] (the worktree had ~1100 uncommitted lines, nothing modified for 32 minutes, a draft PR with only a placeholder commit: adopted after two identical `git status` hashes).
