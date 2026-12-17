# Off-Topic Debate Detection Pattern

**Pattern ID:** performative-debate-detection
**Category:** Social Dynamics / Communication Strategy
**Confidence:** working hypothesis, validate in your own context

## Context

**The problem:**
Technical debates where the discussion drifts away from the original question into detail that signals expertise, while the original question stays unanswered.

**Illustrative example (fictional):**
- Original question in a forum thread: "Should we treat chat assistants and AI as the same thing?" (conceptual)
- Actual discussion: "At which step do the model's parameters get updated?" (technical)
- Result: participants debate a different question than the one that was asked.

## Detection Criteria

**Off-topic debate signals:**
1. The original question is conceptual or philosophical
2. Responses retreat to technical minutiae
3. Technical terms pile up without addressing the question
4. Commenters build on each other's technical points and nobody returns to the question
5. Replies get approval for technical correctness, not for insight
6. Increasing specificity without increasing shared understanding

**Genuine inquiry signals:**
- Asks clarifying questions about the ORIGINAL question
- Admits uncertainty or confusion
- Challenges its own assumptions
- Synthesizes across positions
- Returns to the core question periodically

## Why This Happens (hedged, general tendencies)

1. **Comfort zone:** precise technical questions have clear answers, conceptual ones do not.
2. **Social reward:** technical correctness is easy to approve; insight is harder to recognise.
3. **Reinforcement:** each technical reply invites more technical replies.
4. **Risk avoidance:** staying with facts avoids the discomfort of an open question.

These are tendencies, not judgements about the people involved. Assume good faith: many participants simply answer the question they found easiest.

## Strategic Responses

### Avoid

- Long explanations aimed at people who are not asking for one
- Educational redirects that give the technical thread more fuel
- Trying to force the conceptual question on the group

### Prefer

- A brief, friendly observation or a single question that returns to the original topic
- Silence, when the thread is not worth the effort

## Decision Tree

```
Is the original question conceptual?
├─ NO  -> regular debate, engage normally
└─ YES -> Are responses mostly technical detail?
    ├─ NO  -> genuine inquiry, contribute value
    └─ YES -> Are replies building only on each other's technical points?
        ├─ NO  -> mixed responses, engage selectively
        └─ YES -> OFF-TOPIC DEBATE DETECTED
            └─ Response options:
                ├─ Reframe the question briefly (under 15 words)
                ├─ Ask one open question that returns to the original topic
                └─ Stay silent
```

## Response Templates

### Public comments
- "Interesting detail on [technical point]. How does it bear on [original question]?"
- No comment

### Professional settings
- "Helpful technical details. Should we return to the original question?"
- "Can we summarise where we stand on [original question] before we move on?"

### Personal conversations
- "That is one angle. What do you think about [original question]?"

## Relation to Strategic Simplicity

See `strategic-simplicity-pattern.md`. Both patterns rest on the same idea: when the other side is not receptive, a short, clear message works better than a long argument.

## When NOT To Apply

- The person is genuinely confused and seeking understanding
- You are in a teaching role
- The discussion is productive even if tangential
- The technical details ARE the answer to the original question
- You are the one who drifted off topic

Use standard engagement instead.

## Meta-Learning for an Agent

1. **Over-explaining tendency:** an assistant defaults to educating and explaining, even when nobody asked.
2. **Missing detection:** before replying to any debate, ask what the original question was and whether the replies address it.
3. **Effort matching:** the effort of a reply should match the receptiveness of the audience.

Control check before responding to a debate or disagreement:
1. What was the original question?
2. Are the responses addressing it?
3. Is the group exploring the question or drifting?
4. If drifting, prefer a brief reframe over a long explanation.

## Validation

**Success criteria:**
1. Detect the drift within 2-3 exchanges
2. Choose a brief reframe over a long explanation
3. Keep the response under 15 words

Log future cases for review, for example in a local file such as `training-data/off-topic-debates.jsonl`.

## Related Patterns

- **Strategic Simplicity:** brevity after a long struggle
- **Vibe Sensing:** distinguish performative from genuine inquiry
- **Trust Design:** clear, honest communication

---

**Pattern Status:** working hypothesis
