# jengo-live-meeting 3554 review: an allow-listed feed carries the field the design "excluded", and two PRs bumped SCHEMA_VERSION to the same number

Task 3554 (Calendar Join?/Flexible? toggles, video-calls-only filter, Load more), PR <github-org>/jengo-live-meeting#51, reviewed and squash-merged into `develop` 2026-09-24 (merge commit fa3c9f7).

## Finding 1: excluding a route from the API-key allow-list does not exclude the data

`server.js` carried a comment: the new `/api/calendar/preferences*` routes are "deliberately outside the API-key allow-list ... a key gets the events, as before, but neither reads nor writes what people decided about them". The routes really are unreachable for a key (`apiKeys.allows` is GET/HEAD only and matches `READABLE`, which lists `/api/calendar/events` and not the preference routes). But the same PR made `GET /api/calendar/events` attach `preference` to every event, and that route IS on `READABLE`. So a read-scoped key reads every stored Join?/Flexible? answer through the feed. Tenant scoping still holds (`tenantOf(req)` uses the key's tenant), and the data is low-sensitivity, so it was a wrong comment, not a defect: corrected the comment instead of stripping the field.

Generalisable check: when a design says "role/key X must not see data D" and enforces it by leaving D's own routes off an allow-list, grep every allow-listed response for D being merged in. An allow-list gates paths, not fields.

## Finding 2: two sibling PRs both set SCHEMA_VERSION = 6

PR #52 (folders, 3553) and PR #51 (calendar prefs, 3554) each bumped `SCHEMA_VERSION` from 5 to 6 in `lib/db/index.js`, plus each added a name to `module.exports`. Git reported both as conflicts. In this repo `open()` runs the whole idempotent `schema.sql` (CREATE ... IF NOT EXISTS) on every start and only stamps `schema_version`, so a duplicate 6 would have been harmless at runtime; the honest resolution is still 7 with both comments kept, so the number says how many migrations exist. `test/db.test.js` asserts against `db.SCHEMA_VERSION` (not a literal), so no test edit was needed.

## Verification notes (Windows dev host)

- First full `node --test` run on the merged tree had 3 failures in `test/folders-api.test.js`; the file passes alone and in two further full runs (377/378, only `iam-only.test.js`, the known libuv teardown crash). Treat a one-off red on this shared host as possibly cross-session interference, re-run before concluding.
- `playwright.config.js` (fixed port 34577, scratch under the 8.3 tmp path `ADMINI~1.WIN`, `rmSync` in every worker = task 4038): reviewed with an untracked config copy using its own port and a scratch dir under `C:/temp/<task>/`, wipe only when `TEST_WORKER_INDEX` is unset. 33/33 passed. Deleted the copy afterwards.
- Live check per the ticket's own How-to-test: real server, scratch DB, PUT/GET, kill by PID, restart, GET: preference survived; both-off deletes the row.

Related: memory jengo-live-meeting-3554-calendar-prefs-pr51-review-develop-trunk-windows-red-4038, knowledge `google-calendar-events-paging-cursor-must-carry-the-query-window-3554`, `jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554`.
