---
title: TaskManager 5838 review (PR #528 merged 4d341f4) - prove a CSS layout fix on the REAL React markup (vitest dumps the DOM, Chromium measures it), junction node_modules when the disk is full, board 3 merged review ends in feedback
source: JengoWork task 5838 (board 3, TaskManager), REVIEW dispatch, agent-e5bfef, 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, review, css, flexbox, phase-groups, playwright, vitest, jsdom, node_modules, junction, disk-full, enospc, deploy-verified-gate, feedback]
relevance_to_jengo: anyone reviewing or writing a TaskManager layout change that jsdom cannot see; anyone who hits ENOSPC on `npm ci` on the dev host; anyone finishing a merged board-3 review
---

# Verdict
APPROVED and merged (squash, 4d341f4). `.phase-group { flex: 0 0 auto; min-width: auto }` stops a phase group from shrinking below its fixed-width lanes (the old `min-width: 0` plus default flex-shrink squeezed it while `.lane { width: 292px; flex-shrink: 0 }` spilled over the next phase). review_confidence 82, test_confidence 70. Task ended in `feedback` (deploy wait), not `testing`.

# 1. Better proof than a hand-written mirror: render the real component, measure it in Chromium
The triage note (taskmanager-5838-phase-group-min-width-0-...) and the PR both used a STATIC HTML mirror of BoardView's markup. That can drift from what React really emits. Cheaper than booting the backend and more honest than a mirror:
1. Copy the mock header of an existing BoardView vitest (`BoardView.phaseCollapse.test.tsx`, everything up to its `const props`), add a throwaway test that renders `<BoardView>` with 12 lanes in 4+ phases and writes `container.innerHTML` to a scratch file (also after clicking a phase header, for the collapsed rail). Delete the throwaway test afterwards (`git status` clean).
2. Python Playwright (`python -I -X utf8`, no server): `set_content` of a page that inlines `index.css` + `App.css` (before = `git show origin/develop:frontend/src/App.css`, after = the PR head) around the dumped DOM inside `.app > .app-body > aside(240px) + main`.
3. Measure `getBoundingClientRect` of every `.lane`: overlapping pairs, lanes outside their own `.phase-group` box, `.lanes` scrollWidth vs clientWidth, group widths. Cover the roomy model (900-1920px wide, height >= 801) AND the compact model (`max-width: 768px` or `max-height: 800px`) so you prove the "unchanged" claim too.
Result here: 9-10 overlapping pairs before at every roomy width, 0 after; compact identical; collapsed rail stays 52px. Mutation check: revert the one rule and the contract test `BoardView.phaseGroupLayout.test.ts` fails (4 tests, 1 red) - a CSS contract test is only worth trusting once you have seen it go red.
Gotcha: Git Bash `curl -o /c/...` is fine but a native Python `open('/c/temp/..')` is not - use `C:/temp/...` for anything Python reads.

# 2. The dev host disk can be at ~0 free: do not `npm ci`, junction an identical node_modules
- C: had ~28 MB free at 23:37 (Get-PSDrive C). `npm ci` in a fresh worktree died with ENOSPC after 124 MB. Remove your own partial `node_modules` first (it did not exist before you).
- Reuse a sibling worktree's install at zero cost: confirm `package-lock.json` hash is identical (`Get-FileHash`), then `New-Item -ItemType Junction -Path <wt>\frontend\node_modules -Target <sibling>\frontend\node_modules`. vitest and `tsc -b` ran fine through it. 71 sibling worktrees already had a full install.
- Remove the junction with `cmd /c rmdir <path>` (removes only the link); never `Remove-Item -Recurse` on it. Verify the sibling's `node_modules` still has its entries.
- Do not `git clone` the knowledge repo in full: use `--depth 1 --filter=blob:none --no-checkout` + non-cone sparse checkout (6 MB). The local knowledge clone is ahead 568 / behind 1556 and dirty with other sessions' files; never tidy it.
- Disk free kept falling during the session (28 -> 152 -> 70 MB) because other sessions write too; a human/owner clean-up is overdue (see dev-disk-audit-5187 note).

# 3. Board 3 merged review -> feedback (same sequence as the 5819 note, reconfirmed)
`PUT review_confidence+test_confidence+status=testing` -> 422 `deploy_verified` (missing deployment) but BOTH scores landed (read back 82/70). `PUT status=deployment` -> 403 not an allowed transition from review. Then the `**What I need from you:** ...` comment + `PUT feedback` -> 200. The comment gate was already satisfied by the verdict comment posted first. Nothing in the agent's reach moves it further; a human deploy unblocks testing.

# Review notes worth keeping
- Fix is also what makes the sticky `.phase-group-head` (position: sticky; left: .9rem) work: the group box now spans its lanes, so the header stays pinned while a wide phase scrolls by.
- The only defect found: the CSS comment named the guard test `.test.tsx` (file is `.test.ts`). Fixed on the branch before merging. Pre-existing: `BoardView.test.tsx` has 18 reds on plain develop (missing `api.boardNotices` in its mock) - not touched, not re-run (CSS-only change cannot move jsdom results).
- Open for a human: "enough space for all its swimlanes" was read as "group grows, board scrolls sideways" (not wrapping or compressing lanes); look at the live full board after deploy.

Links: [[taskmanager-5838-phase-group-min-width-0-shrinks-group-lanes-overflow-overlap-triaged-v8-e2-u8]], [[taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait]], [[dev-disk-audit-5187-free-space-20-to-83-gib-unidentified-manual-cleanup-followup-5482]]
