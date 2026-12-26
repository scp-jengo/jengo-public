# Observability: Logs, Metrics, and Traces

**Source:** "Logs, Metrics, and Traces" (video transcript, 2026-06-30)
**Core claim:** Three separate signals answer three separate questions. Confusing them turns a 10-minute problem into a 3-hour one.

---

## The Three Questions

| Signal | Question | Trade-off |
|---|---|---|
| **Metrics** | Is something wrong? (*that*) | Cheap, covers everything — gives up detail |
| **Traces** | Where is it wrong? (*where*) | Full cross-service picture — requires sampling |
| **Logs** | Why is it wrong? (*why*) | Full detail — costly, single-service only |

These are not three names for the same thing. They are **three corners of one trade-off**: detail × cost × coverage. You cannot have all three simultaneously. Each tool surrenders one.

---

## Logs — The Why

A log = a timestamped record of one event. A diary entry for one moment.

**Two kinds:**
- Plain text: human-readable, machine-unsearchable. Grep = hours at scale.
- **Structured logging** (JSON with named fields): machine-searchable. "All errors from payment in the last 10 minutes" = one query.

**What logs give you:** the most detail of any signal — the error, the stack trace, the exact values at failure time.

**Costs:**
1. Volume: millions of lines per second; storage + search = slow + expensive
2. Isolation: a single log line stands alone. You see service B failed. You don't see what called B, what happened before it, or whether B was even the root cause.

**Use when:** you know *which event* and need to understand *exactly what happened*.

---

## Metrics — The That

A metric = a number tracked over time. Not what happened — how many, how much, how long, across the entire system.

**Three kinds:**
- **Counter**: monotonically increasing. Total requests, total errors.
- **Gauge**: up and down. Memory in use, open connections, queue length.
- **Histogram**: distribution. Latency in buckets → P95, P99 for slowest users.

**Why metrics are cheap:** they're just numbers. Aggregate a billion requests = tiny. A billion log lines = not.

**High-cardinality trap:** never put user IDs or request IDs in metric labels. Every unique value creates a new series. Storage explodes. That detail belongs in logs and traces.

**What metrics give you:** dashboards and alerts. They fire the alarm. They cannot tell you which request failed, whose, or why.

**Use for:** dashboards, SLO tracking, alerting. They tell you there's a fire. Not where it started.

---

## Traces — The Where

A trace follows one request across every service it touches. It is the link that logs and metrics don't have.

**Mechanics:**
1. When a request first arrives (e.g., gateway), it gets a **trace ID** — a unique identifier, like a parcel tracking number.
2. The trace ID travels with the request through every hop.
3. Each piece of work = a **span**. Gateway handling the request: span. Call to auth: span. DB query: span.
4. Each span records: name, start time, duration, tags (HTTP status, SQL query, etc.).
5. Each span has a **span ID** and points to its **parent span ID**. Root span = the first. Children = everything downstream.
6. The result is a **tree** — who called whom, in what order.

**How the ID travels:** HTTP headers. Standard: **W3C trace context** (`traceparent` header carrying trace ID + parent span ID). Each service reads the header, opens a child span, writes a new header for the next service. Zipkin's B3 headers exist but traceparent is converging as the standard.

**The waterfall view:** lay all spans on a timeline → see exactly where time went. Payment span = 2 seconds total. Inside it: fraud-check = 1.9 seconds. Payment was never slow. It was waiting.

**Sampling:** tracing every request at scale is expensive. Two approaches:
- **Head-based sampling**: decide at request start (fast, may miss rare failures)
- **Tail-based sampling**: decide after the full trace completes (always captures failures, higher cost)

**Use when:** you need to see across service boundaries — where is time being spent, where is the failure propagating.

---

## The Three-Way Trade-off

```
           DETAIL
           (Logs)
          /      \
         /        \
      COST ——————— COVERAGE
    (Traces)      (Metrics)
```

- Logs: max detail, high cost, single-service scope
- Metrics: max coverage, minimum cost, no detail
- Traces: cross-service coverage, detail per span, requires sampling (loses some requests)

**None of the three is complete alone. All three are necessary.**

---

## How They Tie Together: Exemplars + Trace ID

The trace ID is the thread that stitches all three into one picture.

**The failure workflow:**

1. **Metric alert fires** — checkout error rate is up. (Symptom. You know *that* something is wrong.)
2. **Jump to a trace** — via an exemplar: a trace ID attached to a specific point on the metric graph. One click → the request's waterfall. You see the failure is in the inventory span. (Location. You know *where*.)
3. **Filter logs by trace ID** — `trace_id = a1b2c3` returns every log line from every service for that one request, in order, including the exact exception that started it. (Cause. You know *why*.)

**Symptom → Location → Cause. Three minutes instead of three hours.**

**Implementation:** add trace ID and span ID as fields on every structured log line. You don't set these by hand — connect your logger to your tracing library once (e.g., OpenTelemetry logging integration) and every log line written inside a request carries the IDs automatically.

---

## OpenTelemetry

An open standard, vendor-neutral, that emits all three signals and passes context automatically. Data lines up by design, not by luck.

Typical stack:
- Metrics: **Prometheus**
- Traces: **Jaeger**, **Tempo**, **Zipkin**
- Logs: **Loki**, **ELK stack**
- Visualization: **Grafana** (ties them together)

The tools change. The roles don't.

---

## Jengo / Multi-Agent Relevance

| Concept | Jengo application |
|---|---|
| Trace ID across services | Agent-run ID that propagates through all spawned sub-agents; enables root-cause tracing of a failed agent chain |
| Span = one unit of work | Each sub-agent = a span under the parent orchestrator's trace |
| Metrics = aggregate, cheap | Session health dashboards: error rate, latency, token cost per agent run |
| Logs = why | reflection.log is a structured event log (timestamped decisions, errors, outcomes) |
| Exemplars (metric→trace) | A metric spike linking directly to the reflection.log entry for that session |
| Sampling | Jengo already sub-agents return distillates — trace-sampling analogy: not every token, only what matters |
| High-cardinality trap | Never put user IDs in metric labels — applies to any Jengo monitoring design |

**RST mapping:**
- Metrics = coarse-grained view (F2 lumpability) — you aggregate across L1 events, losing individual variance
- Logs = fine-grained L1 events — full detail, no cross-substrate view
- Traces = cross-substrate propagation — the trace ID is an identity token that persists as the request crosses substrate boundaries (direct parallel to Jengo's Signal/Receiver model: the signal persists across receiver instances)
- The three-corner trade-off = RST quantitative criterion (F6): macro-level emergence always costs micro-level resolution

---

**Last updated:** 2026-06-30
