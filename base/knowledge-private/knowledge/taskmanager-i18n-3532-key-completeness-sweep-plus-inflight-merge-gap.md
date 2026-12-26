---
title: TaskManager i18n rollout (task 3532, PR #111) — automated key-completeness sweep catches an in-flight-merge translation gap a manual scan missed
source: JengoWork task 3532 (board 3), PR #111
type: pattern
date_integrated: 2026-09-16
tags: [taskmanager, i18n, react-i18next, code-review, verification]
relevance_to_jengo: General technique for reviewing ANY react-i18next (or similar JS-object-catalog) rollout PR — reusable beyond this one task.
---

# Core Claims

1. **A large i18n conversion PR that itself merges `develop` mid-flight can convert a
   SIBLING task's just-merged hardcoded strings to `t()` calls without adding the
   corresponding catalog keys — and this survives the PR author's own "manually scanned
   all live components" claim, because a manual scan checks for *remaining hardcoded
   strings*, not for *`t()` calls with no matching key*.** Confirmed on task 3532
   (TaskManager NL/EN i18n rollout, PR #111): `AppSidebar.tsx`'s board-actions dropdown
   (Access / Move to folder / Mark active-inactive / AGI-monitored) was added by an
   unrelated sibling task (3396, PR #109) and landed on `develop` while this PR was still
   open. When PR #111 merged `develop` in and converted the newly-arrived hardcoded
   strings to `t('appSidebar.access')` etc., it never added those 7 keys to either
   `en.ts` or `nl.ts` — react-i18next's default missing-key behavior renders the raw key
   path (`appSidebar.access`) as visible UI text in BOTH languages, not just a fallback to
   English. No build error, no test failure (the existing 76 vitest tests never render
   that specific dropdown), and the PR's own comment explicitly claimed "manually
   scanned... only legitimate brand names and keyboard-key labels remained."

2. **An automated key-completeness sweep is cheap and catches this class of gap
   completely, where a manual/grep-based hardcoded-string scan cannot.** The technique
   (repo has no dedicated i18n extraction tooling, so this was built ad hoc):
   - Regex-extract every literal `t('...')`/`t("...")` call across `frontend/src/*.tsx`
     (excluding `.test.tsx` and the `i18n/` directory itself) into a `(key, file)` list.
   - Load `en.ts`/`nl.ts` as real JS objects via Node (strip `export default` →
     `export const _obj =` and the trailing `as const`, write to a temp `.mjs`, dynamic
     `import()` it, delete the temp file) and recursively flatten to dotted key paths.
   - Diff the two catalogs against each other (parity check) AND diff the used-keys list
     against the catalog (completeness check).
   - Two categories of expected "false positive" to filter before trusting the result:
     dynamic template-literal keys (`` t(`agents.${key}.name`) ``) — resolve by checking
     the literal array driving `key` instead of the template itself; and i18next
     pluralization suffixes (`_one`/`_other`/`_zero`) — a base key used with
     `{ count }` legitimately has no bare entry, only suffixed ones.
   - On task 3532 this surfaced exactly 1 real gap (the appSidebar keys — already
     partially fixed as an uncommitted diff sitting in the shared worktree from an
     apparent earlier, unfinished review pass) plus a second, independently-found
     hardcoded-string miss (`BoardView.tsx`'s task-count tooltip, `title="Total tasks on
     this board"`, sitting two lines above a correctly-converted `t()` call in the same
     JSX block — found via a `grep -E '(title|placeholder|aria-label|label)="[A-Z]...'`
     sweep across every touched component, not the key-completeness script).

3. **A shared worktree can already contain a partial, uncommitted fix for the exact gap
   about to be found** — `git status`/`git diff` in the worktree BEFORE starting any new
   verification work showed 2 modified files (`en.ts`/`nl.ts`) with exactly the 7
   `appSidebar.*` keys this session's own key-completeness sweep would otherwise have
   found from scratch. Read the working-tree diff first; it can save the whole
   investigation and confirms a prior session (likely an earlier review attempt that
   ran out of turns before committing) had already reached the same conclusion.

4. **Live verification of the persisted-language claim is stronger when done across TWO
   separate browser contexts, not one.** A single Playwright context that switches
   language then reloads only proves `localStorage`-level persistence (which this repo's
   `i18n/index.ts` also does, for instant paint before `/api/auth/me` resolves). Closing
   that context and opening a completely fresh one (no cookies, no localStorage) and
   confirming the UI STILL renders in the previously-selected language on first login
   proves the server-side `Users.Language` DB field is the actual source of truth, which
   is the task's literal "persists across sessions and devices" requirement.

# Actionable Takeaways

1. For any react-i18next (or similar) rollout PR review, run the used-keys-vs-catalog
   completeness sweep described above — it is a ~15-line Node script plus a Python regex
   pass, cheap relative to the false-negative risk of a manual "scanned for hardcoded
   strings" claim, and catches a DIFFERENT failure mode (missing keys for already-t()-ed
   calls) that a hardcoded-string grep structurally cannot see.
2. When an i18n PR's own history shows it merged `develop` mid-flight (check via `gh pr
   view --json commits` for a "Merge origin/develop into..." commit), specifically
   suspect any component touched by a SIBLING task that landed during the same window —
   that is exactly where a converted-but-unseeded key gap will live.
3. Before starting review verification in an existing/shared worktree, always read
   `git status`/`git diff` first — an uncommitted partial fix from an earlier session can
   already answer part of the question.
4. To verify "persists per user across devices" (not just "persists in this browser"),
   always test with a second, cookie-free browser context, not just a reload of the same
   one.

# Connections to Existing Knowledge

- [[taskmanager-local-dev-bypass-auth-playwright-verification]] — the underlying local
  dev-bypass + Playwright recipe this session's live verification was built on
  (including the throwaway `Program.cs` admin-claim edit needed to reach the
  admin-gated Board Access modal used to trigger the localized backend error).
- [[taskmanager-selfheal-ordering-incident-1434]] — the same repo's EnsureCreated/
  self-heal-ordering constraint; PR #111's new `Users.Language` column was placed
  correctly (after every CREATE TABLE block, before the first `db.Users` LINQ query),
  confirmed by re-reading `Program.cs`'s self-heal block in full rather than trusting
  the PR's own claim.
