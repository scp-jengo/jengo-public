# Debate Thermometer: sortable overview (task 3802, PR #2) + two PRs editing the same route

**Date:** 2026-09-20 | **Board:** JengoWork 73 | **Level:** 1-2 (code pattern + concurrent-PR handling)
Repo/PR access mechanics (SSH alias, vault PAT, deployed venv python for tests) are in
`debate-thermometer-topic-tags-3803-implementation-pr-access-llm-dedup-lessons.md`; not repeated here.

## Design that held up
- Sort lives in `storage.sort_reports(items, sort)` + `parse_sort()`; `list_reports()` stays newest-first (the `/health` count and any other caller are untouched). The route only reads `?sort=`, builds three plain links, passes the sorted list.
- Sort on exactly what the card badge shows (`debat`, fallback `gesprek`), which `list_reports()` already flattens into `temperature`.
- Python's `sorted(..., reverse=True)` is stable, so "ties newest first" in BOTH hot and cold falls out of pre-sorting newest first and then sorting the scored subset; unscored measurements are appended last for both directions (never sort `None` against numbers).
- `0` is a real temperature: use an `isinstance(number)` check (excluding `bool`/NaN), never truthiness.
- Link builder must copy every other query param (`request.args.items(multi=True)` minus `sort`) so it composes with the tag filter of the sibling PR. `urlencode(..., safe=",")`, and remember Jinja HTML-escapes `&` to `&amp;` in the href, so tests must `html.unescape` before comparing.

## Two open PRs on the same route: trial-merge before you finish
PR #1 (tags, 3803) and PR #2 (sorting) both edit `index()` and `index.html`; the task text even said "3802 must read `?sort=`". Stacking on the unmerged branch was wrong (repo memory says base on `master`), so the conflict is unavoidable and lands on whoever merges second. What removes the risk in advance:
1. `git worktree add -b tmp/combo <path> <my-branch>`, `git merge --no-commit agent/<sibling>`, resolve (here: purely additive, keep both blocks, call `topic_tags.facet(storage.sort_reports(...), selected)`), run BOTH test suites. 52/52 passed, so the resolution is proven and can be quoted in the PR body.
2. Remove the throwaway worktree and branch afterwards (`git worktree remove --force`, `git branch -D`); nothing was pushed.
3. The trial merge caught a real defect in MY test, not the code: the "links keep other params" test used a made-up `?tags=a,b`, which after the sibling lands filters to zero measurements, so the grid and sort bar correctly disappear and the test crashed. Fix: use a neutral pass-through param (`?ref=a,b`) so the test means the same before and after either merge order. Rule: a test must not borrow a parameter the sibling feature will start interpreting.
- Also expect an `AGENT_PROGRESS.md` add/add conflict when two sessions each create it on a repo that had none; resolution is keep both sections.

## Small operational notes
- TaskManager (`tasks.a client project.com`) returned HTTP 503 for ~10 s mid-session (IIS `Service Unavailable`, HTML body, so `json.load` failed with "Expecting value"). A 10 s backoff retry succeeded on the second try; always check the status code before parsing when a JSON parse suddenly fails.
- Local browser check on a `BASE_PATH=/debat` app: IIS strips the prefix in production, so locally either run without `BASE_PATH` or expect 404 on prefixed links. `BASE_PATH=/debat` passed as a Git Bash env prefix was rewritten to `C:/Program Files/Git/debat` (see `msys-env-var-path-conversion-and-shared-host-file-lock-workarounds.md`; `MSYS_NO_PATHCONV=1` fixes it).
- `$!` in Git Bash is the MSYS PID; the real listener PID came from `netstat -ano | grep :<port>`. Kill only that.

## Reuse
For any "second feature on the same route while the first is in review" task: base on trunk, keep the new logic in a pure helper (`storage`/module function) so the route/template diff stays tiny, trial-merge against the sibling in a throwaway worktree, and write tests that are independent of the sibling's query params.
