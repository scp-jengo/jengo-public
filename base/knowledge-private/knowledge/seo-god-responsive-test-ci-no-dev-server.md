---
id: seo-god-responsive-test-ci-no-dev-server
tags: [seo-god, ci, false-signal]
domain: seo-god
---
# SEO God: "Mobile Responsive Testing" / responsive-test CI jobs always fail (pre-existing, unrelated to any PR's diff)

**Learned:** 2026-08-03, task 869ceckdr (Bulk Operations Manager, PR #628)

## Symptom

Every `responsive-test (<breakpoint>)` job under the "Mobile Responsive Testing" workflow on
`owner/seo-god` PRs fails with:

```
Error: page.goto: net::ERR_CONNECTION_REFUSED at http://localhost:3000/
```

## Root cause

The workflow runs `npx playwright test responsive-test.spec.js` directly against
`http://localhost:3000` (or `$SERVER_URL`) without ever starting a dev server first — no
`npm run dev &`, no `wait-on`, nothing. It is structurally guaranteed to fail on every run,
regardless of what the PR's diff touches. Confirmed on PR #628 both before and after a
backend-only one-line fix: identical `ERR_CONNECTION_REFUSED` failure, unrelated to the code
change.

## How to use this

When reviewing/verifying a seo-god PR and `gh pr checks` shows `responsive-test (*)` failures:
do NOT treat this as a signal that the PR broke something. Check the failure log once
(`gh run view --repo owner/seo-god --job <id> --log-failed`) to confirm it's the same
`ERR_CONNECTION_REFUSED` pattern, then rely on the OTHER checks instead — `Backend Tests`,
`Build Backend Release`, `Build Frontend Production`, `Frontend Tests & E2E`, `Security Scan`,
`parallel-tests (...)`, `static-analysis` are all real and meaningful. If those are green plus
your own local build/test run, the PR is verified regardless of the `responsive-test` red X.

This is a repo-level CI gap (the workflow needs a `npm run dev` + `wait-on` step, or to point
at a deployed preview URL) — not something to fix inside an unrelated task's PR.

## See Also

- Jengo memory: "SEO God repo locations and prod URL" (base clone C:/buildagents/seo-god)
