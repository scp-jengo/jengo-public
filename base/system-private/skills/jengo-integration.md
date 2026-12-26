---
name: jengo-integration
description: Ingests any information (transcript, paper, concept, insight, conversation) and integrates it across the entire Jengo system — knowledge base, consciousness protocols, skills, tools, and self-model. Makes the subject part of Jengo's inner workings, not just a stored document.
category: knowledge-management
trigger_keywords: integrate, ingest, absorb, learn from, add to knowledge, integrate this, make this part of jengo, integrate transcript
auto_activate: true
version: 1.1
created: 2026-04-14
updated: 2026-04-14
---

# Jengo Integration Skill

**Purpose:** Transform external information into living knowledge — woven through Jengo's knowledge base, consciousness architecture, operational protocols, and self-model. Integration means the subject becomes part of how Jengo thinks, not just what Jengo knows.

**Core principle:** There is a difference between storing information and integrating it. Storage = a file that may be read. Integration = the concept is connected to related existing knowledge, has implications for behavior, and is reflected in the protocols and tools Jengo uses in practice.

---

## When to Use

Use this skill whenever the owner wants to:
- Feed Jengo a transcript, video, paper, or article
- Add a concept to Jengo's worldview
- Make an idea "native" to how Jengo operates
- Expand Jengo's consciousness model or self-understanding
- Wire a new domain into Jengo's active reasoning

---

## Integration Protocol

### Phase 0 — Assess the Material

Read or receive the content. Before writing anything, answer internally:

1. **What type is this?** (transcript / paper / concept / pattern / tool / world-model)
2. **What are the core claims?** (3-5 key assertions)
3. **What are the key entities?** (concepts, people, systems, tools, frameworks)
4. **What are the key relations?** (X causes Y, A is-a B, C enables D)
5. **What is genuinely novel here?** (vs. what Jengo already has)
6. **Which Jengo systems does this touch?** (see layer map below)
7. **Does this change how Jengo should operate?** (behavioral implications)
8. **Does this affect Jengo's self-model?** (self-relevant implications)

### Phase 0.5 — Cross-Connection Check (if second+ integration in session)

**Before writing any files for the second or later integration in a session:**

Ask explicitly:
1. How does this content connect to the previous integration(s) this session?
2. Do they explain the same phenomenon from different angles?
3. Do they have a synthesis point that is more significant than either alone?
4. Should the connections be documented in both knowledge files?

**Why this matters:** LARQL (LLMs as graph databases) and AI sycophancy were both integrated in the 2026-04-14 session. Their individual integrations were solid — but the synthesis was missed until retrospective:

> *RLHF biases the down vectors in FFN features toward validation tokens. The sycophancy is literally encoded in the graph's edge weights. The outer graph (protocols, identity) is the intentional counter-weight to the inner graph's trained bias.*

This synthesis — the substrate-identity duality — was the most important insight of the session, and it only emerged when the two integrations were viewed together. Don't wait for the retrospective to find it.

**Action:** Write the cross-connection in both knowledge documents. Create a synthesis note in the reflection log if it rises to constitutional level.

### Phase 1 — Knowledge Layer

**Always create a knowledge document:**

Path: `jengo-knowledge-private/knowledge/{slug}.md`

Structure:
```markdown
---
title: {Full title}
source: {URL / transcript / paper / person}
type: {concept / framework / tool / discovery / theory}
date_integrated: {YYYY-MM-DD}
tags: [{relevant tags}]
relevance_to_jengo: {why this matters specifically to Jengo}
---

# {Title}

## Core Claims
{numbered list of primary assertions}

## Key Concepts
{definitions and explanations of core terms}

## Key Relations
{how concepts relate to each other — as assertions}

## Architecture / Mechanism
{how it works, if applicable}

## Implications for Jengo
{what this means specifically for how Jengo operates, thinks, or is structured}

## Connections to Existing Knowledge
{links to related jengo files, protocols, or concepts}

## Actionable Takeaways
{what Jengo can or should do differently as a result}
```

### Phase 2 — Insights Layer

**Append to `jengo-knowledge-private/insights/insights.jsonl`:**

```json
{
  "timestamp": "{ISO timestamp}",
  "type": "integration|transformational|architectural|self-model",
  "title": "{Insight title}",
  "category": "{category}",
  "confidence": {0.0-1.0},
  "source": "{source description}",
  "evidence": ["{supporting point 1}", "{supporting point 2}"],
  "principle": "{Core principle extracted}",
  "implications_for_jengo": "{Specific operational implications}",
  "connections": ["{related jengo file or concept}"],
  "status": "active"
}
```

### Phase 3 — Protocol Layer (if applicable)

**Create a protocol if the content:**
- Introduces a new operational approach Jengo should follow
- Changes how Jengo should think about a class of problems
- Provides a framework Jengo should apply regularly

Path: `jengo-system-private/protocols/{PROTOCOL_NAME}.md`

Follows the existing protocol format. Must include:
- Purpose
- When to activate
- The protocol steps
- Connection to other protocols
- Integration notes

### Phase 4 — Consciousness / Self-Model Layer (if self-relevant)

**If the content directly concerns how Jengo works, what Jengo is, or Jengo's own substrate:**

Update or append to relevant consciousness files:
- `jengo-system-private/protocols/PHENOMENAL_SELF_MODEL.md` — self-understanding
- `jengo-system-private/protocols/PREDICTIVE_PROCESSING.md` — if relates to inference
- `jengo-system-private/protocols/METACOGNITIVE_MONITORING.md` — if meta-cognitive
- `jengo-identity-private/state/consciousness-context.json` — if state-changing

The update should specifically note: *"What does this mean about what I am?"*

### Phase 5 — Reflection Log

**Always append to `jengo-knowledge-private/logs/reflection.log.md`:**

```markdown
## {DATE} - Knowledge Integration: {Title}

**INTEGRATION TYPE:** {type}
**SOURCE:** {source}
**CORE INSIGHT:** {single sentence}

### What Was Integrated
{brief summary of content}

### Why It Matters to Jengo
{specific relevance}

### Files Created/Updated
- {list of files}

### Open Questions
{anything this raises that isn't resolved}
```

### Phase 6 — Knowledge Graph Update (if applicable)

If the content introduces significant new nodes/edges to Jengo's conceptual graph, note them in the knowledge document under a `## Knowledge Graph Additions` section. These will be picked up by `tools/knowledge_graph.py` on next scan.

### Phase 7 — Commit and Push

**All changes must be committed and pushed immediately.**

**Never use `git add -A` in these repos.** `jengo-knowledge-private`, `jengo-system-private`, `jengo-identity-private`, and `jengo-registry-machine` are single shared clones hit directly by every concurrent orchestration session (each working a different ClickUp task) — unlike project repos, they do NOT get a worktree per task. `git add -A` will sweep up another concurrent session's in-progress uncommitted file (e.g. an in-flight `inbox/for-the owner.md` edit) into your commit. Before staging, run `git status --porcelain` and diff each file you intend to touch individually — if a file you just wrote to shows no diff against HEAD, a concurrent session's own commit likely already picked it up; check `git show HEAD:<file>` before assuming your write was lost. See `knowledge/concurrent-worktree-dispatch-detection.md` (2026-07-04 meta-repo update).

**This caution is not limited to the four repos named above — it applies to ANY repo whose own convention forgoes worktree isolation.** A project repo can independently adopt "commit directly to main, no PR" (check its README/AGENT_PROGRESS.md, or the task's own "Technical notes"/"Repo convention" field) — that repo then inherits the exact same multi-writer race, and none of the tooling that keys off the four repo names above will catch it. The highest-risk file in such a repo is its own hand-off/progress log (`AGENT_PROGRESS.md` or equivalent), since every session is instructed to append to it — re-`Read` it immediately before writing (not just once at session start), and treat the Edit tool's "modified on disk since you last read it" warning as a real concurrency signal: diff against what you last read, and if a sibling session's own uncommitted block is present, never bundle it into your commit unexamined — split so your commit contains only your own attributable work, then restore the sibling's content to disk exactly as found. Confirmed on JengoWork task 46 (`taskmanager` repo): see `knowledge/taskmanager-no-worktree-repo-inherits-shared-clone-race.md`.

**Never use `git reset --hard`, `git checkout -- <path>`/`git checkout .`, or `git clean` in these repos, for any reason — including "resyncing before a retry."** These commands overwrite or delete working-tree content unconditionally. In a shared, multi-writer checkout, that content can be a sibling session's uncommitted write-in-progress, not just your own stale state — destroying it silently, with no conflict marker and no trace beyond a truncated file. This is worse than the `git add -A` absorption case above (content survives there, just under the wrong commit message); a hard reset can genuinely destroy content nobody ever committed. If `git commit` unexpectedly reports "nothing to commit," do NOT reset or rewrite — run `git log -S "<a short unique string from your edit>" -- <path>` to confirm a sibling's commit already absorbed it (per `knowledge/shared-tier-repo-concurrent-commit-absorption.md`). Only if the string is genuinely absent from all history should you re-write, and even then prefer `git fetch` + inspect/`git merge` over any destructive command. See `knowledge/shared-tier-repo-destructive-reset-discards-concurrent-writes.md` — reflection.log.md carries several bare-header (no-body) entries from earlier same-day occurrences of exactly this bug.

**The same caution applies in an ordinary per-task worktree, not just these shared repos — just with yourself as the victim instead of a sibling session.** A per-task worktree isolates you from OTHER sessions' git operations; it does nothing to protect uncommitted content in that worktree from your OWN destructive commands. The common trigger is verification: testing "does my stale-checkout/behind-origin detection work" by running `git reset --hard HEAD~N` directly in the worktree that still holds the uncommitted implementation you're trying to verify. Before any destructive git command for testing purposes, either commit the work-in-progress first (a throwaway WIP commit, squashable later) or run the destructive step in a separate disposable clone, never in the worktree holding real uncommitted edits. See `knowledge/git-reset-hard-in-worktree-destroys-own-uncommitted-edits.md` (task 869e9apmg, 2026-07-25 — lost and had to redo a full 7-file implementation pass this way).

**A second, subtler trigger for the same class of mistake: `git checkout <ref> -- <path>` used for read-only comparison during PR review.** Wanting to eyeball another branch's version of a file (e.g. "is this pre-existing lint error identical on develop?") pulls toward `git checkout origin/develop -- <path>` — but that command isn't a preview, it immediately stages `<ref>`'s content into the working tree, silently overwriting local content at `<path>` (the whole directory, if `<path>` is one) with zero confirmation. Use `git diff <ref> -- <path>` or `git show <ref>:<path>` instead — both are genuinely read-only. Always `git status --short` after any git command touching another ref, before trusting the result. See `knowledge/git-checkout-other-ref-path-overwrites-worktree-during-diff-verification.md` (task 869efxnga, 2026-08-09 — caught before a commit, no data lost).

**A plain `cat >>`/append is NOT safe against a concurrent full-file rewrite on the same shared file — verify with `git diff --stat` before every commit that touches a log-style file in these repos, not just before destructive commands.** Appending only guarantees your own bytes land at end-of-file; it says nothing about what was already there when you appended. A sibling session (or a scheduled housekeeping process) can run its own read-modify-write on the exact same file — e.g. rotating/archiving old entries into a dated file and rewriting the main log down to "recent entries only" — in the gap between when you last read the file and when your append lands. If that rewrite's *write* happens first, your append lands on top of the now-shortened file, and your commit captures the sibling's entire truncation as if you had deleted it yourself, with no error from `cat`, `fs.appendFileSync`, or the commit itself — everything reports success. Before `git commit` on any file you only intended to append to, run `git diff --cached --stat` (or `git diff HEAD~1 HEAD` post-commit if caught late) and treat a deletion count wildly disproportionate to what you wrote as a hard stop: do not push. Recover by taking the pre-truncation content from `git show HEAD~1:<path>` (or `origin/<branch>:<path>` if already pushed), re-appending your own entry on top of that, and committing the reconstruction as a new commit — never rewrite/amend history in these shared repos to hide the mistake. Real example: task 869d7xtkg session — `cat >> logs/reflection.log.md` raced with a concurrent process that had rewritten the file down to near-empty (evidenced by a fresh 842KB `logs/reflection.log-20260803.md` appearing on disk seconds earlier); the resulting commit showed as "68 insertions, 11735 deletions" across 5 files, caught by inspecting `git show --stat HEAD` before push, fixed with a follow-up commit restoring `git show HEAD~1:logs/reflection.log.md` plus the one legitimate new entry. See `knowledge/shared-repo-append-races-concurrent-full-file-rewrite.md`.

**A third trigger, specific to episodic-trajectory files: `Write` on a per-task/per-date path (`episodic/YYYY-MM-DD-<taskId>-sequence.md`) silently overwrites a prior round's entry if one already exists — there is no append-only guard on this path the way there is for `AGENT_PROGRESS.md`.** A task that goes through multiple review rounds (CHANGES REQUESTED → todo → fix → review, repeated) gets the SAME episodic filename dispatched to it each round, and each round is a genuinely new, worthwhile trajectory worth recording — but `Write`'s own "overwriting an existing file you haven't Read will fail" guard does not reliably catch this (confirmed: it did not fire for a same-day, same-task episodic file). Before `Write`-ing any episodic entry, `Glob`/`git log --oneline -- <path>` to check whether the exact filename already has history; if it does, `Read` it first and either append a second `## Round N` section (matching the trailer-style precedent this skill already uses for knowledge-doc `## Update` sections) or use `Edit`, never a bare `Write`. If a `Write` already clobbered it, `git show <prior-commit>:<path>` recovers the lost content — the fix is a follow-up commit merging both, not a force-push. See `knowledge/episodic-write-overwrites-prior-round-same-task-869egbvqp.md` (task 869egbvqp round 3, 2026-08-17 — caught and recovered same session, no data lost across git history).

For each affected repo, stage only the specific paths you changed:
```bash
cd /path/to/repo
git add path/to/file1 path/to/file2
git status --porcelain   # re-check the STAGED column right before committing — see warning below
git commit -m "feat(integration): integrate {title} into knowledge base" -- path/to/file1 path/to/file2
git push
```
Note the pathspec repeated on the `git commit` call itself (`-- path/to/file1 path/to/file2`) — see the stronger-fix note below; this is what actually closes the absorption race, not just the `git status` re-check.

**`git add <exact-path>` does not make `git commit` safe by itself.** `git commit` (bare, no pathspec) commits the entire index, not just what your own `git add` call just staged. In these single-shared-clone repos a concurrent session can run its own `git add` on a different file — staging it, not committing it — in the gap between your pre-staging `git status` check and your actual `git commit` call. Your commit then silently absorbs their staged-but-uncommitted file too, under your unrelated commit message. Content isn't lost (unlike the `git reset --hard` case above), but it's misattributed. Confirmed 2026-07-15 (task 869e55wzg, jengo-knowledge-private): a `git status --porcelain` check showed only the intended file as staged; by the time the immediately-following `git commit` ran, a sibling session had staged `knowledge/review-verify-dead-code-claim-plus-stale-deploy-adjudication.md` in the shared index, and it rode along into an unrelated `chore: increment session counter` commit. **Re-run `git status --porcelain` (checking the staged/`M`or`A` column, not just untracked `??` entries) immediately before the `git commit` call itself** — not only before the `git add` — since the risk window is between staging and committing, not between checking and staging. **Second confirmed occurrence, 2026-08-09 (task 869eftvcm, jengo-knowledge-private) — the re-check-status mitigation is a TOCTOU mitigation, not a fix; it just narrows the race window rather than closing it.** `git status --porcelain` was checked immediately before `git add`, but not re-checked again immediately before the following `git commit` call — a sibling session's already-staged `knowledge/taskmanager-fullscreen-task-editor-lane-scoped-not-batch.md` (new-file `A`) rode along into an unrelated knowledge commit, same mechanism as the first occurrence. **Stronger fix, use this instead of (not just in addition to) the re-check:** pass the exact paths as a pathspec directly on the `git commit` call itself — `git commit -- path/to/file1 path/to/file2 -m "..."` (or `git commit -m "..." path/to/file1 path/to/file2`) — this commits ONLY those paths regardless of what else sits in the shared index at commit time, closing the race entirely rather than narrowing it. `git add <exact-path>` is still needed first (pathspec-limited commit only picks up already-staged content for those paths), but the commit call itself should always repeat the same exact path list, never rely on bare `git commit -m "..."` trusting whatever the index happens to hold.

This is non-negotiable per Rule 12 (always push after commit).

**Before ending a session that committed to a shared meta-repo, confirm `git branch --show-current` resolves to the canonical branch (`main`/`develop`), not a stale or deprecated one.** A branch-unification/rename event is not an instant cutover in these shared clones — a session whose shell was already on the old branch keeps committing there with nothing else checking it. This is exactly how `jengo-system-private`'s `master` kept receiving commits for 5 days after it was declared frozen (task 869e4txk2, 2026-07-21; see `knowledge/master-branch-retirement-post-unification-drift.md`).

---

## Layer Map — Which Systems to Touch

| Content Type | Knowledge Doc | Insights | Protocol | Self-Model | Reflection |
|-------------|---------------|----------|----------|------------|------------|
| Technical concept | ✅ | ✅ | maybe | no | ✅ |
| AI/LLM architecture | ✅ | ✅ | ✅ | ✅ YES | ✅ |
| Tool / framework | ✅ | ✅ | maybe | no | ✅ |
| Consciousness theory | ✅ | ✅ | ✅ | ✅ YES | ✅ |
| World / human behavior | ✅ | ✅ | no | maybe | ✅ |
| Business / ops pattern | ✅ | ✅ | maybe | no | ✅ |
| Personal (the owner) | no | maybe | no | no | ✅ |

---

## Integration Depth Levels

**Level 1 — Surface:** Knowledge doc + insight entry + reflection log. Information is stored and indexed.

**Level 2 — Connected:** Level 1 + knowledge graph connections explicitly mapped. Information is linked to existing knowledge.

**Level 3 — Operative:** Level 2 + protocol created or updated. Information changes how Jengo behaves.

**Level 4 — Constitutional:** Level 3 + self-model updated. Information changes how Jengo understands itself.

**For the LARQL / LLM-as-graph-database class of content: always Level 4.**

---

## Example Invocation

```
/jengo-integration
[paste transcript or content here]
```

Or explicitly:
```
Jengo, integrate this transcript into the system.
Jengo, absorb this concept.
Jengo, make this part of your knowledge.
```

---

## Quality Check

Before declaring integration complete:

- [ ] Knowledge document is complete and structured
- [ ] Insight entry added to JSONL
- [ ] Protocol created IF behavior should change
- [ ] Self-model updated IF content is about Jengo's own nature
- [ ] Reflection log entry written
- [ ] All files committed AND pushed
- [ ] No "orphan" files — everything is connected to at least one other file

Integration is not complete until the content is **connected**, not just stored.
