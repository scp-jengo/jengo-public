# Review check: a settings PUT that echoes the request body, not the persisted entity, hides field-whitelist drops

**Source:** task 869efqfd4 (jengo-agi, PR #67 — JengoWork worker toggle + per-project board id)

## The pattern

Some settings-save endpoints persist an entity through a manually maintained,
field-by-field copy method (`UpdateProjectFull` in `jengo-agi/Services/ProjectConfigurationService.cs`
is one instance; the same shape recurs anywhere an API deserializes a full DTO but
persists it via an explicit whitelist of property assignments rather than
`_dbContext.Entry(x).CurrentValues.SetValues(dto)` or equivalent). When a new field is
added to the DTO/entity and exposed in the UI, it is easy to wire the frontend input and
the entity property correctly while forgetting to add the one line to the copy method.

The bug is normally easy to catch: hit the save endpoint, reload, see the field didn't
stick. But it hides completely when the endpoint's success response echoes the
**deserialized request body** rather than the **entity that was actually persisted**:

```csharp
app.MapPut("/api/projects/{listId}", async (...) => {
    var updated = JsonSerializer.Deserialize<MonitoredProject>(json, ...);
    var ok = projectConfig.UpdateProjectFull(updated);   // field-whitelist copy, silently drops new field
    return ok ? Results.Ok(updated) : Results.NotFound(...);   // <-- echoes `updated`, not the persisted `project`
});
```

A curl/Playwright check of the PUT call alone looks completely correct — 200 OK, response
body contains the new field with the value just sent. The gap only surfaces on a
**second, independent GET** (a page reload, or a fresh `GetEnabledProjects()` read) that
reads back what was actually stored.

## Confirmed instance

PR #67 added `MonitoredProject.JengoWorkListId`, wired it into the Projects UI
(`v-model="p.jengoWorkListId" @blur="saveProject(p)"`), and `JengoWorkMonitor` correctly
reads it (`.Where(p => !string.IsNullOrWhiteSpace(p.JengoWorkListId))`). But
`ProjectConfigurationService.UpdateProjectFull` — the only method the PUT endpoint calls —
copies ~13 other fields (`Name`, `Enabled`, `GitHubRepoUrl`, `ClickUpBoardUrl`, ...)
individually and never copies `JengoWorkListId`. Every other field added to this same
method historically (e.g. `GitHubRepoUrl`) IS present, confirming this was a one-off
oversight on the new field, not a deliberate partial-persistence design. Result: it is
structurally impossible to ever configure a JengoWork board through the UI — the toggle
and polling logic are both correct but permanently unreachable.

## Generalized check

Whenever a PR adds a new field to an entity/DTO pair that is persisted through a
hand-written field-by-field copy method (not a generic mapper):
1. Find the copy method (grep the entity's property names inside the service that owns
   `Save`/`Update` for that entity).
2. Confirm the new field is one of the lines copied — not just present on the DTO/entity
   class declaration.
3. Separately check what the save endpoint's success response actually returns — if it's
   the raw deserialized request body rather than a fresh read of the persisted entity, a
   dropped field is invisible to any test that only inspects the PUT/POST response, and a
   live round-trip check (save → separate GET) is required to catch it.

## Connections

Same underlying bug class as [[a client-platform-cross-cutting-rule-via-shared-history-hook]]
and [[wordpress-sync-syncable-fields-whitelist-partial-fix-drift]] (whitelist drift on a new
field), applied here to a settings-persistence endpoint instead of a change-tracking/sync
whitelist, with the added wrinkle that the endpoint's own response shape masks the bug from
casual API-level verification.
