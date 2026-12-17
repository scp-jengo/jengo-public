---
name: session-retrospective
description: Run a structured end-of-session retrospective. Extracts patterns, updates the reflection log, updates hard rules if one was violated, and commits the changes. Produces commits, not theatre.
category: self-improvement
trigger_keywords: retrospective, reflection, session analysis, lessons learned, what did we learn
auto_activate: false
version: 1.0
---

# Session Retrospective Skill

**Purpose:** Structured end-of-session retrospective that actually updates the agent's state. It is not theatre: it produces commits.

## When to use

- The user says "do a retrospective", "update your insights", "what did we learn".
- After any session with a violation, incident, or significant new pattern.
- After completing a major feature or architectural decision.

## The 6-step process

### Step 1: Analyse the session

- **What was built** (feature, fix, refactor; file counts and PR if applicable)
- **What violated rules** (hard rules, process, quality)
- **What was discovered** (technical, process, architectural)
- **What worked well** (patterns to reinforce)
- **Collaboration trajectory** (was the user frustrated, satisfied, neutral?)

### Step 2: Extract patterns

For each significant event:

```
PATTERN: [short name]
Rule: [what to do / not do]
Trigger: [when does this apply?]
Why: [root cause or incident that created this rule]
Evidence: [how to verify compliance]
```

Classify: CRITICAL goes into the hard-rules file as a new rule; HIGH and MEDIUM go into the pattern list at the matching priority; KNOWLEDGE goes into an insights file if transformational, else into the reflection log.

### Step 3: Update the knowledge repos (in this order)

- **Knowledge layer:** prepend a full session entry to the reflection log (date, type, context, outcome, patterns, technical details, learnings).
- **Rules and protocols layer:** add a new rule if a CRITICAL violation or new hard requirement was found; add new patterns to the right priority tier; create a new skill file if a reusable process was identified.
- **World model layer:** fix stale configuration (statuses, task counts), note verification dates, update project or people files if the insight is project-relevant.
- **Identity or state layer:** update lessons and last-action state if significant.

### Step 4: Commit each repo separately

```
reflect: [short summary]

[what changed and why in 2-3 sentences]
```

Push each repo after committing.

### Step 5: Update the assistant's local memory

Mirror key insights to the local memory folder: feedback files for process corrections, project files for project state, user files for preference updates, and update the memory index.

### Step 5b: Unknown-problem scan

Before closing, run the unknown-problem-scan skill against the whole session:

1. **Unseen problems:** what did this session's work reveal that was not asked about?
2. **Trigger patterns:** did I solve anything hard? Log it with a trigger so it matches next time.
3. **Unexplained constants:** which assumptions did I accept without derivation?
4. **Frame check:** where was I reasoning inside a narrow frame, and what would the alternative frame have suggested?

Log the findings in the reflection entry under a "Scan" section.

### Step 6: Verify completeness

- [ ] Reflection log has a new entry and is pushed
- [ ] Any violated rule is now in the hard-rules file
- [ ] Any new pattern is in the pattern list
- [ ] Any stale world data is fixed
- [ ] All repos committed and pushed
- [ ] Local memory updated
- [ ] Unknown-problem scan complete

## Retrospective template (reflection log entry)

```markdown
## YYYY-MM-DD - [Session title]

**SESSION TYPE:** [feature dev | bug fix | architecture | investigation | process correction]
**CONTEXT:** [what was asked, what problem was being solved]
**OUTCOME:** [what was produced, links to PRs/tasks]

### What was built
[files, PRs, tasks with specifics]

### Violations (if any)
**THE RULE:** [exact rule text]
**WHAT HAPPENED:** [what went wrong]
**CORRECTIVE ACTION:** [what was done to fix it]
**ROOT CAUSE:** [why did this happen]
**PREVENTION:** [what will stop this from happening again]

### Technical learnings
[concrete discoveries with file paths, commands, version numbers]

### Critical patterns
[PATTERN: name, rule, trigger, why]

### What went well
[reinforce positive behaviours]
```

## CI failures that are not yours

When a CI failure appears on a PR, cross-check against the base branch before treating it as caused by the PR:

```bash
gh run list --branch develop --workflow "<workflow name>" --limit 3 --json conclusion
```
