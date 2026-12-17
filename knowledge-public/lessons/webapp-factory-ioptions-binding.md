---
title: WebApplicationFactory fixtures need IOptions for runtime-bound config
type: pattern
tags: [aspnet-core, testing, options-pattern]
---

# Bind config via IOptions, not eager reads, when test fixtures must override it

## The failure mode

`Program.cs` reads config eagerly at builder time:

```csharp
var jwtOptions = builder.Configuration.GetSection("Auth:Jwt").Get<JwtOptions>() ?? new JwtOptions();
var jwtService = new JwtTokenService(jwtOptions);   // captures values NOW
builder.Services.AddSingleton<IJwtTokenService>(jwtService);
```

`WebApplicationFactory<Program>` overrides config with `ConfigureAppConfiguration(... AddInMemoryCollection ...)`. That callback fires during `builder.Build()`, after the top-level statements already read the configuration. The factory's keys never reach the captured options, and tests fail (for example 503 because `IsConfigured` is false).

## Fix

Bind through the options pattern and resolve lazily:

```csharp
builder.Services.Configure<JwtOptions>(builder.Configuration.GetSection("Auth:Jwt"));
builder.Services.AddSingleton<IJwtTokenService>(sp =>
    new JwtTokenService(sp.GetRequiredService<IOptions<JwtOptions>>().Value));
```

For post-config wiring such as `JwtBearerOptions.TokenValidationParameters`, use `AddOptions<T>(scheme).Configure<TDep>(...)`, which runs after all configuration sources are merged.

## Diagnostic

Symptoms: 503 from endpoints gated on `IsConfigured`, bearer validation failing on tokens the app itself issued, `[Authorize]` returning 401 for a fresh token. Print the config key just before the eager read: empty in tests but populated at runtime means the overrides arrive too late.

## Proactive rule

A `Program.cs` line that does `GetSection(X).Get<T>()` and immediately builds a singleton from it is a tripwire. Construct the service inside a factory that takes `IOptions<T>`.
