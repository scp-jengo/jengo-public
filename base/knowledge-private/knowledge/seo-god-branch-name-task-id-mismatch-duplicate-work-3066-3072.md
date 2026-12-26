---
title: A merged PR's branch name cited a JengoWork task ID that belongs to an unrelated task
source: task 3066 (seo-god), TODO dispatch, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [duplicate-ticket, gh-pr-search, seo-god, jengowork, worktree-cleanup]
relevance_to_jengo: closes a gap in the existing duplicate-ticket detection family (5d/5f in the TODO prompt) — those cover a near-identical or cross-tracker sibling ID, but not a branch whose cited task ID is simply wrong.
---

# Branch-name task ID can be fabricated/wrong, not just near-identical

## Core Claims

1. Task 3066 ("web.config SPA allow-list missing duplicate-posts route") had zero comments
   and status `todo` — looked completely untouched.
2. A local worktree `seo-god-3066` already existed with the identical one-line fix, committed
   and pushed to `origin/fix/3066-webconfig-duplicate-posts-route`, but no PR had ever been
   opened for it, and no ClickUp comment existed either (an interrupted prior session, per the
   "abandoned WIP, no PR" pattern already in the TODO prompt).
3. Separately, `gh pr list --search "web.config"` (a topic-keyword fallback, NOT a task-ID
   search) surfaced PR #871, titled "fix: allow-list duplicate-posts in web.config SPA-fallback
   rule", already MERGED to develop minutes earlier, from branch
   `fix/3072-webconfig-duplicate-posts-route`.
4. Task 3072 in JengoWork is a completely unrelated backlog item ("Focus mode: dispatch agents
   for one selected project/board only") — nothing to do with web.config or duplicate-posts.
   The branch name's task ID was simply wrong (not a near-identical sibling ticket, not a
   cross-tracker duplicate — just a fabricated/incorrect number in the branch name).
5. `gh pr list --search "3066"` and `--search "3072"` both returned `[]` — a task-ID-keyed
   search structurally cannot find this, since neither ID appears anywhere in the PR's title,
   body, or a comment. Only the topic-keyword fallback (searching "web.config",
   "duplicate-posts") found it.

## Key Relations

- This is a new variant of the duplicate-ticket family already documented in the TODO prompt
  (5d "near-identical ID", 5f "cross-tracker sibling") — those assume the cited ID is a REAL
  task that is either very similar or genuinely related. Here the cited ID resolves to a real,
  unrelated task, which could mislead a lazy check that fetches task 3072 and concludes "no
  overlap, ignore this PR."
- The topic-keyword search (already mandated as a fallback in the TODO prompt's Step 0 item 3)
  is what actually caught this — reconfirms that task-ID-only searches are never sufficient,
  even when the PR *looks* like it should reference the right ID.

## Implications for Jengo

- Do not trust a branch/PR's own cited task ID number at face value, even when a plausible
  near-neighbor task exists — verify by reading that task's actual content. If it's unrelated,
  treat the branch/PR as a "same fix, wrong or fabricated ID" case, not as evidence of a
  different overlapping ticket.
- Always run the topic-keyword search fallback, not just an ID-keyed one, especially on tasks
  that read as "one-line mechanical fix matching an established pattern" — those are exactly
  the tasks most likely to get raced/duplicated by another session picking a slightly wrong ID.
- When an abandoned local worktree/branch for THIS task turns out to be functionally identical
  to an already-merged PR shipped under a different (even if wrong) ID, clean it up: delete the
  redundant local branch and its pushed remote copy (`git worktree remove --force`,
  `git push origin --delete <branch>`, `git branch -D <branch>`) rather than leaving two
  parallel copies of the same fix around.

## Connections to Existing Knowledge

- Sibling of `duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md` (5d)
  and `duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated.md` (5f) — same
  family, different root cause (wrong ID vs. real sibling ID).

## Actionable Takeaways

- When Step 0's topic-keyword PR search surfaces a merged PR whose branch cites a DIFFERENT
  task ID, always fetch that cited task's own content before assuming it's a real duplicate
  ticket — it may simply be a wrong number with no bearing on either task's tracker relationship.
- Independent re-verification (full test suite + build, not just trusting the PR's own claimed
  pass counts) is still worthwhile even when the fix is already merged — it's what let this
  session close task 3066 confidently at `testing` rather than leaving it stuck.
