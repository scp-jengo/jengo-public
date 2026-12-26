---
id: claude-code-session-recovery
domain: claude
---
# Claude Code Session Recovery

**Pattern ID:** session-recovery-001
**Category:** Operational Recovery
**Learned:** 2026-05-18 Session b6135407
**Severity:** HIGH - Critical for recovering lost work

## Context

When Claude Code windows crash or close unexpectedly, active sessions may be lost. However, all session data is persisted in history files and can be recovered by analyzing timestamps and session IDs.

## Problem

User reported: "ineens sloten al je jengo vensters af" - all Jengo windows closed unexpectedly. Need to:
1. Identify which sessions were active during specific timeframe
2. Determine what work was in progress
3. Restore and complete unfinished tasks

## Session Storage Locations (Windows)

```
C:\Users\{USER}\.claude\
├── history.jsonl              # All conversation history (JSONL format)
├── projects\{PROJECT}\
│   └── {SESSION_ID}\          # Per-session data
└── file-history\              # File edit tracking

C:\Users\{USER}\AppData\Roaming\Claude\
├── claude-code-sessions\      # Session metadata
├── logs\main.log             # Application logs (7.8MB)
└── Local Storage\leveldb\    # Browser storage

C:\Users\{USER}\AppData\Local\claude-cli-nodejs\Cache\
└── {PROJECT}\                # MCP logs per project
    └── mcp-logs-*/
```

## Recovery Procedure

### Step 1: Identify Active Sessions

```bash
# Find all session activity in timeframe
grep -a '"timestamp"' "C:\Users\<user>\.claude\history.jsonl" | \
  grep "2026-05-18" | \
  grep -E "18:|19:|20:|21:|22:|23:" | \
  tail -50

# Extract unique session IDs
grep -a "2026-05-18" "C:\Users\<user>\.claude\history.jsonl" | \
  grep -oP '"sessionId":"[^"]+"' | \
  sort -u
```

### Step 2: Analyze Session Content

```bash
# Get all messages for specific session
grep -a '"sessionId":"SESSION_ID"' \
  "C:\Users\<user>\.claude\history.jsonl" | \
  tail -50

# Extract just display text (user messages)
grep -a '"sessionId":"SESSION_ID"' \
  "C:\Users\<user>\.claude\history.jsonl" | \
  grep -oP '"display":"[^"]*"'
```

### Step 3: Categorize by Status

From 2026-05-18 recovery (7 sessions found):

| Session | Topic | Status |
|---------|-------|--------|
| 0537db0a | Jengo architecture | ⚠️ Incomplete |
| cf98e312 | a client + jengo update | ⚠️ Incomplete |
| ae2d5ca7 | Business repos | ⚠️ Incomplete |
| fbddc828 | Smart Extract | ✅ Complete |
| 51974895 | Discussion | ✅ Complete |
| 930b13e9 | Email security | ✅ Complete |
| b6135407 | Current session | 🔄 Active |

### Step 4: Restore with Parallel Agents

For incomplete sessions, launch parallel agents:

```xml
<invoke name="Task">
  <parameter name="subagent_type">general-purpose</parameter>
  <parameter name="description">Complete business repos</parameter>
  <parameter name="prompt">
    Context from session ae2d5ca7:
    - Created 4 business repos
    - Last: "ja push ze. welke files zitten er nu in?"
    - Task: Check repo contents, verify structure
  </parameter>
</invoke>
```

**Result:** 3 agents launched, all completed in 15 minutes (vs 45 min sequential)

## Results from 2026-05-18

**Recovered:**
- Agent 1: Business repos inventory (10 min, 36K tokens)
- Agent 2: Architecture docs (15 min, 62K tokens)
- Agent 3: Knowledge updates (14 min, 57K tokens)

**Output:**
- 9 documents created (106KB)
- 2 repos updated
- 1 tool created
- 100% success rate

## See Also

- [parallel-agent-task-completion.md](./parallel-agent-task-completion.md) - Multi-agent patterns
- [windows-appdata-claude-structure.md](./windows-appdata-claude-structure.md) - File locations
- [github-multi-account-workflow.md](./github-multi-account-workflow.md) - Multi-account Git
- [../workflows/session-recovery-workflow.md](../../jengo-system-private/workflows/session-recovery-workflow.md) - Full procedure

## References

- Session b6135407-ebe7-4512-93a4-7b1036429ecd (2026-05-18)
- Recovered 3/3 sessions successfully
- 15 minutes total recovery time
- 3x speedup using parallel agents
