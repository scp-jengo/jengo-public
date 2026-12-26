# Jengo System Machine

**PowerShell Tool Ecosystem (Machine-Local)**

---

## Active Location

**Primary:** `<jengo-root>\jengo-system-machine\tools\` (400+ tools)

This repository provides:
1. **Tool catalog** - Index of available tools by category
2. **Critical tools list** - Essential bootstrap tools
3. **Tool patterns** - Common usage patterns and workflows

---

## Critical Bootstrap Tools

Essential tools for system startup and operation:

### 1. Identity & State
- `consciousness-bridge.ps1` - Consciousness system integration
- `consciousness-startup.ps1` - Morning protocol initialization
- `temporal-awareness.ps1` - Time-of-day calibration

### 2. Configuration & Context
- `vault.ps1` - Secure credential storage/retrieval
- `refresh-all-context.ps1` - Rebuild all context files
- `load-quick-context.ps1` - Fast context loading
- `build-quick-context-v2.ps1` - Quick context builder
- `build-project-context-v2.ps1` - Project context builder

### 3. Services & Infrastructure
- `services-query-v2.ps1` - Query running services
- `register-service.ps1` - Register new services
- `check-hazina-service.ps1` - Hazina service health

### 4. ClickUp Integration
- `clickup-task-operations-v3.ps1` - Core task operations
- `clickup-post-comment.ps1` - Post task comments
- `clickup-update-status.ps1` - Update task status
- `clickup-get-tasks-by-status.ps1` - Fetch tasks by status

### 5. Git & Worktrees
- `daily-git-maintenance.ps1` - Daily git cleanup
- `cleanup-stale-branches.ps1` - Remove stale branches
- `validate-pr-base.ps1` - Verify PR base branch

### 6. Meta-Learning
- `pattern-analyzer.ps1` - Pattern detection
- `learning-velocity-tracker-v2.ps1` - Learning metrics
- `self-analysis.ps1` - Self-improvement analysis

---

## Tool Categories

### Consciousness & Meta-Cognition (40+ tools)
- consciousness-* (startup, bridge, audit, trainer, etc.)
- meta-* (control, reasoning, enhancer, log)
- attention-*, perception-*, prediction-*
- emotional-state-logger, intuition-*, bias-*

### ClickUp Integration (30+ tools)
- clickup-* (core operations, refinement, review, sync)
- clickhub-* (orchestrator, metrics, learning, demo)
- temp-* (temporary task scripts)

### AI Integration (20+ tools)
- ai-image*, ai-vision
- opencode-*, autonomous-*
- learning-*, training-*

### Infrastructure (25+ tools)
- deploy-*, setup-*, install-*
- services-*, register-*
- vault, github-cached, clickup-cached

### Development Tools (30+ tools)
- cs-format, code-analyzer
- test-*, verify-*, validate-*
- build-*, generate-*

### Monitoring & Analytics (25+ tools)
- monitor-*, watch-*
- analyze-*, diagnose-*
- performance-*, health-check*

### Experimental (100+ tools)
- Active research and development
- Pattern exploration
- Prototype systems

---

## Tool Discovery

**Find by pattern:**
```powershell
# All consciousness tools
Get-ChildItem $env:JENGO_ROOT\jengo-system-machine\tools\consciousness-*.ps1

# All ClickUp tools
Get-ChildItem $env:JENGO_ROOT\jengo-system-machine\tools\clickup-*.ps1

# All test tools
Get-ChildItem $env:JENGO_ROOT\jengo-system-machine\tools\test-*.ps1
```

**Search by functionality:**
```powershell
# Find tools that mention "learning"
Select-String -Path "$env:JENGO_ROOT\jengo-system-machine\tools\*.ps1" -Pattern "learning" -List
```

---

## Tool Usage Patterns

### Morning Startup
```powershell
consciousness-startup.ps1
temporal-awareness.ps1 -Action GetTimeOfDay -Silent
refresh-all-context.ps1
```

### Task Work
```powershell
# Fetch tasks
clickup-get-tasks-by-status.ps1 -Status "todo"

# Post comment
clickup-post-comment.ps1 -TaskId "xxx" -Comment "..."

# Update status
clickup-update-status.ps1 -TaskId "xxx" -Status "review"
```

### Credentials
```powershell
# Store credential
vault.ps1 -Action set -Service "github" -Token "ghp_xxx"

# Retrieve credential
vault.ps1 -Action get -Service "github"

# List all
vault.ps1 -Action list
```

### Services
```powershell
# List all services
services-query-v2.ps1 -ListAll

# Check specific service
services-query-v2.ps1 -ServiceName "Hazina"

# Register service
register-service.ps1 -ServiceName "API" -Port 5000
```

---

## Archive Structure

**Archive location:** `jengo-system-machine/tools/archive/`

Contains historical tools from major refactorings:
- `aggressive-cleanup-20260205\` - 100+ archived tools
- Tools are preserved for pattern reference
- Not actively maintained

---

## Tool Development Guidelines

1. **Naming:** `category-action-version.ps1` (e.g., `clickup-task-operations-v3.ps1`)
2. **Parameters:** Use proper param validation
3. **Help:** Include synopsis, description, examples
4. **Error handling:** Try/catch with meaningful messages
5. **Logging:** Log to appropriate location
6. **Testing:** Create test-* script for validation

---

**Version:** 1.0.0
**Status:** ACTIVE - Links to jengo-system-machine/tools/
**License:** PRIVATE
