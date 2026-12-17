---
name: ef-core-setvalues-pk-preservation
version: 1.0.0
weight: 1.5  # ENHANCEMENT
status: pattern
incident: illustrative
---

# EF Core SetValues PK Preservation

**When updating entities with SetValues(), preserve the tracked entity's primary key to avoid InvalidOperationException**

## Problem

Entity Framework Core's `SetValues()` copies ALL property values from a source object, including the primary key:

```csharp
// FAILS: InvalidOperationException
var existing = await db.Contexts.FindAsync(contextId);
var newContext = MapToEntity(updatedDto);  // newContext.Id = 0 or different value

db.Entry(existing).CurrentValues.SetValues(newContext);
// ERROR: Cannot change PK of tracked entity
```

**Root Cause:** `SetValues()` copies the `Id` property from the new object, overwriting the tracked entity's PK. EF Core prohibits PK changes on tracked entities.

## Solution: Set PK Before SetValues

**Principle:** Copy the existing entity's PK to the new object BEFORE calling SetValues()

```csharp
var existing = await db.Contexts.FindAsync(contextId);
var newContext = MapToEntity(updatedDto);

// CRITICAL: Preserve PK before SetValues
newContext.Id = existing.Id;

db.Entry(existing).CurrentValues.SetValues(newContext);
await db.SaveChangesAsync();
```

## Behavioral Tests

**Test 1: PK Preserved During Update**
```yaml
scenario: Update existing entity with new values
expected_behavior: |
  1. Fetch existing entity (has PK = 42)
  2. Create new object from DTO (has PK = 0)
  3. Set newObject.Id = existing.Id (42)
  4. Call SetValues() - PK unchanged
  5. SaveChanges succeeds
verification: |
  assert existing.Id == 42  # Before
  newContext.Id = existing.Id
  db.Entry(existing).CurrentValues.SetValues(newContext)
  assert existing.Id == 42  # After (unchanged)
failure_mode: InvalidOperationException on SetValues()
```

## Version History

**v1.0.0** - Initial public release
- Key fix: Set newObject.Id = existingEntity.Id BEFORE SetValues()
- Status: pattern
