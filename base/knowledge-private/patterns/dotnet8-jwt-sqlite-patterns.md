# .NET 8 JWT + SQLite Patterns

## .NET 8 JsonWebTokenHandler — AuthenticationType Mismatch Bug

**Context:** ASP.NET Core 8 switched from `JwtSecurityTokenHandler` to `JsonWebTokenHandler` as the default JWT handler. This changes the `ClaimsIdentity.AuthenticationType` value on the resulting principal.

**The bug:** Code that checks `User.Identity?.AuthenticationType == "Bearer"` (or `JwtBearerDefaults.AuthenticationScheme`) always evaluates to `false` in .NET 8, because `JsonWebTokenHandler` sets `AuthenticationType = "AuthenticationTypes.Federation"` instead.

**Wrong:**
```csharp
if (User.Identity?.AuthenticationType != JwtBearerDefaults.AuthenticationScheme)
    return Forbid();
```

**Correct — check for a JWT-specific claim instead:**
```csharp
if (User.FindFirst(JwtRegisteredClaimNames.Jti) == null)
    return Forbid();
```

**For API key detection:**
```csharp
private bool IsApiKey() => User.FindFirst("apiKeyId") != null;
```

**Applies to:** Any .NET 8+ project using JWT auth with custom scheme checks. Check for claim presence, not AuthenticationType string.

---

## SQLite Schema Migrations Without EF Migrations (EnsureCreated pattern)

**Context:** Projects using `context.Database.EnsureCreated()` instead of `dotnet ef migrations` — EnsureCreated only creates schema on a new (empty) DB; it's a no-op on existing databases.

**Pattern for adding columns to existing DBs at startup:**

```csharp
// Check which columns exist, add missing ones
var existingColumns = context.Database
    .SqlQueryRaw<string>("SELECT name AS Value FROM pragma_table_info('TableName')")
    .AsEnumerable()
    .ToHashSet();

if (!existingColumns.Contains("NewColumn"))
    context.Database.ExecuteSqlRaw(
        "ALTER TABLE TableName ADD COLUMN NewColumn INTEGER NOT NULL DEFAULT 0");
```

**Rules:**
- SQLite `ALTER TABLE ... ADD COLUMN` supports `NOT NULL DEFAULT x` — use it to backfill existing rows safely
- Always check column existence first; `ALTER TABLE` throws if column already exists
- For bool columns: `INTEGER NOT NULL DEFAULT 0` (false) or `DEFAULT 1` (true)
- For nullable string columns: `TEXT NULL`
- Multiple columns: check each separately, add in order

**Used in:** passwordmanager — added `CanRead/CanCreate/CanUpdate/CanDelete` to `ApiKeys` table.

---

## IIS + ASP.NET Core outofprocess vs inprocess

**Rule:** Always use `hostingModel="outofprocess"` for IIS-hosted ASP.NET Core apps unless there's a specific reason for inprocess.

`inprocess` can silently fail to start with no stdout logs and no useful IIS error (sub-status 500.30). `outofprocess` spins up `dotnet.exe` as a separate process which is easier to diagnose.

**web.config:**
```xml
<aspNetCore processPath="dotnet" arguments=".\MyApp.dll"
            stdoutLogEnabled="false" stdoutLogFile=".\logs\stdout"
            hostingModel="outofprocess">
```

---

## IIS SPA + API on Same Domain — Rewrite Rule Gotcha

**Problem:** When frontend (React/Vite SPA) and backend API are served from the same IIS site, the SPA catch-all rewrite rule intercepts API routes because `/api/` is not a physical directory.

**Fix — add an exclusion condition for the API path:**
```xml
<rule name="SPA Routes" stopProcessing="true">
  <match url=".*" />
  <conditions logicalGrouping="MatchAll">
    <add input="{REQUEST_FILENAME}" matchType="IsFile" negate="true" />
    <add input="{REQUEST_FILENAME}" matchType="IsDirectory" negate="true" />
    <add input="{REQUEST_URI}" pattern="^/api/" negate="true" />
  </conditions>
  <action type="Rewrite" url="/index.html" />
</rule>
```

Without the `^/api/` exclusion: all API calls return `index.html` with 200, masking the real 404/403.

---

## MSDeploy — SQLite DB File Lock During Deployment

**Problem:** MSDeploy cannot overwrite `.db`, `.db-shm`, `.db-wal` files while the ASP.NET Core process holds them open.

**Solution:** Push `app_offline.htm` before sync (forces IIS to shut down the app), delete it after. Also skip DB files explicitly:

```powershell
# Put app offline
& $msdeploy '-verb:sync' "-source:contentPath=`"$tmpOffline`"" `
  "-dest:contentPath=`"$destPath\app_offline.htm`",$destArg" '-allowUntrusted'
Start-Sleep 3

# Sync with skips
$args = @(
    '-verb:sync'
    "-source:contentPath=`"$distDir`""
    "-dest:contentPath=`"$destPath`",$destArg"
    '-allowUntrusted'
    '-skip:objectName=filePath,absolutePath=.*\.db$'
    '-skip:objectName=filePath,absolutePath=.*\.db-shm$'
    '-skip:objectName=filePath,absolutePath=.*\.db-wal$'
    '-skip:objectName=dirPath,absolutePath=.*\\logs$'
)
& $msdeploy @args

# Bring back online (ignore exit code — file may not exist)
& $msdeploy '-verb:delete' "-dest:contentPath=`"$destPath\app_offline.htm`",$destArg" '-allowUntrusted' 2>&1 | Out-Null
$LASTEXITCODE = 0
```
