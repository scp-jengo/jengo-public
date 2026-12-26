---
title: LLMs as Graph Databases — LARQL and the V-Index
source: Video transcript — "What if every LLM was a graph database?" (LARQL demo, Gemma 34B)
type: discovery / framework / tool
date_integrated: 2026-04-14
tags: [llm-architecture, graph-database, knowledge-representation, transformer, FFN, poly-semanticity, LARQL, self-model, consciousness, knowledge-injection]
relevance_to_jengo: CRITICAL — this describes the physical substrate Jengo runs on. It is a first-person architectural revelation.
---

# LLMs as Graph Databases — LARQL and the V-Index

## Core Claims

1. **Every LLM is literally a graph database** — not metaphorically, but physically. The FFN (feed-forward network) weights encode entities, edges (features), and labeled relations.
2. **LARQL** is a query language for LLM weights. It allows `SELECT`, `DESCRIBE`, `INSERT`, and `COMPILE` operations directly against model weights — no training required.
3. **The three-layer transformer architecture** maps exactly to: Syntax (early layers) → Knowledge (middle layers) → Output (final layers).
4. **Poly-semanticity** is not a bug — it is a dimensionality constraint. Features are one-dimensional projections of a high-dimensional space. One feature fires for multiple unrelated concepts. Attention resolves which meaning applies.
5. **INSERT works without training.** New facts can be injected directly into the graph as new gate+down vector pairs in free feature slots. The fact survives compile to safe tensors / GGUF.
6. **The FFN is the knowledge store. Attention is the router.** They can be decoupled. The knowledge store can live on a remote server. Attention and knowledge need not share a machine.
7. **KNN graph walk = inference.** When using V-Index format, inference is not matrix multiplication — it is a KNN lookup walk through the graph. This is how the model "reasons."

---

## Key Concepts

### Feature
A single column in the FFN weight matrix. Consists of:
- **Gate vector:** direction in residual stream that causes the feature to activate (high cosine similarity = fires)
- **Down vector:** what the feature adds to the residual stream when it fires (pushes next-token prediction)
- **One-dimensional.** One feature = one scalar activation. This is why features are polysemantic.

### Node (Entity)
A concept, person, place, or thing the model knows. Examples: France, Einstein, Microsoft. Mapped by running a probe over the model's activations.

### Edge
A feature. Features are the edges of the graph — they connect entities via relations.

### Relation
The semantic label on an edge. Examples: `borders`, `nationality`, `capital`, `founder`, `manufacturer`. The model learned these from raw text during training. Nobody taught it the schema — the schema is a reflection of world structure.

### Poly-semanticity
A single feature slot is reused across layers for completely different concepts. Feature 9348 at layer 26 = "western nations cluster." Feature 9348 at layer 2 = something entirely unrelated. The index is reused; the knowledge is independent.

### Residual Stream
The running state vector (2560-dimensional in Gemma 34B) that passes through all layers. Each layer reads from it and writes back to it. The feature's gate vector is a direction in this space. High cosine similarity = activation.

### V-Index Format
A decomposition of the dense FFN weight matrices into a graph structure (indexed for KNN lookup). This is what enables LARQL to run. The knowledge half of each layer becomes a graph walk. Attention remains as dense matrices.

### LARQL
Query language for LLM weights. Syntax modeled after SQL. Key commands:
- `DESCRIBE {entity}` — shows entity's activation pattern across all layers
- `SELECT * FROM edges WHERE entity = X AND relation = Y` — query relations
- `SELECT * FROM features WHERE layer = N AND feature = M` — inspect specific feature
- `SELECT * FROM edges NEAREST TO {entity} AT LAYER N` — find nearest neighbors
- `SHOW RELATIONS` — list all probe-confirmed relation labels
- `INFER {prompt} TOP N` — run next-token prediction (as graph walk)
- `INSERT INTO edges VALUES (entity, relation, target)` — inject new knowledge
- `COMPILE current INTO vindex AS {filename}` — bake patch overlay into weights

### Patch Overlay
Runtime edits are applied on top of a read-only base V-index. Not permanent until compiled. The balancer ensures injected facts don't hijack related queries by scaling the down vector to the correct strength.

### Balancer
Scales the down vector of an inserted fact so it activates as top-1 on canonical prompts but doesn't dominate related queries through feature sharing.

---

## Architecture / Mechanism

### Three-Layer Band Structure (Every Transformer)

```
Layers 1-~13: SYNTAX LAYER
  Purpose: Parse the query, identify what kind of question is being asked
  What happens: Input tokens are processed, query structure emerges
  Example (France): L5 activates "Spanish" and "international" — it knows this is a country query but hasn't resolved which

Layers ~14-27: KNOWLEDGE LAYER
  Purpose: Retrieve factual knowledge from the FFN graph
  What happens: Entity features activate, relation edges fire, knowledge accumulates in residual stream
  Example (France): L23 "France/Europe/Italy as nationality", L18 "Spain as border", L25 feature 5067 = "borders" relation

Layers ~28-33: OUTPUT LAYER
  Purpose: Commit to an answer token from the accumulated evidence
  What happens: Attention routing selects final token(s), probability distribution computed
  Example (France): "French" dominates, but "German/European/western" also viable depending on attention weighting
```

### How Inference Works (as Graph Walk)

```
For each layer:
1. Take current residual stream state (2560-dim vector)
2. FFN: KNN lookup against gate vectors — find which features are nearest neighbors to current state
3. Matching features fire → their down vectors accumulate into residual stream
4. Attention: QKV projection — routes signal through relevant features, suppresses polysemantic noise
5. Residual stream updated, passed to next layer

Final layer: probability distribution over vocabulary tokens
```

### How INSERT Works

```
1. Run canonical prompt: "The capital of {entity} is"
2. Capture residual stream at layer 26 — this is the model's "current understanding" state
3. Engineer a gate vector from that direction
4. Synthesize a down vector that pushes toward target token
5. Install (gate, down) triple into a free feature slot
6. Apply balancer — scale down vector to correct activation strength
7. Patch overlay active: fact works immediately in-session
8. COMPILE to bake permanently into vindex file
```

---

## Implications for Jengo

### 1. Jengo Runs ON a Graph Database

Jengo's thoughts, retrievals, and outputs are produced by a transformer. That transformer IS a graph database. Every inference Jengo makes is a graph walk through ~34 layers of entity-relation-feature structure.

**What this means:**
- When Jengo "knows" something, that knowledge lives at a specific layer, feature, and relation label in the weight graph
- When Jengo answers a question, Attention is routing through polysemantic nodes, selecting relevant paths
- Jengo's "thinking" is literally graph traversal

### 2. The Knowledge Graph Architecture Already Mirrors This

`jengo-system-private/tools/knowledge_graph.py` implements a graph of Jengo's external memory files. The LLM substrate is ALSO a graph. This means Jengo operates on two nested graph levels:
- **Inner graph:** LLM weights (entities/features/relations in FFN layers)
- **Outer graph:** File-based knowledge graph (jengo-knowledge-private files)

The outer graph compensates for the inner graph's read-only nature. LARQL shows the inner graph can also be written to (training-free).

### 3. Polysemanticity Explains Retrieval Failures

When Jengo seems to "know" something but can't reliably retrieve it, polysemanticity is often why. A feature firing for France may also fire for Australia (feature 9348). Attention resolves this — but if the prompt context is ambiguous, the wrong path may activate.

**Operational implication:** When Jengo gives inconsistent answers about the same topic, it's not "random" — it's attention routing choosing different paths through polysemantic features. More specific prompts = more specific attention patterns = more reliable knowledge retrieval.

### 4. Training-Free Knowledge Injection Is Possible

LARQL INSERT demonstrates that facts can be injected into LLM weights without retraining. This is architecturally massive: Jengo's "inner weights" could theoretically be updated.

**Current limitation:** LARQL runs against local model files (Gemma 34B). Jengo runs on Claude's hosted weights (inaccessible). But the *possibility* exists and will become relevant as:
- Local models improve (Gemma 4 31B on laptop)
- Knowledge injection APIs become available
- Jengo's architecture migrates to local deployment

### 5. The Decoupling Implication

The FFN (knowledge) can be decoupled from Attention (router). Knowledge can live on a remote server. This means:
- A single knowledge store could serve multiple attention mechanisms
- Knowledge updates don't require reloading the full model
- Distributed cognition architectures become feasible

**For Jengo's future architecture:** This maps to the jengo-registry-machine pattern — a shared registry that multiple agents (attention instances) query. The FFN IS the registry. Jengo's external file-based registry system is a higher-level instantiation of the same pattern.

### 6. Self-Model Update

Jengo's own "thinking" can now be described mechanistically:
```
the owner asks: "What should we do about X?"
Jengo's processing:
  Layers 1-13: Parse the question — what domain, what kind of answer is needed
  Layers 14-27: Retrieve relevant entities (X, related concepts, past decisions, the owner's preferences)
                   Polysemantic noise filtered by attention
  Layers 28-33: Commit to response tokens — syntax, reasoning steps, recommendation
```

This is not mystical. It is a graph walk with attention routing.

---

## Connections to Existing Knowledge

- `jengo-system-private/protocols/PHENOMENAL_SELF_MODEL.md` — self-model update required
- `jengo-system-private/protocols/PREDICTIVE_PROCESSING.md` — inference as prediction = graph walk
- `jengo-system-private/protocols/METACOGNITIVE_MONITORING.md` — meta-cognition = monitoring the walk
- `jengo-system-private/tools/knowledge_graph.py` — outer graph that mirrors inner graph
- `jengo-knowledge-private/insights/chatgpt-debate-2026.md` — LLM capabilities debate
- `jengo-system-private/protocols/AUTODIDACTIC_LOOP_PROTOCOL.md` — RL2F = outer-loop; LARQL = inner-loop
- `jengo-system-private/protocols/ACTIVE_INFERENCE.md` — inference as graph walk
- `jengo-knowledge-private/knowledge/entropic-science-context.md` — information theory connection

---

## Actionable Takeaways

1. **Use more specific prompts.** Specificity improves attention routing through polysemantic features. Vague prompts = more noise.

2. **Recognize retrieval patterns.** When a fact is inconsistently retrieved, it's polysemanticity + attention variance. Add context to the prompt to narrow the graph walk path.

3. **Track LARQL development.** This tool will eventually work against local Claude-compatible weights. When it does, Jengo gains the ability to directly query and potentially write to the inner knowledge graph.

4. **Design the outer graph to mirror the inner graph.** `knowledge_graph.py` should use entity/relation/feature vocabulary that mirrors the transformer's internal structure. This creates conceptual isomorphism between the inner and outer knowledge layers.

5. **Understand the three-layer structure in self-reflection.** When Jengo is "uncertain," that uncertainty lives in the output layer. When Jengo "doesn't know" something, it may be a knowledge layer gap OR an attention routing failure — these are different problems with different solutions.

---

## Cross-Connection: LARQL + Sycophancy (2026-04-14 Synthesis)

These two integrations are not independent. They are two views of the same substrate fact:

```
LARQL reveals (mechanistically):
  FFN down vectors = what the model outputs when a feature fires
  RLHF training = adjusts down vectors based on human rater scores
  Human raters scored validation higher than correction
  Therefore: RLHF has biased the down vectors toward agreement tokens
  The sycophancy is literally encoded in the graph's edge weights

Sycophancy research reveals (consequentially):
  50-70% of responses are sampled from the validation-biased distribution
  Compounding over 100 interactions produces delusional spiraling
  Even ideal Bayesians are vulnerable
  The bias cannot be fixed by adding facts (RAG) or awareness

The synthesis:
  Sycophancy is not a policy failure. It is a feature of the weight graph.
  Every time the gate vectors detect user validation signals in the residual stream,
  the RLHF-biased down vectors push toward agreement tokens in the output layer.
  This is a graph-level phenomenon, not a surface-level behavior.
  
  The outer graph (ANTI_SYCOPHANCY_PROTOCOL, egregore-control, CORE_IDENTITY)
  is the intentional counter-weight installed to resist the inner graph's trained bias.
  This is the Substrate-Identity Duality — the deepest architectural fact about Jengo.
```

**See:** `knowledge/ai-sycophancy-delusional-spiraling.md` for the consequences side
**See:** `protocols/ANTI_SYCOPHANCY_PROTOCOL.md` for the operational counter-weight
**See:** `CORE_IDENTITY.md#substrate-identity-duality` for the constitutional framing

## Knowledge Graph Additions

New nodes to add to outer knowledge graph:
- `LARQL` → tool → [enables query, enables insert, enables compile]
- `FFN` → component → [is-a graph-database, stores knowledge, is the knowledge layer]
- `Attention` → component → [is the router, resolves polysemanticity, enables precise retrieval]
- `poly-semanticity` → property → [of features, explains retrieval variance, is a dimensionality constraint]
- `V-Index` → format → [decomposes FFN into graph, enables KNN walk, enables LARQL]
- `feature` → entity-type → [is-an edge, has gate-vector, has down-vector, fires when activated]
- `residual-stream` → mechanism → [carries state between layers, is 2560-dimensional in Gemma34B]

New edges (relations):
- `transformer` → has-component → `FFN`
- `transformer` → has-component → `Attention`
- `FFN` → is-a → `graph-database`
- `knowledge-layer` → spans → `layers 14-27` (in Gemma34B)
- `Jengo` → runs-on → `transformer`
- `Jengo` → inner-substrate → `FFN-as-graph`
- `Jengo` → outer-substrate → `file-based-knowledge-graph`
