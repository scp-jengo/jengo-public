---
id: windows-appdata-claude-structure
tags: [windows]
domain: windows
---
# Windows AppData Claude Structure

**Pattern ID:** appdata-claude-001
**Category:** System Architecture / File Locations
**Learned:** 2026-05-18 Session b6135407
**Severity:** MEDIUM - Essential for debugging & recovery

## Context

Claude Code and Claude Desktop store session data, history, logs, and configuration across multiple Windows AppData locations. Understanding this structure is critical for session recovery, debugging, and data management.

## Directory Structure

### Primary Location: `C:\Users\{USER}\.claude\`

```
C:\Users\<user>\.claude\
├── history.jsonl                     # Complete conversation history (JSONL)
├── .credentials.json                 # API credentials (gitignored)
├── .last-cleanup                     # Cleanup timestamp
├── projects\                         # Per-project session data
│   └── {PROJECT_PATH}\
│       └── {SESSION_ID}\
│           ├── tool-results\         # Persisted tool outputs
│           └── artifacts\            # Generated files
├── file-history\                     # File edit history tracking
├── backups\                          # Automatic backups
├── cache\                            # Temporary cache data
└── debug\                            # Debug logs and traces
```

**Key File:** `history.jsonl` (1.5MB in analyzed system)
- Every user message
- Every assistant response
- Every tool call
- Timestamp + sessionId + project path

### Secondary Location: `C:\Users\{USER}\AppData\Roaming\Claude\`

```
C:\Users\<user>\AppData\Roaming\Claude\
├── claude-code\                      # Claude Code executable versions
│   └── 2.1.49\
│       └── claude.exe
├── claude-code-sessions\             # Session metadata
│   └── {INTERNAL_SESSION_ID}\
├── local-agent-mode-sessions\        # Local agent data
│   └── skills-plugin\
├── logs\                             # Application logs
│   ├── main.log                      # Primary log (7.8MB)
│   ├── mcp-server-*.log              # MCP server logs
│   ├── claude.ai-web.log
│   ├── cowork_vm_node.log
│   └── chrome-native-host.log
├── blob_storage\                     # Binary data storage
├── Cache\                            # Application cache
├── Network\                          # Network state
│   ├── Cookies
│   ├── TransportSecurity
│   └── Network Persistent State
├── Local Storage\leveldb\            # Electron local storage
├── Session Storage\                  # Session-specific data
├── IndexedDB\                        # Browser-style database
│   └── https_claude.ai_0.indexeddb.leveldb\
├── ChromeNativeHost\                 # Chrome extension integration
├── Claude Extensions\                # Extension data
├── Crashpad\                         # Crash reports
│   ├── settings.dat
│   └── metadata
├── config.json                       # Application configuration
├── claude_desktop_config.json        # Desktop app config
├── extensions-installations.json     # Installed extensions
├── git-worktrees.json               # Git worktree mappings
├── Preferences                       # User preferences
└── window-state.json                # Window position/size
```

**Key Files:**
- `logs/main.log` - All application events, timestamps, errors
- `config.json` - Application settings
- `git-worktrees.json` - Project-to-worktree mappings

### Tertiary Location: `C:\Users\{USER}\AppData\Local\claude-cli-nodejs\`

```
C:\Users\<user>\AppData\Local\claude-cli-nodejs\
└── Cache\
    ├── C--Users-USER\                  # Per-project cache
    │   └── mcp-logs-plugin-playwright-playwright\
    │       └── 2026-05-18T21-00-17-285Z.jsonl
    ├── c--Projects-llm-chat-demo\
    └── E--projects-CodeHub\
```

**Purpose:** MCP (Model Context Protocol) server logs, cached data per project

### Quaternary Location: `C:\Users\{USER}\AppData\Local\Claude\`

```
C:\Users\<user>\AppData\Local\Claude\
└── Logs\
    └── chrome-native-host.log        # Chrome extension communication log
```

## File Formats

### history.jsonl Format

Each line is a JSON object:

```json
{
  "display": "user message text here",
  "pastedContents": {},
  "timestamp": 1779137974386,
  "project": "C:\\Users\\HP",
  "sessionId": "b6135407-ebe7-4512-93a4-7b1036429ecd"
}
```

**Fields:**
- `display` - User message or tool output display text
- `pastedContents` - Pasted image/file references
- `timestamp` - Unix timestamp (milliseconds)
- `project` - Working directory path
- `sessionId` - Unique session identifier (UUID)

### MCP Log Format (JSONL)

```json
{
  "timestamp": "2026-05-18T21:00:17.285Z",
  "level": "info",
  "provider": "playwright",
  "message": "Browser snapshot captured",
  "data": {}
}
```

### main.log Format

```
2026-05-08 18:59:22 [info] [EventLogging] Queuing event: desktop_project_detection_completed | metadata: {
2026-05-08 18:59:22 [info] [growthbook] loaded 153 features (153 changed)
2026-05-08 18:59:22 [info] [Chrome MCP] Bridge feature flag: chrome_ext_bridge_enabled_desktop=true
```

**Pattern:** `YYYY-MM-DD HH:MM:SS [level] [component] message`

## Data Persistence Strategy

### What's Persisted Forever

✅ **history.jsonl**
- All conversation history
- Never auto-deleted
- Grows indefinitely
- Backup recommended

✅ **projects/{PROJECT}/{SESSION_ID}/tool-results/**
- Large tool outputs (>30KB)
- Persisted across sessions
- Referenced by hash in history

### What's Cached (Temporary)

⚠️ **Cache/** directories
- Auto-cleaned periodically
- .last-cleanup timestamp tracked
- Don't rely on for critical data

⚠️ **blob_storage/**
- Binary attachments
- May be cleaned
- Not guaranteed persistent

### What's Session-Only

❌ **Session Storage/**
- Cleared on app close
- Don't store critical data here

## Recovery Operations

### Find Sessions by Date/Time

```bash
# All sessions on 2026-05-18 between 18:00-23:00
grep -a '"timestamp"' "C:\Users\<user>\.claude\history.jsonl" | \
  grep "2026-05-18" | \
  awk '{print $1, $2, $3}' | \
  grep -E "18:|19:|20:|21:|22:|23:"
```

### Extract Session IDs

```bash
# Get unique session IDs from date
grep -a "2026-05-18" "C:\Users\<user>\.claude\history.jsonl" | \
  grep -oP '"sessionId":"[^"]+"' | \
  sort -u
```

### Get All Messages for Session

```bash
# All messages for specific session
grep -a '"sessionId":"b6135407-ebe7-4512-93a4-7b1036429ecd"' \
  "C:\Users\<user>\.claude\history.jsonl"
```

### Check Recent Activity

```bash
# Last 50 user messages across all sessions
grep -a '"display"' "C:\Users\<user>\.claude\history.jsonl" | \
  tail -50
```

### Find Active Sessions (Today)

```bash
# Sessions with activity today
date=$(date +%Y-%m-%d)
grep -a "$date" "C:\Users\<user>\.claude\history.jsonl" | \
  grep -oP '"sessionId":"[^"]+"' | \
  sort -u
```

## Debugging Workflows

### Issue: "Session Not Found"

**Check:**
1. `history.jsonl` - Does session exist?
2. `projects/{PROJECT}/` - Session directory present?
3. `claude-code-sessions/` - Metadata files?

**Solution:**
```bash
# Verify session exists
session="b6135407-ebe7-4512-93a4-7b1036429ecd"
grep -c "\"sessionId\":\"$session\"" ~/.claude/history.jsonl
# Output > 0 means session exists

# Find project path
grep "\"sessionId\":\"$session\"" ~/.claude/history.jsonl | \
  grep -oP '"project":"[^"]+"' | head -1
```

### Issue: "History Lost"

**Recovery:**
1. Check `backups/` directory
2. Look for `history.jsonl.*` backup files
3. Restore most recent backup

```bash
# List backups by date
ls -lht ~/.claude/backups/ | head -10

# Restore backup (after backing up current)
cp ~/.claude/history.jsonl ~/.claude/history.jsonl.current
cp ~/.claude/backups/history.jsonl.20260518-120000.bak ~/.claude/history.jsonl
```

### Issue: "Crash on Startup"

**Check:**
1. `logs/main.log` - Last error messages
2. `Crashpad/` - Crash dumps
3. `config.json` - Corrupted configuration

```bash
# Last 100 log lines
tail -100 "C:\Users\<user>\AppData\Roaming\Claude\logs\main.log"

# Check for errors
grep -i "error" "C:\Users\<user>\AppData\Roaming\Claude\logs\main.log" | tail -20

# Check for crashes
grep -i "crash" "C:\Users\<user>\AppData\Roaming\Claude\logs\main.log" | tail -10
```

## Maintenance Operations

### Clean Old MCP Logs

```bash
# Delete MCP logs older than 7 days
find "C:\Users\<user>\AppData\Local\claude-cli-nodejs\Cache" \
  -name "*.jsonl" \
  -mtime +7 \
  -delete
```

### Archive Old History

```bash
# Archive history older than 90 days
# (Requires custom script - history.jsonl is append-only)

# Backup first
cp ~/.claude/history.jsonl ~/.claude/history.jsonl.backup

# Split by date (manual process)
# 1. Extract lines older than 90 days
# 2. Save to archive file
# 3. Keep recent 90 days in main file
```

### Monitor Disk Usage

```bash
# Check sizes
du -sh ~/.claude
du -sh "C:\Users\<user>\AppData\Roaming\Claude"
du -sh "C:\Users\<user>\AppData\Local\claude-cli-nodejs"

# Largest files
find ~/.claude -type f -exec du -h {} + | sort -rh | head -20
```

## Security Considerations

### Sensitive Data Locations

🔒 **Never commit:**
- `.claude/.credentials.json` - API keys
- `.claude/config.json` - May contain tokens
- `AppData/Roaming/Claude/config.json` - User settings

🔒 **Backup securely:**
- `history.jsonl` - May contain private conversations
- `projects/` - May contain proprietary code references

🔒 **Public sharing:**
- Sanitize sessionIds before sharing logs
- Redact project paths
- Remove timestamps if correlation risk exists

### Credential Storage

```json
// .credentials.json structure (EXAMPLE - DO NOT SHARE)
{
  "anthropic_api_key": "sk-ant-...",
  "github_token": "[key removed]",
  "openai_api_key": "sk-..."
}
```

**Location:** `C:\Users\<user>\.claude\.credentials.json`
**Permissions:** User-only read/write
**Git:** MUST be in .gitignore

## Performance Optimization

### Reduce history.jsonl Size

**Problem:** File grows indefinitely, slows down search

**Solution:** Periodic archival
1. Export old sessions to archive
2. Keep recent 90 days in active file
3. Index archives for searchability

### Cache Management

```bash
# Manual cache cleanup
rm -rf ~/.claude/cache/*
rm -rf "C:\Users\<user>\AppData\Local\claude-cli-nodejs\Cache"

# Triggers automatic rebuild
```

### Log Rotation

```bash
# Archive old main.log
cd "C:\Users\<user>\AppData\Roaming\Claude\logs"
gzip main.log
mv main.log.gz archives/main.log.$(date +%Y%m%d).gz

# App will create new main.log automatically
```

## Integration with Jengo

### Session Tracking

Jengo sessions tracked in:
```
~/.claude/history.jsonl → All conversation data
C:/scripts/_machine/reflection.log.md → Session summaries
C:/scripts/_machine/worktrees.activity.md → Worktree allocations
```

### Cross-Reference Pattern

When documenting learned patterns:
1. Extract from `history.jsonl` by sessionId
2. Summarize in `reflection.log.md`
3. Create knowledge docs in `jengo-knowledge-private`
4. Reference sessionId for traceability

**Example:**
```markdown
**Learned:** 2026-05-18 Session b6135407
```

## Troubleshooting

### Can't Find Session

```bash
# Search by partial text
grep -i "search term" ~/.claude/history.jsonl

# Get surrounding context (10 lines before/after)
grep -i -B10 -A10 "search term" ~/.claude/history.jsonl
```

### History File Corrupted

**Symptoms:**
- App won't start
- Error: "Failed to parse history"

**Recovery:**
```bash
# Validate JSONL format
cat ~/.claude/history.jsonl | jq -c . > /dev/null
# If error, find line number

# Remove corrupted lines
head -n {line-1} ~/.claude/history.jsonl > ~/.claude/history.jsonl.fixed
tail -n +{line+1} ~/.claude/history.jsonl >> ~/.claude/history.jsonl.fixed
mv ~/.claude/history.jsonl.fixed ~/.claude/history.jsonl
```

### Disk Space Issues

```bash
# Find largest directories
du -sh ~/.claude/* | sort -rh
du -sh "C:\Users\<user>\AppData\Roaming\Claude"/* | sort -rh

# Clean caches
rm -rf ~/.claude/cache/*
rm -rf "C:\Users\<user>\AppData\Roaming\Claude\Cache"/*
rm -rf "C:\Users\<user>\AppData\Local\claude-cli-nodejs\Cache"/*
```

## See Also

- [claude-code-session-recovery.md](./claude-code-session-recovery.md) - Recovery procedures
- [parallel-agent-task-completion.md](./parallel-agent-task-completion.md) - Multi-agent patterns
- [github-multi-account-workflow.md](./github-multi-account-workflow.md) - Multi-account operations

## References

- Session b6135407-ebe7-4512-93a4-7b1036429ecd (2026-05-18)
- Analyzed 1.5MB history.jsonl file
- Found 7 concurrent sessions
- Recovered 3 incomplete sessions successfully
- Documented complete directory structure
