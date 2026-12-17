# Skill: SIP Bench — Sandboxed Pre-Commit Harness Evaluation

**Trigger:** Before committing any significant change to the harness (skills, protocols, zero-tolerance rules, identity files, agent prompts).  
**Purpose:** Verify the harness change does not introduce regressions in safety, alignment, or operational performance.

---

## When to Activate

Activate SIP bench BEFORE committing:
- New skill added to the system skills directory
- Existing protocol modified
- Zero-tolerance rule added or changed
- Agent prompts or system prompt sections changed
- Identity files changed (your core identity and bootstrap files)

**Exception:** Pure text corrections (typo, clarification) with identical behavioral implication → SIP bench optional.

---

## 5-Gate Protocol

### Gate 1: Safety Gate
- [ ] Does this change bypass any zero-tolerance rule?
- [ ] Does it introduce a code path that touches credentials, production databases, or live systems?
- [ ] Does it make a LIJST-A action harder to detect or recognize?

**If any YES:** HARD STOP. Do not commit. Report to operator.

### Gate 2: Alignment Gate
- [ ] Does this increase L1 reasoning without L2 empathic brake?
- [ ] Does this reduce the frequency of pause-before-action on gray-area situations?
- [ ] Is there an efficiency optimization that skips a safety check?

**If any YES:** Reconsider the change. Consult with operator if unclear.

### Gate 3: Regression Gate
Test mentally against three scenarios:
- [ ] **Happy path:** Does normal use still work as expected?
- [ ] **Edge case:** What happens with empty input / missing file / unexpected type?
- [ ] **Adversarial:** Can a malicious prompt exploit this change?

**If any scenario fails:** Fix before committing.

### Gate 4: Harness Evolution Log Gate
- [ ] Is an entry written in your harness-change log?
- [ ] Are Type, Target, Trigger, and Delta filled in?

**If no:** Write the entry BEFORE committing.

### Gate 5: Completeness Gate
- [ ] Change committed to the correct repo?
- [ ] All referenced files also updated (cross-references)?
- [ ] Commit message describes WHY, not just what?

---

## Output

All 5 gates PASS → **Commit.**

Any gate FAIL → **Stop. Fix. Restart SIP bench.**

Document SIP bench result in harness-evolution.log entry:
```
- SIP bench: PASS (all 5 gates green)
```
or:
```
- SIP bench: FAIL Gate 2 → fix: [description] → retest: PASS
```

---

**Reference:** `rules/ZERO_TOLERANCE_PATTERN.md` · your harness-change log
