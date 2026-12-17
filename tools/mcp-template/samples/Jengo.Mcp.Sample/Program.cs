using System.Security.Claims;
using System.Text.Encodings.Web;
using Jengo.Mcp;
using Microsoft.AspNetCore.Authentication;
using Microsoft.Extensions.Options;

// A Jengo app that already has a REST API and API-key auth, and now gets an /mcp endpoint on top of it.
// Everything MCP-specific is the three lines marked (MCP).

// `dotnet run -- --new-key` prints a fresh API key and the hash that goes into configuration.
if (args.Contains("--new-key"))
{
    var newKey = McpApiKeys.Generate();
    Console.WriteLine($"API key (shown once, give it to the client): {newKey}");
    Console.WriteLine($"Sha256 (goes into Mcp:Auth:ApiKeys[].Sha256):  {McpApiKeys.Hash(newKey)}");
    return;
}

var builder = WebApplication.CreateBuilder(args);

// --- the app as it already is: a REST API guarded by API keys ------------------------------------
builder.Services.AddSingleton<NoteStore>();
builder.Services.AddAuthentication("ApiKey")
    .AddScheme<AuthenticationSchemeOptions, ApiKeyRestHandler>("ApiKey", _ => { });
builder.Services.AddAuthorization();

// (MCP) 1/3: register the MCP server. Tools, auth keys and options come from the "Mcp" section of appsettings.
builder.Services.AddJengoMcp(builder.Configuration);

var app = builder.Build();

app.UseAuthentication();
app.UseAuthorization();

app.MapGet("/api/notes", (NoteStore store, string? q, int? take) => Results.Ok(store.Search(q, take ?? 50)))
    .RequireAuthorization();
app.MapGet("/api/notes/{id:int}", (NoteStore store, int id) =>
        store.Find(id) is { } note ? Results.Ok(note) : Results.NotFound(new { error = $"No note with id {id}." }))
    .RequireAuthorization();
app.MapPost("/api/notes", (NoteStore store, NewNote body) => Results.Created("/api/notes", store.Add(body.Title)))
    .RequireAuthorization();

// (MCP) 2/3: map the endpoint. It is always authenticated; the app refuses to start if no auth is configured.
app.MapJengoMcp();

app.Run();

// (MCP) 3/3: nothing. The REST endpoints above become MCP tools through the "Mcp:Tools" configuration.

public record Note(int Id, string Title);
public record NewNote(string Title);

public sealed class NoteStore
{
    private readonly List<Note> _notes = new() { new(1, "Buy milk"), new(2, "Ship the MCP template") };
    public IEnumerable<Note> Search(string? q, int take) =>
        _notes.Where(n => string.IsNullOrEmpty(q) || n.Title.Contains(q, StringComparison.OrdinalIgnoreCase)).Take(take);
    public Note? Find(int id) => _notes.FirstOrDefault(n => n.Id == id);
    public Note Add(string title)
    {
        var note = new Note(_notes.Count + 1, title);
        _notes.Add(note);
        return note;
    }
}

/// <summary>
/// Stand-in for "the app's existing API-key authentication". It reuses the MCP key validators, so the REST API
/// and /mcp accept exactly the same keys. A real app usually already has this and instead exposes its key
/// store to MCP with <c>AddApiKeyValidator&lt;T&gt;()</c>.
/// </summary>
public sealed class ApiKeyRestHandler(
    IOptionsMonitor<AuthenticationSchemeOptions> options,
    ILoggerFactory logger,
    UrlEncoder encoder,
    IOptions<JengoMcpOptions> mcpOptions) : AuthenticationHandler<AuthenticationSchemeOptions>(options, logger, encoder)
{
    protected override async Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        var key = Request.Headers[mcpOptions.Value.Auth.ApiKeyHeader].ToString();
        if (key.Length == 0)
        {
            var authorization = Request.Headers.Authorization.ToString();
            if (authorization.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase)) key = authorization["Bearer ".Length..].Trim();
        }
        if (key.Length == 0) return AuthenticateResult.NoResult();

        foreach (var validator in Context.RequestServices.GetServices<IMcpApiKeyValidator>())
        {
            var principal = await validator.ValidateAsync(key, Context, Context.RequestAborted);
            if (principal != null) return AuthenticateResult.Success(new AuthenticationTicket(principal, Scheme.Name));
        }
        return AuthenticateResult.Fail("Invalid API key.");
    }
}
