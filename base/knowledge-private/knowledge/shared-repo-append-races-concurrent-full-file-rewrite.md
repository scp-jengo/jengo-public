---
title: A plain append can race a concurrent full-file rewrite in shared meta-repos
source: Task 869d7xtkg session, 2026-08-03 (jengo-knowledge-private)
type: discovery
date_integrated: 2026-08-03
tags: [git-safety, shared-repo, concurrency, reflection-log]
relevance_to_jengo: near-miss — almost pushed an 11,700-line history deletion to origin/main
---

# A plain append can race a concurrent full-file rewrite in shared meta-repos

## Core Claims

1. `cat >> file` / `fs.appendFileSync` only guarantees where YOUR bytes land — it says nothing about what was already in the file the instant before, in a repo multiple concurrent sessions write to directly (no per-task worktree).
2. A sibling session or housekeeping process doing a read-modify-write (e.g. "keep recent entries, move the rest to a dated archive") can shrink the file to near-nothing between your last read and your append landing. The append still succeeds; the commit then shows the shrink as if you had deleted the content.
3. Nothing in the normal command path signals this — `cat`, `git add`, `git commit` all report success. The only tell is a disproportionate deletion count in `git diff --stat`/`git show --stat` relative to what you actually wrote.

## Key Concepts

- **Append is not atomic against external truncation.** Append-mode writes are atomic with respect to concurrent OTHER appenders (both writers' bytes survive, interleaved) but not against a concurrent writer that opens the file in truncate/overwrite mode.
- **Silent success trap.** Every individual command in the chain (read tail, heredoc, append, git add, git commit) returns success. The defect is only visible by inspecting the resulting diff size, not any single command's exit code.

## Key Relations

- `jengo-knowledge-private`, `jengo-system-private`, `jengo-identity-private`, `jengo-registry-machine` are single shared clones with no per-task worktree isolation (established prior knowledge, `concurrent-worktree-dispatch-detection.md`).
- This finding extends that risk model from "concurrent `git add`/`git commit` absorbs a sibling's staged file" (already documented) to "a concurrent full-file rewrite corrupts what your own append lands on top of" — a distinct mechanism, same root cause (no isolation).

## Architecture / Mechanism

Sequence observed on 869d7xtkg (Hazina refinement task), 2026-08-03 ~09:02-09:06 local:
1. Session A (this one) reads the tail of `logs/reflection.log.md` implicitly via prior context, then runs `cat >> logs/reflection.log.md << EOF ... EOF` to add one new entry (21 lines).
2. Between the read and the append landing, some other process rewrote `logs/reflection.log.md` down to a much shorter form and produced a new file `logs/reflection.log-20260803.md` (842KB, timestamped ~09:02, i.e. just before Session A's append).
3. Session A's append lands on the ALREADY-SHRUNK file. `cat` reports nothing unusual (it never reads the target, it only writes).
4. `git add` + `git commit` succeed normally. `git show --stat HEAD` on the resulting commit reads "68 insertions(+), 11735 deletions(-)" across 5 files — the true signal, only visible if explicitly checked.
5. Caught before push by running `git show --stat HEAD` as a sanity check on an unexpectedly-themed commit message ("why does a knowledge-doc commit touch 11700 lines"). `origin/main` still had the pre-truncation content (never pushed), so recovery was exact: `git show HEAD~1:<path>` gave the last-known-good full content; reconstructed as [that content] + [the one legitimate new entry]; committed as a new (non-destructive, non-amend) fix commit.

## Second Occurrence (2026-08-09, task 869eftvfk) — caught AFTER push, not before

Same file (`logs/reflection.log.md`), same mechanism, worse timing: `cat >>` appended one entry, `git add`/`git commit`/`git push` all ran and succeeded WITHOUT checking `git diff --cached --stat` first — the pre-commit gate this doc recommends was skipped. The pushed commit showed `19565 +... / 17 insertions(+), 19556 deletions(-)`, only noticed because the raw `git push` output line-count summary looked wrong on manual review, not because a `--stat` check was run deliberately. `origin/main` had already advanced (the bad commit itself). Recovery was still exact — `git show HEAD~1:logs/reflection.log.md` (the commit before the bad one, still on origin since nothing was force-pushed) gave the last-known-good content; reconstructed as [that content] + [the one legitimate new entry]; committed as a new fix commit and pushed. Confirms: the mandatory check must run **before every push**, not just "before commit if convenient" — a bad commit that's already merged to shared `main` is still recoverable via a forward-fixing commit, but only because nobody amends/force-pushes in these repos (per this doc's own rule).

## Third Occurrence (2026-08-10, task 869eg5kc7) — a NEW, quieter tell: `git diff HEAD` comes back completely EMPTY for a file you just edited

Distinct symptom from the first two occurrences, which both surfaced as a suspiciously large deletion count in a real commit. Here: appended one entry each to `insights/insights.jsonl` and `logs/reflection.log.md`, and overwrote `logs/session-counter.txt` with an incremented value — then, before committing, ran `git add <paths>` and `git commit`. The resulting commit contained ONLY the two genuinely-new files from the same session (a knowledge doc + an episodic doc); the three edited shared files were silently absent, with no error and no oversized-diff anomaly to notice. `git diff --stat HEAD -- <the three paths>` came back **completely empty** even though the working-tree files clearly differed from what had been read minutes earlier (tail of `insights.jsonl` now showed a different task's entry, `session-counter.txt` had jumped from 856 to 858 — two OTHER sessions' increments, not the append target failing).

Mechanism: a concurrent session performed its own read-then-append/overwrite cycle on the exact same files, using a fuller rewrite (Read+Edit/Write tool, not `>>`) that happened to capture the file's state and land its own commit in the same narrow window — the working-tree copy on disk was reset to (a newer) HEAD by that concurrent write, discarding this session's uncommitted edit with zero trace. Because the file returned to a state that legitimately WAS a valid history (a real HEAD, just missing this session's contribution), there was no "disproportionate deletion" signal at all — the diff was simply empty, which reads as "nothing to commit," not as an error.

**New rule:** before trusting a `git add`+`git commit` on any of these four shared, non-worktree-isolated repos, run `git diff --stat HEAD -- <paths>` (or just inspect `git status --short` for those exact paths) immediately beforehand — an EMPTY result for a file you just intentionally wrote to is itself the race signal, on top of the original doc's "oversized deletion" signal. Recovery is the same either way: re-read the current (now-HEAD) file content, re-apply your own addition on top of it, and re-commit/push immediately to minimize the next race window.

## Fourth Occurrence (2026-08-12, task 869ehd2cb) — benign resolution confirms the recovery check works

Same shell-command failure signature as the third occurrence: appended one reflection-log line and overwrote `session-counter.txt` (1116→1117), then ran `git commit -m "..." -- logs/reflection.log.md logs/session-counter.txt`. Output was "no changes added to commit" — the empty-diff race signal. `git log --oneline -8` then showed a DIFFERENT commit as HEAD (`270fbc25`, by a concurrent session refining a near-identical sibling ticket, `869ehd2c5`, one character off from this session's `869ehd2cb` — both investigating the same a client-platform OCR/extraction subsystem). `git show --stat 270fbc25` confirmed it touched `logs/reflection.log.md` (+19 lines, not their commit's own ~1-line worth) and `logs/session-counter.txt` — the concurrent session's own `git add`/`git commit` had scooped this session's uncommitted working-tree edits into their commit before this session's commit ran. Unlike the third occurrence, nothing was lost: `git show 270fbc25:logs/reflection.log.md` contained this session's exact line, `git log origin/main..HEAD` was empty (already pushed). **Confirmed recovery step for the benign case:** before assuming data loss on an empty-diff signal, check whether the content already landed in the new HEAD (`git log --oneline` for an unfamiliar recent commit + `git show --stat` to confirm your files are in it + grep the file for your exact added line) — only reconstruct from `HEAD~1` if the content is genuinely absent from current HEAD. Also: two sibling ClickUp tasks differing by one character in ID, both hitting the LIVE-STATUS GUARD in the same few minutes, is itself a signal two concurrent sessions were dispatched on duplicate/near-duplicate tickets — worth a dedup check on the ClickUp side, not just a git-safety note.

## Fifth Occurrence (2026-08-18, task 869ekjkzj) — reached `origin/main` again, same skipped-check failure as the Second Occurrence

Same file, same mechanism, same root cause as every prior occurrence: `cat >> logs/reflection.log.md` landed on a file a concurrent session had already truncated from ~31753 lines to ~35 in the shared working tree; `git add logs/reflection.log.md` (exact path, correctly not `-A`) staged that truncation along with three legitimate new entries (two from other same-day sessions, one from this one); `git commit` + `git push` both ran without the mandatory `git diff --cached --stat` check this doc has recommended since the very first occurrence. The bad commit reached `origin/main` before the diffstat was ever read — caught only because `git commit`'s own printed output ("31751 +-------, 31717 deletions") was implausible for a one-entry append, i.e. the same lucky catch as the first two occurrences, not a deliberate pre-commit gate. Recovery followed the established pattern exactly: `git show <last-good-commit>:logs/reflection.log.md` for the pre-truncation content, re-spliced with the three legitimate new entries (careful to preserve all three, not just this session's own), committed as a new non-destructive fix commit, pushed.

**What this occurrence adds:** four prior write-ups of this exact failure, with an explicit "mandatory check" instruction repeated in `jengo-integration.md` Phase 7, did not prevent a fifth live recurrence — the gap is not documentation quality, it's that the check is easy to skip under normal task momentum (the session's attention is on the ClickUp task's own commit, and the shared-repo write is a late "mandatory final step" formality by the time it happens). Prose reinforcement alone is evidently not sufficient after 4 attempts. A stronger fix would be mechanical (e.g. a repo-local pre-commit hook rejecting a commit that deletes >100 lines from `logs/reflection.log.md`/`insights/insights.jsonl` without an explicit override) rather than a fifth paragraph — flagged here as unresolved, not actioned this session (out of scope for the task that surfaced it; git hooks under `.git/hooks` are themselves un-versioned per-clone state, so this would need to live somewhere every session's bootstrap actually re-applies it, e.g. a startup script in `jengo-system-machine` or `jengo-identity-machine`).

## Implications for Jengo

- Treat `git diff --cached --stat` (pre-commit) or `git show --stat HEAD` (post-commit, pre-push) as a MANDATORY check on every commit to a shared meta-repo log/append-style file — not just before destructive commands like `reset --hard`.
- A deletion count that doesn't match "zero, I only appended" is a hard stop: do not push. Recover via `git show HEAD~1:<path>` (or `origin/<branch>:<path>` if the bad commit is already pushed) + reapply your own addition + new commit. Never amend/rewrite history in these repos to cover the mistake — that risks a force-push conflicting with a sibling session's own concurrent commits.
- This is now folded into `jengo-integration.md` Phase 7 as a permanent check, alongside the existing `git add -A` and `git reset --hard` warnings.

## Connections to Existing Knowledge

- `knowledge/concurrent-worktree-dispatch-detection.md` — same shared-clone root cause, different failure mode.
- `knowledge/shared-tier-repo-concurrent-commit-absorption.md` — sibling risk (staging absorption vs. content truncation).
- `knowledge/shared-tier-repo-destructive-reset-discards-concurrent-writes.md` — the destructive-command sibling of this non-destructive-command finding.

## Actionable Takeaways

- Before every `git commit` in a shared meta-repo: `git diff --cached --stat`. Line counts should roughly match your own edit.
- Before every `git push` in a shared meta-repo, unconditionally (not just "if skipped pre-commit"): `git show --stat HEAD` (and any other un-pushed local commits) as a final gate. Second occurrence (2026-08-09) happened specifically because this was treated as optional/conditional rather than a hard, always-run step.
- If a disproportionate deletion is found: reconstruct from `git show HEAD~1:<path>` (or the last known-good ref), never `git reset --hard` or amend.
