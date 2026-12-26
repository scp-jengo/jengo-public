---
name: sinema-jsondefaults-writeindented-breaks-jsonl-append
description: Sinema's shared JsonDefaults.Options has WriteIndented=true — reusing it to serialize a one-JSON-object-per-line (JSONL) append-only file silently produces multi-line entries, breaking any naive File.ReadAllLines-based reader with a "depth to be zero" JsonException
metadata:
  type: project
---

Task 3109 added an append-only transcript file (`agent-sessions/{id}/transcript.jsonl`, one
`AgentSessionTranscriptEntry` per line) to `ProjectStore`, following the same pattern every other
`ProjectStore` write method already uses: `JsonSerializer.Serialize(entity, JsonDefaults.Options)`
(`backend/Sinema.Api/Models/EditSpec.cs`). Every existing use of `JsonDefaults.Options` writes one
whole JSON *document* per file (`session.json`, `project.json`, etc.), where `WriteIndented=true`
is harmless — pretty-printing a single object doesn't affect anything that reads the whole file
back with `JsonSerializer.Deserialize`.

A JSONL file breaks that assumption: the read side (`File.ReadAllLines(path).Select(line =>
JsonSerializer.Deserialize<T>(line, ...))`) treats each *physical line* as one complete JSON
document. With `WriteIndented=true`, a single serialized entry spans several physical lines (the
opening `{`, each property, the closing `}`), so `ReadAllLines` split it into fragments — each
fragment is either invalid JSON on its own or, worse, silently valid-looking but wrong. The actual
failure mode observed: every test touching the transcript threw
`System.Text.Json.JsonException: Expected depth to be zero at the end of the JSON payload` — the
reader hit a line containing only `{` (or a single property) and choked immediately. This surfaced
instantly (10 of 246 tests failed, unambiguous stack trace pointing at the exact
`JsonSerializer.Deserialize` call), so it's cheap to catch — but only if you actually run the test
suite; a change that "builds clean" gives zero signal here, since `WriteIndented` only affects
runtime string shape, not compile-time types.

**Fix:** define a second, file-local `JsonSerializerOptions` for any line-oriented (JSONL/NDJSON)
format, cloning the shared options but forcing `WriteIndented=false`:
```csharp
private static readonly JsonSerializerOptions TranscriptLineOptions =
    new(JsonDefaults.Options) { WriteIndented = false };
```
and use it for both the append (`Serialize`) and read (`Deserialize`) sides of that one file —
never the shared `JsonDefaults.Options` directly, for anything read back line-by-line.

**Generalizable check:** before reusing a project's shared "pretty" `JsonSerializerOptions` for
ANY new file format, check whether the reader treats one physical line as one document (JSONL,
NDJSON, a log-tail pattern) rather than parsing the whole file as one JSON value/array. If so, the
shared options are the wrong default and need a `WriteIndented=false` override scoped to that file
— this is a correctness bug, not a style choice, and it will not show up in a build, only in a
runtime read of real multi-entry data (a single-entry manual smoke test can pass by accident if
the reader happens to tolerate one leading unclosed brace before crashing on the second entry).
