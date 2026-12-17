# ClickUp Definition of Ready Workflow

**Version:** 1.0
**Created:** 2026-06-05
**Authority:** JENGO System
**Enforcement:** Zero Tolerance (see your hard-stop rules)

## Purpose

Standardize task refinement across all ClickUp boards to ensure implementation-ready tasks before development begins.

## Scope

**Applies To:**
- Any active development project you mark as mandatory
- All future ClickUp projects managed by JENGO

**Does NOT Apply To:**
- Personal todo lists
- Non-development tasks (marketing, admin, etc.)
- Tasks in "ideas" or "someday" statuses

## Definition of Ready Checklist

A task is "ready" when it meets ALL 7 criteria:

### 1. ✓ Title Quality
- [ ] Clear and action-oriented (Add, Fix, Update, Implement, Remove)
- [ ] Under 70 characters
- [ ] Specific (indicates WHAT and WHERE)
- [ ] No prefixes (no task IDs, tags, labels)

**Example:**
- ✅ "Add pagination to item registry page"
- ❌ "the registry page should use pagination for the item"

### 2. ✓ Description Structure
- [ ] **SUMMARY** section (1-2 sentences, plain language, WHAT + WHY)
- [ ] **TECHNICAL DETAILS** section (current behavior, desired behavior, scope, user flow, UI/UX, backend/frontend requirements, data format)
- [ ] **ACCEPTANCE CRITERIA** section (minimum 3 testable checkboxes)
- [ ] **TECHNICAL CONSIDERATIONS** section (files to check, edge cases, dependencies, performance, security)
- [ ] **TESTING CHECKLIST** section (3-5 manual test scenarios)
- [ ] **REFINEMENT ATTRIBUTION** ("Refined by [Agent/Person] on YYYY-MM-DD HH:MM")

### 3. ✓ Priority Assigned
- [ ] Priority set to 1-4:
  - **1 (Urgent)**: Production bugs, security issues, blocking work
  - **2 (High)**: Bugs affecting data consistency, important features
  - **3 (Normal)**: Standard features, enhancements, non-critical bugs
  - **4 (Low)**: Nice-to-haves, future improvements, minor polish

### 4. ✓ Proper Status
- [ ] Status = "refined" (when DoR is met)
- [ ] Status workflow: backlog → refined → planned → todo → busy → review → testing → done

### 5. ✓ Tags Applied
- [ ] At least one tag from these categories:
  - **Feature Type**: feature, bug, enhancement, refactor, technical-debt
  - **Area**: registry, admin, wordpress-sync, api, frontend, backend, database, ui/ux
  - **Complexity**: simple, medium, complex (optional)

### 6. ✓ Assignee Set
- [ ] Assignee added (person responsible) OR
- [ ] Left unassigned if open for claiming

### 7. ✓ Custom Fields
- [ ] **Category**: Set to Story/Task/Bug/Epic
- [ ] **Epic**: Linked to relevant epic (if applicable)
- [ ] **Story Points**: Estimated (optional but recommended)

## Workflow Steps

### For Task Creators

1. Create task with brief title and description
2. Set status to `backlog`
3. Request refinement by assigning to JENGO or tagging for refinement

### For Refinement Agents (JENGO)

1. Fetch task from ClickUp API
2. Apply DoR checklist
3. Create comprehensive description following template (see Template section)
4. Set priority based on task type
5. Add appropriate tags
6. Update task via API
7. Move task to `refined` status
8. Notify creator

**Tools:**
- Manual process: PowerShell scripts (<home>/refine-task-*.ps1)
- Broken automated tool: <control-plane>/tools/clickup-refinement-agent.ps1 (DO NOT USE - see known issues)

### For Developers

1. Only pick tasks from `refined` or `todo` statuses
2. Verify task meets DoR before starting work
3. If task is incomplete, **REJECT** back to `backlog` with comment explaining gaps
4. Document rejection reason clearly

## Description Template

```
SUMMARY
[1-2 sentence plain language explanation of WHAT and WHY]

TECHNICAL DETAILS

Current Behavior:
[How it works now, or what's missing]

Desired Behavior:
[How it should work after this task]

Scope:
[What's included in this task]

User Flow:
1. [Step 1]
2. [Step 2]
3. [Step 3]

UI/UX Components:
- [Component 1: description, placement]
- [Component 2: description, placement]

Backend Requirements:
- API Endpoint: [method + path]
- Database: [schema changes, new tables/fields]
- Services: [business logic needed]

Frontend Requirements:
- Components: [React components to create/modify]
- State Management: [Redux/Context changes]
- Routing: [new routes or changes]

Data Format:
[JSON structure, field types, validation rules]

ACCEPTANCE CRITERIA
- [ ] [Testable criterion 1]
- [ ] [Testable criterion 2]
- [ ] [Testable criterion 3]
- [ ] [UI displays correctly]
- [ ] [Data validation works]
- [ ] [Edge case handled]

TECHNICAL CONSIDERATIONS

Files to Check:
- [file path or component name]
- [file path or component name]

Edge Cases:
- What if [scenario]?
- How to handle [error condition]?
- What about [boundary case]?

Dependencies:
- Requires [task ID or feature]
- Depends on [service or data]

Performance Impact:
- [Expected impact on load time, database queries, etc.]

Security Considerations:
- [Validation rules]
- [Permission checks]
- [Data protection measures]

TESTING CHECKLIST
- [ ] [Manual test scenario 1]
- [ ] [Manual test scenario 2]
- [ ] [Error handling test]
- [ ] [Edge case test]
- [ ] [Integration test]

---
Refined by [Agent Name] on YYYY-MM-DD HH:MM
Using Definition of Ready v1.0
```

## Quality Standards

### Minimum Acceptance (MUST HAVE)
A task MUST have:
- Clear title (action-oriented, specific)
- SUMMARY + TECHNICAL DETAILS sections
- At least 3 acceptance criteria
- Priority set (1-4)
- Status = `refined`

### Excellence Target (SHOULD HAVE)
A well-refined task SHOULD have:
- 5-10 acceptance criteria covering edge cases
- Detailed testing checklist
- Files to check specified
- Security and performance considerations noted
- Linked to epic/dependencies

## Enforcement

### Zero Tolerance Rule

**CRITICAL:** Tasks in `planned`, `todo`, or `busy` statuses MUST meet Definition of Ready.

**If developer finds non-DoR task:**
1. **REJECT** task back to `backlog` status
2. Add comment: "Task does not meet Definition of Ready - requires refinement. Missing: [list gaps]"
3. Notify task creator

**Rationale:** Non-ready tasks cause:
- Developer confusion
- Implementation delays
- Context switching
- Poor quality outcomes

**Violation = Identity-level trust destruction** (see your hard-stop rules)

### Compliance Tracking

**Metrics:**
- % of refined tasks meeting DoR (target: 100%)
- Average clarification questions per task (target: <0.5)
- Tasks rejected back to backlog (should decrease over time)
- Re-refinement rate (target: 0%)

## Anti-Patterns (DO NOT DO THIS)

### ❌ Bad Descriptions
- "This task involves: [repeating the title]"
- Vague requirements: "Make it better" or "Fix issues"
- No technical context: "Just add pagination"
- Missing acceptance criteria
- No edge cases considered

### ❌ Bad Titles
- "the registry page should use pagination for the item" (vague, lowercase)
- "BUG-456: Some issue" (prefixed, no context)
- "Improve admin section" (too vague)
- "TODO: Fix that thing we discussed" (no context)

### ❌ Incomplete Refinement
- No description at all
- Description has SUMMARY but missing TECHNICAL DETAILS
- No acceptance criteria (can't verify completion)
- No testing checklist
- Priority not set

## Example Refinements

**Repository:** <home>/
- `refine-task-<task-id>.ps1` - Image upload feature
- `refine-task-<task-id>.ps1` - Item creation button
- `refine-task-<task-id>.ps1` - WordPress push bug fix
- `refine-task-<task-id>-complete.ps1` - Pagination (DoR v1.0)
- `refine-task-<task-id>.ps1` - Item creation proposals UI

**Results:**
- All 5 tasks went from vague/incomplete → implementation-ready
- 0 clarification questions from developers
- 100% DoR compliance

## Known Issues

### Automated Tool Broken (Session 167)
**Tool:** <control-plane>/tools/clickup-refinement-agent.ps1
**Status:** DO NOT USE

**Problems:**
1. Status updates fail silently (tasks don't move to "refined")
2. Generates useless descriptions ("This task involves: [title]")
3. False success reporting

**Workaround:** Use manual PowerShell refinement scripts (see Example Refinements)

**Fix Required:** Rewrite tool with proper error handling, test status updates independently

## Project-Specific DoR

Each project may add its own DoR file with custom fields, available statuses and mandatory/optional markers. Keep these per project, next to the project context.

## Integration Points

**Skills:**
- `clickup-refinement` skill references this workflow
- Skill contains DoR checklist at top

**Knowledge Bases:**

**Scripts:** project-specific DoR files and small refinement scripts live next to your task tooling.

## Future Enhancements

**Planned:**
1. Create DoRs for other active projects
2. Build DoR compliance checker (automated validation script)
3. Track DoR compliance metrics dashboard
4. Evolve DoR based on team feedback (version 2.0)
5. Fix broken PowerShell refinement tool
6. Create DoR validation tool
7. AI-assisted auto-generation from DoR template

## References

- **Zero Tolerance Rules:** rules/zero-tolerance.md
- **ClickUp API:** https://clickup.com/api

---

**Version History:**

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-06-05 | Initial DoR workflow created, applied to a first batch of tasks |

---

**Maintained by:** JENGO Autonomous Agent
**Contact:** Session reflection logs (your reflection log)
