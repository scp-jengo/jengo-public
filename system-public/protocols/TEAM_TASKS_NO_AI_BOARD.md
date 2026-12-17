# Team Tasks (no AI) Board: Human Escalation Protocol

**Status:** Design / experimental. Applies to interactive sessions AND all autonomous agent sessions on every machine.
**Board:** a dedicated "Team Tasks (no AI)" list in your task tracker.

---

## What this board is

This board **reverses the normal task direction**. Everywhere else, humans create tasks and AI executes them. Here, **AI creates tasks and humans execute them**. It is the single place where Jengo gives the team work or must-know information that requires human action.

"no AI" means: **no AI ever picks up, refines, implements, or closes tasks from this board.** Tasks here are for the team — the owner and the humans working with him.

The owner's instruction, in short: tasks are made here only for pressing things, with the highest quality and human readability, never missing important items and never spamming. This applies to the autonomous agent as well, which must be aware of this board and act cautiously with it.

---

## Hard rules (mirrored as Zero-Tolerance Rule 23)

1. **NEVER execute, pick up, refine, auto-process, or change the status of tasks on this board.** They belong to humans.
2. **NEVER add this board to the autonomous agent's configuration "boards" array** (or any worker polling list). It is deliberately absent. Its absence is a feature, not an oversight.
3. **NEVER delete or close tasks here** — not even ones Jengo created. Humans close their own tasks. If a task Jengo created becomes obsolete, post a comment saying so and why; let a human close it.
4. **NEVER put secrets in tasks here.** Vault references only ("vault entry") — this board is read by the whole team.
5. **Posting is allowed only via the criteria below.** When in doubt whether something qualifies: do NOT post — route it to the owner inbox or the daily digest and let an interactive session decide.

---

## When to post — navigating the fine line

### Post ONLY if ALL of these hold

1. **Human action or awareness is genuinely required** — the thing cannot be done by any AI agent: credential rotation, billing, physical actions, legal steps, client decisions, admin access only the user has.
2. **The consequence of it staying unseen is real** — work is blocked, money is leaking, a deadline or client relationship is at risk, or there is a security exposure.
3. **It is not already on the board** — ALWAYS search open tasks on this board first. If an existing task covers the issue, post a comment/update on it instead of creating a duplicate. Duplicates are spam.

### Always-post categories — NEVER miss these

These must ALWAYS result in a task (or an update to an existing one). Missing one of these is a protocol violation:

- **Security incidents** and exposed/leaked/expired credentials that need human rotation
- **Billing or quota exhaustion blocking active work** (API keys depleted, storage full, hosting suspended)
- **Client-facing breakage that AI cannot fix** (needs credentials, DNS, third-party support, a decision)
- **Decisions that block work for more than ~48h** — especially when a client deliverable is behind it
- **Deadlines at risk** that the team may not be aware of

### Never post

- Progress updates and routine completions → reflection log / daily digest
- FYI-only findings without a required action → owner inbox (`for-owner.md`) — that is the personal FYI channel; this board is the team ACTION channel
- Speculative ideas → `jengo-knowledge-*/ideas/`
- Anything an AI agent can just do itself → do it
- Several small related items as separate tasks → batch them into ONE task with a checklist

### Cadence guard

About to create a **third** task in a single session? Stop. Re-evaluate all three against the criteria, batch what can be batched, and defer what can wait. A board the team trusts is a board that is never noisy.

---

## Quality bar — every task, no exceptions

Tasks here are read by humans who were not in the AI session. They have zero context. Write for them.

**Title:** verb-first, concrete, plain language. A non-technical reader must understand it without opening the task. No task IDs, no jargon, no codenames in the title.

- Bad: `OAUTH_025 rotation vault credential`
- Good: `Rotate the tracker API token (current one has expired)`

**Description template (all five sections, in this order):**

```markdown
## What's going on
2–4 sentences, plain language. Assume the reader has no context.

## Why it matters
What breaks, leaks, or stalls if this waits — concrete, not dramatic.

## What we ask of you
Numbered, concrete steps. Name WHO should act if known.

## Urgency
Deadline or urgency level, and the reason for it.

## Context
Links: ClickUp tasks, PRs, docs, vault references (never the secrets themselves).
```

**Footer (always):** `— Jengo (AI), YYYY-MM-DD` plus one line of originating context (which session/system surfaced this).

**Status:** create as `todo`. **Priority:** set it honestly; reserve `urgent` for the security-incident / production-outage class.

**Language:** clear, simple English by default (the team is mixed NL/EN). Dutch only when the task is for a Dutch-only audience.

---

## For autonomous agent sessions: act cautiously

Autonomous sessions have no human in the loop to catch a judgment error, so the bar is HIGHER:

- Post ONLY for the **always-post categories** above, and only with concrete evidence in hand (an error message, a 402/quota response, a leaked credential you found).
- Everything below that bar: write it to the reflection log / daily digest / `SERVER_NOTES.md` "NEEDS OWNER" section instead. An interactive session will triage it.
- ALWAYS dedupe first: the tracker API for the list's open tasks and check open tasks for the same issue before creating anything.
- The existing `HUMAN_ONLY:` flow (needs_input + comment) still applies to client-board tasks. Additionally check: does this blocker stall client-facing work? If yes, it likely warrants a task here too.
- Never touch this board's existing tasks in any other way. Reading is fine; writing is comments-on-own-tasks and new-tasks-per-protocol only.

---

## Session wrap-up check — the never-miss mechanism

At the end of every significant session (interactive or autonomous), ask explicitly:

> "Did this session surface anything the team must DO or KNOW that will otherwise be lost?"

If yes → post per this protocol (or update the existing task). This check is part of session reflection — same standing as writing the reflection log entry.

---

## Channel map — where does a finding go?

| Finding | Channel |
|---|---|
| Team must ACT on something pressing | **This board** (per criteria above) |
| The user should KNOW something (FYI, insight, idea) | owner inbox `for-owner.md` |
| Machine-local issue needing the user, not urgent | `SERVER_NOTES.md` → "NEEDS OWNER" / daily digest |
| Blocked client-board task | `HUMAN_ONLY:` flow + needs_input (+ this board if client-facing work stalls) |
| Session learning / pattern | reflection log / kaizen_pending |
| Speculative idea | knowledge repo `ideas/` |
