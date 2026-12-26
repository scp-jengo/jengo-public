# Task Refinement Quality Standards

**Created:** 2026-06-04 (session 167)
**Purpose:** Define what "refined" actually means for ClickUp tasks

---

## The Problem

The automated refinement agent produces garbage like:

```
SUMMARY
This task involves: With timeline import the history is not imported as extra descriptions

---
Refined by ClickUp Refinement Agent on 2026-06-03 20:47
```

**Why this is useless:**
- Zero added value - just parrots the title
- No clarity on what the problem is
- No technical context
- No acceptance criteria
- Developer still has to ask "what does this mean?"

**User reaction:** "is this task really refined? it is not clear what is meant"

---

## What "Refined" Actually Means

A task is **refined** when a developer can:
1. Understand the problem/feature without asking questions
2. Know exactly what success looks like
3. Identify required files, dependencies, and integration points
4. Write a test before implementing
5. Estimate effort accurately

**Refined = Making implicit knowledge explicit**

---

## Refinement Template

### Minimum Viable Refinement

```
SUMMARY
[1-2 sentences explaining the problem/feature in plain English]

EXPECTED BEHAVIOR
- What should happen (bullet points or step-by-step flow)
- Clear outcomes
- Edge cases covered

CURRENT BEHAVIOR
- What's actually happening
- What's broken/missing
- Why it's a problem

ACCEPTANCE CRITERIA
- [ ] Testable success condition 1
- [ ] Testable success condition 2
- [ ] No regressions in related features
```

### Full Refinement (Complex Tasks)

```
SUMMARY
[1-2 sentences explaining the problem/feature in plain English]

CONTEXT
- Why this is needed
- User story or business value
- Related features/dependencies

EXPECTED BEHAVIOR
1. Step-by-step flow of what should happen
2. Input → Processing → Output
3. Edge cases and error handling
4. Performance requirements (if applicable)

CURRENT BEHAVIOR
- What's happening now
- Specific symptoms/errors
- When it fails (conditions)
- Impact on users

TECHNICAL REQUIREMENTS
- Files/modules that need changes
- Dependencies or integrations
- Data models/schemas
- API endpoints (if applicable)
- Configuration changes

ACCEPTANCE CRITERIA
- [ ] Specific, testable condition 1
- [ ] Specific, testable condition 2
- [ ] Performance: [metric] under [load]
- [ ] No regressions in [related feature]
- [ ] Documentation updated

TECHNICAL NOTES
- Implementation hints
- Known gotchas
- Suggested approach
```

---

## Real Example: Before vs After

### Before (Useless)

**Title:** With timeline import the history is not imported as extra descriptions

**Description:**
```
SUMMARY
This task involves: With timeline import the history is not imported as extra descriptions

---
Refined by ClickUp Refinement Agent on 2026-06-03 20:47
```

**Problems:**
- Just repeats title
- "Timeline import" - what timeline?
- "History" - what kind of history?
- "Extra descriptions" - where? for what?

### After (Proper Refinement)

**Title:** Extract book page text during timeline import and add to vehicle descriptions

**Description:**
```
SUMMARY
During timeline import, when a timeline entry is a book page containing a paragraph of text about a vehicle, that text should be extracted and added to the vehicle's descriptions in WordPress (if it doesn't already exist there). Currently, this book page text is not being imported as additional descriptions.

EXPECTED BEHAVIOR
1. Timeline import processes each timeline entry
2. If the entry is a book page with a paragraph of text about a car:
   - Extract the text from the book page
   - Check if the vehicle already has this information in its descriptions
   - Compare the book page text with existing descriptions to identify new/missing information
   - Add only the new information that is not yet included in the descriptions
   - Append it as an additional description field in WordPress

CURRENT BEHAVIOR
- Timeline import runs and processes timeline entries
- Book pages with vehicle text are encountered
- The text from these book pages is NOT being added to the vehicle's descriptions in WordPress
- Vehicle descriptions remain incomplete, missing the historical information from book pages

TECHNICAL REQUIREMENTS
- Detect timeline entries that are book pages with text content
- Extract text/paragraphs from book page entries
- Query existing vehicle descriptions from WordPress
- Perform text comparison/diff to identify new information
- Append new information to descriptions without duplicating existing content
- Handle multiple book pages per vehicle

ACCEPTANCE CRITERIA
- [ ] Book page text is successfully extracted during timeline import
- [ ] System correctly identifies which information is already in descriptions
- [ ] Only new/missing information is added to descriptions
- [ ] No duplicate text in vehicle descriptions
- [ ] All book page information is preserved in WordPress after import

---
Properly refined on 2026-06-03 by Jengo
```

**What changed:**
- ✅ Clear summary explaining the feature
- ✅ Step-by-step expected behavior
- ✅ Current behavior showing what's broken
- ✅ Technical requirements for implementation
- ✅ Testable acceptance criteria
- ✅ Developer can implement without asking questions

---

## Common Refinement Anti-Patterns

### 1. Title Repetition

**Bad:**
```
SUMMARY
This task involves: Fix the login bug
```

**Good:**
```
SUMMARY
Users cannot log in when their email contains uppercase letters. The login endpoint performs case-sensitive comparison instead of normalizing to lowercase, causing authentication to fail even with correct credentials.
```

### 2. Vague Problem Statement

**Bad:**
```
The sync doesn't work properly.
```

**Good:**
```
CURRENT BEHAVIOR
- WordPress category sync shows loading bar counting from 1 to n
- No categories are created or updated in WordPress
- Sync operation completes without errors
- Database shows no new category records after sync
```

### 3. Missing Acceptance Criteria

**Bad:**
```
Make it work.
```

**Good:**
```
ACCEPTANCE CRITERIA
- [ ] Categories successfully created in WordPress after sync
- [ ] Loading bar accurately reflects sync progress
- [ ] Error handling displays user-friendly messages
- [ ] Existing categories are updated, not duplicated
- [ ] Sync log records success/failure for each category
```

### 4. No Technical Context

**Bad:**
```
Add authentication.
```

**Good:**
```
TECHNICAL REQUIREMENTS
- Implement JWT authentication in AuthController.cs
- Add authentication middleware to Program.cs
- Create UserService for credential validation
- Store refresh tokens in RefreshTokens table
- Add [Authorize] attribute to protected endpoints
- Configure CORS for frontend domain
```

---

## Refinement Quality Checklist

Before marking a task as "refined", verify:

- [ ] **Clear summary** - Non-technical person could understand the problem
- [ ] **Expected behavior** - Developer knows what "working" looks like
- [ ] **Current behavior** - Developer knows what's broken (for bugs)
- [ ] **Technical requirements** - Files, dependencies, integration points identified
- [ ] **Acceptance criteria** - At least 3 testable conditions
- [ ] **No ambiguity** - Developer shouldn't need to ask "what does this mean?"
- [ ] **Actionable** - Can start coding immediately

---

## When to Ask for Clarification

If you encounter a task with:
- Ambiguous terms ("it", "the thing", "that feature")
- Multiple possible interpretations
- Missing context about "where" or "which"
- Unclear expected outcome

**DO NOT GUESS.** Ask the user:
```
"I see the task '[title]' but I'm unclear about [specific ambiguity].
Could you clarify:
1. [Question about expected behavior]
2. [Question about scope]
3. [Question about technical context]"
```

**Example from session 167:**
- Title: "With timeline import the history is not imported as extra descriptions"
- Assumption: Timeline = vehicle timeline events
- Reality: Timeline = book pages containing vehicle text
- **Should have asked:** "What kind of history should be imported? Timeline events, or text from book pages?"

---

## Automation Quality Standards

If building automated refinement:

**Minimum requirements:**
- Generate unique description (not just "This task involves: [title]")
- Extract meaningful context from existing description
- Identify file/module scope from title keywords
- Suggest basic acceptance criteria

**Better:**
- Use LLM (GPT-4) to analyze task and generate structured description
- Cross-reference with codebase to identify affected files
- Generate step-by-step expected behavior
- Suggest technical requirements based on project patterns

**Best:**
- Interview user for ambiguous tasks (clarification questions)
- Analyze similar completed tasks for pattern matching
- Generate comprehensive acceptance criteria
- Validate refinement quality before marking complete

**NEVER:**
- Just repeat the title with "This task involves:"
- Report success without actually moving task to "refined" status
- Generate generic descriptions that apply to any task
- Skip validation of output quality

---

## Conclusion

**Refinement is not:**
- A checkbox to tick
- Reformatting the title
- Adding boilerplate text

**Refinement is:**
- Making implicit knowledge explicit
- Removing ambiguity
- Enabling autonomous implementation
- Defining testable success criteria

**Quality gate:** If a developer has to ask "what does this mean?", it's not refined.

---

**See also:**
- `<jengo-root>\jengo-knowledge-private\logs\reflection.log.md` (session 167) for real-world example
- `<jengo-root>\jengo-system-private\KNOWN_ISSUES.md` for refinement agent bug details
