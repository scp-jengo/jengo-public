---
name: swashbuckle-openapi-version-conflict
version: 1.0.0
weight: 1.5  # ENHANCEMENT
status: pattern
incident: illustrative
---

# Swashbuckle + Microsoft.AspNetCore.OpenApi Version Conflict

**Remove Microsoft.AspNetCore.OpenApi when using Swashbuckle to avoid TypeLoadException**

## Problem

Installing both `Microsoft.AspNetCore.OpenApi` and `Swashbuckle.AspNetCore` causes a runtime crash:

```
TypeLoadException: Could not load type 'Microsoft.OpenApi.Models.OpenApiOperation'
from assembly 'Microsoft.OpenApi, Version=1.6.0.0'
```

**Root Cause:** Both packages reference different versions of `Microsoft.OpenApi`. Swashbuckle expects one version, `Microsoft.AspNetCore.OpenApi` brings another. The version mismatch causes a `TypeLoadException` at runtime (not compile time).

**Versions that conflict:**
- `Microsoft.AspNetCore.OpenApi 9.0.11`
- `Swashbuckle.AspNetCore 10.1.7`

## Solution: Remove Microsoft.AspNetCore.OpenApi

```xml
<!-- BEFORE (broken) -->
<ItemGroup>
  <PackageReference Include="Microsoft.AspNetCore.OpenApi" Version="9.0.11" />
  <PackageReference Include="Swashbuckle.AspNetCore" Version="10.1.7" />
</ItemGroup>

<!-- AFTER (working) -->
<ItemGroup>
  <!-- Removed Microsoft.AspNetCore.OpenApi - Swashbuckle handles OpenAPI independently -->
  <PackageReference Include="Swashbuckle.AspNetCore" Version="10.1.7" />
</ItemGroup>
```

**Why this works:** Swashbuckle provides its own complete OpenAPI implementation. `Microsoft.AspNetCore.OpenApi` is an alternative, not a complement. Using both creates version conflicts.

## Detection

**Symptoms:**
- Application starts but crashes on first API request
- `TypeLoadException` mentioning `OpenApiOperation` or `Microsoft.OpenApi`
- Error only appears at runtime, not at compile time
- Both packages present in .csproj

**Quick check:**
```bash
# Check for both packages
grep -l "Microsoft.AspNetCore.OpenApi" *.csproj
grep -l "Swashbuckle.AspNetCore" *.csproj
# If both return results -> potential conflict
```

## Behavioral Tests

**Test 1: Version Conflict Detection**
```yaml
scenario: New ASP.NET Core project with Swashbuckle needs OpenAPI
expected_behavior: |
  Do NOT add Microsoft.AspNetCore.OpenApi
  Swashbuckle already provides OpenAPI documentation
  Use only Swashbuckle.AspNetCore package
verification: |
  assert "Microsoft.AspNetCore.OpenApi" not in project_references
  assert "Swashbuckle.AspNetCore" in project_references
  assert app.starts_successfully
failure_mode: TypeLoadException at runtime from version conflict
```

## Version History

**v1.0.0** - Initial public release
- Key fix: Remove Microsoft.AspNetCore.OpenApi when using Swashbuckle
- Versions: Microsoft.AspNetCore.OpenApi 9.0.11 + Swashbuckle 10.1.7 = TypeLoadException
- Status: pattern
