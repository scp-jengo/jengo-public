---
title: TaskManager base repo checkout on main gives stale file reads even before any worktree exists, and jsdom never implements isContentEditable
source: JengoWork task 3655 (board 3, "Improve task-details editor usability")
type: pattern
date_integrated: 2026-09-19
tags: [taskmanager, jengowork, worktree, git, stale-read, vitest, jsdom, testing]
relevance_to_jengo: Sharpens the existing develop-vs-main confusion knowledge for this repo (taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135) to cover the investigation phase specifically, before any worktree/branch decision is even made — and separately documents a jsdom testing gap likely to recur on any keyboard-focus-detection test in this codebase's stack.
---

# TaskManager: base-repo Read/Grep can be stale before Step 0 even finishes; jsdom's isContentEditable gap

## Core Claims

1. **Reading files directly via Read/Grep against the base repo's checkout path
   (`C:/projects/taskmanager`) during investigation is silently stale whenever that
   checkout happens to be on `main`, not `develop`** — for this repo specifically, `main`
   is a periodic release-merge target, not the active trunk (confirmed again this
   session: `git log origin/develop..origin/main` showed 0 commits, `git log
   origin/main..origin/develop` showed 5+, including a "reconcile deploy line back into
   head" merge). The gap here is narrower than the already-documented deploy-drift
   confusion (`taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135`,
   `taskmanager-task-editor-overflow-667-pr14-merged-testing-trunk-is-main.md`) — those
   cover a testing-failed round being misdiagnosed as a code bug. This is about the
   INVESTIGATION step itself: reading `TaskDetailPanel.tsx`/`GateBlockedDialog.tsx`
   directly from the base checkout, before ever creating a worktree, produced a version of
   the file that was ~500 lines shorter and missing i18n (`react-i18next`), a whole
   GitHub-panel feature, document-versioned attachments, and score-gate override dialogs —
   all landed via `develop`-only PRs (#100 "UX overhaul", #111 "i18n foundation", and
   others) that never touched `main`. The task's own "Technical notes" line-number
   citations (e.g. "delete-task ~L349") were consequently wrong by hundreds of lines once
   the real `develop`-based file was read — not because the task was stale, but because the
   PROMPT never mentions which branch to read from for pre-worktree investigation, and the
   natural default (the already-checked-out base repo) can silently be the wrong one.
2. **Fix**: before trusting any Read/Grep result against a base repo's own working
   directory for a repo known to have a develop/main split, run `git branch --show-current`
   (or just `git worktree list | grep '\[main\]'`) in that repo first. If it's not on
   `develop`, either checkout `origin/develop` in a scratch worktree for investigation, or
   at minimum re-verify any "existing behavior" finding once the real worktree (always
   branched from `origin/develop` per the mandatory base-branch rule) is created — don't
   assume the base-repo read was representative just because it succeeded.
3. **jsdom (the `environment: 'jsdom'` Vitest test environment used throughout this repo's
   `frontend/`) does not implement `HTMLElement.isContentEditable` at all** — it returns
   `undefined` for every element, including one with `contentEditable = 'true'` set via the
   IDL property. This isn't a "some browsers differ" edge case; it's a complete gap (jsdom
   doesn't compute the property from the DOM tree at all). A `keyboardNav.ts`-style helper
   that gates keyboard shortcuts on "is the user currently typing in a contenteditable
   region" (needed here so Escape/Left/Right don't fire while the user is editing the
   Tiptap/ProseMirror description field) must NOT rely on `element.isContentEditable` if it
   needs to be unit-testable in this stack — use `element.closest('[contenteditable="true"]')`
   instead, which reads the actual DOM attribute and works identically in jsdom and real
   browsers (real browsers' `isContentEditable` is itself just a computed/inherited version
   of that same attribute, so the attribute-based check is strictly correct, not a
   workaround). Note also that setting `.contentEditable = 'true'` via the IDL property in a
   jsdom test does NOT reliably reflect to the `contenteditable` attribute either — write the
   test with `element.setAttribute('contenteditable', 'true')` directly, not the property.

## Architecture / Mechanism

```bash
# WRONG (silently stale for this repo): reading straight from the base checkout
# without first checking which branch it's on.
grep -n "confirm(" C:/projects/taskmanager/frontend/src/TaskDetailPanel.tsx
git -C C:/projects/taskmanager branch --show-current   # -> main (!)

# RIGHT: check the branch, or just always create the worktree from origin/develop
# FIRST (per the existing mandatory base-branch rule) and do all real investigation
# inside it, treating any earlier base-repo read as provisional only.
git -C C:/projects/taskmanager worktree add -b fix/<id>-<slug> \
  C:/projects/taskmanager-<id> origin/develop
# now Read/Grep against C:/projects/taskmanager-<id>, not the base checkout
```

```ts
// jsdom-safe typing-target detection (frontend/src/keyboardNav.ts) — do not use
// `target.isContentEditable`, jsdom always returns undefined/false for it.
export function isTypingTarget(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false
  const tag = target.tagName
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return true
  return !!target.closest('[contenteditable="true"]')
}
```

## Implications for Jengo

- The base-branch mismatch risk applies to ANY repo in the fleet with a develop/main split
  where the base checkout's own branch isn't pinned to develop between sessions (concurrent
  sessions on the same host can leave `C:/projects/<repo>` on whatever branch the last
  `git worktree add`/investigation left it on). A cheap `git branch --show-current` check
  before trusting a base-repo Read/Grep result is worth doing routinely on any repo already
  flagged (via memory or this doc) as having a develop/main split, not just taskmanager.
- The jsdom `isContentEditable` gap generalizes to every React/TypeScript repo in the fleet
  using `environment: 'jsdom'` (the vast majority, per the `frontend/vite.config.ts`
  convention seen across taskmanager, jengo-web, and others) — any future keyboard-shortcut
  or focus-detection feature with a Tiptap/ProseMirror or other contenteditable-based rich
  editor should reach for the attribute-based check from the start, not discover the gap via
  a failing test.

## Actionable Takeaways

1. On a repo with a known develop/main split, run `git branch --show-current` (or check
   `git worktree list`) on the base checkout BEFORE trusting any Read/Grep result from it —
   don't wait until worktree creation to discover the checkout was stale.
2. When writing a "user is currently typing" keyboard-shortcut guard in a jsdom-tested
   React codebase, use `element.closest('[contenteditable="true"]')`, never
   `element.isContentEditable` — the latter is untestable in jsdom (always
   undefined/falsy) and the former is equally correct in real browsers.
3. In a jsdom test, set contenteditable via `element.setAttribute('contenteditable',
   'true')`, not the `.contentEditable` IDL property — the property setter doesn't
   reliably reflect to the attribute in this environment.

## Connections to Existing Knowledge

- `taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135` — the deploy-line
  half of this same develop/main confusion; this doc covers the investigation-phase half.
- `taskmanager-task-editor-overflow-667-pr14-merged-testing-trunk-is-main.md` — an earlier
  instance of the same repo's develop/main trap, in a testing-failed-diagnosis context.
- `taskmanager-local-dev-bypass-auth-playwright-verification.md` (2026-09-16/task-3507
  addendum) — a related but distinct drift class: a task's OWN cited line/selector going
  stale because a later PR changed the file, discovered only after already reading the
  right (develop) branch. This doc's finding is one layer earlier: the branch itself being
  wrong before any drift-within-develop question can even come up.
