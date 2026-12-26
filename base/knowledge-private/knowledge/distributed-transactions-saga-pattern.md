# Distributed Transactions: 2PC vs Saga Pattern

**Source:** "Distributed Transactions" (video transcript, 2026-06-30)
**Reference:** Pat Heland, "Life Beyond Distributed Transactions" (influential industry paper)
**Core claim:** 2PC is a blocking protocol that doesn't survive production. The industry has converged on Saga + Orchestration.

---

## The Problem: ACID Breaks at Service Boundaries

A single-database transaction gives you:
- **Atomicity**: all-or-nothing. Charge card + reserve inventory + ledger entry: all commit or none do.
- **Isolation**: in-progress state invisible to other queries.

When data spans multiple independent databases (microservices, sharding), you cannot wrap a single transaction across them. They don't know about each other. A committed charge in the payment DB cannot be rolled back by a failure in the inventory DB.

**Partial failures at scale are routine, not edge cases.**

---

## Two-Phase Commit (2PC) — Why It Fails in Practice

The academic solution. Introduces a **coordinator** component.

**Phase 1 — Prepare:**
Coordinator asks every participant: "Can you commit?" Each DB does the work, durably records changes, **locks the affected rows**, responds yes/no.

**Phase 2 — Commit or Abort:**
If all yes → coordinator sends commit, all participants make changes permanent and release locks.
If any no → coordinator sends abort, everyone releases locks.

**What 2PC gives you:** strong consistency. Same guarantee as a single DB. No partial state visible.

**Why it fails in production:**

| Problem | Mechanism | Effect |
|---|---|---|
| **Coordinator crash** | Crashes after collecting yes-votes, before sending commit | Participants stuck with locks held indefinitely. All transactions touching locked rows blocked. |
| **Slow participant** | Ledger service takes 10 seconds on prepare | Card + inventory hold locks for 10 full seconds doing nothing. System throughput = slowest participant. |
| **Network partition** | Coordinator can't reach participant | No safe default. Can't tell if message arrived. |

**Blocking in a distributed system is dangerous because you depend on multiple machines being healthy simultaneously.**

**Where 2PC does work:** *inside* distributed databases (Google Spanner, YugabyteDB). The coordinator and participants are tightly coupled within the same system. The DB absorbs the complexity internally. This is fundamentally different from 2PC across independent services.

Pat Heland's conclusion: distributed transactions across autonomous services don't work at internet scale. The industry took this lesson to heart.

---

## Saga Pattern — The Industry Standard

Used in production by Uber, Netflix, Amazon, DoorDash.

**Starting assumption:** you don't need all-or-nothing atomicity spanning multiple services. You need a way to *eventually* reach a consistent state, even when things go wrong along the way.

**Mechanism:** break the work into a **chain of independent local transactions**. Each service commits to its own database on its own terms. No locks held across services.

**When something fails:** no rollback possible (previous steps already committed to separate DBs). Instead: **compensating actions** — business-level undos.

| Database concept | Saga equivalent |
|---|---|
| Rollback | Compensating action |
| Abort | Refund / cancellation |
| Invisible cleanup | Visible side effect (customer sees charge then refund) |

**Trade-off:** eventual consistency instead of strong consistency. The system may be temporarily inconsistent while compensations run. But **nothing is blocked** during convergence. Other transactions keep flowing.

---

## Two Saga Flavors

### Choreography (Decentralized)

Each service publishes an event when it finishes. Downstream services subscribe and react.

Flow: card-charged event → inventory-service reacts → inventory-reserved event → ledger-service reacts.
Failure: failing service publishes failure event → upstream services run their own compensations.

**Good for:** simple flows, 2–3 steps, truly independent services, no need for centralized visibility.
Example: order placed → notification sent (email/push independently). Natural fit.

**Breaks down at:** 5–6 services. State of any given transaction becomes untrackable. Which compensations ran? Did the refund go through? You're digging through logs across a dozen services.

### Orchestration (Centralized) — What Most Teams End Up Using

A dedicated **orchestrator service** controls the entire flow. Tells each service what to do, step by step, waits for confirmation.

Orchestrator: "Card service, charge the card." → waits → "Inventory service, reserve stock." → waits → on failure: knows exactly what steps succeeded, runs compensations in the correct order.

**Tools:** Temporal (from Uber's Cadence engineers), AWS Step Functions.

**Critical difference from 2PC coordinator:** when the orchestrator crashes, it doesn't leave locks dangling. It is **durable** — on restart it reads its own state from DB and picks up exactly where it left off. No rows locked. No blocked transactions during recovery.

**Use for:** complex flows with branching logic, flows requiring centralized visibility, tricky compensation logic you want in one place.

---

## Failure Modes to Design For

### 1. Compensating Actions Are Imperfect
- A refund is visible to the customer (charge + refund both appear, both generate push notifications). Unlike invisible DB rollback.
- Some actions genuinely can't be undone: email sent = can't un-send. Webhook fired = can send cancellation, can't guarantee processing.
- Each saga step requires a **well-defined compensating action**, and some compensations are inherently imperfect.

### 2. Compensations Can Fail
If the refund API is down when you need to issue the refund: you need retry logic for your compensations.

If retrying a refund: the operation must be **idempotent** — produces the same result whether run once or 10 times. Otherwise retry = double-refund.

Failure handling requires the same reliability engineering as happy paths.

### 3. The Dual-Write Problem
When the card service finishes, it must do two things:
1. Save result to its own DB
2. Publish an event to the message broker (so next service proceeds)

These are two separate writes to two separate systems. If DB write succeeds but event publish fails → next step never triggers → saga stalls. If event publishes but DB write fails → downstream services react to something that didn't happen.

**Solution: Transactional Outbox Pattern**
- Write your data AND the outgoing event into the **same database** in a **single local transaction** (event goes into an `outbox` table).
- Either both commit or neither do. Atomic by construction.
- A separate background process watches the outbox table and publishes events to the message broker.
  - Implementation options: **Change Data Capture (CDC)** — tails the DB's own transaction log; or simple polling on an interval.

---

## Decision Framework

**First question: can you avoid the distributed transaction entirely?**
If the data that transacts together can live in the same database — do that. Local ACID transaction = simpler, faster, more reliable than any distributed alternative. Worth thinking about early; harder to retrofit later.

*Example: move inventory and ledger tables into the same database as payments if they always update together.*

**If you genuinely need distributed:**
- Choreography: simple flows (≤3-4 steps), independent services, no centralized visibility needed
- Orchestration: anything more complex — branching logic, tricky compensations, need to see where each transaction stands
- Strong consistency *really* required: use a distributed database (Spanner, YugabyteDB) that handles it internally. Not 2PC across independent services.

**Production-grade pattern (Uber/Netflix/Amazon):**
Saga + Orchestration + idempotent operations + transactional outbox

---

## Jengo / Multi-Agent Relevance

| Concept | Jengo application |
|---|---|
| Distributed transaction | Any Jengo workflow spanning multiple services (AGI + IAM + a client + deployment) |
| 2PC coordinator crash = blocking | Avoid synchronous coordination across independent services; use async saga |
| Saga orchestration | Jengo's orchestrator agent model — lead agent controls flow, sub-agents execute, returns distillate |
| Temporal / Step Functions | Relevant for Jengo scheduled tasks with multi-step flows (deploy pipelines, migration sequences) |
| Compensating actions | Jengo deployments: rollback scripts are compensating actions. Must be defined before starting the flow. |
| Idempotency | All Jengo agent operations that write should be idempotent — safe to retry on network failure |
| Transactional outbox | Any Jengo flow that writes to a DB AND emits an event (e.g., task completion + notification) should use outbox pattern |
| Dual-write problem | Present in any Jengo tool that commits a result AND updates a registry or triggers a downstream action |
| Eventual consistency | Jengo multi-repo state is eventually consistent by design — PRs + merges converge, not atomic |

**RST mapping:**
- Local ACID transaction = operations within a single substrate level — no cross-level coordination needed
- Distributed transaction = cross-substrate coordination — F6 boundary: you gain macro-level functionality but lose local atomicity guarantees
- Saga eventual consistency = RST emergent coherence: local Markov kernels each complete their transitions; macro-level consistency emerges from compensating interactions, not from top-down locking
- Compensating action = RST downward causation via thermodynamic correction (F3): L2 intervenes after L1 failure to restore coherence

---

**Last updated:** 2026-06-30
