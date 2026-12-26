---
title: Two independently-green sibling PRs compose into a test break when one mounts a self-fetching child into a component the other tests with a global HTTP mock
source: JengoWork task 300 (SEO God, Step 14 PhaseAdvancementButton wiring), PR #723 reviewed against sibling task 305 / PR #716 (merged ~2h earlier)
type: pattern
date_integrated: 2026-08-26
tags: [code-review, testing, vitest, mocking, merge-composition, react, seo-god, concurrent-siblings]
relevance_to_jengo: "Extends the STACKED-SIBLING / concurrent-merge review checks with a failure that neither PR's own green suite can see: the break lives only in the COMPOSITION. Both suites are honest; the merged tree is what fails. Also records the convergent-parallel-implementation hazard on sibling 298 (same new file, two authors, no PR yet)."
---

# Two independently-green sibling PRs compose into a test break when one mounts a self-fetching child into a component the other tests with a global HTTP mock

## Core Claims

1. A PR that mounts a NEW self-fetching child component (`useEffect` → `axios.get('/api/.../phase')`)
   inside an existing parent is correct on its own branch, and a sibling PR that adds tests for that
   parent using a GLOBAL `vi.mock('axios', { get: vi.fn().mockResolvedValue(PARENT_PAYLOAD) })` is
   correct on its own branch — but on the merged tree the parent's mock now also answers the child's
   fetch with the parent's payload shape, and the child throws on the first field it expects
   (`status.reasons.join` → `TypeError: Cannot read properties of undefined`).
2. Neither PR's own verification can catch this. PR #723 ran 138/138 (before #716's 6 widget tests
   existed); PR #716 ran 140/140 (before #723 mounted the button). The failure exists only after
   `git merge origin/develop` — 3 of 305's 6 widget tests red, on a tree where every individual
   commit was green.
3. The correct fix is in the PARENT's test, not the child: stub the child module
   (`vi.mock('./PhaseAdvancementButton', () => ({ PhaseAdvancementButton: (props) => <stub/> }))`)
   because the child has its own dedicated test file and the parent test's contract is only the
   parent's endpoint. Making the child defensive against a wrong payload (`status.reasons ?? []`)
   would hide a real API-contract violation in production — do not do that.
4. The stub can double as a test seam: exposing the child's callback prop (`onAdvanced`) on the stub
   lets the parent test assert the new parent-side wiring (refetch on advance) without the real
   child — one mock serves both isolation and coverage.

## Key Concepts

- **Merge-composition failure** — a defect that is a property of two changes together, not of either
  diff. Git sees no conflict (different files), CI on each branch is green, and only a build+test on
  the merged head exposes it. Sibling of the STOWAWAY-SEMANTIC-DUPLICATE and
  STACKED-SIBLING-MERGES-INTO-YOUR-BRANCH checks, which also only surface post-merge.
- **Global HTTP-client mock leakage** — `vi.mock('axios')` with a single `mockResolvedValue` answers
  EVERY `axios.get` in the render tree, including children the test author never knew would exist.
  Any later PR that adds a fetch anywhere under the tested component silently inherits that mock.
- **Self-fetching child** — a component that owns its own data load (designed so it can be "dropped
  into any page that knows the id"). Great for wiring flexibility; exactly the shape that trips the
  mock leak above.

## Key Relations

- Root-cause twin of task 305 (`opt-in-wiring-gap-cluster`): both PRs fix "built but never mounted"
  gaps against the same dead `Dashboard.tsx`; 305 mounts the widget, 300 mounts the button inside
  the widget. Their tests collide precisely because they touch the same parent from two directions.
- Convergent parallel implementation on sibling 298 (`fix/298-velocity-alert-wiring`, no PR, status
  `needs input`): it carries its OWN `VelocityPhaseAlertService.cs` + test (filters reasons by keyword,
  reuses `DriftBlocked`/`LowIndexation` triggers, swallows sink exceptions) vs. #723's (dedicated
  `PhaseRegression` trigger, forwards every regression, relies on `VelocityAlertService.RaiseAsync`'s
  own per-sink try/catch). When 298 resumes it hits an add/add conflict; the merged one (dedicated
  trigger, no keyword sniffing) is the version to keep. Named in the task comment, branch untouched
  (different task, may have a session in flight).
- Pre-existing scope gap confirmed and NOT re-fixed: `PhaseService.ShouldAutoRegress` still has zero
  production callers (its own docstring defers to "a metrics watcher introduced in Step 7/8" that never
  shipped). 298's `GscIngestionWorker` change wires low-indexation alerts, not auto-regression. Flagged
  as follow-up, not blocked — the QA bounce listed exactly two gaps and both are closed.

## Architecture / Mechanism

```
VelocityWidget (parent, tested by 305 with vi.mock('axios') → READY_RESPONSE for ALL gets)
  └─ useVelocity(websiteId)            → GET /api/websites/{id}/velocity   ← mock intended here
  └─ PhaseAdvancementButton (new, 300) → GET /api/websites/{id}/phase      ← mock leaks here
                                          status = READY_RESPONSE            (wrong shape)
                                          status.reasons.join(...)           → TypeError
```

Fix shape (parent test only):

```ts
vi.mock('./PhaseAdvancementButton', () => ({
  PhaseAdvancementButton: ({ onAdvanced }) => (
    <button data-testid="stub-phase-advance" onClick={() => onAdvanced?.('Validation')}>advance</button>
  ),
}))
// + one test: click stub → expect(mockedAxios.get).toHaveBeenCalledTimes(2) with '/velocity'
```

Parent-side improvement found by the browser check (not by any test): after a successful advance the
widget's own `PhaseBadge` stayed "Foundation" until the 30s poll. `useVelocity(websiteId, refreshToken)`
+ `onAdvanced={() => setRefreshToken(t => t + 1)}` makes it flip immediately — cheap, testable, and the
kind of "it didn't update" observation that triggers a testing-failed bounce.

## Implications for Jengo

- After merging the base branch into a PR branch during review, ALWAYS run the full frontend test
  suite on the merged head, even when `git merge` reported zero conflicts outside `AGENT_PROGRESS.md`
  and both sides' own suites were green. The implementer's stated count (138/138) was true and is not
  evidence about the merged tree.
- When a sibling PR that merged after the branch point added TESTS for a component this PR now
  modifies (mounts into, adds a fetch under), read the sibling's mocks before trusting a green run
  from either side.
- Prefer stubbing the child in the parent's test over loosening the child's runtime checks.

## Connections to Existing Knowledge

- `sibling-pr-new-test-file-mock-silently-noops-revert-869eed1d8.md` — the mirror-image failure:
  there, a mock added to fix a sibling-induced compile break silently no-op'd the assertion (green,
  wrong). Here, a sibling's pre-existing mock breaks a newly-mounted child (red, honest). Same root:
  global mocks are a shared resource across concurrently-authored tests.
- `review-stacked-sibling-merge-push-rejection-variant-869cf620x.md` — same "re-verify on the merged
  head, not the pre-merge head" rule, different trigger.
- `headless-verify-vite-scratch-entry-playwright-screenshot.md` — the harness used here (scratch
  `harness300.html` + `src/harness300.tsx` mounting `<VelocityWidget/>`, `vite --port 5199`, Playwright
  `page.route('**/api/**')` for `/velocity`, `/phase`, `/phase/advance`); note this repo's vite dev
  server is HTTPS (local cert in `vite.config.ts`), so `ignore_https_errors=True` and `curl -k`.
  Kill by the node listener's PID (`netstat -ano | grep :PORT`), not the `sh` wrapper PID `$!` returns.
- `seo-god-github-cli-all-accounts-revoked-746.md` — a vault-stored token can serve
  PR view/diff/merge when the CLI accounts are revoked; delete the temp file afterwards.

## Actionable Takeaways

1. Review protocol addition (frontend): after `git merge origin/<base>` in the review worktree, run the
   FULL vitest suite on the merged head; a sibling's global `vi.mock('axios'|'fetch')` plus this PR's
   new child fetch is a silent composition break.
2. Fix location: parent test stubs the child module; never loosen the child's payload handling.
3. Use the stub to assert parent-side callback wiring (`onAdvanced` → refetch) in the same test file.
4. Convergent sibling branch with the same new file and no PR: name it in the task comment with the
   dedupe direction; do not touch its branch.
5. Self-fetching children mounted into a polling parent: wire the child's success callback to a
   parent refetch, or the parent's own state visibly lags the action the user just took.
