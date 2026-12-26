# Known Issues - Jengo System

**Last updated:** 2026-06-04

This document tracks critical bugs and issues in Jengo system tools and infrastructure.

---

## 🚨 CRITICAL - ClickUp Refinement Agent (BROKEN)

**Status:** DO NOT USE
**Discovered:** 2026-06-04 (session 167)
**File:** `C:\scripts\tools\clickup-refinement-agent.ps1`
**Severity:** ZERO TOLERANCE VIOLATION

### The Problem

The refinement agent reports successful task refinement but:

1. **Tasks are NOT moved to "refined" status** - They remain in "backlog" despite success messages
2. **Useless descriptions generated** - When task has no description, generates "This task involves: [title]" garbage
3. **False success reporting** - Reports "Processed: X, Skipped: 0, Errors: 0" but actual state unchanged

### Evidence

**Session 167 test:**
- Command: `clickup-refinement-agent.ps1 -ListId "901211620065" -TargetStatus "refined" -MaxTasks 50`
- Output: "Processed: 6, Skipped: 0, Errors: 0"
- Reality: 0 tasks moved to "refined" status
- Verification: Manual task checks showed all still in "backlog"

**Manual API test:**
- Direct ClickUp API call to update status: ✅ WORKS
- Conclusion: Bug is in the PowerShell script, not ClickUp API

### Root Cause Analysis

**Script location:** Lines 380-383 in clickup-refinement-agent.ps1

```powershell
# Only change status if TargetStatus is specified
if ($TargetStatus) {
    $UpdateBody.status = $TargetStatus
}
```

**Code looks correct** but status field is not being sent to API. Possible causes:
- UpdateBody modified/cleared between lines 382 and 386
- JSON serialization stripping the status field
- API call using wrong body parameter
- Silent exception being swallowed

### Impact

- **Workflow broken** - Tasks cannot be moved from backlog → refined automatically
- **Time wasted** - Users think refinement succeeded but must manually fix everything
- **Trust violation** - Tool reports success when it failed (ZERO TOLERANCE issue)

### Workaround

**DO NOT USE the automated agent.** Instead:

1. **Manual task refinement:**
   - Read task via ClickUp API
   - Use AI (Claude) to write proper structured description
   - Update task via API with correct description + status

2. **Example PowerShell for manual update:**
   ```powershell
   $body = @{
       description = "SUMMARY\n[Clear explanation]\n\nEXPECTED BEHAVIOR\n..."
       status = "refined"
   } | ConvertTo-Json

   Invoke-RestMethod -Uri "https://api.clickup.com/api/v2/task/$taskId" `
       -Headers @{'Authorization' = $apiKey; 'Content-Type' = 'application/json'} `
       -Method PUT -Body $body
   ```

### Fix Required

**Debug steps:**
1. Add verbose logging to show exact API request body
2. Test if status + description can be sent in same API call
3. Check if UpdateBody hashtable is being modified after status is added
4. Consider splitting into two API calls: update description, then update status
5. Add validation: after update, verify task status actually changed

**Testing:**
- Test on dummy tasks first
- Verify status change via separate API GET
- Compare request body in logs vs what ClickUp receives

### Related Documentation

- Reflection log: `<jengo-root>\jengo-knowledge-private\logs\reflection.log.md` (session 167)
- Skill documentation: `C:\Users\<user>\.claude\skills\clickup-refinement\SKILL.md` (warning added)

---

## Future Issues

Add new critical issues here with same format:
- Status (CRITICAL/HIGH/MEDIUM)
- Discovered date
- Description
- Evidence
- Workaround
- Fix required
