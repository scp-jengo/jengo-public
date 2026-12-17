# Session Recovery Protocol

**Version:** 1.0
**Status:** Design / experimental

---

## Purpose

Systematic protocol for recovering lost session work when uncommitted changes exist across multiple repositories.

## When to Use

- User reports lost/missing session work
- Cannot locate recent changes
- Multiple sessions merged/confused
- Need to reconstruct work chronology

## The 6-Step Discovery Protocol

### Step 1: Claude Code Session Log Search

Search recent Claude Code session logs (last 3 days):

```bash
# List all recent sessions
find "<home>\.claude\projects" -type f -name "*.jsonl" -mtime -3 | head -20

# For each session, read first and last messages
for logfile in $(find "<home>\.claude\projects" -name "*.jsonl" -mtime -3); do
    echo "=== Session: $(dirname $logfile) ==="
    echo "First message:"
    head -1 "$logfile" | jq -r '.content[0].text' 2>/dev/null | head -5
    echo "Last message:"
    tail -1 "$logfile" | jq -r '.content[0].text' 2>/dev/null | head -5
    echo "---"
done
```

**Goal:** Identify which sessions were active during the lost timeframe.

---

### Step 2: Git Status Across All Repos

Check for uncommitted changes in ALL repositories:

```bash
# Jengo repos
cd <jengo-root>
for dir in jengo-*/; do
    [ -d "$dir/.git" ] && (
        cd "$dir"
        status=$(git status --short 2>/dev/null)
        [ -n "$status" ] && echo "📝 <jengo-root>/$dir" && git status --short && echo "---"
    )
done

# Other project repos
cd <projects-root>
for dir in */; do
    [ -d "$dir/.git" ] && (
        cd "$dir"
        status=$(git status --short 2>/dev/null)
        [ -n "$status" ] && echo "📝 <projects-root>/$dir" && git status --short && echo "---"
    )
done
```

**Goal:** Find all uncommitted files across all repositories.

---

### Step 3: File Timestamp Analysis

Determine when files were created/modified:

```bash
# Check file modification times
stat -c '%y %n' path/to/suspicious/file

# Find files modified in specific date range
find <projects-root> -type f -mtime -3 ! -path "*/.git/*" 2>/dev/null | head -50

# Recently modified code files only
find <projects-root> -type f -mtime -1 \
    \( -name "*.cs" -o -name "*.js" -o -name "*.ts" -o -name "*.py" -o -name "*.md" \) \
    ! -path "*/.git/*" 2>/dev/null
```

**Goal:** Establish chronology of work (what was created when).

---

### Step 4: Reflection Log Search

Search reflection logs for topic clues:

```bash
# Get last 1000 lines (covers ~3-5 recent sessions)
tail -1000 <machine-dir>/reflection.log.md

# Search for specific date range
grep "<YYYY-MM-DD>" <machine-dir>/reflection.log.md -A 20
```

**Goal:** Find topics/themes that were being worked on.

---

### Step 5: State File Read

Read the current agent state for strategic directives:

```bash
# Read the state file for current focus
cat <identity-repo>/state/consciousness-context.json | jq -r '.lessons' | tail -500

# Check strategic focus directive
cat <identity-repo>/state/consciousness-context.json | jq -r '.lessons' | grep -i "strategic focus"
```

**Goal:** Understand what SHOULD have been prioritized.

---

### Step 6: Cross-Reference Work Streams

Correlate findings from steps 1-5:

1. **Session logs** → What topics were discussed?
2. **Git status** → What files were modified?
3. **Timestamps** → When was work done?
4. **Reflection** → What was learned?
5. **Context** → What was the strategic priority?

**Goal:** Reconstruct complete picture of lost work.

---

## Critical Insights

### Uncommitted Work Spans Multiple Domains

**Pattern observed:** Lost work is rarely in just one location.

Typical distribution:
- **Documentation:** knowledge-public (analysis, research)
- **Implementation:** system-private (code, tools)
- **State tracking:** identity-private (state, anomaly logs)

**Implication:** MUST check ALL repos, not just working directory.

### Worktree Pool Check

**BEFORE recovery:** Check worktree pool to prevent conflicts.

```bash
cat <machine-dir>/worktrees.pool.md | grep -E "FREE|BUSY"
```

If all agents are FREE → safe to proceed.
If agents are BUSY → coordinate to avoid conflicts.

---

## Example Recovery Timeline (illustrative)

| Step | Finding | Files Found |
|------|---------|-------------|
| 1. Session logs | Several sessions active in the last days | a few sessions |
| 2. Git status | Uncommitted changes in several repos | dozens of files |
| 3. Timestamps | project A (earlier), project B (later) | Chronology established |
| 4. Reflection | Last entry is old | Gap confirmed |
| 5. Context | "PRIMARY = project A" | Strategic alignment |
| 6. Cross-ref | Work streams identified | Full recovery |

**Result:** all uncommitted work located and committed; no data loss.

---

## Success Criteria

- ✅ All uncommitted work identified
- ✅ Chronology reconstructed
- ✅ Work streams categorized
- ✅ Strategic alignment verified
- ✅ No data loss

## Common Pitfalls

1. **Only checking working directory** → WRONG, check ALL repos
2. **Assuming single work stream** → WRONG, work spans multiple domains
3. **Ignoring timestamps** → WRONG, timestamps reveal chronology
4. **Skipping the state file** → WRONG, provides strategic priority

---

## Automation Opportunity

Future improvement: Create `recover-session.ps1` (not included in this repository) that executes all 6 steps automatically.

---

**Pattern 265** - Session Recovery Protocol
