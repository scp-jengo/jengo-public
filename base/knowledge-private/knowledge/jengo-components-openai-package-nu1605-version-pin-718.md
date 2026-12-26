---
title: OpenAI NuGet package forces Microsoft.Extensions.*.Abstractions to 10.* in jengo-components extractions
source: JengoWork task 718 (jengo-components, ModelRouter extraction from client-manager)
type: pattern
date_integrated: 2026-09-04
tags: [dotnet, nuget, jengo-components, extraction, nu1605]
relevance_to_jengo: jengo-components has an established convention (task 685 onward) of pinning
  Microsoft.Extensions.Configuration.Abstractions / Microsoft.Extensions.Logging.Abstractions to
  "9.*" in every extracted component's standalone .csproj. Any future extraction that also needs
  the `OpenAI` NuGet package will hit a restore error if it copies that convention verbatim.
---

## The problem

`dotnet/agents/JengoComponents.Agents.csproj` and every sibling component's `.csproj` in
jengo-components pin `Microsoft.Extensions.Configuration.Abstractions` and
`Microsoft.Extensions.Logging.Abstractions` to `Version="9.*"` (matching `TargetFramework
net9.0`). Adding `PackageReference Include="OpenAI" Version="2.*"` (needed by `OpenAIProvider.cs`
for `ChatClient`) to a project that also pins those two packages to `9.*` fails restore:

```
error NU1605: Warning As Error: Detected package downgrade:
Microsoft.Extensions.Configuration.Abstractions from 10.0.3 to 9.0.19.
 -> OpenAI 2.13.0 -> System.ClientModel 1.14.0 -> Microsoft.Extensions.Configuration.Abstractions (>= 10.0.3)
```

`OpenAI` 2.13.0's own transitive dependency, `System.ClientModel` 1.14.0, requires
`Microsoft.Extensions.Configuration.Abstractions` and `...Logging.Abstractions` **>= 10.0.3** —
independent of the project's own `net9.0` `TargetFramework`. A `9.*` pin on either package is a
downgrade relative to what the transitive graph demands, and NuGet treats that as a hard error
(not just a warning) under this repo's default restore settings.

## The fix

In any jengo-components `.csproj` that references `OpenAI`, pin those two `Microsoft.Extensions.*`
packages to `10.*` instead of the repo's usual `9.*` — this is safe even on `net9.0`, since these
are pure abstraction packages with no runtime-version coupling to the SDK's `net9.0` moniker:

```xml
<PackageReference Include="Microsoft.Extensions.Configuration.Abstractions" Version="10.*" />
<PackageReference Include="Microsoft.Extensions.Logging.Abstractions" Version="10.*" />
<PackageReference Include="OpenAI" Version="2.*" />
```

Comment the deviation inline in the `.csproj` — a `10.*` pin standing next to nine sibling
`.csproj` files all pinned to `9.*` looks like a typo without an explanation.

## Related: don't copy a source repo's real config file verbatim as a "sample"

Same task also found `client-manager`'s real `Configuration/model-routing.config.json` had a
production Ollama base URL (internal IP), an internal Basic-auth username, and multiple
`brand2boost.com`/`a client project` references baked into `"notes"` fields. When a task's Done-when
asks for "a sample config as a starting template," don't just copy the source's real config file
into a public component repo — write a genericized rewrite (placeholder task names, `localhost`
URLs, no real usernames/IPs/brand references) even if it's less immediately "realistic". Grep the
whole new component folder for the source repo's known internal hostnames/IPs/product names before
committing, not just for its C# namespace.

## Cross-reference

[[jengo-components-extraction-cluster-overview]] — this is one more entry in the ongoing
jengo-components extraction series (685, 687, 688, 689, 690, 718, ...); the `.csproj`
per-subfolder pattern and the sibling-project `<Compile Remove>` fix (task 690) both applied
unchanged here.
