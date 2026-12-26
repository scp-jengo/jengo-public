# Resumable pipeline: checkpoint-before-apply ordering can permanently brick a run

**Task**: SEO God 568 (multi-pass humanized content pipeline), PR #684 review, 2026-08-22.

## Pattern

A resumable multi-stage pipeline that persists "this call succeeded" to a durable log
*before* running the code that consumes the call's output is vulnerable to a specific
failure mode: if the consuming step throws on malformed output, the run is bricked
forever, not just failed-and-retryable.

Concretely, in `ContentPipelineService.RunAsync` (seo-god), the per-pass loop does:

```csharp
results = await pass.RunCallsAsync(context, alreadyCompleted, ct);
foreach (var call in results) { passLog.Add(...with Status "completed"...); }
SavePassLog(run, passLog);
await _context.SaveChangesAsync(ct);   // <-- checkpointed here

pass.ApplyOutcome(context, results);   // <-- can still throw, AFTER checkpoint
```

`ApplyOutcome` for most passes just does `context.AssembledContent = calls[0].OutputText`
(cannot throw). But `StrategicOutlinePass.ApplyOutcome` does
`JsonDocument.Parse(calls[0].OutputText).RootElement` with **no try/catch**, unlike a
sibling pass (`FinalQCPass`) in the exact same PR that wraps every LLM-output JSON parse
defensively with a fallback. Given `response_format: json_object` does not guarantee a
*complete* JSON body within `max_tokens` — a truncated response is syntactically invalid
JSON, not an API error — this is a real, reachable failure mode, not a hypothetical.

The bug: once the outline call's `PipelinePassLogEntry` is saved with
`Status: "completed"`, every future `RunAsync(runId)` call (i.e. every resume attempt)
reuses that persisted call via `alreadyCompleted.FirstOrDefault(c => c.PassKey == Key)`
— skipping the LLM entirely, as resumability intends — and then calls `ApplyOutcome`
with the *same corrupt output*, which throws the *same exception*, forever. There is no
automatic path back to a fresh LLM call for that one pass; only manual DB surgery (e.g.
flipping that log entry's status away from "completed") can unstick it.

## Why this is easy to miss in review

- The pass log's "completed" status is genuinely true about the *call* (the LLM
  request/response round-trip succeeded) — it's the *application* of that output to
  pipeline state that can still fail. A reviewer skimming "is the call checkpointed
  correctly" sees correct code; the gap is one line further, in a different method.
- The task's own testing checklist names a *different*, well-tested resume scenario
  ("kill the API key during pass 4") — a call-level failure, which resumes cleanly since
  nothing was checkpointed for the killed call. The PR's own new tests only cover that
  shape. A parse-level failure in the *apply* step of an *earlier*, JSON-producing pass
  is a structurally different failure mode the existing tests never exercise.
- The fix pattern already exists one file away in the same PR (`FinalQCPass` wraps every
  `JsonDocument.Parse` in try/catch with a fallback) — the omission reads as an
  inconsistency once you know to look for it, but nothing prompts you to compare sibling
  files' defensiveness unless you're specifically auditing every `JsonDocument.Parse`
  call site across the diff.

## Detection method

Grep the diff for every `JsonDocument.Parse` / `JsonSerializer.Deserialize` call that
parses **LLM-produced content** (not internally-serialized data), and check two things
for each: (a) is it wrapped in try/catch with a safe fallback, and (b) does the
call/loop structure checkpoint "completed" *before* or *after* that parse runs. A parse
that's unguarded AND runs after checkpointing is a permanent-brick risk in any
resumable pipeline.

Confirmed live (not just by reading code) with a throwaway xUnit test: fed the outline
pass a truncated JSON string, ran the pipeline once (throws, log shows
`strategic_outline` as `completed`), then ran it again with a fresh HTTP handler that had
**zero** queued responses — it still threw the identical `JsonException` with zero LLM
calls attempted, proving the run was permanently stuck.

## Generalization

This is the resumable-pipeline-specific case of a broader rule: whenever a system
persists "step N succeeded" as a durable fact *before* processing step N's output,
that persisted fact needs to be scoped precisely to what's actually guaranteed true
(the raw call succeeded) — not conflated with "and everything downstream of it will
also succeed on replay." Any consumer of the persisted call must treat its own
parse/apply logic as still-fallible on every resume, not just on the first attempt.

## Cross-reference

Distinct from `idempotency-gate-tied-to-record-not-action-success-474.md` (a *different*
gap: a gate gets marked "known" without confirming a REQUIRED downstream action actually
ran) — this pattern's downstream step isn't optional/best-effort, it's mandatory pipeline
state-building that the rest of the run depends on, and the failure mode is "permanently
stuck," not "silently under-delivered."

## Resolution (2026-08-22, same task, TODO dispatch)

Fixed in the same PR: `ApplyOutcome`'s parse is now wrapped in try/catch (falling back to
a safe single-section outline, mirroring `FinalQCPass`), applied both on `JsonException`
and on well-formed-but-empty `sections` (an empty outline is just as undraftable
downstream as malformed JSON). A permanent regression test now lives in
`ContentPipelineServiceTests.cs` (`RunAsync_MalformedOutlineJson_...`) — a truncated
outline response no longer needs a throwaway repro to prove; it's asserted on every CI
run of this suite going forward.

Fixing this task also required merging `origin/develop` twice mid-session (6 sibling PRs
landed while this branch's review round was open) — one merge broke the build because a
sibling PR (task 553) had replaced `BlogPostQualityScorer.Score` with an async
`ScoreAsync(..., IAnswerQualityJudge, ...)` that this pipeline's two quality-check call
sites hadn't been updated for. Nothing new to generalize there beyond what this repo's
own `AGENT_PROGRESS.md` already documents repeatedly (a shared scoring/config API's
signature changing underneath an in-flight branch is a recurring seo-god merge shape,
not specific to this pattern) — noted here only so a future reader of this doc knows the
fix round touched more than just the file this doc is about.
