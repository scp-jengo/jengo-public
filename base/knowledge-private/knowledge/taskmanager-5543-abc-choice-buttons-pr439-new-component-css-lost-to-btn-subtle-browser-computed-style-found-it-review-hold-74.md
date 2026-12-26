# TaskManager 5543 - A/B/C choice buttons (PR #439): new component CSS lost to `.btn.subtle`; only a real browser saw it

**Date:** 2026-10-16 - REVIEW dispatch - PR #439 (<github-org>/taskmanager, squash 699c4bd), review_confidence 74 / test_confidence 70, task held at `review`.

## What the PR does
Server-side `ChoiceOptions.Parse` (line-start `Option A:` / `A)` / `Choice 1:` / `Optie A:`, >=2 unique keys, max 6, code fences skipped, bare `1)` excluded) feeds `options` on question/decision cards of `GET .../human-view`, parsed from the SAME latest comment the callout shows. The card renders one button per option; a click posts `**Choice B:** <label>` through the ordinary `POST /api/v2/task/{id}/comment` as the logged-in user. No server-side move: the comment endpoint only adds the comment + activity row, so "advancement" = the existing reply-by-comment flow the waiting agent already reads (same semantics as typing "B", minus the typing).

## The defect only a browser could see
The button used `className="btn subtle hv-btn hv-choice-btn"` with a bare `.hv-choice-btn { border/background/color... }` rule. `App.css` `.btn.subtle` (2 classes) out-ranks a single-class rule, so computed style was `border: 1px solid transparent; background: transparent; white-space: nowrap; display: flex` - the "buttons" looked like plain text, hover went white, and a long label was clipped mid-word with no ellipsis (`text-overflow` does not apply to the anonymous flex item). 60/60 vitest + 2643 backend tests were green: jsdom never evaluates the cascade, and the implementer's browser run was queued behind a suite lock and never happened.
- Detect: in Playwright read `getComputedStyle(btn)` (border colour/style, background, white-space) of the NEW element and compare with a plain `.btn.subtle` - a computed style identical to the base class means your rules lost.
- Fix: scope under a parent (`.hv-choice-row .hv-choice-btn`), drop `subtle` from the class list, and for a two-line clamp use `display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; white-space:normal` (flex `.btn` cannot ellipsise).

## Review notes worth keeping
- Real option phrasing by Jengo often carries a qualifier: `**Option A (recommended):**`, `Option A (keep disabled):` (~5 of 20 sampled lines in knowledge notes). The parser requires the separator right after the key, so these return null and fall back to the plain Decide/Answer flow. Left as a follow-up (recall, not a spec defect).
- `ChoiceOptions.ChoiceComment` (C#) is only used by tests; the frontend re-implements the same string. Harmless duplication.
- Concurrent push mid-review: the implementer's session ("a team member") merged develop into the PR branch while I was building; my push was non-fast-forward until I merged `origin/<branch>` into my local branch (the diff vs remote was then exactly my 3 files). Re-run `git fetch` + `merge-base --is-ancestor` right before pushing.
- Dev-user local instance logs `403 /api/approvals` + "Network error - connection lost" on every page: unrelated noise, not from the PR.
- The review PUT of `review_confidence: 74` (< threshold 80) made the server park the task: `this task is held for human approval ... agents cannot advance it` on `PUT status=testing` (task 5265). The honest low score is the designed signal; leave the task at `review`, say so, do not retry or inflate.
- GitHub from this host: the keyring tokens are all invalid and default `GH_TOKEN` is <ambient-account>; <ci-account> token via `printf 'protocol=https\nhost=github.com\npath=<github-org>/taskmanager.git\n\n' | git credential fill`, re-exported in EVERY Bash call (shell env does not persist).

Related: [[taskmanager-5412-human-attention-pr338-review-changes-requested-inline-approve-guess-changes-strands-rc40]], a client-brand-skin-scoped-override-plus-cascade-verify-869etqypm.md (same cascade lesson on WordPress).
