---
name: task-capsule
description: Generate a compact task capsule before any execution. Re-attach periodically to survive context compaction and keep J-space anchors live. Send to sub-agents as bootstrap context.
allowed-tools: Read, Write, Edit, PowerShell
user-invocable: true
---

# Task Capsule

**Purpose:** Context compaction silently strips early-session reads (BOOTSTRAP, zero-tolerance, identity files) into thin summaries. J-space re-populates from whatever is currently in the window — meaning after compaction, constraint anchors fade and task context dominates. The Task Capsule solves this by pre-compiling all task-critical context into a single small file that can be re-read at any point, surviving compaction by living on disk.

## When to Generate

Generate a capsule BEFORE any execution step on a new task. Generation IS the planning step — writing the capsule forces you to identify exactly which rules, files, servers, and tools are in scope before touching anything.

**Mandatory triggers:**
- ClickUp task starts
- Multi-step deployment
- Sub-agent spawn (capsule becomes sub-agent's primary bootstrap)
- Any task spanning more than ~5 tool calls
- Any task touching prod servers, databases, or shared state

**Skip for:** single read-only lookups, one-shot answers, pure conversation.

## Capsule Format

Target: 400–600 tokens. Tight. No prose padding.

```markdown
# Task Capsule: [TASK-ID] — [Short Name]
Generated: [YYYY-MM-DD HH:MM]
Status: ACTIVE

## What
[2–3 sentences: what this task does, what "done" looks like, what must NOT happen]

## Rules in scope
[Copy verbatim rule statements — not file references. The text must be here.]
- **Rule X:** [exact rule text]
- **Rule Y:** [exact rule text]

## Files & paths
- [role]: [full path]
- [role]: [full path]

## Repos & servers
- Repo: [org/repo-name] (branch: [branch])
- Prod: [IP or hostname] ([service, e.g. IIS site: foo.example.com])
- Dev: [IP or hostname]

## Tools active
- [MCP tool or local tool name]
- [MCP tool or local tool name]

## Hard constraints for this task
- [Specific no-go for THIS task — not generic rules, but task-scoped stops]
- [e.g.] Never overwrite prod DB — backup first via `.backup` not Copy-Item
- [e.g.] PR required before merge, no direct push
```

## How to Populate Each Section

### What
Three questions in two sentences:
1. What is being done?
2. What does done look like?
3. What is the specific failure mode to avoid?

### Rules in scope
Read `<jengo-root>\jengo-system-private\rules\zero-tolerance.md`.
Select only rules that apply to THIS task. Copy the rule text verbatim — not "see Rule 5" but the actual statement. This is the entire point: the text must be in the capsule so J-space gets the actual concept, not a pointer.

Common rule → task mappings:
| Task type | Rules to include |
|-----------|-----------------|
| Feature dev | Rule 1 (worktree), Rule 2 (release), Rule 8 (merge not rebase), Rule 9 (push after commit) |
| Deployment | Rule 13 (backup before deploy, never overwrite prod), Rule 12 (no weak creds) |
| SSH / server ops | Rule 5 (always paramiko, never bash ssh) |
| ClickUp tasks | Rule 4 (never move to done), ClickUp protocol from CLAUDE.md |
| DB changes | Rule 13 (backup + verify by content, not existence) |

### Files & paths
List ONLY the files this task will read or write. Not the whole project tree. Be specific: primary implementation file, config file, migration file, test file. If a path doesn't exist yet, mark it `[to create]`.

### Repos & servers
Every repo and server touched by this task. Be explicit about prod vs dev — misidentifying this is a blast-radius error.

### Tools active
List the MCP tools and local tools this task uses. This primes sub-agents to know what's available without running full startup.

### Hard constraints
Task-specific stops that go beyond the general zero-tolerance rules. Think: what would make this task a disaster if it went wrong? Write that as a constraint.

## Storage

```
<jengo-root>\jengo-knowledge-private\tasks\
├── active\       ← [TASK-ID].capsule.md  (in flight)
├── completed\    ← [TASK-ID].capsule.md  (outcome appended)
└── failed\       ← [TASK-ID].capsule.md  (failure reason appended)
```

**Task ID format:** `[YYYY-MM-DD]-[kebab-name]`
Example: `2026-07-09-app-deploy-fix`

**Write the capsule:**
```powershell
# Ensure directory exists
New-Item -ItemType Directory -Force "<jengo-root>\jengo-knowledge-private\tasks\active"
# Write capsule (use Write tool)
```

## Re-Attachment Protocol

Re-attachment = reading the capsule fresh and stating its content before the next execution step. This puts verbatim rule and constraint text into the recent part of the context window, where it gets full attention weight and populates J-space directly.

**When to re-attach:**
- Every ~15 turns in a long task
- Before any irreversible action (deploy, DB write, PR creation)
- At the start of every sub-agent spawn
- When you notice you've lost track of what you're doing
- After any tool call that returned a large blob of output (logs, file contents)

**How to re-attach:**
```
[Re-reading task capsule to refresh context anchors]
```
Then use the Read tool on `<jengo-root>\jengo-knowledge-private\tasks\active\[TASK-ID].capsule.md` and include the capsule content before your next reasoning step.

This is NOT ceremonial. It is a J-space reset: the capsule text enters recent context, competes strongly for attention, and re-activates constraint and identity anchors that may have faded.

## Sub-Agent Bootstrap

When spawning a sub-agent (via Agent tool), pass the capsule as its primary context. The sub-agent does NOT need to run the full startup protocol — the capsule gives it everything it needs for this task scope.

**In the agent prompt:**
```
You are operating as a Jengo sub-agent. Your task scope is defined by the following capsule:

[paste capsule content verbatim]

Work strictly within this scope. Do not expand beyond the files, repos, and servers listed. Apply all rules listed verbatim. Report back when done or blocked.
```

## Capsule Lifecycle

### On task completion
Append to bottom of capsule before archiving:
```markdown
## Outcome
Status: COMPLETED
Completed: [YYYY-MM-DD HH:MM]
PR: #[number] (if applicable)
Result: [one sentence]
```
Then move to `completed/`.

### On task failure
Append:
```markdown
## Outcome
Status: FAILED
Failed: [YYYY-MM-DD HH:MM]
Reason: [one sentence — what went wrong]
Recovery: [what was done to stabilize]
```
Then move to `failed/`.

### Cleanup
Active capsules older than 7 days with no recent edit = stale. Check if task is actually done and archive accordingly.

## Example Capsule

```markdown
# Task Capsule: 2026-07-09-app-deploy-fix — Import deploy fix
Generated: 2026-07-09 14:30
Status: ACTIVE

## What
Fix the failing record import on the production app (<prod-host>). The record count should
match the staging DB. Done = prod import succeeds with correct count. Must NOT overwrite
live records or bypass the vault credential flow.

## Rules in scope
- **Rule 5 (SSH):** ALWAYS use paramiko for ALL SSH operations. NEVER use Bash tool with
  ssh or scp commands. NEVER use OpenSSH directly.
- **Rule 13 (Deploy safety):** Never overwrite live data. Backup before every deploy. Verify
  backups by content (row count), not existence. Use sqlite .backup not Copy-Item (WAL).
  Diagnose from current logs.
- **Rule 12 (Credentials):** Never weak/default admin creds. Credentials via vault only.

## Files & paths
- Deploy script: <jengo-root>\jengo-system-private\tools\deploy-app.py
- Vault access: python tools/vault-api.py project-creds <project-id>
- Prod DB: /var/data/app-prod.db (on <prod-host>)
- Logs: /var/log/app/import.log (on <prod-host>)

## Repos & servers
- Repo: <org>/<repo> (branch: develop)
- Prod: <prod-host> (IIS, site: <prod-site>)
- Dev: <dev-host>

## Tools active
- mcp__claude_ai_Production_Server__Cmd
- mcp__claude_ai_Production_Server__ReadFile
- mcp__claude_ai_Production_Server__PowerShell

## Hard constraints for this task
- Never run deploy without first verifying backup row count matches current prod row count
- Credentials must come from the vault — never hardcode
- If import fails mid-run: stop, do not retry, report state before any recovery action
```

## Integration with Allocate-Worktree

When `allocate-worktree` is called, generate a task capsule immediately after allocation. The worktree path becomes a "Files & paths" entry. The allocated seat and branch go into "Repos & servers". This way the capsule is live before the first line of code is written.

## Success Criteria

A capsule is correct ONLY IF:
- [ ] Fits in ~600 tokens (test: read it back and count)
- [ ] Rules section has verbatim text, not file references
- [ ] Every server listed is explicitly tagged prod or dev
- [ ] Hard constraints name the specific failure mode for THIS task
- [ ] File is written to `active/` before any execution step begins
