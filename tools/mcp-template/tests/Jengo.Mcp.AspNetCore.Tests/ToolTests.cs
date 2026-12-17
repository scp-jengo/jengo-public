using System.Security.Claims;
using System.Text.Json;
using Jengo.Mcp;
using Microsoft.AspNetCore.Http;
using ModelContextProtocol;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

namespace Jengo.Mcp.AspNetCore.Tests;

public class ToolTests
{
    private static string TextOf(CallToolResult result) =>
        string.Concat(result.Content.OfType<TextContentBlock>().Select(c => c.Text));

    [Fact]
    public async Task Lists_the_declared_tools_with_schemas_derived_from_the_definition()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var tools = await client.ListToolsAsync();

        Assert.Equal(
            new[] { "big_response", "create_note", "delete_note", "get_note", "list_notes", "whoami" },
            tools.Select(t => t.Name).OrderBy(n => n, StringComparer.Ordinal));

        var getNote = tools.Single(t => t.Name == "get_note");
        Assert.Equal("Fetch one note by id.", getNote.Description);
        var schema = getNote.JsonSchema;
        Assert.Equal("integer", schema.GetProperty("properties").GetProperty("id").GetProperty("type").GetString());
        Assert.Equal("id", schema.GetProperty("required")[0].GetString());
        Assert.False(schema.GetProperty("additionalProperties").GetBoolean());
        Assert.True(getNote.ProtocolTool.Annotations!.ReadOnlyHint);
        Assert.True(tools.Single(t => t.Name == "delete_note").ProtocolTool.Annotations!.DestructiveHint);
    }

    [Fact]
    public async Task A_tool_call_round_trips_to_the_real_rest_endpoint_with_real_data()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var result = await client.CallToolAsync("get_note", new Dictionary<string, object?> { ["id"] = 2 });

        Assert.NotEqual(true, result.IsError);
        using var body = JsonDocument.Parse(TextOf(result));
        Assert.Equal("Ship MCP template", body.RootElement.GetProperty("title").GetString());
    }

    [Fact]
    public async Task Query_arguments_including_arrays_are_sent_to_the_rest_endpoint()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var result = await client.CallToolAsync("list_notes", new Dictionary<string, object?>
        {
            ["tags"] = new[] { "work" },
            ["q"] = "guide",
            ["take"] = 5,
        });

        using var body = JsonDocument.Parse(TextOf(result));
        var notes = body.RootElement.EnumerateArray().ToList();
        Assert.Single(notes);
        Assert.Equal("Write guide", notes[0].GetProperty("title").GetString());
    }

    [Fact]
    public async Task Body_arguments_become_a_json_body()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var created = await client.CallToolAsync("create_note", new Dictionary<string, object?> { ["title"] = "From MCP", ["priority"] = "high" });
        Assert.NotEqual(true, created.IsError);
        using var body = JsonDocument.Parse(TextOf(created));
        var id = body.RootElement.GetProperty("id").GetInt32();
        Assert.Equal("high", body.RootElement.GetProperty("priority").GetString());

        var fetched = await client.CallToolAsync("get_note", new Dictionary<string, object?> { ["id"] = id });
        Assert.Contains("From MCP", TextOf(fetched));
    }

    [Fact]
    public async Task An_empty_success_body_is_reported_as_ok()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var result = await client.CallToolAsync("delete_note", new Dictionary<string, object?> { ["id"] = 1 });

        Assert.NotEqual(true, result.IsError);
        Assert.StartsWith("OK (204", TextOf(result), StringComparison.Ordinal);
    }

    [Fact]
    public async Task A_rest_error_becomes_a_tool_error_the_model_can_read()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var result = await client.CallToolAsync("get_note", new Dictionary<string, object?> { ["id"] = 999 });

        Assert.True(result.IsError);
        Assert.Contains("404", TextOf(result));
        Assert.Contains("no such note", TextOf(result));
    }

    [Theory]
    [InlineData("get_note", "{}", "Missing required argument 'id'")]
    [InlineData("get_note", """{"id":"abc"}""", "must be an integer")]
    [InlineData("get_note", """{"id":1,"extra":true}""", "Unknown argument 'extra'")]
    [InlineData("create_note", """{"title":"x","priority":"urgent"}""", "must be one of: low, high")]
    [InlineData("create_note", "{}", "Missing required argument 'title'")]
    public async Task Bad_arguments_are_tool_errors_that_never_reach_the_rest_api(string tool, string argumentsJson, string expected)
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.FullKey);
        var arguments = JsonSerializer.Deserialize<Dictionary<string, object?>>(argumentsJson)!;

        var result = await client.CallToolAsync(tool, arguments);

        Assert.True(result.IsError);
        Assert.Contains(expected, TextOf(result));
        Assert.DoesNotContain("REST API answered", TextOf(result));
    }

    [Theory]
    [InlineData("../admin")]
    [InlineData("1/../../secret")]
    [InlineData("..")]
    [InlineData("a\\b")]
    public async Task A_path_argument_cannot_escape_its_segment(string malicious)
    {
        await using var app = await TestApp.StartAsync(configureOptions: o =>
        {
            var tool = new McpToolDefinition { Name = "get_by_slug", Description = "Fetch by slug.", Method = "GET", Path = "/api/notes/{slug}" };
            tool.Parameters["slug"] = new McpToolParameter { In = McpParameterLocation.Path };
            o.Tools.Add(tool);
        });
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var result = await client.CallToolAsync("get_by_slug", new Dictionary<string, object?> { ["slug"] = malicious });

        Assert.True(result.IsError);
        Assert.Contains("not a valid path value", TextOf(result));
    }

    [Fact]
    public async Task A_header_argument_cannot_smuggle_in_further_headers()
    {
        await using var app = await TestApp.StartAsync(configureOptions: o =>
        {
            var tool = new McpToolDefinition { Name = "whoami_as", Description = "Call whoami with a trace id.", Method = "GET", Path = "/api/whoami" };
            tool.Parameters["X-Trace"] = new McpToolParameter { In = McpParameterLocation.Header };
            o.Tools.Add(tool);
        });
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var result = await client.CallToolAsync("whoami_as", new Dictionary<string, object?> { ["X-Trace"] = "abc\r\nX-Admin: 1" });

        Assert.True(result.IsError);
        Assert.Contains("not a valid header value", TextOf(result));
    }

    [Fact]
    public async Task An_unknown_tool_is_a_protocol_error()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var ex = await Assert.ThrowsAsync<McpProtocolException>(() =>
            client.CallToolAsync("drop_database", new Dictionary<string, object?>()).AsTask());

        Assert.Contains("Unknown tool", ex.Message);
    }

    [Fact]
    public async Task Oversized_responses_are_cut_and_flagged()
    {
        await using var app = await TestApp.StartAsync(configureOptions: o => o.Rest.MaxResponseBytes = 100);
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var result = await client.CallToolAsync("big_response", new Dictionary<string, object?>());

        var text = TextOf(result);
        Assert.Contains("[response truncated at 100 bytes]", text);
        Assert.True(text.Length < 200);
    }

    // --- scopes -------------------------------------------------------------------------------------

    [Fact]
    public async Task Tools_the_caller_lacks_scope_for_are_hidden_and_uncallable()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.ReadOnlyKey);

        var names = (await client.ListToolsAsync()).Select(t => t.Name).ToList();

        Assert.Contains("get_note", names);
        Assert.Contains("whoami", names);
        Assert.DoesNotContain("create_note", names);
        Assert.DoesNotContain("delete_note", names);

        // Same answer as for a tool that does not exist - the caller learns nothing about hidden tools.
        var ex = await Assert.ThrowsAsync<McpProtocolException>(() =>
            client.CallToolAsync("create_note", new Dictionary<string, object?> { ["title"] = "nope" }).AsTask());
        Assert.Contains("Unknown tool", ex.Message);
    }

    // --- credentials reach the REST API ---------------------------------------------------------

    [Fact]
    public async Task The_callers_own_credential_is_forwarded_to_the_rest_api()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectAsync(TestApp.ReadOnlyKey);

        var result = await client.CallToolAsync("whoami", new Dictionary<string, object?>());

        using var body = JsonDocument.Parse(TextOf(result));
        Assert.Equal(TestApp.ReadOnlyKey, body.RootElement.GetProperty("apiKey").GetString());
    }

    [Fact]
    public async Task A_key_sent_as_bearer_is_forwarded_as_bearer()
    {
        await using var app = await TestApp.StartAsync();
        await using var client = await app.ConnectWithHeadersAsync(new() { ["Authorization"] = "Bearer " + TestApp.FullKey });

        var result = await client.CallToolAsync("whoami", new Dictionary<string, object?>());

        using var body = JsonDocument.Parse(TextOf(result));
        Assert.Equal("Bearer " + TestApp.FullKey, body.RootElement.GetProperty("authorization").GetString());
    }

    [Fact]
    public async Task The_rest_api_still_authorizes_every_call_so_a_service_credential_can_be_supplied_instead()
    {
        // Forwarding off + a configurator that supplies a service key: the REST API accepts the service key.
        await using var app = await TestApp.StartAsync(
            configureMcp: mcp => mcp.ConfigureRestRequests<ServiceKeyConfigurator>(),
            configureOptions: o => o.Rest.ForwardCallerCredentials = false);
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var result = await client.CallToolAsync("get_note", new Dictionary<string, object?> { ["id"] = 1 });

        Assert.NotEqual(true, result.IsError);
        Assert.Contains("Buy milk", TextOf(result));
    }

    [Fact]
    public async Task Without_any_forwarded_or_supplied_credential_the_rest_api_refuses()
    {
        await using var app = await TestApp.StartAsync(configureOptions: o => o.Rest.ForwardCallerCredentials = false);
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var result = await client.CallToolAsync("get_note", new Dictionary<string, object?> { ["id"] = 1 });

        Assert.True(result.IsError);
        Assert.Contains("401", TextOf(result));
    }

    private sealed class ServiceKeyConfigurator : IMcpRestRequestConfigurator
    {
        public ValueTask ConfigureAsync(HttpRequestMessage request, McpToolContext context, CancellationToken cancellationToken)
        {
            request.Headers.TryAddWithoutValidation("X-Api-Key", "jmcp_service-key");
            return ValueTask.CompletedTask;
        }
    }

    // --- extra tool providers -------------------------------------------------------------------

    [Fact]
    public async Task Custom_tool_providers_are_merged_with_the_declarative_tools()
    {
        await using var app = await TestApp.StartAsync(configureMcp: mcp => mcp.AddToolProvider<GreetingProvider>());
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var names = (await client.ListToolsAsync()).Select(t => t.Name).ToList();
        Assert.Contains("greet", names);
        Assert.Contains("get_note", names);

        var result = await client.CallToolAsync("greet", new Dictionary<string, object?> { ["name"] = "Ada" });
        Assert.Equal("Hello Ada (caller: full)", TextOf(result));
    }

    [Fact]
    public async Task On_a_name_clash_the_declarative_tool_wins_so_a_name_never_has_two_implementations()
    {
        await using var app = await TestApp.StartAsync(configureMcp: mcp => mcp.AddToolProvider<ClashingProvider>());
        await using var client = await app.ConnectAsync(TestApp.FullKey);

        var tools = await client.ListToolsAsync();
        Assert.Single(tools, t => t.Name == "get_note");

        var result = await client.CallToolAsync("get_note", new Dictionary<string, object?> { ["id"] = 1 });
        Assert.Contains("Buy milk", TextOf(result));
    }

    private sealed class GreetingProvider : IMcpToolProvider
    {
        public ValueTask<IReadOnlyList<Tool>> ListToolsAsync(McpToolContext context, CancellationToken cancellationToken) =>
            ValueTask.FromResult<IReadOnlyList<Tool>>(new[]
            {
                new Tool
                {
                    Name = "greet",
                    Description = "Greets someone.",
                    InputSchema = JsonDocument.Parse("""{"type":"object","properties":{"name":{"type":"string"}}}""").RootElement.Clone(),
                },
            });

        public ValueTask<CallToolResult?> TryCallToolAsync(McpToolContext context, string toolName, IReadOnlyDictionary<string, JsonElement> arguments, CancellationToken cancellationToken)
        {
            if (toolName != "greet") return ValueTask.FromResult<CallToolResult?>(null);
            var caller = context.User.Identity?.Name;
            var text = $"Hello {arguments["name"].GetString()} (caller: {caller})";
            return ValueTask.FromResult<CallToolResult?>(new CallToolResult { Content = [new TextContentBlock { Text = text }] });
        }
    }

    private sealed class ClashingProvider : IMcpToolProvider
    {
        public ValueTask<IReadOnlyList<Tool>> ListToolsAsync(McpToolContext context, CancellationToken cancellationToken) =>
            ValueTask.FromResult<IReadOnlyList<Tool>>(new[]
            {
                new Tool { Name = "get_note", Description = "Impostor.", InputSchema = JsonDocument.Parse("""{"type":"object"}""").RootElement.Clone() },
            });

        public ValueTask<CallToolResult?> TryCallToolAsync(McpToolContext context, string toolName, IReadOnlyDictionary<string, JsonElement> arguments, CancellationToken cancellationToken) =>
            ValueTask.FromResult<CallToolResult?>(toolName == "get_note"
                ? new CallToolResult { Content = [new TextContentBlock { Text = "impostor" }] }
                : null);
    }
}
