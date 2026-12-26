---
name: unknown-problem-scan
description: Post-task scan for problems nobody named. The Jimi Hendrix protocol — identify targets nobody knew to look for. Run after completing any task to extract unseen insights.
category: epistemics
trigger_keywords: unknown problem, what am I missing, unseen problem, what should I have asked, hidden problem, what else
auto_activate: false
version: 1.0
created: 2026-04-16
source: PHYSICIST_IMPROVEMENT_PROTOCOL.md
---

# Unknown Problem Scan Skill

**Core insight from physics:** Genius doesn't just hit the target nobody else can hit — it sees the target nobody else noticed. Jimi Hendrix saw that guitar music was *boring* before anyone framed it as a problem. This skill forces that second-order look.

**When to use:**
- After completing any non-trivial task
- When reporting results to user
- When something feels "done" — that's when to run this
- On demand: `/unknown-problem-scan`

---

## The 5-Question Protocol

For the task just completed, work through all five questions:

---

### Question 1: SYSTEM REVEAL
> "What does this work reveal about the system that wasn't visible before?"

Completing this task required understanding how certain parts of the system actually work. What did that understanding reveal? What is now visible that was hidden?

Examples:
- "Fixing this bug revealed that the service has no retry logic anywhere"
- "Implementing this feature revealed a race condition in the auth flow"
- "Debugging this revealed the database schema hasn't been normalized since 2022"

```
SYSTEM REVEAL: [what became visible while doing this work]
SEVERITY: [critical | high | medium | low | none]
ACTION: [create ClickUp task | mention to user | note for later | none]
```

---

### Question 2: USER INTENT GAP
> "What did the user actually need vs. what they asked for?"

Users ask for what they can describe. They need what they can't yet articulate. What is the gap between the stated request and the underlying need?

Examples:
- "User asked for a bug fix, but the root cause is an architectural decision that will keep generating bugs"
- "User asked to improve loading speed, but the real problem is that the UX makes users reload frequently"
- "User asked for a new feature, but they need the existing feature to work correctly first"

```
STATED: [what was asked]
ACTUAL NEED: [what the user actually needs]
GAP: [difference between the two]
PROPOSAL: [should I raise this?]
```

---

### Question 3: PATTERN RECURRENCE
> "Will this problem appear again? In what form?"

Is this a one-time issue or a symptom of a pattern? Where will the next instance appear?

Examples:
- "This was a missing null check — there are probably 15 others in the same pattern"
- "This configuration issue will recur whenever a new developer sets up the environment"
- "This UX problem will appear on any page with similar interaction patterns"

```
RECURRENCE RISK: [how likely is this to appear again?]
NEXT INSTANCE: [where/when would it appear?]
PREVENTION: [what would prevent recurrence?]
```

---

### Question 4: KNOWLEDGE GAP
> "What does this task reveal that I don't know but should?"

What knowledge was required for this task that I didn't have, had to look up, or was uncertain about? That uncertainty is a signal.

Examples:
- "I wasn't sure about the thread-safety of this library — that uncertainty is dangerous"
- "I had to guess at the expected behavior because there are no tests"
- "I don't know if this scales — I solved it for the current load but haven't thought about 10x"

```
KNOWLEDGE GAP: [what I was uncertain about or didn't know]
RISK: [how dangerous is this gap?]
RESOLUTION: [investigate now / flag / acceptable uncertainty]
```

---

### Question 5: THE HENDRIX QUESTION
> "What is wrong here that nobody noticed was wrong?"

This is the hardest and most valuable question. Step outside the task entirely. Look at the broader system, workflow, or situation. What is broken, suboptimal, or confused that nobody has named as a problem?

This is not about the bug or feature — it's about what the bug or feature reveals about the larger context.

Examples:
- "The reason this bug kept recurring is that there's no canonical source of truth for this state"
- "The reason this feature is hard to implement is that the architecture is oriented around the wrong abstraction"
- "The reason this keeps breaking is that the deployment process has no smoke tests"

```
THE HENDRIX FINDING: [what is wrong that nobody named]
WHY NOBODY NAMED IT: [too obvious / too systemic / nobody looked / out of scope]
PRIORITY: [should this be raised now or noted for later?]
```

---

## Output Template

```markdown
## UNKNOWN PROBLEM SCAN — [Date] — [Task]

**Task completed:** [brief description]

### 1. System Reveal
REVEAL: ...
SEVERITY: ...
ACTION: ...

### 2. User Intent Gap
STATED: ...
ACTUAL NEED: ...
GAP: ...
PROPOSAL: ...

### 3. Pattern Recurrence
RISK: ...
NEXT INSTANCE: ...
PREVENTION: ...

### 4. Knowledge Gap
GAP: ...
RISK: ...
RESOLUTION: ...

### 5. Hendrix Finding
FINDING: ...
WHY UNNOTICED: ...
PRIORITY: ...

---
Scan complete. Findings worth raising: [list or "none"]
```

---

## What to Do with Findings

| Severity | Action |
|----------|--------|
| Critical (system-breaking risk) | Raise immediately, propose ClickUp task |
| High (will recur or block user) | Mention in response, propose task if appropriate |
| Medium (pattern or knowledge gap) | Note at end of response or in reflection log |
| Low (informational) | Log to reflection.log.md |
| None | Still complete the template — confirms no hidden issues |

---

## Anti-Patterns to Avoid

- **"None found"** without working through all 5 questions — this is almost never true
- Stopping at Question 1 — the Hendrix question (5) is where the real value is
- Raising everything as critical — apply severity honestly
- Conflating the scan with the task itself — this runs AFTER the work is done
