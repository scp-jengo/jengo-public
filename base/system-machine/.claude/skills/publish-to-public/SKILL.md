---
name: publish-to-public
description: Safely publish content from private repos to public repos with sensitive data scanning
user_invocable: true
triggers:
  - "publish to public"
  - "push to public"
  - "make public"
  - "publish pattern"
  - "share publicly"
---

# Publish to Public Repository

Safely publish content from private Jengo repositories to their public counterparts.
Every publish goes through a 7-step workflow with mandatory sensitive data scanning.

## Domain Mapping

| Domain | Private Repo | Public Repo | Status |
|--------|-------------|-------------|--------|
| Identity | `<jengo-root>\jengo-identity-private` | `<jengo-root>\jengo-identity-public` | ACTIVE |
| Knowledge | `<jengo-root>\jengo-knowledge-private` | `<jengo-root>\jengo-knowledge-public` | ACTIVE |
| System | `<jengo-root>\jengo-system-private` | `<jengo-root>\jengo-system-public` | ACTIVE |
| World | `<jengo-root>\jengo-world-private` | `<jengo-root>\jengo-world-public` | ACTIVE |
| Registry | `<jengo-root>\jengo-registry-private` | N/A | BLOCKED (no public tier) |

## 7-Step Workflow

### Step 1: Identify Source & Target
- User specifies what to publish (file, directory, or pattern)
- Map the content to source (private) and target (public) repos using the domain mapping above
- If source is from registry domain: STOP, inform user registry has no public tier
- Confirm the mapping with user before proceeding

### Step 2: Copy to Staging
- Create staging area: `C:\jengo\documents\temp\publish-staging\`
- Copy specified files to staging area
- Preserve directory structure relative to repo root

### Step 3: Scan for Sensitive Data
Run the scanner on ALL staged files:
```powershell
powershell -File C:\scripts\tools\scan-sensitive-data.ps1 -Path "C:\jengo\documents\temp\publish-staging" -Recursive -IncludeFilePaths
```
- If ZERO findings: proceed to Step 5
- If ANY findings: proceed to Step 4

### Step 4: Generalize
For each finding:
- Apply the replacement hint from the scanner output
- Use context-appropriate replacements (e.g., `the owner` → `[OWNER]`, `C:\Projects\client-manager` → `[PROJECT_PATH]`)
- Preserve the meaning and usefulness of the content
- After all replacements, re-run scanner (Step 3)
- Repeat until ZERO findings
- NEVER proceed with findings > 0

### Step 5: Show Diff & Results
Present to user:
- List of files to be published
- Diff between original and generalized versions (if any changes were made)
- Final scan result (must be PASS)
- Target repo and branch name

### Step 6: Create PR (User Must Confirm)
**ONLY after explicit user confirmation:**
- Create branch `publish/<short-description>` on the public repo
- Copy staged files to the public repo working copy
- Commit with message: `publish: <description of what's being published>`
- Push and create PR
- PR body includes:
  - Source: which private repo/files
  - Scan result: PASS (0 findings)
  - Changes: summary of what was generalized

### Step 7: Log & Cleanup
- Append entry to `C:\scripts\_machine\publish-log.jsonl`:
  ```json
  {"timestamp": "...", "source": "...", "target": "...", "files": [...], "findings_before": N, "generalizations": N, "pr_url": "...", "status": "published"}
  ```
- Delete staging area: `C:\jengo\documents\temp\publish-staging\`
- Report PR URL to user

## Hard Rules

1. **NEVER push directly to public repo** - always via PR
2. **NEVER auto-publish** - user must explicitly request AND confirm
3. **NEVER skip the scan** - even for "obviously clean" content
4. **NEVER proceed with findings > 0** - generalize until clean
5. **NEVER publish from registry domain** - no public tier exists
6. **ALWAYS show diff before creating PR** - user reviews what changes
7. **ALWAYS log every publish attempt** - audit trail is non-negotiable
