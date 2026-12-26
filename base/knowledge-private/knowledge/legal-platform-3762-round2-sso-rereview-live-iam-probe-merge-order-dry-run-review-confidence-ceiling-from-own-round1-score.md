# Legal Platform 3762 round 2: SSO re-review against the live IAM, merge-order dry run, and a review_confidence ceiling made by my own round-1 score

Date: 2026-10-22. Task 3762 (role login + Jengo IAM SSO), PR <github-org>/legal-platform#2, head 6f4be4f, squash-merged to develop as 89f4af9. Task moved review -> testing.

## What the re-review did (reusable recipe for an OIDC consumer PR)

1. Do not trust the updated stub. Run the app's OWN discovery/auth code read-only against the live IAM
   (`auth._discovery(cfg)` with IAM_ISSUER written with and without the trailing slash, plus a wrong issuer),
   load the live JWKS with `jwt.PyJWK`, and build the authorization URL with `start_login`.
2. Probe every endpoint the code DERIVES rather than reads from discovery (here userinfo = token endpoint with `token`
   replaced by `userinfo`). Compare against a made-up path on the same host: the real endpoint answered 401 with an
   OpenIddict `WWW-Authenticate: Bearer error=...`, the made-up path answered 200 `text/html` (the SPA fallback). A bare
   200/401 check without that control would not tell the two apart.
3. Read the IAM controller for the wire shape (iam-system `AuthorizationController.Userinfo`: `email_verified` is
   `user.EmailConfirmed`, a JSON bool, only with the `email` scope). A strict `is True` check fails closed on it.
4. Mutation-test the guards in a throwaway detached worktree (5 mutations: document join, session claim, dossier
   ownership, `iss` from stripped config, `email_verified` ignored -> 1, 3, 2, 11, 2 test failures), then `git checkout`
   the files. Note `sed -i` on a CRLF file rewrites every line ending; restore with git, never commit from that tree.

## New attack surface from "claim the first-used id" designs

A "claim the first-used id" design makes any client-chosen string a primary key and renders it in a staff view. Probe such ids with quotes, markup, backslashes and path fragments: template autoescape handles most, but an id embedded in an inline script string can still break the page. The cheap fix is a charset check on the id; a client-chosen timestamp id can also be squatted by another client. Server-made ids are the real fix.

## Merge order between two open PRs on the same file

PR #3 (3761 tenant foundation) was already CONFLICTING with develop. A throwaway `git merge --no-commit` of #3 into #2's head
(then `merge --abort`, `worktree remove`) showed ONE hunk in the `app/main.py` header plus the AGENT_PROGRESS.md add/add. With
the other PR already needing a resolve, merging the mergeable one first minimises total conflict work. The DoD line "hard
predecessor merged" was met in substance (per-office DB/settings/uploads were on develop via the earlier feat/multi-tenant
merge, per 3761's own comment) but not literally; say so in the verdict comment instead of silently ignoring it.

## Score and gate mechanics

- `PUT review_confidence=72` returned HTTP 200 with `{"err":"agents cannot raise review_confidence above the human-set value (35); only a human may raise it (task 5447)"}`.
  The 35 was MY OWN round-1 score: the agent API key maps to the human user, so the server treats it as human-set.
  Consequence: a send-back review that writes a low provisional review_confidence makes that number the ceiling for every
  later re-review of the same task. If the honest round-1 number is low, accept that cost knowingly (it routes attention to a
  human) and state the real post-fix judgment in the comment; I posted a correction comment because my verdict comment had
  already claimed 72% (comments cannot be deleted - write the comment AFTER the PUT outcome is known).
- The status PUT to `testing` first returned the `completion_evidence` gate with `evidence_unverifiable` ("GitHub could not
  be reached"). The PR was already linked (`get_task_github_refs` showed it under manual_pull_requests). One retry after
  ~20 s landed. Do not re-link or loop; one retry.

Related: [[taskmanager-6144-pr-already-open-from-other-session-finish-clickup-side-and-board3-implementation-confidence-capped-at-human-set-value]], [[jengo-cloud-workspace-legal-concept-docs-round-4-review-range-belongs-to-windows-mode1-path-lowering-human-set-score-works-1164]], [[jengowork-score-gate-review-confidence-required-for-testing-lane-transition-1616]].
