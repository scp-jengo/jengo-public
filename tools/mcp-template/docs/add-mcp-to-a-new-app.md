# Add MCP to a Jengo app

About 30 minutes for an app that already has a REST API and API-key or OAuth2 auth. You add one package, two
lines of code and a configuration section. No per-tool code.

Prerequisite: an ASP.NET Core app on .NET 9 or .NET 10 that already has its REST API.

## 1. Get the package

`Jengo.Mcp.AspNetCore` is not on nuget.org. Pick one:

**Vendored package.** Build the package and drop it in your repo, so builds and build
agents need no private feed and no sibling checkout:

```powershell
cd mcp-template
dotnet pack src/Jengo.Mcp.AspNetCore -c Release -o ..\your-app\nuget-local
```

Add a `nuget.config` next to your solution (keep any existing sources, do not `<clear/>` nuget.org):

```xml
<configuration>
  <packageSources>
    <add key="jengo-local" value="nuget-local" />
  </packageSources>
</configuration>
```

Commit `nuget-local/Jengo.Mcp.AspNetCore.<version>.nupkg` and `nuget.config`, then in the app's `.csproj`:

```xml
<PackageReference Include="Jengo.Mcp.AspNetCore" Version="1.0.0" />
```

To upgrade, pack the new version, drop it in next to the old one, and bump the version in the `.csproj`.
Always bump `Version` in the template when the library changes: NuGet keeps a global cache per version, so a
re-packed 1.0.0 is silently ignored on machines that already restored the old 1.0.0.

**ProjectReference.** If the template repo is checked out next to yours, reference
`..\mcp-template\src\Jengo.Mcp.AspNetCore\Jengo.Mcp.AspNetCore.csproj` instead (this is what the sample does).

## 2. Wire it in

In `Program.cs`:

```csharp
using Jengo.Mcp;

builder.Services.AddJengoMcp(builder.Configuration);    // reads the "Mcp" configuration section

// ... your existing app.UseAuthentication(); app.UseAuthorization(); ...
app.MapJengoMcp();                                        // put it BEFORE any catch-all such as MapFallbackToFile
```

`MapJengoMcp()` needs `UseAuthentication()` and `UseAuthorization()` to be in the pipeline already, which any app
with auth has.

`AddJengoMcp` also has an overload that takes an `Action<JengoMcpOptions>` for settings you would rather keep in
code; code wins over the configuration file.

## 3. Choose how callers authenticate

At least one mechanism is required. The app refuses to start otherwise, and `/mcp` is never served anonymously
(mapping it as `AllowAnonymous` also fails at startup). You can offer several side by side; a call is accepted if
any mechanism accepts its credential.

### API key (the app's existing keys)

If the app already has a key table, expose it to MCP so MCP and REST accept exactly the same keys:

```csharp
builder.Services.AddJengoMcp(builder.Configuration)
    .AddApiKeyValidator<MyApiKeyValidator>();

public sealed class MyApiKeyValidator(MyDb db) : IMcpApiKeyValidator     // scoped: may take a DbContext
{
    public async ValueTask<ClaimsPrincipal?> ValidateAsync(string apiKey, HttpContext http, CancellationToken ct)
    {
        var key = await db.ApiKeys.FirstOrDefaultAsync(k => k.Hash == Hash(apiKey) && k.RevokedAt == null, ct);
        return key == null ? null
            : McpPrincipal.Create("ApiKey", key.OwnerEmail, scopes: key.Scopes);   // null = rejected
    }
}
```

The key is read from the `X-Api-Key` header (configurable via `Mcp:Auth:ApiKeyHeader`) or from
`Authorization: Bearer <key>` (some MCP clients can only send a bearer; turn that off with
`Mcp:Auth:AcceptApiKeyAsBearer: false`).

No key table yet? Keep hashed keys in configuration:

```powershell
dotnet run --project samples/Jengo.Mcp.Sample -- --new-key
# API key (shown once, give it to the client): jmcp_...
# Sha256 (goes into Mcp:Auth:ApiKeys[].Sha256):  4e0c...
```

```jsonc
"Mcp": { "Auth": { "ApiKeys": [ { "Id": "claude-desktop", "Sha256": "4e0c...", "Scopes": [ "notes:read" ] } ] } }
```

Only the hash goes into configuration. A plaintext key there is refused at startup. Put real keys in
`appsettings.Local.json` or a secret store, not in a committed file.

### OAuth2 bearer token from an authority (Jengo IAM or any OpenID Connect issuer)

```jsonc
"Mcp": { "Auth": { "Jwt": { "Authority": "https://iam.example.com/auth", "Audience": "notes-mcp" } } }
```

`Audience` is required with `Authority`: a token minted for another API must not open this one. Scopes come from
the token's `scope` (space-separated) or `scp` claim. The `401` challenge carries the RFC 9728
`resource_metadata` link (`/.well-known/oauth-protected-resource`) so an MCP client can discover the authority.
Use `.ConfigureJwtBearer(o => ...)` to tweak the underlying JwtBearer handler.

### Opaque tokens from an authorization server the app hosts itself

Implement `IMcpBearerTokenValidator` (same shape as the key validator, receives the raw bearer token, returns a
principal or `null`) and register it with `.AddBearerTokenValidator<T>()`. Set
`Mcp:Auth:ResourceMetadata:SelfIsAuthorizationServer: true` so clients are told to fetch tokens from the app
itself. An app can do exactly this with its own token store.

## 4. Turn REST endpoints into tools

One entry per endpoint in `Mcp:Tools`. This is the whole "boilerplate":

```jsonc
"Tools": [
  {
    "Name": "search_notes",
    "Description": "Search notes by text. Use when the user asks what notes exist about a topic.",
    "Method": "GET",
    "Path": "/api/notes",
    "RequiredScopes": [ "notes:read" ],
    "Parameters": {
      "q":    { "In": "query", "Type": "string",  "Description": "Text to search for" },
      "take": { "In": "query", "Type": "integer", "Description": "Maximum number of notes" }
    }
  },
  {
    "Name": "create_note",
    "Description": "Create a note.",
    "Method": "POST",
    "Path": "/api/notes",
    "RequiredScopes": [ "notes:write" ],
    "Parameters": {
      "title":    { "In": "body", "Type": "string", "Required": true },
      "priority": { "In": "body", "Type": "string", "Enum": [ "low", "high" ] }
    }
  }
]
```

| Field | Meaning |
|---|---|
| `Name` | Tool name: letters, digits, `_`, `-`, at most 64 characters. |
| `Description` | Written for the model: it is the tool's only documentation. Required. |
| `Method`, `Path` | The REST endpoint. `Path` is app-relative (`/api/notes/{id}`), no query string, no absolute URL. |
| `Parameters` | One entry per argument, keyed by name. `In`: `path` (fills a `{placeholder}`, always required), `query`, `header`, `body` (a property of the JSON body). `Type`: `string`, `integer`, `number`, `boolean`, `array` (`ItemsType` for the element type), `object` (body only). Also `Description`, `Required`, `Enum`. |
| `RequiredScopes` | Scopes the caller must hold. A tool the caller lacks scope for is hidden from `tools/list` and answers as if it did not exist. Empty = any authenticated caller. |
| `ReadOnly`, `Destructive` | Override the hints clients show (default: read-only for GET, destructive for DELETE). |

What the library does for you:

- The JSON Schema the model sees is built from `Parameters`; arguments are validated (type, enum, required,
  unknown names) before any request is sent.
- Path values stay one segment (`../admin` is refused), query values are escaped, header values cannot carry
  line breaks.
- The response body is handed back as the tool result; a non-2xx becomes a tool error the model can read
  (`The REST API answered 404 Not Found: ...`); bodies over `Mcp:Rest:MaxResponseBytes` (256 KB) are cut and flagged.
- Redirects are not followed, so a redirect cannot carry the caller's credential to another host.

Definitions are validated at startup: a bad name, a placeholder without a matching path parameter, a body on a
GET, or a duplicate tool name stops the app from starting with a message naming the tool.

Choosing tools: expose the operations a person would want an assistant to do, not the whole API. Prefer a few
well-described tools over one per endpoint.

### Where tool calls go

`Mcp:Rest:BaseUrl` is the base URL the paths are appended to. Empty means "this app, as the caller reached it".
In production prefer a loopback URL (`http://localhost:5100`, including any path base) so tool calls do not leave
the machine.

By default the caller's own credential (`Authorization` and the API-key header) is forwarded, so the REST API
authorizes every call as the actual caller. If the REST API cannot use the caller's credential (for example the
caller authenticated with an opaque MCP token the REST API does not know), turn forwarding off
(`Mcp:Rest:ForwardCallerCredentials: false`) and supply the credential with
`.ConfigureRestRequests<T>()` (an `IMcpRestRequestConfigurator` that sets headers on the outgoing request).

### Tools that are not a REST call

Implement `IMcpToolProvider` and register it with `.AddToolProvider<T>()`. `ListToolsAsync` may return a different
list per caller; `TryCallToolAsync` returns `null` for names it does not own. On a name clash the declarative
tool wins. A host app can run its tools in-process against its own services and scope them by the API key the
token is bound to.

## 5. Verify it with a real MCP client

Start the app, then:

```powershell
# tool list appears
npx @modelcontextprotocol/inspector --cli http://localhost:5000/mcp --transport http `
    --method tools/list --header "X-Api-Key: <a valid key>"

# a tool call round-trips to the real endpoint with real data
npx @modelcontextprotocol/inspector --cli http://localhost:5000/mcp --transport http `
    --method tools/call --tool-name search_notes --tool-arg q=milk --header "X-Api-Key: <a valid key>"

# a missing or wrong credential is rejected (401)
curl -i -X POST http://localhost:5000/mcp -H "Content-Type: application/json" `
    -H "Accept: application/json, text/event-stream" -H "X-Api-Key: wrong" `
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

`npx @modelcontextprotocol/inspector` without `--cli` opens the interactive UI (choose *Streamable HTTP*).

Real assistants:

- Claude Code: `claude mcp add --transport http notes http://localhost:5000/mcp --header "X-Api-Key: <key>"`
- Claude Desktop: add a custom connector with the URL (OAuth flow), or bridge a static key with `mcp-remote`
  in `claude_desktop_config.json` (`npx -y mcp-remote <url> --header X-Api-Key:${KEY}`, key in `env`).

## 6. Test it in your app

`tests/Jengo.Mcp.AspNetCore.Tests/TestApp.cs` shows how to host the app in a `TestServer` and drive it with the
SDK's `McpClient`. At minimum, cover: a valid key lists the tools and one call returns real data; a missing and
a wrong key get `401`; a caller without a tool's scope neither sees nor can call it.

## Troubleshooting

| Symptom | Cause |
|---|---|
| App fails at startup: "No authentication is configured for the MCP endpoint" | Add a key, a validator or a JWT authority (step 3). Intended. |
| Client cannot connect, `/mcp` answers 404 or the SPA page | `MapJengoMcp()` comes after `MapFallbackToFile`, or a proxy strips the path. The library answers `405` to `GET`/`DELETE` on the stateless endpoint on purpose: a 404 there makes clients give up before listing tools. |
| `401` with a key that looks right | The key is sent in a header other than `Mcp:Auth:ApiKeyHeader`, or the key validator returned `null` (check its logs; a validator that throws is logged and treated as rejected). |
| Every tool call answers `401 Unauthorized` from the REST API | The REST API does not accept the forwarded credential: see "Where tool calls go". |
| Package restores an old build after you re-packed | Bump the package `Version`; NuGet caches per version. |

## What the template does not do

It is transport, auth and the REST-to-tool mapping. Anything specific to one app (its tools, its key store, its
token format) stays in that app's adapter. It does not host an OAuth2 authorization server; an app that needs
one brings its own and plugs its token check in as a validator.
