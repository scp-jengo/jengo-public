# Jengo MCP template (3912): shipped, and the vendored-nupkg stale-cache trap

Task 3912 (JengoWork): shared MCP server template for Jengo apps. Shipped 2026-09-24 as
`<github-org>/jengo-mcp-template` PR #1 (library `Jengo.Mcp.AspNetCore`, sample, guide, CI) plus the pilot
retrofit `<github-org>/jengomail` PR #46 (JengoMail's own MCP server (3380) moved onto it). Both in review, nothing deployed.

## What the template is (so the next adopter does not re-derive it)

- `AddJengoMcp(configuration)` + `MapJengoMcp()`; options bind from the `Mcp` config section.
- Auth is enforced by construction: options validator fails startup with no auth mechanism, `MapJengoMcp` puts the endpoint
  behind an authorization policy and throws if it is marked AllowAnonymous. Mechanisms: API key (header or bearer),
  JWT from an authority (Audience mandatory), app-hosted opaque tokens via `IMcpBearerTokenValidator`.
- REST endpoint -> tool is config (`Mcp:Tools`); the caller's own credential is forwarded to the REST API.
- Escape hatch `IMcpToolProvider` (JengoMail uses it: its tools are in-process and scoped by the API key bound to the token).
- Remaining adopters: CoachOS (blocked on 3925), jengo-live-meeting (3710/3929/4002 already built their own).

## Traps found while building it

1. **Re-packing the same NuGet version is silently ignored on a machine that already restored it.** On this host the
   global-packages folder is `C:\Windows\System32\config\systemprofile\.nuget\packages` (dotnet runs as the service profile),
   NOT `~/.nuget/packages`. `rm -rf ~/.nuget/packages/<pkg>` deletes nothing and the next `dotnet test` happily uses the stale
   build. Find it with `dotnet nuget locals global-packages -l`; prove which build a project used by comparing `md5sum` of
   the DLL in `bin/` with the one inside the `.nupkg` (`unzip -p x.nupkg lib/net10.0/x.dll | md5sum`). The stale 1.0.0
   passed all 175 JengoMail tests, so a green run proved nothing until the hashes matched.
2. **Stateless streamable-http + SPA catch-all**: ModelContextProtocol.AspNetCore 2.2.0 defaults `Stateless=true`, and stateless
   mode leaves `GET`/`DELETE` on `/mcp` unmapped. Jengo apps end with `MapFallbackToFile`, so `GET /mcp` returns the SPA shell or
   404, and MCP clients read 404 as "session gone" and stop before listing tools. The template maps `GET`/`DELETE` to a
   405 (behind the same auth policy).
3. **`dotnet run` without launchSettings is Production.** A sample that ships its dev key in `appsettings.Development.json`
   needs `dotnet run --project X -- --environment Development`; in Production it correctly refuses to start (fail closed).
4. **MCP inspector CLI hides raw 401s**: `npx @modelcontextprotocol/inspector --cli <url> --transport http --method tools/list
   --header "X-Api-Key: ..."` works headless, but a rejected credential surfaces as `auth_required` (the client tries OAuth).
   Use curl for the raw status matrix and the inspector for tool list / tool call evidence.
5. A prior interrupted session left both worktrees dirty; file mtimes ~10 h old (and no live dotnet on those paths) was the
   evidence it was abandoned rather than concurrent. Checkpoint-commit, then continue.

## Live-verification recipe for a JengoMail-style app (reusable)

Boot the built DLL with `ASPNETCORE_ENVIRONMENT=Development Data__Dir=<temp> ASPNETCORE_URLS=http://<ip-address>:<port>` (dev user
bypass `Auth:DevUser`, email `<user>@localhost`), seed a `MailAccounts` row by sqlite, `GET /api/auth/login` (cookie),
`POST /api/apikeys`, `POST /mcp/register`, `POST /mcp/authorize` (form, approve, PKCE S256, do not follow the redirect), `POST
/mcp/token`, then run the inspector CLI with `Authorization: Bearer mcpt_...`. Revoke via `POST /api/apikeys/{id}/revoke` and
the same token must 401. Kill the app by its own PID only.

Related: [[jengomail-mcp-server-3380-refined-depends-on-3379]] (memory), knowledge/chatgpt-app-mcp-facade-pattern-2991.md,
knowledge/a client-insights-mcp-server-already-exists-3923.md.
