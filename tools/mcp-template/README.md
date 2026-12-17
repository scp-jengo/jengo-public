# MCP template

The shared MCP (Model Context Protocol) server template for Jengo apps. One library, one way to give an
app a `/mcp` endpoint, instead of a bespoke MCP integration per app.

`Jengo.Mcp.AspNetCore` gives an ASP.NET Core app:

| | |
|---|---|
| **Transport** | `/mcp` over streamable-http, on the official `ModelContextProtocol.AspNetCore` SDK. Stateless by default, so it scales out and survives restarts. |
| **Auth, enforced by default** | API key (`X-Api-Key`, or as a bearer for clients that can only send `Authorization`) and OAuth2 bearer tokens (JWT from an authority such as the Jengo IAM, or opaque tokens from an authorization server the app hosts). The app refuses to start with no auth configured; the endpoint can never be served anonymously. |
| **REST endpoint to tool, no C#** | Declare `{ Method, Path, Parameters }` in the `Mcp:Tools` configuration array and that REST endpoint is an MCP tool. Input schema, argument validation, scopes and error mapping are generated. |
| **Same authorization as the REST API** | Tool calls go to the app's own REST API carrying the caller's own credential, so MCP can never reach more than the caller could reach directly. |
| **Escape hatch** | `IMcpToolProvider` for tools that are not a plain REST call (in-process services, per-caller tool lists). |

An app adopts it as a thin adapter: one package reference, two lines of code, a configuration section.

```csharp
builder.Services.AddJengoMcp(builder.Configuration);   // reads the "Mcp" section

app.UseAuthentication();
app.UseAuthorization();
app.MapJengoMcp();                                      // /mcp, always authenticated
```

```jsonc
"Mcp": {
  "ServerName": "Notes",
  "Auth": { "ApiKeys": [ { "Id": "claude", "Sha256": "<hash of the key>", "Scopes": [ "notes:read" ] } ] },
  "Tools": [
    { "Name": "get_note", "Description": "Fetch one note by id.", "Method": "GET", "Path": "/api/notes/{id}",
      "RequiredScopes": [ "notes:read" ],
      "Parameters": { "id": { "In": "path", "Type": "integer", "Description": "The note id" } } }
  ]
}
```

**Start with the guide: [docs/add-mcp-to-a-new-app.md](docs/add-mcp-to-a-new-app.md).**

## Repository layout

| Path | What it is |
|---|---|
| `src/Jengo.Mcp.AspNetCore` | The library (multi-targets `net9.0` and `net10.0`). No app's business logic lives here. |
| `samples/Jengo.Mcp.Sample` | A small "existing app" (notes REST API + API-key auth) with `/mcp` added on top. Run it to try the template. |
| `tests/Jengo.Mcp.AspNetCore.Tests` | xUnit tests that stand up an app with the template and drive it with the real MCP client SDK. |
| `docs/add-mcp-to-a-new-app.md` | The "add MCP to a new app" guide. |

## Try it

```powershell
dotnet run --project samples/Jengo.Mcp.Sample -- --environment Development --urls http://127.0.0.1:5187
npx @modelcontextprotocol/inspector --cli http://127.0.0.1:5187/mcp --transport http `
    --method tools/list --header "X-Api-Key: jmcp_dev-only-sample-key"
```

`Development` loads the sample's dev-only key (`jmcp_dev-only-sample-key`). Without the key, or with a wrong one,
`/mcp` answers `401`. In any other environment the sample has no key configured and, by design, refuses to start.

## Build and test

```powershell
dotnet test        # 69 tests on net9.0 and net10.0
dotnet pack src/Jengo.Mcp.AspNetCore -c Release -o artifacts
```

## Adopters

Apps adopt the template as a thin adapter. An app that hosts its own OAuth2 authorization server plugs its opaque-token check in through `IMcpBearerTokenValidator` and exposes its in-process tools through `IMcpToolProvider`, instead of keeping a bespoke MCP integration.

## Versioning

`Version` in `Directory.Build.props` is the package version. Consuming apps pin an exact version, so bump it for
every change to the library that an app should pick up.
