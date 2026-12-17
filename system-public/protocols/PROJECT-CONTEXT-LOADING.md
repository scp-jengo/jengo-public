# Project Context Loading via PROJECT_MASTER_MAP

**Version:** 1.0
**Date:** 2026-06-07
**Pattern:** 268
**Confidence:** 1.0

---

## Purpose

PROJECT_MASTER_MAP.md provides persistent "memory" of all projects, enabling context-aware operations without manual path lookup.

---

## The Problem

**Before PROJECT_MASTER_MAP:**
```
User: "Check the project V1 blockers"
Agent: "Where is the project located?"
User: "<projects-root>\<project-name>"
Agent: "Thanks, now checking..."
```

**Inefficient:** Agent should already know project locations.

---

## The Solution

**File:** `<jengo-root>\<registry-machine-repo>\projects\PROJECT_MASTER_MAP.md`

**Contains:**
- All project paths (local + remote)
- GitHub repository URLs
- ClickUp board IDs
- Deployment configurations
- Port allocations
- Related repositories
- Project status

**Total:** 30+ projects fully documented.

---

## How It Works

### Automatic Loading

PROJECT_MASTER_MAP.md is loaded into Claude Code context via:
1. Additional working directories configuration
2. CLAUDE.md project instructions reference
3. Registry machine repository inclusion

**Result:** Agent has immediate access to all project metadata.

### Example Usage

**User asks:** "Check the project V1 blockers"

**Agent knows:**
- Path: `<projects-root>\<project-name>`
- GitHub: `<org>/<repo>`
- Task board: `<board-id>`
- Key files: `V1-BLOCKERS.md` (not included in this repository), `DEPLOYMENT-COMPLETE-*.md`

**No manual path lookup needed.**

---

## PROJECT_MASTER_MAP Structure

### Entry Format

```markdown
### Project Name
- **Local Path:** `<projects-root>\project-name`
- **GitHub:** https://github.com/org/repo
- **Branch:** main
- **ClickUp Board:** `board-id` (Board Name)
- **Type:** Full-stack / Framework / Tool / etc.
- **Ports:**
  - Frontend: HTTP xxxx
  - Backend: HTTP yyyy, HTTPS zzzz
- **Deployment:**
  - Server: IP/hostname
  - Paths: Production/Test paths
  - URLs: Production URLs
- **Status:** Active development / Production / Archived
```

### Example: an example platform

```markdown
### Example Platform (consolidated)
- **Local Path:** `<projects-root>\<project-name>`
- **GitHub:** https://github.com/<org>/<repo>
- **Branch:** main
- **ClickUp Board:** `<board-id>` (Project Board)
- **Type:** Monorepo — ASP.NET Core 9.0 backend + WordPress + React/Vite
- **Layout:**
  - `backend/` — C# API, SQLite DB
  - `wordpress/` — Theme + plugins
  - `docs/` — Architecture, deployment
- **Deployment (Production):**
  - Server: <production server, see registry>
  - API Path: `<prod deploy path>`
  - URL: https://app.example.com
- **Status:** Active production
```

---

## Benefits

### 1. Instant Project Access

No need to ask user for paths:
```bash
# Agent can directly access
cd <projects-root>\<project-name>
cat V1-BLOCKERS.md
```

### 2. Cross-Project Awareness

Agent knows relationships:
- The platform depends on a shared framework
- A second app uses the same shared framework
- A multi-repo project can have several related repos

### 3. Deployment Context

Agent knows deployment targets:
- Production server IPs
- App pool names
- Database locations
- URL structures

### 4. Strategic Prioritization

Agent knows project status:
- Active development
- Production deployed
- Archived (ignore)

---

## Maintenance

### When to Update

Update PROJECT_MASTER_MAP.md when:
1. New project created
2. Project paths change
3. GitHub repo created/moved
4. ClickUp board created
5. Deployment configuration changes
6. Project status changes (active → archived)

### How to Update

```bash
# 1. Edit the file
cd <jengo-root>\<registry-machine-repo>\projects
code PROJECT_MASTER_MAP.md

# 2. Add new project entry (follow format above)

# 3. Commit
git add PROJECT_MASTER_MAP.md
git commit -m "docs: Add [project-name] to PROJECT_MASTER_MAP"
git push origin main
```

### Validation

Periodic validation script (recommended):
```bash
# Check all listed paths exist
grep "Local Path:" PROJECT_MASTER_MAP.md | while read line; do
    path=$(echo "$line" | grep -oP 'E:\\projects\\.+' || echo "$line" | grep -oP 'C:\\Projects\\.+')
    [ -d "$path" ] || echo "MISSING: $path"
done
```

---

## Integration with Other Tools

### deploy-dotnet-iis.py

Deployment script reads PROJECT_MASTER_MAP to determine:
- Server IP
- App pool name
- Deployment paths
- Production URLs

### ClickUp Integration

ClickUp scripts use PROJECT_MASTER_MAP to map:
- Board IDs → Local paths
- Tasks → Repositories

### Git Hooks

Pre-commit hooks can verify:
- Committing to correct repo
- On correct branch
- With correct remote

---

## Example Case

**User:** "Where is <project-name>?"
**Agent (wrong):** "Let me check... where should I look?"
**Agent (right):** reads the project map that is already loaded in context and answers with the path.

**Lesson:** the project map IS loaded in context and SHOULD be used proactively.

---

## Best Practices

### For Agents

1. **Check PROJECT_MASTER_MAP first** before asking user for paths
2. **Read relevant entry** when working on a project
3. **Suggest updates** when discovering new projects
4. **Validate paths** before operations

### For Developers

1. **Add project immediately** when created
2. **Update promptly** when config changes
3. **Mark archived** when project deprecated
4. **Keep format consistent** for easy parsing

---

## Future Enhancements

### Potential Improvements

1. **JSON version** for programmatic access
2. **Auto-discovery** script that scans filesystem
3. **Validation** script that checks paths/URLs
4. **ClickUp sync** to update board IDs automatically
5. **Git hook** to remind about updating after project creation

### Example Auto-Discovery

```powershell
# scan-projects.ps1
Get-ChildItem <projects-root> -Directory | ForEach-Object {
    $gitConfig = Join-Path $_.FullName ".git\config"
    if (Test-Path $gitConfig) {
        $remote = git -C $_.FullName remote get-url origin 2>$null
        Write-Output "$($_.Name): $($_.FullName) → $remote"
    }
}
```

---

## Summary

**PROJECT_MASTER_MAP.md is the single source of truth for all project metadata.**

**Benefits:**
- ✅ Instant project access (no path lookup)
- ✅ Cross-project awareness (dependencies)
- ✅ Deployment context (servers, URLs)
- ✅ Strategic prioritization (status)

**Maintenance:**
- Update on project creation
- Update on config changes
- Validate periodically

**Integration:**
- Loaded in Claude Code context
- Used by deployment scripts
- Referenced by ClickUp tools

---

**Pattern 268** - PROJECT_MASTER_MAP as Context Source
**Confidence:** 1.0 (verified 2026-06-07)
