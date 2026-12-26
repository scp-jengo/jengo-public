# JengoKnowledge 5517 - graph/plotly endpoint: review recipe + the score-gate bounce loop

Task 5517 (board 75): `GET|POST /api/projects/{slug}/graph/plotly?maxNodes=80` in `EntitiesController` - top-N best connected entities, deduplicated edges, server-side Fruchterman-Reingold layout, ready Plotly `data` array (edges trace + nodes trace) for the Mendix demo. PRs #65 (endpoint) and #66 (POST alias) were already merged and deployed (backend-only, commit 2c222b9) when the REVIEW dispatch ran, so the review was verification, not merge. Verdict APPROVED, task -> testing, review_confidence 80, test_confidence 72.

## Verification recipe that worked (reusable for any "server computes a client-ready payload" endpoint)

1. **Merged-code identity**: `git diff <deployed-commit> <develop-head>` was empty, and `/api/health` reports the live commit - so what runs is what is on develop.
2. **Cross-check against a sibling endpoint, not against the code**: the 80 nodes (label, classUri, relation count parsed from `hovertext`) were set-equal to `/entities?page=1&pageSize=80` (`QueryAsync` orders by relation count in the DB). That proves "top-N best connected" and the relation counts without trusting the new code's own arithmetic.
3. **Payload invariants from the live JSON**: no NaN, 440 distinct edge segments / 0 self loops, min node distance 29.9, byte-identical on repeat calls (deterministic layout) and GET bytes == POST bytes, maxNodes 5 -> 10 nodes, 1000 -> 300, 401 without/with a bogus key, 404 for an unknown slug, 52-83 ms.
4. **Real consumer render**: the python `plotly` package is not installed here, but headless Playwright + a local `http.server` + the plotly.js CDN build (`cdn.plot.ly/plotly-2.35.2.min.js`) renders the saved JSON in seconds: 80 marker points, 25 labels, no console errors. This is the only check that proves "ready Plotly data array" for real (property names are validated by plotly.js, not by reading the C# anonymous types).
5. Read the entitlement/auth middleware before trusting a new route: `EntitlementMiddleware` keys on the `/api/projects/{slug}` prefix and `AuthMiddleware` does no HTTP-method gating, so the new route (and its POST alias on Read scope) inherits both gates for free.

## Findings (non-blocking, named in the task comment)

- 95 of 440 drawn segments are reverse duplicates (A->B and B->A overlap); deduping on the unordered pair would trim ~20 %. Lesson 7 (HANDOFF.md) is about duplicate edge ids for React Flow and is satisfied.
- All project relations are loaded into memory (2 ints each) instead of scoped to the node ids like `QueryEntities` does; 52-83 ms live, fine until a project has ~100k+ relations.
- No automated test for the endpoint or the layout (the test project has no WebApplicationFactory; controllers are covered by Python e2e on a scratch instance). 541/541 existing tests pass on develop head.
- No AGENT_PROGRESS.md entry for 5517 on develop.
- Mendix CustomChart rendering was verified only by the implementer (HP machine, not reachable from the dev server).

## The score-gate bounce loop (repeating failure mode)

Before this review the thread held ~90 identical `[SCORE GATE] ... missing review_confidence` comments, one every ~65 s for hours, while the task sat in `review`: some non-review automation kept retrying the `testing` move, the one automatic repair attempt could not supply `review_confidence` (a REVIEW-stage field), and each failure posted a new comment. The loop only ended when a REVIEW dispatch set `review_confidence` in the same PUT as `status: testing` (HTTP 200, no `err`, scores echoed). Reviewer takeaway: on a review-status task with a wall of SCORE GATE comments, do not read them for content - verify the work, then send `{"review_confidence":N,"test_confidence":M,"status":"testing"}` in ONE PUT and re-GET. Related: [[taskmanager-score-gate-later-stage-field-blocks-todo-testing-jump-3405]], [[jengowork-score-gate-review-confidence-required-for-testing-lane-transition-1616]].

## Access notes

- Repo `<github-org>/jengo-knowledge` needs the <ci-account> token (vault); the ambient gh account (<ambient-account>) gets "Could not resolve to a Repository". A scratch shallow clone works without storing the token: `git -c http.extraheader="AUTHORIZATION: basic <b64 x-access-token:TOKEN>" clone --depth 30 --branch develop ...`.
- Mendix demo key = vault entry (`vault-api.py credential <project> <id>`; the scoped key id reads `/entities`, `/sparql-lite` and `/graph/plotly`).
- Windows Python cannot write to `/c/...` MSYS paths; use `C:/temp/...` in `python -c`.
