# Strategic Simplicity - Communication Pattern

**Pattern ID:** strategic-simplicity
**Category:** High-Stakes Communication
**Confidence:** working hypothesis, validate in your own context

## Context

**When to use:**
- High-stakes situation (formal, final chance, relationship at risk)
- After a prolonged back-and-forth (months of attempts)
- The recipient has been slow or obstructive
- You have a strong case but the relationship must be maintained
- A final attempt before escalation

**Signals:**
- The user mentions "final attempt", "after all this time", "many failed attempts"
- A formal context with emotional stakes
- Frustrated but still hoping for resolution
- Multiple failed attempts documented

**Anti-signals (do NOT use):**
- First contact (use a detailed explanation instead)
- Low stakes (use casual communication)
- No prior struggle (use a standard request format)
- The relationship does not matter (use a direct demand)

## The Core Principle

**After a long struggle:**
- Instinct: BUILD THE CASE (all evidence, arguments, citations), which is defensive
- Alternative: ASK SIMPLE QUESTIONS that expose the gap in their reasoning, which is firm but kind

**Why this works:**
- Long arguments mean you are justifying yourself
- Simple questions invite the other side to explain themselves
- It stays polite, so the relationship is maintained
- Brevity reads as confidence, length as strain

## The Formula

**Structure (4-5 sentences, about 100-150 words):**

1. **Gratitude/hope** (1 sentence): start positive even if it is forced; it lowers defensiveness.
2. **Binary question** (1-2 sentences): exposes the gap; a yes/no answer is required. Example: "Is this a formal requirement?"
3. **Concrete fear** (1 sentence): name a specific scenario, not an abstract right. Example: "So that if something unexpected happens, we do not have to start the whole process again."
4. **Request** (1 sentence): frame it as a favour, not a demand. Example: "Would you consider removing this deadline?"
5. **Thank you** (1 sentence): end positive.

**Total: at most 150 words.**

## The 8 Principles

1. **Brevity is power.** More words give more to attack; fewer words make the reader answer.
2. **Lead with hope, not grievance.** It shows willingness to move forward and makes refusal harder.
3. **Questions over arguments.** Not "X is wrong because Y" but "Is X based on Y? If not, can we remove it?"
4. **Concrete fears over abstract rights.** "If Y happens (illness, delay), we will have to start over."
5. **Trust the reader's intelligence.** State facts, ask the question, let the reader connect the dots.
6. **Request, do not demand.** Even when you are entitled to demand.
7. **Context that matters.** A specific scenario beats a statistic.
8. **Binary over spectrum.** Two options (yes/no, keep/remove) force a clear next step.

## Example Transformation (fictional)

**Long first draft (about 500 words):**
```
Dear Acme Permits Office,

Thank you for your email. I have analysed the deadline you mentioned
and have several concerns.

According to Rule X, an approval is valid for 6 months from the date
of issuance. The approval in question was issued on [Date A], which
means it expires on [Date B], not [Date C].

Furthermore, in your email of [Date D] you stated that the approval
"is still valid." This is inconsistent with your current position.

[300 more words of arguments and citations]

Therefore I request that you either provide the legal basis for this
deadline or remove it from the conditions.
```

**Short version (about 150 words):**
```
Dear Acme Permits Office,

Great to hear that the approval has been granted!
After such a long process, that is a relief.

I have two questions, just to be sure:

You write that we have until [deadline] at the latest.
Is this a formal requirement?

If not, would you consider removing this deadline? That way, if
something unexpected happens, we do not have to start the whole
process again.

Thank you in advance,
[Author]
```

**Analysis:**
- Opens with gratitude
- Binary question ("Is this a formal requirement?")
- Concrete fear (starting over)
- Request format ("would you consider")
- About 150 words instead of 500
- No citations; trusts the reader
- Ends with thanks

## Detection Algorithm

**Input:** draft message plus context.

**Check:**
1. Does the context include a prolonged back-and-forth (months)?
2. Are the stakes high (emotional or formal)?
3. Has the recipient been slow or obstructive?
4. Must the relationship be maintained?
5. Is the draft longer than 200 words?
6. Does the draft contain many formal arguments or citations?

**If YES to 4 or more:** flag for Strategic Simplicity.

**Recommendation:**
- Cut to under 150 words
- Replace arguments with questions
- Replace abstract rights with concrete fears
- Add a gratitude opening
- Frame it as a request, not a demand

## Integration Points

**Control:** detect the "post-struggle high-stakes message" context and suggest this pattern before drafting a long case.

**User model:** note when the user shortens a draft and extract the principle.

**Prediction:** a long message in this context is likely to be ignored or debated; a short message with clear questions is likely to be answered.

**Action hook (example):** when drafting a letter that matches the context and runs over 200 words, suggest cutting to 150, converting arguments to questions, and offer the template above.

## Validation

**Success criteria:**
1. The first draft in a similar context is under 200 words
2. It contains gratitude, a binary question, a concrete fear and a request
3. The user approves it with few edits

## Related Patterns

- **Legal argument pattern:** use when the relationship does not matter and escalation is appropriate
- **Diplomatic request pattern:** use for first contact with no prior struggle
- **Crisis communication pattern:** use when immediate action is required and there is no time for questions
- **Off-topic debate detection** (`performative-debate-detection.md`): the same idea for discussions where the other side is not listening

---

**Pattern Status:** working hypothesis
