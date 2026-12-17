using System.Text.Json;
using Jengo.Mcp;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Hosting.Server;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;
using ModelContextProtocol.Client;

namespace Jengo.Mcp.AspNetCore.Tests;

/// <summary>
/// A tiny "existing app" with its own REST API (notes) protected by its own API key, plus the Jengo MCP
/// endpoint on top of it - configured exactly the way a real adopter would: tools in configuration,
/// keys hashed, REST calls looped back to the app itself.
/// </summary>
internal sealed class TestApp : IAsyncDisposable
{
    public const string FullKey = "jmcp_full-access-key";
    public const string ReadOnlyKey = "jmcp_read-only-key";

    public static readonly string ToolsJson = """
    {
      "Mcp": {
        "Tools": [
          { "Name": "list_notes", "Description": "List notes, optionally filtered.", "Method": "GET", "Path": "/api/notes",
            "RequiredScopes": ["notes:read"],
            "Parameters": {
              "q":    { "In": "query", "Type": "string", "Description": "Text to search for" },
              "tags": { "In": "query", "Type": "array", "ItemsType": "string", "Description": "Only notes with all of these tags" },
              "take": { "In": "query", "Type": "integer", "Description": "Max notes to return" } } },
          { "Name": "get_note", "Description": "Fetch one note by id.", "Method": "GET", "Path": "/api/notes/{id}",
            "RequiredScopes": ["notes:read"],
            "Parameters": { "id": { "In": "path", "Type": "integer", "Description": "Note id" } } },
          { "Name": "create_note", "Description": "Create a note.", "Method": "POST", "Path": "/api/notes",
            "RequiredScopes": ["notes:write"],
            "Parameters": {
              "title":    { "In": "body", "Type": "string", "Required": true, "Description": "Note title" },
              "priority": { "In": "body", "Type": "string", "Enum": ["low", "high"], "Description": "Priority" } } },
          { "Name": "delete_note", "Description": "Delete a note.", "Method": "DELETE", "Path": "/api/notes/{id}",
            "RequiredScopes": ["notes:write"],
            "Parameters": { "id": { "In": "path", "Type": "integer" } } },
          { "Name": "whoami", "Description": "Echo the credentials the REST API received.", "Method": "GET", "Path": "/api/whoami" },
          { "Name": "big_response", "Description": "Returns a large body.", "Method": "GET", "Path": "/api/big" }
        ]
      }
    }
    """;

    private TestApp(WebApplication app) => App = app;

    public WebApplication App { get; }

    public HttpClient Http => App.GetTestClient();

    /// <summary>Everything the REST API saw on <c>/api/whoami</c>-style calls, for pass-through assertions.</summary>
    public static async Task<TestApp> StartAsync(
        Action<IJengoMcpBuilder>? configureMcp = null,
        Action<JengoMcpOptions>? configureOptions = null,
        Action<IServiceCollection>? configureServices = null,
        bool defaultKeys = true,
        bool mapMcp = true,
        Action<IEndpointConventionBuilder>? configureEndpoint = null)
    {
        var builder = WebApplication.CreateBuilder();
        builder.WebHost.UseTestServer();
        builder.Logging.ClearProviders();
        builder.Configuration.AddJsonStream(new MemoryStream(System.Text.Encoding.UTF8.GetBytes(ToolsJson)));

        var services = builder.Services;
        var mcp = services.AddJengoMcp(builder.Configuration, options =>
        {
            options.ServerName = "Test notes app";
            if (defaultKeys)
            {
                options.Auth.ApiKeys.Add(Key("full", FullKey, "notes:read", "notes:write"));
                options.Auth.ApiKeys.Add(Key("readonly", ReadOnlyKey, "notes:read"));
            }
            configureOptions?.Invoke(options);
        });
        // Loop the tool calls back into this same in-process app.
        services.AddHttpClient(JengoMcpRestOptions.HttpClientName)
            .ConfigurePrimaryHttpMessageHandler(sp => ((TestServer)sp.GetRequiredService<IServer>()).CreateHandler());
        configureMcp?.Invoke(mcp);
        configureServices?.Invoke(services);

        var app = builder.Build();
        app.UseAuthentication();
        app.UseAuthorization();
        MapRestApi(app);
        if (mapMcp)
        {
            var endpoint = app.MapJengoMcp();
            configureEndpoint?.Invoke(endpoint);
        }
        // Like the SPA catch-all (MapFallbackToFile) most Jengo apps have; it must not swallow /mcp.
        app.MapFallback(() => Results.Text("spa shell", "text/html"));

        await app.StartAsync();
        return new TestApp(app);
    }

    public static McpConfigured Key(string id, string plaintext, params string[] scopes) => new(id, plaintext, scopes);

    public HttpClientTransport Transport(Dictionary<string, string>? headers = null) =>
        new(new HttpClientTransportOptions
        {
            Endpoint = new Uri("http://localhost/mcp"),
            TransportMode = HttpTransportMode.StreamableHttp,
            AdditionalHeaders = headers,
        }, Http, ownsHttpClient: false);

    public Task<McpClient> ConnectAsync(string apiKey) =>
        McpClient.CreateAsync(Transport(new() { ["X-Api-Key"] = apiKey }));

    public Task<McpClient> ConnectWithHeadersAsync(Dictionary<string, string> headers) =>
        McpClient.CreateAsync(Transport(headers));

    public async Task<HttpResponseMessage> PostInitializeAsync(Dictionary<string, string>? headers = null, string path = "/mcp")
    {
        using var request = new HttpRequestMessage(HttpMethod.Post, path)
        {
            Content = new StringContent(
                """{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"raw","version":"1"}}}""",
                System.Text.Encoding.UTF8, "application/json"),
        };
        request.Headers.Accept.ParseAdd("application/json");
        request.Headers.Accept.ParseAdd("text/event-stream");
        if (headers != null)
            foreach (var (name, value) in headers) request.Headers.TryAddWithoutValidation(name, value);
        return await Http.SendAsync(request);
    }

    public async ValueTask DisposeAsync()
    {
        await App.StopAsync();
        await App.DisposeAsync();
    }

    // --- the "existing app": a notes REST API guarded by its own API key ---------------------------

    private sealed record Note(int Id, string Title, string Priority, string[] Tags);

    private static void MapRestApi(WebApplication app)
    {
        var notes = new Dictionary<int, Note>
        {
            [1] = new(1, "Buy milk", "low", new[] { "home" }),
            [2] = new(2, "Ship MCP template", "high", new[] { "work", "mcp" }),
            [3] = new(3, "Write guide", "high", new[] { "work", "docs" }),
        };
        var nextId = 4;

        // The app's own key check - the same keys the MCP endpoint accepts; the REST API also accepts a bearer.
        app.Use(async (ctx, next) =>
        {
            if (ctx.Request.Path.StartsWithSegments("/api") && !ctx.Request.Path.StartsWithSegments("/api/whoami"))
            {
                var key = ctx.Request.Headers["X-Api-Key"].ToString();
                if (key.Length == 0)
                {
                    var authorization = ctx.Request.Headers.Authorization.ToString();
                    if (authorization.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase)) key = authorization["Bearer ".Length..];
                }
                if (key is not (FullKey or ReadOnlyKey or "jmcp_service-key"))
                {
                    ctx.Response.StatusCode = StatusCodes.Status401Unauthorized;
                    return;
                }
            }
            await next();
        });

        app.MapGet("/api/notes", (string? q, string[]? tags, int? take) =>
        {
            var result = notes.Values.AsEnumerable();
            if (!string.IsNullOrEmpty(q)) result = result.Where(n => n.Title.Contains(q, StringComparison.OrdinalIgnoreCase));
            if (tags is { Length: > 0 }) result = result.Where(n => tags.All(t => n.Tags.Contains(t)));
            return Results.Ok(result.Take(take ?? 100));
        });
        app.MapGet("/api/notes/{id:int}", (int id) => notes.TryGetValue(id, out var n) ? Results.Ok(n) : Results.NotFound(new { error = "no such note" }));
        app.MapPost("/api/notes", (JsonElement body) =>
        {
            var title = body.GetProperty("title").GetString() ?? "";
            var priority = body.TryGetProperty("priority", out var p) ? p.GetString() ?? "low" : "low";
            var note = new Note(nextId++, title, priority, Array.Empty<string>());
            notes[note.Id] = note;
            return Results.Created($"/api/notes/{note.Id}", note);
        });
        app.MapDelete("/api/notes/{id:int}", (int id) => notes.Remove(id) ? Results.NoContent() : Results.NotFound());
        app.MapGet("/api/whoami", (HttpContext ctx) => Results.Ok(new
        {
            apiKey = ctx.Request.Headers["X-Api-Key"].ToString(),
            authorization = ctx.Request.Headers.Authorization.ToString(),
        }));
        app.MapGet("/api/big", () => Results.Text(new string('x', 5000), "text/plain"));
    }

    /// <summary>Plain-text key definition, hashed when it reaches the options.</summary>
    internal sealed record McpConfigured(string Id, string Plaintext, string[] Scopes);
}

internal static class TestAppOptionsExtensions
{
    public static void Add(this List<McpConfiguredApiKey> keys, TestApp.McpConfigured key)
    {
        var configured = new McpConfiguredApiKey { Id = key.Id, Sha256 = McpApiKeys.Hash(key.Plaintext) };
        configured.Scopes.AddRange(key.Scopes);
        keys.Add(configured);
    }
}
