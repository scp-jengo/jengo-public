# Jengo Cloud Workspace legal concept (task 1164), round 2: audit EVERY absolute claim against the code, not only the ones the reviewer cited

Date: 2026-10-22. Repo: <github-org>/jengo-cloud-workspace, PR #77 (`docs/legal/`: AV, DPA, role split). Follows
`jengo-cloud-workspace-legal-concept-docs-absolute-never-claims-vs-headless-vault-key-and-unenforced-eu-location-1164.md`
(the review that sent the task back).

## What happened
The review of PR #77 named four wrong statements (headless vault key, EU-only not enforced, missing controller role, two
missing art. 28(3) AVG elements). Fixing exactly those four would have left two more false statements in the same texts.
Re-reading every "never / all / no / each" sentence against the code found:

- **"Each customer gets its own server, no shared compute between customers"** (DPA Bijlage 3, AV art. 1/4.1) is false for
  **pool nodes**: one the cloud provider server, one Linux account per customer (`image/pool-adduser.sh`: loop-image home with disk cap,
  CPU/memory limits, 0700 unix socket), placed by the control plane (`docs/pool-lifecycle.md`). Both forms now described;
  "which forms do we offer pilot customers" became decision point 6 in `docs/legal/README.md`.
- **Verifiable deletion after 30 days** (DPA art. 8.3) is only partly true: pool accounts keep an archive 14 days after
  release (`PoolRetentionDays`) and an immediate hard delete is manual (`pool-deluser --purge`). Marked `[TBD]`.

## Method that worked (reuse for any legal/compliance text about a system)
1. List every absolute claim (`never`, `always`, `all`, `no`, `only`, `each`) in the drafts.
2. For each, name the code path that would break it and grep for it: credentials (`resolveProfileApiKey`), location
   (`_check_availability`, `b.location` in `portal/provisioner.js`), isolation (pool vs dedicated), deletion
   (`pool-lifecycle.md`), logging, security headers. The security claims in Bijlage 3 (cookie flags, rate limits, CSP nonce,
   session cap) did check out in `portal/server.js`.
3. Also check each doc a legal text cites as proof for what it actually covers: `docs/credential-audit.md` audits only the
   interactive login, and `docs/feasibility.md` ("nooit centraal bij ons") disagrees with the code.
4. Where the code cannot back the claim, do not soften silently: mark `[TBD - nog niet technisch afgedwongen]`, name the
   precondition, and file the engineering task (here: board 31, "Provisioner: enforce an EU-only the cloud provider location allowlist
   (fail closed)").

## JengoWork traps hit on the way out
- An agent cannot raise `implementation_confidence` above a human-set value (HTTP 200 with `err: agents cannot raise
  implementation_confidence above the human-set value (62)... (task 5447)`). I had already announced "62% -> 66%" in a
  comment and had to post a correction. **Do the score PUT first, post the score comment after it succeeds.**
- Board 31 `todo -> review` is refused ("not in the allowed transitions configured for this lane") even though the board
  default list contains review; the working path is the known hop `todo -> busy`, then a comment written by you, then
  `busy -> review` (see `jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md`).
- First `curl -X POST ... -o file` for task creation wrote an empty file while a retry succeeded; count tasks by name
  afterwards before assuming no duplicate exists (there was exactly one, 6249).

## PDF recipe
Playwright chromium (`C:\ms-playwright`, via python `playwright`) + `markdown` (tables, sane_lists) renders the combined
PDF; PyMuPDF (`fitz`) rasterises pages for a visual read-back (the Read tool's PDF path needs `pdftoppm`, which is not
installed). Upload goes through `create_attachment_upload` + `curl -X PUT -T` + `finalize_attachment_upload`; the sha256 is
verified server-side. An agent cannot delete the superseded attachment, so name the new file with a version and say in the
README and the comment which one to use.
