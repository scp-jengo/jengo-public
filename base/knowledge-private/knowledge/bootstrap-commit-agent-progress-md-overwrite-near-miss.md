---
name: bootstrap-commit-agent-progress-md-overwrite-near-miss
description: The "open a draft PR immediately" bootstrap-commit step invites overwriting an existing AGENT_PROGRESS.md's real history if the stub is created with Write/redirect instead of Read+Edit
metadata:
  type: project
  created: 2026-08-09
  task: 45 (JengoWork)
---

# Bootstrap-commit AGENT_PROGRESS.md overwrite near-miss

**Repo:** any repo using the `IF NO OPEN PR EXISTS` flow in `AgentCoordinator.cs`'s
`BuildTodoTaskPrompt` (confirmed on `owner/iam-system`, task 45).

## What happened

The orchestration prompt tells the agent to open a draft PR immediately, before
implementing, via "one small bootstrap commit (your AGENT_PROGRESS.md session-entry
stub is ideal)". On a fresh worktree, `AGENT_PROGRESS.md` almost always **already
exists** on the base branch, holding real hand-off notes from prior sessions — on
`iam-system` it held 211 lines of dated entries going back weeks. Creating the "stub"
with a bash heredoc (`cat > AGENT_PROGRESS.md << 'EOF' ... EOF`) or any other
Write/redirect overwrites the whole file, silently deleting all of that history. `git
commit` then reports something like "1 file changed, 211 deletions(-)" — easy to miss
in a busy terminal output, and by the time it's noticed the commit (and possibly the
push) may already have happened.

In this session the mistake was caught only because the following `git push` happened
to fail for an unrelated reason (stale GH_TOKEN auth — see
[[gh-token-env-var-overrides-gh-auth-switch-per-bash-call]]). That gave a chance to
`git diff HEAD~1` (showing the 211 deleted lines), `git reset --soft HEAD~1`, and
restore the original content via `git show HEAD:AGENT_PROGRESS.md` before anything
reached the remote. Without that lucky unrelated failure, the overwrite would have
been pushed and become part of the PR's history.

## The fix

Patched `AgentCoordinator.cs`'s `BuildTodoTaskPrompt` (commit `e462e11`, jengo-agi) to
explicitly warn: read the file first (or `git show HEAD:AGENT_PROGRESS.md`); if it
exists, APPEND the dated entry with Edit; only create it fresh with a header if it
genuinely doesn't exist yet.

## Pattern

**Symptom class:** any prompt instruction that says "create a stub file" or "make a
small placeholder commit" for a path that is a *shared, accumulating* log rather than
a fresh scratch file. The instruction's own phrasing ("stub", "small") primes the
reader to assume the target starts empty, which is exactly backwards for a running
hand-off log that every prior session appended to. The same failure mode already had a
guard for a different file — `consciousness-context.json`'s Step B explicitly says
"prefer Read+Edit ... over any whole-file JSON round-trip" for the same
destroy-by-overwrite reason (see `jengo-integration.md` Step B) — but that guard didn't
generalize to every other shared/accumulating file the harness tells an agent to
touch. Before writing to ANY file the harness describes as a running log, hand-off
note, or accumulating record (not a fresh generated artifact), check whether it already
exists and read it first; only ever append/Edit, never Write/overwrite blind.
