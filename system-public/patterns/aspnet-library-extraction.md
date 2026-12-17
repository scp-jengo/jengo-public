---
name: aspnet-library-extraction
version: 1.0.0
weight: 2.0  # HIGH - reusable architectural pattern
status: pattern
incident: illustrative
---

# ASP.NET Core Reusable API Library Extraction

**Extract controllers/services from monolithic Web apps into reusable class libraries using Microsoft.NET.Sdk + FrameworkReference**

## Problem

Monolithic ASP.NET Core Web apps contain reusable API logic locked inside a single host:

**Problem 1: Non-Reusable Controllers**
- Controllers, services, models tightly coupled to host project
- Cannot share API logic between multiple hosts
- Duplicate code when same API needed in different contexts

**Problem 2: Wrong SDK Choice**
- Using `Microsoft.NET.Sdk.Web` for libraries includes host infrastructure
- Library becomes a full web app instead of reusable component
- Cannot be referenced as normal NuGet package

**Problem 3: Controller Discovery Failure**
- Library controllers not discovered by host's MVC system
- Missing `AddApplicationPart()` call
- Controllers exist but never respond to requests

**Inefficiency:**
- Copy-paste of API code between projects
- Host infrastructure bloat in library packages
- Debugging controller routing that silently fails

**Root Cause:** ASP.NET Core's default project templates use Web SDK for everything. Library extraction requires specific SDK + FrameworkReference pattern.

## Solution: Microsoft.NET.Sdk + FrameworkReference + ApplicationPart

**Principle:** Use class library SDK with ASP.NET framework reference for reusable API libraries

```xml
<!-- Library .csproj - CORRECT -->
<Project Sdk="Microsoft.NET.Sdk">  <!-- NOT Microsoft.NET.Sdk.Web -->
  <PropertyGroup>
    <TargetFrameworks>net8.0;net9.0;net10.0</TargetFrameworks>
  </PropertyGroup>
  <ItemGroup>
    <FrameworkReference Include="Microsoft.AspNetCore.App" />
  </ItemGroup>
</Project>
```

## Implementation

### 1. Library Project Setup

**CRITICAL: Use Microsoft.NET.Sdk (NOT Web SDK):**

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFrameworks>net8.0;net9.0;net10.0</TargetFrameworks>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>

  <ItemGroup>
    <!-- THIS is how you get ASP.NET types in a class library -->
    <FrameworkReference Include="Microsoft.AspNetCore.App" />
  </ItemGroup>

  <ItemGroup>
    <!-- Your library dependencies -->
    <PackageReference Include="Microsoft.EntityFrameworkCore" Version="9.0.0" />
  </ItemGroup>
</Project>
```

**Why NOT Web SDK:**
- `Microsoft.NET.Sdk.Web` includes host infrastructure (Kestrel, IIS, etc.)
- Library should only contain reusable components
- Web SDK makes library act like a full web app
- Cannot be cleanly referenced as NuGet package

### 2. Controller Discovery via ApplicationPart

**Register library controllers in host:**

```csharp
// In library extension method:
public static class ServiceCollectionExtensions
{
    public static IServiceCollection AddMyLibraryApi(
        this IServiceCollection services,
        Action<MyLibraryOptions>? configure = null)
    {
        // Configure options
        var options = new MyLibraryOptions();
        configure?.Invoke(options);
        services.AddSingleton(Options.Create(options));

        // Register library services
        services.AddScoped<IMyService, MyService>();

        // CRITICAL: Register library controllers
        services.AddMvcCore()
            .AddApplicationPart(typeof(ServiceCollectionExtensions).Assembly);

        return services;
    }
}

// Host Program.cs - controllers auto-discovered:
builder.Services.AddMyLibraryApi(options => {
    options.ConnectionString = "...";
});

builder.Services.AddControllers();  // Picks up library controllers
```

### 3. Conditional Controller Exclusion

**Allow host to exclude specific library controllers:**

```csharp
public class ExcludeControllerFeatureProvider
    : IApplicationFeatureProvider<ControllerFeature>
{
    private readonly Type _controllerType;

    public ExcludeControllerFeatureProvider(Type controllerType)
        => _controllerType = controllerType;

    public void PopulateFeature(
        IEnumerable<ApplicationPart> parts,
        ControllerFeature feature)
    {
        var controller = feature.Controllers
            .FirstOrDefault(c => c.AsType() == _controllerType);
        if (controller != null)
            feature.Controllers.Remove(controller);
    }
}

// Usage in app configuration:
if (!options.IncludeAuthController)
{
    var partManager = app.Services
        .GetRequiredService<ApplicationPartManager>();
    partManager.FeatureProviders.Add(
        new ExcludeControllerFeatureProvider(typeof(AuthController)));
}
```

### 4. Namespace-Class Collision Resolution

**When class name collides with namespace:**

```csharp
// FAILS: CS0118 'DocumentStore' is a namespace but is used like a type
var store = new DocumentStore(path);

// FIX: Use global:: prefix
var store = new global::DocumentStore(path);
```

### 5. Options at Registration Time

**When options needed DURING service registration (not just at runtime):**

```csharp
public static IServiceCollection AddMyLibraryApi(
    this IServiceCollection services,
    Action<MyLibraryOptions>? configure = null)
{
    var options = new MyLibraryOptions();
    configure?.Invoke(options);

    // Create IOptions<T> directly (bypasses PostConfigure)
    services.AddSingleton(Options.Create(options));

    // Now options available for registration-time decisions
    if (options.UseCustomStore)
    {
        services.AddSingleton(sp =>
            options.StoreFactoryOverride!(sp));
    }

    return services;
}
```

**Trade-off:** `PostConfigure` and `ValidateOptions` won't work, but options are available immediately for DbContext connection strings, factory setup, etc.

### 6. Factory Pattern for Pluggable Dependencies

```csharp
public class MyLibraryOptions
{
    public string ConnectionString { get; set; } = "";
    public bool IncludeAuthController { get; set; } = true;

    // Pluggable dependencies via factories
    public Func<IServiceProvider, ILLMClient>? LLMClientFactory { get; set; }
    public Func<IServiceProvider, IStoreFactory>? StoreFactoryOverride { get; set; }
}

// Consumer usage:
services.AddMyLibraryApi(options => {
    options.ConnectionString = config.GetConnectionString("Default")!;
    options.LLMClientFactory = sp => new OpenAIClient(apiKey);
    options.IncludeAuthController = false;  // Host handles auth
});
```

## Build Error Quick Reference

| Error | Fix |
|-------|-----|
| CS0246: `IApplicationFeatureProvider<>` not found | `using Microsoft.AspNetCore.Mvc.ApplicationParts;` |
| CS0246: `ApplicationPart` not found | Same using as above |
| CS0246: `ControllerFeature` not found | `using Microsoft.AspNetCore.Mvc.Controllers;` |
| CS0103: `StatusCodes` not found | `using Microsoft.AspNetCore.Http;` |
| CS0118: namespace used as type | Use `global::ClassName` prefix |

## Host-Library Responsibility Split

| Concern | Where |
|---------|-------|
| Controllers, Services, Models, Data | **Library** |
| Middleware, Health checks | **Library** |
| JWT/Auth scheme setup | **Host** |
| Swagger/OpenAPI config | **Host** |
| CORS policy | **Host** |
| Serilog/Logging config | **Host** |
| Security headers | **Host** |

## Behavioral Tests

**Test 1: Library SDK Choice**
```yaml
scenario: Extracting ASP.NET controllers into reusable library
expected_behavior: |
  Use Microsoft.NET.Sdk (NOT Microsoft.NET.Sdk.Web)
  Add <FrameworkReference Include="Microsoft.AspNetCore.App" />
  Library does NOT include Kestrel/IIS host infrastructure
verification: |
  assert library.csproj.Sdk == "Microsoft.NET.Sdk"
  assert library.csproj.Contains("FrameworkReference")
  assert not library.csproj.Contains("Microsoft.NET.Sdk.Web")
failure_mode: Use Web SDK for library, bloated package
```

**Test 2: Controller Discovery**
```yaml
scenario: Host references library but controllers don't respond
expected_behavior: |
  Add AddApplicationPart(typeof(LibraryType).Assembly) in extension method
  Host AddControllers() picks up library controllers automatically
verification: |
  assert services.AddMvcCore().AddApplicationPart(assembly) called
  assert GET /api/library-endpoint returns 200 (not 404)
failure_mode: Controllers exist but never discovered, silent 404
```

## Examples

### Example 1: Extracting a shared API library from a monolithic host

**Before:** Monolithic `Acme.Api.Search` web app (everything in one project)

**After:**
- `Acme.Api.DocumentStore` — Reusable class library (25 source files)
- `Acme.Api.Search` — Thin ~100-line host (JWT, CORS, Swagger only)

**Host Program.cs (~100 lines):**
```csharp
var builder = WebApplication.CreateBuilder(args);

// Library provides all API logic
builder.Services.AddDocumentStoreApi(options => {
    options.ConnectionString = config.GetConnectionString("Default")!;
    options.LLMClientFactory = sp => new OpenAIClient(apiKey);
});

// Host provides infrastructure only
builder.Services.AddAuthentication().AddJwtBearer(/*...*/);
builder.Services.AddSwaggerGen();
builder.Services.AddCors();

var app = builder.Build();
app.UseSwagger();
app.UseAuthentication();
app.UseCors();
app.MapControllers();
app.Run();
```

**Result:** the library is reusable across multiple hosts.

## Version History

**v1.0.0** - Initial public release
- ASP.NET Core library extraction pattern
- Based on extracting a shared library from a monolithic search host
- Key techniques: Microsoft.NET.Sdk + FrameworkReference, AddApplicationPart, ExcludeControllerFeatureProvider
- Build error quick reference: CS0246, CS0103, CS0118 fixes
- Host-library responsibility split documented
- Status: in use
