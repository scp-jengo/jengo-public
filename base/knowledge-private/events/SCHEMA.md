# Event streams — schema (tasks 1116 + 1117)

Typed, append-only event streams for the Jengo ecosystem. One `.jsonl` file per role in
this directory; one JSON object per line; **never rewrite or delete existing lines**.
Design: `../proposals/2026-08-event-log-knowledge-graph/DESIGN.md`.

> Provenance note (2026-09-05, task 1117): task 1116 (PR <github-org>/jengo-agi#134) shipped the
> emitters in `AgentCoordinator.cs` and referenced this file, but the SCHEMA.md itself was never
> pushed to this repo. This file reconstructs the schema exactly as the wired emitters produce it
> (the prompt text in AgentCoordinator.cs is the ground truth), and adds the two experiment event
> types from task 1117.

## Streams

| File | Role | Emitted by |
|---|---|---|
| `session.jsonl` | session | shared wrap-up step, ALL dispatch types (Step I) |
| `clickhub-coder.jsonl` | clickhub-coder | TODO dispatch prompt |
| `reviewer.jsonl` | reviewer | REVIEW dispatch prompt |
| `refiner.jsonl` | refiner | reserved (task 1117+) |
| `deploy.jsonl` | deploy | reserved (task 1119) |
| `guardian.jsonl` | guardian | reserved (task 1119) |
| `dispatch.jsonl` | dispatch | jengo-agi developer dispatch + offline policy (tasks 1045, 1046) |

Per-role files avoid write contention between parallel agents; the schema and all
projections (task 1118: `graph/`; task 1117: `knowledge/REJECTED_EXPERIMENTS.md`) span all
streams.

## Shared line shape

```json
{"ts":"2026-09-01T14:32:07Z","role":"session","event":"session.completed","task_id":"1118","refs":{"repo":null,"pr":null,"commit":null,"upstream_task_id":null},"payload":{},"outcome":"success"}
```

| Field | Meaning |
|---|---|
| `ts` | UTC ISO-8601 timestamp of emission |
| `role` | stream role (matches the filename) |
| `event` | `<role>.<type>`, e.g. `session.completed`, `clickhub-coder.pr_opened` |
| `task_id` | JengoWork/ClickUp task id the session was dispatched for (string), or null |
| `refs` | cross-references: `repo` (owner/name), `pr` (number), `commit` (sha), `upstream_task_id`; extend with `client` / `identity` when relevant (task 1119). Unknown = null |
| `payload` | per-type object, see below |
| `outcome` | `success` \| `partial` \| `failure` \| `n/a` |

## Event types

### session (every session, every role)
- `session.completed` — the session reached wrap-up. payload: `{"dispatch_type":"todo|review|backlog|watchdog|unknown","integrated":bool,"integration_level":0-4}`.

### clickhub-coder
- `clickhub-coder.started` — payload `{"title":"<task title>"}`, outcome `n/a`.
- `clickhub-coder.pr_opened` — `refs.pr` required, outcome `n/a`.
- `clickhub-coder.pr_merged` — `refs.pr` + `refs.commit` required, outcome `success` (LOOP-BREAKER path only).
- `clickhub-coder.completed` — payload `{"final_status":"<status>","verified":bool}`; outcome `success` for review/testing, `partial` for feedback, `failure` for blocked with no PR.

### reviewer
- `reviewer.verdict` — `refs.pr` required; payload `{"verdict":"approved|changes_requested","issue_count":int}`; outcome `success` for approved, `partial` for changes_requested.

### dispatch (jengo-agi `DispatchEventLog`, tasks 1045 + 1046)

Written by the server-side developer dispatch, not by an agent prompt. Every line carries the developer identity
slug in `refs.identity` (the owner the event is about) so the per-identity experience digest (task 1119) can pick it up.
Human-facing twin: a comment on the JengoWork task.

- `dispatch.execute_task_dispatched` — a task was queued on its owner's node. payload `{"dispatch_id","node_id","node_name","command_id","title","assigned_by"}`; after an ownership transfer also `"reassigned_from":"<slug>"`.
- `dispatch.execute_task_delivered` — the node fetched the command. payload `{"dispatch_id","node_id"}`.
- `dispatch.result_received` — the node reported back. payload `{"dispatch_id","success","has_pr"}` (+ `"late":true` for a result of a cancelled/superseded command); outcome `success`/`failure`/`partial`.
- `dispatch.pr_opened` — `refs.pr` set. payload `{"dispatch_id","pr_url"}`.
- `dispatch.dispatch_cancelled` — a human released the task. payload `{"dispatch_id","command_withdrawn","actor","reason"}`.
- `dispatch.policy_decision` (task 1046) — one per step of the offline/fallback ladder, so an offline-node scenario can be replayed from the stream.
  payload `{"dispatch_id","decision":"queue|resume|reassign|api-fallback|stalled","trigger":"policy|manual","reason":"<why, in words>","owner":"<slug>", ...}` plus per decision:
  `queue` → `node_id, node_last_seen, queue_ttl_minutes, expires_at, mode`; `reassign` → `from_owner, to_owner, from_node_id, to_node_id, reassign_count, actor`;
  `api-fallback` → `identity_id, identity_name, node_id, actor`; `stalled` → `reassign_count, mode`.
  `refs.identity` is the owner whose node was unreachable. outcome `n/a`, except `stalled` = `partial`.
- `dispatch.api_fallback_finished` (task 1046) — the server run under the API-billed identity moved the task on. payload `{"dispatch_id","identity_id","task_status"}`; outcome `success`.

### experiments (task 1117 — gated self-modification)

Every change to Jengo's own harness — anything under `jengo-system-private/rules/`,
`jengo-system-private/skills/`, or a `CLAUDE.md` file — is an **experiment** and MUST carry a
one-line expected effect. A harness commit with no matching `experiment_proposed` event gets
flagged by the jengo-agi experiment gate (ExperimentGateService) as a JengoWork task.

- `<role>.experiment_proposed` — emitted in the same session that makes the change.
  - `refs.commit`: sha of the commit that changed the file (required once pushed).
  - payload: `{"id":"<stable experiment id, e.g. 2026-09-05-experiment-gate-skill>","target":"<repo-relative path of the changed rule/skill/CLAUDE.md>","expected_effect":"<ONE line: what should observably improve>"}`
  - outcome: `n/a` (a proposal has no outcome yet).
- `<role>.experiment_verdict` — emitted by a LATER session that can judge whether the expected
  effect actually happened.
  - payload: `{"id":"<id of the matching proposal>","verdict":"worked|failed|unknown","evidence":"<ONE line: what was observed>"}`
  - outcome: `success` for worked, `failure` for failed, `n/a` for unknown.
  - Verdicts with `"verdict":"failed"` are projected into `../knowledge/REJECTED_EXPERIMENTS.md`
    (generated, never hand-edited) which every session reads at startup (BOOTSTRAP.md Phase 2) —
    documented dead ends are never retried.
  - A proposal with no verdict after 5 `session.completed` events gets nagged via a JengoWork
    task by the jengo-agi experiment gate.

## Rules

1. Append-only. Fix a wrong event by appending a corrected one, never by editing history.
2. Create the `.jsonl` on first use; keep one JSON object per line (no pretty-printing).
3. Timestamps always UTC ISO-8601 with `Z`.
4. These streams are the machine layer; `logs/reflection.log.md` stays the human narrative.
