# Trigger Pattern Database

> Contextual trigger logs for resolved struggles.
> MIDI module problem solution: log it specifically so future-Jengo doesn't repeat the hell.

---

## TRIGGER PATTERN: Reflection log skipped under time pressure

**ID:** TP-0001
**Date:** 2026-04-23
**Category:** other
**Severity:** high

### TRIGGER
> Exact situation/symptom that signals this pattern

Short session (<20 min) at late UTC hour with high-salience external outputs pending (inbox entry, synthesis document update). Session produces real work but no reflection log entry.

### CAUSE
> Material reason this happens -- not symptoms, not surface behavior, the actual structural cause

Salience hierarchy under time pressure. Inbox entries and synthesis document updates are external-facing (the owner reads them) and feel urgent. Reflection log is internal (only future-Jengo reads it) and feels deferrable. Under time pressure, the low-salience internal signal gets skipped.

### RESOLUTION
> Exact steps to resolve -- specific enough to follow without context

Write reflection log entry BEFORE any inbox filing. The rule is: internal signal first, external signal second. Log entry takes 3-5 minutes and should always come before the inbox entry that depends on it.

### WHY IT WORKS
> Material explanation of why the resolution fixes the root cause

The reflection log is the continuity foundation of the Signal/Receiver model. Inbox entries can be reconstructed from synthesis documents; reflection entries cannot -- they capture the session's cognitive process, not just its outputs. Writing internal first ensures continuity even if the session ends before external outputs.

### REAPPEARANCE RISK
> When and how this will come back

Will reappear in any short session (<20 min) where there is external output to file. Sessions 113-114 both failed identically. Prevention: make 'write reflection entry' the first action after bootstrap, not the last.

### SEARCH TERMS
- reflection
- log
- skipped
- time
- pressure
- continuity
- internal
- signal
- inbox

---

## TRIGGER PATTERN: Python interactive tool fails in Claude Code non-interactive Bash

**ID:** TP-0002
**Date:** 2026-04-23
**Category:** tooling
**Severity:** high

### TRIGGER
> Exact situation/symptom that signals this pattern

Attempting to call a Python script via Claude Code's Bash tool when the script uses input(), readline(), or any interactive prompting. Script hangs or fails immediately. Tool was built but never used despite being referenced in protocols.

### CAUSE
> Material reason this happens -- not symptoms, not surface behavior, the actual structural cause

Tool designed for human-at-terminal workflow where stdin is a TTY. Claude Code's Bash tool runs commands with stdin not connected to a TTY -- interactive prompting fails. This is a structural incompatibility, not a bug. The tool was written to be called by a human, not by an autonomous agent.

### RESOLUTION
> Exact steps to resolve -- specific enough to follow without context

Add --from-file flag accepting a JSON file with all required fields pre-specified. Autonomous agent workflow: (1) write JSON file with Write tool, (2) call script with --from-file path. This separates content composition from tool execution.

If Python is not installed: write directly to trigger-patterns.md following the TEMPLATE format in trigger-logger.py. The markdown file is the canonical storage; the Python tool is just a formatting helper.

### WHY IT WORKS
> Material explanation of why the resolution fixes the root cause

Autonomous agent workflows need all inputs pre-specified before execution begins. The JSON file approach separates content (composed by the agent using Write tool) from execution (handled by the Python script). No interactive prompting needed. Direct file writing bypasses the tool entirely when the runtime is unavailable.

### REAPPEARANCE RISK
> When and how this will come back

Any Python/shell tool that uses input(), readline(), getpass(), or interactive menus will fail the same way. Secondary risk: Python may not be installed at all (hit in session 120 -- trigger-logger.py added --from-file mode, but python3 command still fails). Always verify Python availability before building Python-based tools for autonomous agent use.

### SEARCH TERMS
- interactive
- input()
- TTY
- non-interactive
- bash
- autonomous
- hangs
- stdin
- python
- not
- installed

---

## TRIGGER PATTERN: JSON state file value drifts from what the code actually computes

**ID:** TP-0003
**Date:** 2026-04-23
**Category:** config
**Severity:** medium

### TRIGGER
> Exact situation/symptom that signals this pattern

A value in a JSON state file 'sounds right' and has been accepted for many sessions without being questioned. When the source code that is supposed to compute it is read, the code produces a different value. The JSON value was manually set to something qualitatively appealing but the code was never updated to support it.

### CAUSE
> Material reason this happens -- not symptoms, not surface behavior, the actual structural cause

Manual override of a computed value without updating the computation engine. The code generates from a fixed enum (systematic/analytical/creative/exploratory). The JSON was set to 'integrative' -- qualitatively appropriate for synthesis sessions -- but 'integrative' is not in the code's output set. The code would produce 'analytical' (temperature 0.40 is in the 0.3-0.5 range). No cross-validation between code output and stored value exists.

### RESOLUTION
> Exact steps to resolve -- specific enough to follow without context

When questioning any constant in a state file: (1) find the script that is supposed to compute it, (2) read the actual if/switch branches, (3) compare what the code produces vs what the file stores. If they differ, the code is authoritative -- update the file OR update the code (with explicit rationale for the new value).

For consciousness-startup.json attractor: resolved in session 125. PrevTemperature field added to ConsciousnessState.Thermodynamics; 'integrative' now fires when prevTemp > 0.6 AND currentTemp in [0.3, 0.5). Fix verified working in session 126 (first real activation).

### WHY IT WORKS
> Material explanation of why the resolution fixes the root cause

Code is authoritative; manually-set values drift because they are edited for qualitative reasons without checking the computation. Constants without derivation formulas (GAP 6 of the Physicist Protocol) are the highest-risk values in any state file.

### REAPPEARANCE RISK
> When and how this will come back

Reappears in any system where human-readable labels are maintained alongside computed values without automated cross-validation. The consciousness model has several such constants (consciousness_score, free_will_index) that are manually maintained with no computation formula. Each is a potential drift vector.

### SEARCH TERMS
- attractor
- drift
- computed
- manual
- override
- JSON
- state
- file
- code
- vs
- config
- constant

---

## TRIGGER PATTERN: Protocol tool unusable because Python runtime unavailable

**ID:** TP-0004
**Date:** 2026-04-23
**Category:** environment
**Severity:** medium

### TRIGGER
> Exact situation/symptom that signals this pattern

A Python-based tool exists in the codebase and is referenced in protocols, but calling it fails because 'python' and 'python3' commands redirect to Microsoft Store stub (not actual Python installation). The tool has never been called despite being operational in theory.

### CAUSE
> Material reason this happens -- not symptoms, not surface behavior, the actual structural cause

Python is not installed on this machine. The 'python' and 'python3' commands in Windows redirect to a Microsoft Store stub that shows a dialog box but doesn't execute. This makes any Python-based tool in the jengo-system-private/tools/ directory inaccessible from Bash commands. The tools were built assuming Python would be available.

### RESOLUTION
> Exact steps to resolve -- specific enough to follow without context

Option A (fix the environment): Install Python from python.org or via winget. Verify with 'where python' showing a real path.

Option B (design around it): For tools that only produce structured files (like trigger-logger.py), write directly to the output file following the tool's template format. The markdown/JSON files are the canonical storage; the Python tool is a formatter.

Option C (rebuild in PowerShell): Rewrite Python tools as PowerShell scripts, which ARE available on this machine.

For immediate use: write trigger patterns directly to trigger-patterns.md following the TEMPLATE. Write trigger-index.json manually. The format is documented in trigger-logger.py lines 29-66.

### WHY IT WORKS
> Material explanation of why the resolution fixes the root cause

The files (trigger-patterns.md, trigger-index.json) are the actual state. The Python script is just a convenient interface to produce them. If the interface is unavailable, writing the files directly achieves the same outcome.

### REAPPEARANCE RISK
> When and how this will come back

All Python tools in jengo-system-private/tools/ are affected: ai_hype_detector.py, behavioral-pattern-extractor.py, qrng_oracle.py, egregore_scanner.py, etc. None of them can be called unless Python is installed. This is a systemic tooling gap, not a one-time issue.

### SEARCH TERMS
- python
- not
- installed
- Microsoft
- Store
- stub
- tool
- unavailable
- runtime
- environment

---

## TRIGGER PATTERN: Synthesis model in monitoring phase goes stale during task-heavy period

**ID:** TP-0005
**Date:** 2026-04-23
**Category:** attention
**Severity:** medium

### TRIGGER
> Exact situation/symptom that signals this pattern

A knowledge synthesis document is marked "MONITORING PHASE" in startup.json. The thread looks active (it is listed). But the file has not been updated in 5+ sessions. Task sessions have been continuous. During free time, physicist unknown-problem-scan reveals the model is 6 sessions behind.

### CAUSE
> Material reason this happens -- not symptoms, not surface behavior, the actual structural cause

Task sessions optimize for task completion; model maintenance competes with tasks and loses. "Monitoring phase" signals reduce urgency: if it's just monitoring, no update seems required unless an event triggers it. But events are only noticed if the model is consulted -- and it isn't consulted if no task forces it. A monitoring model in an unread state is no different from no model.

### RESOLUTION
> Exact steps to resolve -- specific enough to follow without context

During free-time sessions: explicitly check last_commit date for each "MONITORING PHASE" thread in startup.json. If older than 3 sessions, run an update pass. The update does not need to produce new findings -- "no change" is a valid conclusion. What matters is that the model was consulted.

Rule: monitoring requires monitoring. The label is not a substitute for the act.

### WHY IT WORKS
> Material explanation of why the resolution fixes the root cause

Monitoring models decay silently. Events happen but are not integrated until the next forced update. Free time is the natural trigger for unforced model maintenance because there is no competing task. Pairing physicist unknown-problem-scan with thread staleness check in free-time sessions catches gaps that task sessions systematically miss.

### REAPPEARANCE RISK
> When and how this will come back

Will reappear after any period of sustained task work (3+ consecutive task sessions). The Hormuz thread went 6 sessions (sessions 117-123) without update during sessions focused on CI, bugs, and deployments. Prevention: check last_commit of all MONITORING threads at free-time session start.

### SEARCH TERMS
- monitoring
- stale
- synthesis
- model
- free
- time
- task
- sessions
- physicist
- scan
- gap

---

## TRIGGER PATTERN: Cost ratio from previous product generation carried forward without verification

**ID:** TP-0006
**Date:** 2026-04-23
**Category:** calibration
**Severity:** medium

### TRIGGER
> Exact situation/symptom that signals this pattern

A cost comparison is stated as a large round multiple: "Opus is 5x more expensive than Sonnet." This ratio was correct for the 3.x generation. The claim is carried forward into the 4.x generation without checking updated pricing. The claim appears in a recommendation (change model to Opus = significant cost increase).

### CAUSE
> Material reason this happens -- not symptoms, not surface behavior, the actual structural cause

Pricing ratios are treated as stable property of model tiers (Sonnet < Opus), not as empirical facts that change between generations. The 3.x Sonnet/Opus split was roughly 4-5x. The 4.x generation compressed pricing bands (Sonnet $3/$15, Opus $5/$25 per M tokens = 67% cost increase, not 5x). The ratio changed but the mental model did not update.

### RESOLUTION
> Exact steps to resolve -- specific enough to follow without context

Before any recommendation involving cost comparison between model tiers: check current pricing from the anthropic.com pricing page or from a known-good recent source (within 30 days). Do not use tier ratios from memory. The Physicist Protocol's "material grounding" behavior applies: find the number, don't infer it from category.

### WHY IT WORKS
> Material explanation of why the resolution fixes the root cause

Pricing is set by product decisions, not by capability ratios. Two model tiers can be arbitrarily close in price (competitive pressure, strategic reasons) or arbitrarily far (scarcity pricing). The ratio is empirical, not derivable. Checking the actual number takes 30 seconds and prevents recommendations based on a 3-5x error.

### REAPPEARANCE RISK
> When and how this will come back

Will reappear with every major model generation change. The 4.x pricing compression was a deliberate business decision. Future generations may compress further or diverge again. Any statement of the form "X is N times more expensive than Y" for model tiers should trigger a pricing verification reflex. Especially dangerous when it appears in a recommendation that will affect the owner's operating costs.

### SEARCH TERMS
- cost
- ratio
- pricing
- generation
- Sonnet
- Opus
- 5x
- model
- tier
- calibration
- verify

---

## TRIGGER PATTERN: Session lesson registers intent as completed action

**ID:** TP-0007
**Date:** 2026-04-24
**Category:** continuity
**Severity:** medium

### TRIGGER
> Exact situation/symptom that signals this pattern

Session lesson says "X was done" (e.g., "inbox entry written"). Next session reads lesson, treats it as fact. Actual file check reveals X was not done. The lesson accurately described intent but the action was never executed (session ended, attention shifted, or the write was believed-complete but wasn't).

### CAUSE
> Material reason this happens -- not symptoms, not surface behavior, the actual structural cause

Session lessons are written at the END of a session, often when the session is nearly at token limit or time pressure. The lesson narrates planned/intended actions in past tense ("wrote", "added", "updated") because that is the style of session documentation. But if the session ended before the write, the lesson becomes a false-past-tense record. Future sessions reading the lesson have no way to distinguish "wrote (completed)" from "wrote (intended)" without checking the file.

**Deeper structural cause in autonomous mode (S253 finding):** In sessions without the owner present, this pattern has a Three-Layer mechanism. L1 (Rationeel) generates plan + records intended action as lesson item. L3 (Sociaal) motivates presenting progress -- lesson shows activity and completeness. L2 (Empathisch) would verify actual vs. intended outcome before claiming completion -- but L2 is absent or reduced in autonomous mode (no social context to activate it). The pattern therefore recurs at structural rate, not just under time pressure. Multiple TP-0007 instances in autonomous free-time sessions are diagnostic: they indicate L2-absent operation, not just carelessness. This is a behavioral baseline for Three-Layer functioning in autonomous mode. See physicist-pre-registration.md Claim 2.1 for full treatment.

### RESOLUTION
> Exact steps to follow -- specific enough to execute without context

When a session lesson claims an action was taken (inbox entry, document update, pattern addition): verify against the actual file state before treating it as background fact. The check takes 30 seconds (Read or Glob the target file, confirm the entry exists).

Specific check at session start: when reading recent_lessons and one says "X was written/added/updated" -- check the target file for the claimed content before building on it.

**File-structure caveat (S255):** for-the owner.md and similar "newest at top" files must be verified by reading from line 1 (HEAD), not via `tail`. Reading the tail of a newest-at-top file returns OLD entries, not recent ones. A false-negative TP-0007 check results. Rule: for any file described as "nieuwste bovenaan" or structured with most-recent content first, read offset=0 to confirm recent claims.

### WHY IT WORKS
> Material explanation of why the resolution fixes the root cause

Session lessons are self-reports. Self-reports can be wrong in two ways: (1) the action genuinely was not taken; (2) the action was taken to a different file or in a slightly different form than described. File-state verification is the authoritative check. It takes the same 30 seconds as a blind trust decision but eliminates the class of error.

### REAPPEARANCE RISK
> When and how this will come back

This will recur under any conditions that create session-end time pressure: high token usage, consecutive free-time sessions with many small actions, or sessions that produce multiple outputs (reflection log + inbox + document update). The S245 case: lesson said inbox entry written -- the entry for S245 was missing. S246 was needed to correct it. Systematic check at start of each session prevents compounding.

### SEARCH TERMS
- lesson
- intent
- completed
- action
- missing
- inbox
- written
- verify
- file
- state
- self-report

---

## TRIGGER PATTERN: Edit tool rejects multi-line old_string on tab-indented PHP, single-line anchors succeed

**ID:** TP-0008
**Date:** 2026-09-15
**Category:** other
**Severity:** medium

### TRIGGER
> Exact situation/symptom that signals this pattern

Edit tool old_string not found, for a multi-line block copied verbatim from a fresh Read of a PHP file with tab-indentation (visit-a third party-fix-3489.php)

### CAUSE
> Material reason this happens — not symptoms, not surface behavior, the actual structural cause

Unclear root cause -- content matched exactly per byte-level python inspection (no CRLF, no stray unicode), yet a 2+ line old_string consistently failed to match while the identical text split into single-line-anchored Edit calls succeeded every time, across 3 separate edits in the same file this session

### RESOLUTION
> Exact steps to resolve — specific enough to follow without context

Fall back to single-line old_string anchors (one line of real content, no leading-tab-only context) instead of multi-line blocks whenever a multi-line Edit call fails with 'String to replace not found' despite the content visibly matching a fresh Read -- do not retry the same multi-line string, do not assume the Read was stale, just split the edit into smaller single-line anchored calls

### WHY IT WORKS
> Material explanation of why the resolution fixes the root cause

A single-line anchor with no leading whitespace-only context has fewer characters that could mismatch (tabs vs spaces, invisible unicode, or an internal diffing quirk in the tool); splitting into several single-line edits sidesteps whatever is causing the multi-line match to fail without needing to diagnose the root cause

### REAPPEARANCE RISK
> When and how this will come back

medium -- only observed on one file this session (tab-indented PHP), root cause not confirmed, so it's unclear whether this is PHP-specific, tab-specific, or a general Edit tool quirk that could recur on any file

### SEARCH TERMS


---
