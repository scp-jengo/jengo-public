# Backlog ticket that is a retroactive write-up of finished work: verify live, then the `testing` move can 422 on `completion_evidence` (task 5734, 2026-10-17)

## Trigger
JengoWork board 44 (IAM) task 5734 arrived as `(created) -> backlog` from the owner's own session. The description was NOT a spec: it was a post-hoc record of a fix already merged and deployed (all Done-when boxes ticked, PR #206 merged, "Deployed ... and verified"). Value, effort, urgency, intent_confidence, risk and the other confidence scores were all already set. The LIVE-STATUS GUARD's "low-end blind spot" applies to this shape too: a low orderindex (backlog = 0) is not proof that nothing happened, and it is not only the re-queue-collapse bug that produces it - a human can file finished work straight into backlog.

## What to do (worked)
1. Do not refine and do not PUT the description (pitfall #8 - full replace). Zero comments is normal here.
2. Verify the claims yourself, headless, without creating real data:
   - `gh pr view N --json state,mergeCommit,mergedAt` and `git merge-base --is-ancestor <merge> origin/develop`.
   - Deployed SPA: `curl` the live `index.html`, read the hashed bundle name, grep the bundle for the new call site (`createUser(e){await this.client.post(`/users`,e)}`) and for the handler's error fallback (`e.response?.data?.error||...||"Failed to create user"`).
   - The API prefix is NOT the SPA base: find it with `grep -oE 'baseURL:`\$\{[^`]*`' bundle.js` (here it sits under a sub-path of the deployment). Guessed paths answer 405 from the wrong handler - a 405 is not evidence either way.
   - An anonymous POST to the admin user-creation route -> 401 proves the admin route is registered and enforces auth. A real authenticated create would add a real user to the live IAM, so it stays a named human step.
3. Reconcile status by what you found: verified and passed -> `testing`.

## The gates that got in the way
- `PUT status=testing` returned 422 `{"gate":"completion_evidence","missing":["evidence_unverifiable"]}` with reason "needs a pull request of this task that GitHub can confirm, and GitHub could not be asked right now". Local `gh api` worked at the same moment, so the failure was the TaskManager server's own GitHub lookup ("did not answer", then "could not be reached" on the retry). The reason text says "nothing is wrong with the work". One retry after ~25 s, same result; do not loop. This is a different gate from the score gate (no score field to repair) and from `input_summary`.
- Fallback used: `feedback`. It is a HUMAN-INPUT lane: the next PUT 422'd with gate `input_summary` until the newest comment led with `**What I need from you:** ...`. The real ask existed (a SuperAdmin creates one user and confirms sign-in), so this was honest, not a dodge.

## Mistake to avoid
I posted the consolidating comment BEFORE the status PUT, and it said "Moving this from backlog to testing". The move failed, the task ended in `feedback`, and a second comment had to correct it (two comments where one would do, and the first one is now stale and cannot be edited). Rule: for a target lane that has no comment prerequisite (`testing`), try the PUT first and post the comment after the status lands, so the comment states what actually happened. For input lanes (`needs input`, `feedback`) the comment must come first and lead with the ask. If the target is uncertain, draft the comment in that order, not in advance.

## Also noticed
`risk` read `null` on my first GET and `10` (plus implementation/review/test confidence 90/80/70) on a GET a few minutes later: the creating session was still writing scores. Re-GET before each write, which the guard already says.

## Links
- `backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md` (the guard branch this extends)
- `jengowork-testing-lane-requires-review-confidence-gate-1515.md` (the score-side testing gate)
- `jengowork-testing-status-server-blocked-review-is-ceiling.md`
