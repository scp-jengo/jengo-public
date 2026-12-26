# TaskManager.Api.Tests: bare `BoardDto`/`SwimlaneDto` resolve to a shadow class in
# SwimlaneTemplatesApiTests.cs, not BoardsController's real nested record

**Repo:** <github-org>/taskmanager. **Discovered:** task 1526 (green "monitored by Jengo AGI"
board-list indicator), 2026-09-05.

## The trap

`BoardsController.cs` defines its response DTOs as **nested records** inside the controller
class itself (`BoardsController.BoardDto`, `BoardsController.SwimlaneDto`, etc. — no
top-level/standalone DTO file). Nested types are NOT brought into scope by a plain
`using TaskManager.Api.Controllers;` — that only imports top-level types. So for a bare
`BoardDto` to resolve unqualified inside a test file, either `using static
TaskManager.Api.Controllers.BoardsController;` must be present, or a **separate type with
the same name** must already be in scope.

`TaskManager.Api.Tests/SwimlaneTemplatesApiTests.cs` defines exactly that second thing: a
plain mutable class, deliberately named identically —

```csharp
// Response shapes mirrored from the controllers under test. Plain mutable classes (not
// records) so System.Text.Json can populate only the properties we care about and silently
// ignore the rest of each endpoint's real response.
public class BoardDto
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public string PublicId { get; set; } = "";
    public string Description { get; set; } = "";
    public int? FolderId { get; set; }
    public bool IsActive { get; set; }
}
```

Because this lives in the SAME namespace (`TaskManager.Api.Tests`) as every other test file
(`BoardsApiTests.cs`, `MoveBoardApiTests.cs`, etc.), it resolves silently and unqualified
everywhere, with **zero visual indication** that it isn't the real controller DTO. Adding a
field to the controller's real `BoardDto` (e.g. a new `AgiMonitored` bool) and then
referencing it in a test (`board.AgiMonitored`) produces:

```
error CS1061: 'BoardDto' does not contain a definition for 'AgiMonitored' ...
```

This is EXTREMELY easy to misdiagnose as a stale build/reference-assembly cache, because:
- The real controller's compiled DLL (and its `obj/.../ref/*.dll`) genuinely DOES contain
  the new property — grepping the binary for the field name finds it.
- A full `rm -rf obj bin` clean rebuild of both projects reproduces the identical error.
- Killing the shared Roslyn compiler server (`VBCSCompiler.exe`) and rebuilding again still
  reproduces the identical error.
- CS1061 (not CS0246) is the exact signature of "the name resolved to A type, just not the
  one you think" — the giveaway, but easy to miss under pressure.

All of that investigation (confirmed on task 1526) is a dead end. The fix has nothing to do
with caching: grep the whole Tests project for a **duplicate DTO class definition**
(`grep -rn "class BoardDto\b" TaskManager.Api.Tests/*.cs`) before assuming any cache/build
issue. If found, the shadow class must be updated too — it is the actual JSON deserialization
target every test in the project uses.

## Takeaway for future field additions here

Whenever adding a field to a `BoardsController`/similar controller DTO that tests will
reference, ALSO update the matching shadow class in `SwimlaneTemplatesApiTests.cs` (currently
the single source of `BoardDto`/`SwimlaneDto`/etc. for the whole test project). Check that
file FIRST if a newly-added DTO field produces a CS1061 "does not contain a definition"
error anywhere in `TaskManager.Api.Tests`, before spending time on build-cache
troubleshooting.
