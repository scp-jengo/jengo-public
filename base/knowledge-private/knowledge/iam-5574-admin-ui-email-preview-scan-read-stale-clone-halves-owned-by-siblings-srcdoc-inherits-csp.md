# IAM 5574 - admin UI e-mail preview XSS: the scan read a stale clone, three of its four asks already had owners

**Task:** JengoWork 5574 (iam-system, BACKLOG refinement, 2026-10-14). Result: refined, value 13 / effort 3 / urgency 5 / risk 15, intent_confidence 74.

## Core Claims

- A security-scan finding is a snapshot of whatever checkout the scanner read. The local base clone was **26 commits behind `origin/develop`**, so the finding described a gap (no server-side HTML sanitisation) that develop had already closed (sanitising on save, in a startup clean-up and on the public endpoints). Reading `origin/develop` via `git show`/`git grep` (not the working tree) is what exposed it.
- A **client-side sink can remain** even when the server side is sanitised: a live preview that renders editable HTML through an innerHTML-style sink is still a self-XSS/paste-a-snippet risk regardless of how clean stored data is. A grep for the sink pattern makes a Done-when checkable.
- The finding bundled four asks. Three already had an owner on the same list (an authorization ask, a server sanitiser, a CSP/security-headers ask). The fourth, token storage hardening in the admin client, had **no owner anywhere**. The refined task was narrowed to the unowned slice (sandboxed-frame preview); the unowned item was named as untracked and left for the owner to file instead of silently dropped or silently absorbed.

## Mechanism worth reusing

- `<iframe sandbox="" srcdoc=...>` (no allow- tokens) makes scripts and event handlers impossible regardless of sanitiser bugs and needs no dependency; DOMPurify was the other option the finding offered.
- An `srcdoc` document **inherits the embedding page's CSP**. a planned CSP that allows self/data/https images and inline styles is exactly what an e-mail preview needs; a stricter CSP would silently blank tenant logos in the preview. Any later CSP change must be checked against the branding preview.
- Interpolating a user-chosen colour into the srcdoc needs a hex check - the frame is isolated, but the srcdoc string itself is an injection point.

## Small operational traps seen

- The ticket URL's last segment is a board-scoped hash, not the API id: `GET /api/v2/task/<hash>` returns the SPA `index.html` with **HTTP 200**, which then fails JSON parsing. Use the numeric id (5574).
- JengoWork returned 429 on a GET after ~15 quick calls; a bounded retry with back-off (idempotent calls only) cleared it. Build PUTs in a script that asserts length/ASCII before any request.
- Description cap: 2406 chars passed (hard cap 2485 incl. CRLF inflation); first two drafts were 2600 and 2494 and had to be trimmed - measure `len + newlines` before writing.

## Connections to Existing Knowledge

- `iam-system-security-headers-5579-refined-csp-constraints-repo-checklist.md` (CSP side)
- `iam-system-tenantid-route-param-ownership-class-4522.md` (IDOR side)
- Skill `clickup-refinement.md` freshness pre-check and the sibling-scope-overlap check (2026-09-22): this is a third confirmation that security-scan tickets need both.

## Actionable Takeaways

1. For any `[Security]` ticket from the scan: `git fetch` first and read `origin/<default>`; list sibling `[Security]` tickets on the list and match by controller/page name before drafting.
2. When a finding bundles asks, spec only the unowned slice, name the owners of the rest, and say plainly which ask has no owner.
3. Prefer a sandboxed frame over a sanitiser for "preview untrusted HTML" - and check what CSP the frame will inherit.
