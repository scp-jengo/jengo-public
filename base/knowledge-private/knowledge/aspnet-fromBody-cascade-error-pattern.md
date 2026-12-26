---
title: ASP.NET Core [FromBody] cascade — "$.field" + "request required" is ONE bug, not two
source: SEO God ticket 869dee9gz (failure saving blog post — keywords array vs. string mismatch)
type: technical-pattern
date_integrated: 2026-05-25
tags: [aspnet, system-text-json, validation, frombody, debugging-pattern]
relevance_to_jengo: Backlog refinement on .NET API repos (SEO God, Hazina, OrgAtlas, Client Manager) will see this error shape repeatedly. The natural first read is "two problems — wire up the missing parameter AND fix keywords." Wrong. It's one root cause with one downstream symptom. Knowing this collapses diagnostic time from ~30 min to ~5.
---

# ASP.NET Core [FromBody] cascade error pattern

When you see a 400 ValidationProblemDetails with **both** a top-level parameter-name key AND a `$.field` key, it is ONE root cause: the JSON binder failed to deserialize the body because of the typed field, so the action parameter was bound to `null`, and the framework then reports it as a missing required parameter.

## The shape

```json
{
  "status": 400,
  "errors": {
    "request":      ["The request field is required."],
    "$.keywords":   ["The JSON value could not be converted to System.String. Path: $.keywords | LineNumber: 0 | BytePositionInLine: 1324."]
  }
}
```

Where the controller looks like:

```csharp
[HttpPut("{id}")]
public async Task<ActionResult> UpdatePost(int id, [FromBody] UpdateBlogPostRequest request) { ... }
//                                                                                ^^^^^^^
//                                                  parameter name == "request" key in errors
```

## Why the cascade

1. Client sends `{ ..., "keywords": ["a", "b"] }`.
2. `UpdateBlogPostRequest.Keywords` is declared `string?`. System.Text.Json bails on the array token with the `$.keywords` error.
3. Because the whole body failed to deserialize, the binder leaves `request = null`.
4. ASP.NET's parameter-binding stage then emits "The request field is required." for the null parameter.

Two errors in the response, one cause in the code.

## How to recognize it fast

- The top-level error key matches the **parameter name** of the action's `[FromBody]` argument (often literally `"request"`, sometimes `"command"`, `"dto"`, `"input"`).
- There is at least one `$.<field>` error in the same payload.
- The `$.` error is a type-conversion message ("could not be converted to System.X") or a token-shape message ("expected StartObject").

When all three signals are present: fix the `$.<field>` mismatch and the top-level "required" error disappears on its own. Do not add `[Required]` reasoning, do not change the parameter name, do not add a default-value workaround — the parameter binding is working correctly given the input it received.

## Common mismatches that trigger it

| Frontend sends | Backend DTO declares | Fix direction |
|---|---|---|
| `string[]` | `string?` | DTO → `List<string>?`, join on save (if DB stores comma-separated) |
| `number` | `string` | DTO → `int?` or `decimal?` (numeric-string roundtrips are a separate JsonNumberHandling problem) |
| `null` | non-nullable value type | DTO → nullable; or fix client to omit |
| `{ ... }` object | `string` JSON-stringified | DTO → strongly-typed nested class |
| ISO timestamp string | `DateTime` with non-ISO converter | align JsonSerializerOptions on both ends |

## Detection heuristic for backlog refinement

When refining a bug ticket whose body is a raw 400 ValidationProblemDetails:
1. Read the top-level error keys. If one matches a likely parameter name (`request`, `command`, `dto`, `input`, `model`) AND another starts with `$.`, this is the cascade pattern.
2. Grep the repo's controllers for that parameter name on `[FromBody]`. That's your action.
3. Inspect the matching DTO's `$.field` property. Match against what the frontend sends.
4. The refined spec should fix the DTO type, NOT the parameter binding.

## Look-alike: self-authored invalid JSON, not a DTO mismatch (2026-08-09, JengoWork task 47)

The exact same error *shape* — a top-level parameter-name key ("req") plus a `$.field` key with a
`BytePositionInLine` — can also come from **outright malformed JSON in your own request body**,
not a type mismatch in the server's DTO at all. Hit this refining a JengoWork/TaskManager ticket:
a `curl -X PUT --data @payload.json` against `/api/v2/task/{id}` returned
`{"req":["The req field is required."], "$.description":["'p' is an invalid escapable character..."]}`.
Root cause: `payload.json` was hand-built with a bash `cat > file << 'EOF'` heredoc, and a Windows
path (`C:\projects\taskmanager`) inside the description text lost one level of backslash escaping
somewhere in the heredoc/tool-parameter round-trip, leaving a literal `\p` in the JSON string — not
valid JSON at all, so the whole body failed to parse and STJ never got far enough to check field
types. **Distinguishing signal:** the real cascade pattern's `$.field` error says "could not be
converted to System.X" or "expected StartObject" (a type/token error on an otherwise-valid JSON
document); this look-alike says "invalid escapable character" or similar raw-tokenizer errors (a
parse failure — the JSON is not well-formed at all). Seeing the tokenizer-error phrasing means the
bug is in how *you* built the request body, not in the server's DTO — grepping the controller for
a mismatched field type is the wrong next step.
**Fix:** never hand-escape JSON containing Windows paths (or any backslash-bearing text) in a bash
heredoc. Build the payload with `python -c` (or a script) using `json.dump`/`json.dumps`, which
escapes correctly by construction, then `curl --data @file.json` the result — same fix direction as
`[[security-audit-parallel-scope-agents-and-heredoc-quoting-gotcha]]` and
`[[headless-verify-visit-t-translation-coverage-via-php-extraction]]` (both already document bash
heredocs mangling backslash-heavy payloads), applied specifically to ClickUp/JengoWork API PUT
bodies where Technical Notes sections routinely reference Windows repo paths.

## Connections to existing knowledge

- `aspnet9-multitenant-test-factory-gotchas.md` — same codebase class (.NET 9 + STJ + EF), different gotcha layer (test factory vs. body binding).
- `feedback_ai_suggester_applier_allowlist.md` — both are "fudged shape" failures, but on different axes: the AI-suggester case is a writable-field allowlist gap, this case is a JSON deserialization-shape gap. Both are caught by treating client-server boundary contracts as code, not convention.
- `security-audit-parallel-scope-agents-and-heredoc-quoting-gotcha.md` and `headless-verify-visit-t-translation-coverage-via-php-extraction.md` — prior confirmed instances of bash heredocs corrupting backslash/quote-heavy payloads; this doc's look-alike section connects that root cause to the specific error shape it produces through an ASP.NET `[FromBody]` action.

## Actionable takeaway

For ASP.NET backends, the test gap that lets this ship is the same every time: there's no integration test that PUTs a representative payload (with the actual array/object/null shapes the frontend sends) against the action. A single round-trip test per write endpoint, asserting 200 + reload-equality, would catch every variant in this table before the user does.
