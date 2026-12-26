---
name: jengowork-comment-crossrefs-task-by-frontend-url-slug-resolve-via-list-dump-1628
description: A JengoWork comment can point at a needed asset/decision via a bare frontend URL (.../board/{boardId}/task/{slug}) instead of a numeric task ID — GET /api/v2/task/{slug} 404s (it only accepts numeric IDs), resolve by scanning a GET /api/v2/list/{listId}/task dump for a matching url field
metadata:
  type: project
---

Task 1628 (a client Insights, JengoWork board 2, "BCC label seal") had a comment reading
"this task contains a zip with the right image <internal-url>"
— pointing at a completely different, unrelated-looking task (no shared keyword, no numeric ID
anywhere in the URL) as the actual location of a promised asset.

**The trap**: `GET /api/v2/task/ZmdRKn8tfm` does not work — that path segment is the frontend
router's own short/opaque slug, not the numeric task ID the REST API expects. It returns
HTTP 200 with the SPA's `index.html` shell (same silent-200-not-an-error shape as the
`/api/items/{itemId}/attachments/{id}` wrong-download-URL trap in
`[[jengowork-attachment-download-url-not-under-items-prefix-3053]]`) — nothing about the
response signals "wrong ID format," it just looks like an empty/broken task.

**The fix**: JengoWork tasks carry BOTH a numeric `id` and a `url` field
(`<internal-url>{boardId}/task/{slug}`) in every task object. There is
no reverse-lookup-by-slug endpoint, so resolve it by dumping the whole list and matching the
`url` field:
```
GET /api/v2/list/{listId}/task?include_closed=true
# then, client-side: find the task object whose .url contains the slug from the comment
```
On task 1628 this surfaced task 3053 ("homepage missing components from design," status
`backlog`, zero keyword overlap with 1628's own title/description) as the real location of the
promised `BCC emblem.zip` — a design asset a third party had attached to a broader unrelated ticket about
homepage components, not to the seal-specific ticket that was actually waiting on it.

**Why this matters beyond the one task**: a "waiting on X" / "see task Y for the asset" comment
is common on design-dependency tickets in this system, and a human posting it from the browser
naturally copy-pastes the address-bar URL, not the numeric ID — so this slug-resolution step
should be treated as a normal, expected part of chasing that kind of cross-reference, not a
one-off oddity. A same-day correction comment on the referenced task (3053) also mattered here:
its first comment guessed "SVG available besides WhatsApp delivery," but a follow-up comment
minutes later corrected that to "the emblem pack is already attached... no WhatsApp delivery
needed" and named the actual attached files — always read a cross-referenced task's own full
comment thread, not just its description, since the most specific ground truth can arrive as a
same-day self-correction.

## Connections
- `[[jengowork-attachment-download-url-not-under-items-prefix-3053]]` — same task's attachment
  itself, once found, needed the sibling download-endpoint fix documented there
  (`GET /api/attachments/{id}`, flat, not nested under `/items/{itemId}/`).
- `[[a client-platform-base-repo-develop-diverged]]` — unrelated mechanism, same session: reading
  the base repo before `git fetch` showed a shield-badge markup that a same-day sibling refactor
  (task 3038, commit `1089ed39`) had already incidentally removed; the worktree created from a
  freshly-fetched `origin/develop` showed the true current state. Both gotchas hit in the same
  session are reminders that this repo's/system's ground truth moves fast enough that "what I
  read five minutes ago" is not a safe assumption without a fresh fetch/list-dump.
