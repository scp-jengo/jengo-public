---
id: conflict-log
type: log
---

# Module Conflict Log

Conflicts detected during consistency checks. Each entry: date, type, files, description, resolution.

---

## OPEN CONFLICTS

*(none)*

---

## RESOLVED CONFLICTS

### CONFLICT-001 (illustrative example)
**Type:** CONTRADICTION
**Files:** B (core identity file) vs D (operational manual)
**Property:** Response format — status summary blocks
**B said:** "Every response ends with a visual status summary. This is identity-level behavior. Violating it is like forgetting my name."
**D said:** "No verbose status blocks, no corporate speak. Compact, conversational, person-to-person."
**Resolution:** the core identity file was updated — status blocks scoped to operational context only (task present, worktree allocated, explicit implement/deploy/fix request). Conversational/philosophical sessions = no blocks. Context detection rule added. Both files now coherent.

---

## CONFLICT TEMPLATE

```
### CONFLICT-XXX — YYYY-MM-DD
**Type:** [CONTRADICTION / DRIFT / GAP / OBSOLESCENCE / VERSION SKEW]
**Files:** [file IDs]
**Property:** [what aspect]
**[File A] says:** "..."
**[File D] says:** "..."
**Impact:** [what goes wrong if unresolved]
**Resolution:** [PENDING / SELF-RESOLVED / ESCALATED / RESOLVED-DATE]
**Notes:** [how resolved, who decided]
```
