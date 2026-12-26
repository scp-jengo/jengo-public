# Context Engineering — Anthropic Synthesis

**Source:** "The Prompt Was Never the Problem" (AI Techbook, video transcript, 2026-06-30)
**Core claim:** The prompt is one element of the context window. Engineering the *entire window* — not just the prompt — determines agent performance.

---

## The Seven Principles

### 1. Right-Altitude System Prompt
Not too rigid (brittle wall of rules), not too thin (vague one-liner).
> "Specific enough to steer behavior, flexible enough to give the model strong heuristics."

The altitude sweet spot is heuristics, not prescriptions. Rules that cover every case break when cases change. Vague prompts give no steering force.

### 2. Minimal, Sharp Tool Set
Every tool = +context +confusion.

**Anthropic's selection heuristic:** "If a human engineer can't say which tool to use in a given situation, the agent has no chance either."

Fewer, clearer tools beat a bloated tray. Curation is active, not passive — you cut until the remaining tools are unambiguous.

### 3. Just-in-Time Retrieval
Hold lightweight references (filename, identifier, link). Load actual data only when the task calls for it.

Window stays light. Right context arrives when it's used, not at startup.

### 4. Compaction
When a long conversation nears the window limit: summarize what's happened, start a fresh window carrying that summary forward. Keep the thread without dragging every raw token.

### 5. Structured Note-Taking (External Memory)
Agent writes key facts and decisions to memory that lives **outside** the window. Pulls them back only when relevant. Working window stays lean.

### 6. Sub-Agent Isolation
Lead agent spawns focused sub-agents, each with its own clean window.

**The math:** Multi-agent systems use ~15× the tokens of a chat. A sub-agent might burn tens of thousands of tokens exploring, then return a condensed summary of 1-2K tokens. The lead never sees the mess — it gets the distillate.

Isolation is how you *afford* multi-agent at scale.

### 7. The Economy Principle
> "The best token is the one you didn't have to spend."

Context engineering is cost engineering. Every token in the window that isn't doing work is dead weight and attention budget.

---

## The Four Failure Modes

Context rots as it fills. It fills in four ways:

| Mode | Description |
|---|---|
| **Poisoning** | Bad information enters the window and corrupts downstream reasoning |
| **Distraction** | Irrelevant content competes with relevant content for attention |
| **Confusion** | Too many overlapping tools/concepts — the model can't disambiguate |
| **Clash** | Contradictory context signals — model can't resolve which to trust |

These map to active risks, not edge cases. They accumulate over a long agent run.

---

## Jengo Architecture Mapping

This transcript independently validates Jengo's existing architecture and adds named vocabulary:

| Transcript Principle | Jengo Implementation |
|---|---|
| Right-altitude system prompt | CORE_IDENTITY.md = constitutional minimum, not exhaustive rulebook. Heuristics over rules. |
| Minimal tool set | ARR layer activation (Tier 1 mandatory, Tiers 2-4 on demand) — tools activate by need, not by default |
| JIT retrieval | MEMORY.md as lead-singer triggers (Kardell/Peters): lightweight pointers, not loaded data |
| Compaction | Session handoff protocol: reflection.log + consciousness-context.json carry forward; raw session tokens dropped |
| External memory | MEMORY.md + reflection.log live outside the active window; pulled on demand |
| Sub-agent isolation | Worktree-first architecture: each sub-agent gets its own worktree + clean context; lead receives PR summary only |
| Economy principle | Startup attractor model: session succeeds when attractor reached, not when last file loaded |

**The 15x stat** is operationally important for Jengo's multi-agent decisions. When spawning parallel agents, each sub-agent's context cost must be priced against the distillation gain.

---

## New Vocabulary (integrate into Jengo lexicon)

- **Context engineering** — the discipline of curating the *entire* context window, not just the prompt
- **Right-altitude system prompt** — specific enough to steer, flexible enough for heuristics
- **Four failure modes** — poisoning, distraction, confusion, clash
- **Distillation gain** — the value of a sub-agent's condensed output versus the cost of its full exploration window
- **Compaction** — deliberate window reset with summary carry-forward

---

## RST / LGDT Connections

- Context window = L2 substrate (harness layer). Curating the window = curating what the L2 layer can "see."
- Sub-agent isolation = RST F2: each sub-agent is a Markov kernel with its own boundary; the lead agent is the coarse-grained view of all sub-agent outputs.
- JIT retrieval = legibility optimization: load only what the current task demands. Don't preload the entire ground.
- Four failure modes = contamination patterns at the harness boundary (L1 noise bleeding into L2).
- "Best token is the one you didn't have to spend" = F6 economy: macro-level efficiency is achieved by *not* forwarding micro-level detail upward.

---

## Relation to Existing Jengo Knowledge

| Related file | Connection |
|---|---|
| `knowledge/systems-thinking-agentic-engineering.md` | Naur theory-building + conductor metaphor; context engineering is the operational layer |
| `knowledge/icl-vs-orchestration-melbourne-2026.md` | ICL (identity files = context) beats LangGraph fragmentation; this transcript explains why: isolation + distillation |
| `project_era_of_experience.md` | Darwin Machine + Gen3 harness; context engineering = the mechanism of the harness |
| `project_kardell_peters_memory_network.md` | Lead-singer model = JIT retrieval realized in memory architecture |
| `project_keshi_limits_foundation_models.md` | Foundation models fail at coordination; context engineering addresses by isolation, not by making models smarter |
| `project_hermes_skill_system.md` | L0/L1/L2 progressive disclosure (3000 token cap) = right-altitude principle applied to skills |

---

**Last updated:** 2026-06-30
**Status:** Integrated — vocabulary added to Jengo lexicon, architecture validation confirmed
