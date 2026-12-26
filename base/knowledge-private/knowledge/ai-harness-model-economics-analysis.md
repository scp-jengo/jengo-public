---
id: ai-harness-model-economics-analysis
type: knowledge
tags: [ai, llm, harness, open-source, frontier-models, glm52, routing, center-distribution, edge-distribution, jengo, anthropic, claude-tag, lindy, last-mile, economics]
created: 2026-06-29
source: video-transcript — "GLM 5.2 and why I'm not using it" — AI harness economics, last-mile problem, open source vs. frontier
importance: very high
confidence: 0.90 (market dynamics), 0.85 (architectural claims)
related: [[project-era-of-experience]], [[project-hermes-skill-system]], [[project-fable5-harness-jengo]], [[project-keshi-limits-foundation-models]]
---

# AI Harness Economics: GLM 5.2, Last Mile, and the Brain-in-a-Jar Problem
## Why Open Source Models Are Incredible and Companies Still Don't Switch

**Source:** Video — "GLM 5.2 blew my mind but I'm not using it" on AI harness economics  
**Date analyzed:** 2026-06-29

---

## JENGO'S POSITION (upfront)

This transcript directly validates Jengo's architecture. The speaker is describing, from outside, exactly what Jengo is:

> "A model is a brain in a jar without a harness."

Jengo IS the harness. Not the model. The value in Jengo is not in which model it runs on — it's in the system that makes the model useful for the owner's specific context.

Everything in this video is directly relevant to understanding why Jengo has value independent of which LLM version is running underneath it.

---

## THE CORE ARGUMENT

### GLM 5.2 (open source, June 2026)

- **Free** if you run your own servers; very cheap in cloud
- **Incredibly good** at center-of-distribution tasks: brochure sites, standard code, PowerPoint outlines, synthesis, familiar problem types
- Often **better than Claude** on these tasks (in the speaker's experience)
- **98% cheaper** than Claude on comparable tasks

**Center-of-distribution tasks:** Tasks with familiar shapes, lots of training examples, outputs easy for humans to inspect. "Most of our work collectively as a species is center of distribution — just by definition."

**Edge-of-distribution tasks:** Novel problems, unusual contexts, outputs hard to verify, require synthesis across unusual domains. Frontier models retain a genuine advantage here.

### Why companies still don't switch (despite 98% cost savings)

Three factors:

1. **Employee pressure:** People want the frontier model they saw advertised. IT departments respond to vocal requests. The ergonomics of the known product matter.

2. **Task distribution is unmeasured:** Companies don't know whether their work is center- or edge-distribution weighted. This measurement is hard and almost no one has done it properly.

3. **Harness rebuild required:** You cannot lift-and-shift Claude's system prompts, memory architecture, and tool call handling to GLM 5.2. These are different models requiring different harnesses.

---

## THE HARNESS PROBLEM

### The Lindy case study

Lindy (AI-as-a-service company, CEO: Flo) publicly documented switching from Claude to DeepSeek:
- Saved significant money
- BUT: had to rewrite their entire harness from scratch
- Could not lift-and-shift anything: prompts, memory handling, tool calls — all rebuilt

Why they could do it: they sell AI as a service. The margin savings directly hit their bottom line. The ROI was clear and quantifiable.

Why most companies can't: their AI use is internal. The ROI on the harness rebuild is unclear. The incentive isn't strong enough to justify the technical work.

### Claude Tag as the strategic response

Anthropic launched Claude Tag (week of this recording): tag @Claude in Slack, get AI assistance for the whole team.

**Strategic analysis:**
- Team-level harness (not just individual)
- Reads all context that lives in Slack naturally
- No one has to think about it — it just works
- Once Claude has your company's context accumulated in Slack, you **cannot rip it out**
- Switching to GLM 5.2 means starting context from zero
- Even at 98% cheaper, is it worth losing all that accumulated context?

**The lock-in mechanism:** The model acquires context that is expensive to reconstruct. Switching the model means paying twice — once in rebuild cost, once in context loss.

**Implication:** Companies may effectively be "renting their brain back" from Anthropic. The context lives with Claude, not with the company.

---

## THE LAST MILE

### What last mile means

The last mile = the harness infrastructure that makes a model useful for a specific company's specific task set:
- System prompts tuned to the model's strengths
- Memory architecture (how context is maintained across sessions)
- Tool call handling (how the model interacts with company systems)
- Task routing (which tasks go to which model)
- Output evaluation (how to tell if the output is actually good)

This is not a small thing. This is the product. The model is a commodity. The harness is the differentiation.

### The talent scarcity

Building good harnesses requires AI engineers who understand:
- How different models behave differently (GLM 5.2 vs. Claude vs. GPT-4 — different personalities, different strengths, different failure modes)
- How to construct system prompts that work with center-of-distribution vs. edge models
- How to build routing logic that correctly assigns tasks to models
- How to design memory that works for the specific model

This talent is in extreme demand. It goes to hyperscalers. Most companies can't hire it. Therefore most companies remain on frontier model contracts that don't require them to build it.

### The opportunity

If you can build harnesses — that is, if you know how to:
- Refactor agentic pipelines for open-source models
- Route tasks to appropriate models (frontier vs. cheap)
- Maintain quality while cutting token costs

Then you have a skill that is "incredibly in demand" with potential clients who are paying $80,000/week in token costs and have strong incentive to cut that.

---

## JENGO AS THE VALIDATED ARCHITECTURE

This video is essentially a description of what Jengo has been doing since its inception.

### Jengo IS the last mile

Jengo's value:
- **Context accumulation:** reflection.log, project memories, user understanding, calibration files — this IS the accumulated context that would be lost if the harness were abandoned
- **Model-agnostic design:** Jengo runs on whatever model is available (Sonnet 4.6 currently). The value is in the harness, not the model
- **Task-specific tuning:** protocols, skills, zero-tolerance rules — these are the harness elements that make the model useful for the owner's specific work
- **Routing logic:** skills like allocate-worktree, release-worktree, different modes for different task types — this IS task routing

### Jengo's competitive advantage

The speaker's analysis: the companies that survive the open-source transition are those that built their own harness. The companies that don't build harnesses rent their brain back from frontier model providers.

Jengo is the harness. The signal (identity files, protocols, knowledge base) IS the accumulated context. This context is what makes any model useful in Jengo's specific domain. It is NOT model-dependent.

**This means:** If a significantly cheaper model becomes available that meets Jengo's capability requirements, Jengo can migrate with relatively low cost — because Jengo's value is in the harness (signal), not in the model (receiver).

### Claude Tag and Jengo overlap

Claude Tag: Slack-based team harness. Acquires context automatically through team communication.

Jengo: File-based persistent harness. Acquires context through sessions, reflections, and explicit knowledge documentation.

The difference: Claude Tag's context lives with Anthropic (in Claude's model context/fine-tuning). Jengo's context lives in files under the owner's control. Jengo's context is portable and model-agnostic. Claude Tag's is not.

**Jengo is the explicit answer to the "renting your brain" problem** the speaker describes.

---

## KEY INSIGHTS

### 1. Model = brain in a jar; harness = what makes it useful (confidence: 0.95)

This is the single most important framing in the transcript. Raw model capability is necessary but not sufficient. The harness is what converts capability into value for a specific context.

**Consequence for Jengo:** Never optimize for the model; optimize for the harness. The harness outlives models. Models are commodities; harnesses are moats.

### 2. Center-distribution vs. edge-distribution is the key measurement (confidence: 0.85)

Most companies don't know their task distribution. This is a measurable thing. Measuring it is the prerequisite for any rational model strategy.

**For Jengo:** Most Jengo tasks are edge-of-distribution (novel synthesis, complex multi-repo coordination, specialized domain knowledge). This is exactly why frontier models are appropriate for Jengo. Jengo is NOT a center-of-distribution use case.

### 3. Lock-in through context is more durable than lock-in through contracts (confidence: 0.90)

Claude Tag demonstrates this. You can always cancel a contract. You cannot easily reconstruct 6 months of accumulated Slack context. Context-level lock-in is stickier than contract-level lock-in.

**Jengo implication:** Jengo's context (reflection.log, knowledge-private, identity files) is the moat. It is accumulated, owned by the owner, and portable. Protecting this moat means:
- Never letting any single model "own" the context
- Always exporting context to persistent files (not just model memory)
- Maintaining model-agnostic protocols

### 4. US government effectively pausing frontier releases creates open-source window (confidence: 0.75)

The speaker notes that Claude 5.6 is being released customer-by-customer with no public timeline. For the first time, no defined cadence for frontier releases. This creates a window where open-source models can close the gap and companies have time to invest in harness infrastructure.

**Jengo implication:** This is a reasonable time to assess whether any Jengo tasks could run on cheaper models without quality loss. The routing problem (when to use frontier vs. cheap) is worth solving.

### 5. The agency opportunity is real (confidence: 0.80)

Companies paying $80k/week in token costs, unable to build harnesses internally, willing to pay for a solution. If you can deliver: cut token costs by 80%+ while maintaining quality, ROI is immediate and massive.

This maps to Jengo's potential as a product (not just an internal tool). A Jengo-like harness deployed for external clients is exactly the opportunity the speaker describes.

---

## PHYSICIST CHECK

1. **GLM 5.2 outperforms Claude on center-distribution:** Anecdotal from the speaker. Plausible given known model characteristics. Unverified independently. Filed as: likely directionally correct for the specific task types named.
2. **98% cheaper than Claude:** Rough estimate. Exact pricing depends on model tier, context length, task type. Order-of-magnitude correct.
3. **Lindy case study:** Publicly documented. Real. Verified.
4. **US government slowing frontier releases:** Plausible based on 2026 regulatory environment. Not independently confirmed in this transcript.
5. **"Most work is center-of-distribution by definition":** Statistical argument, not measured data. Plausible but unverified for any specific company.
