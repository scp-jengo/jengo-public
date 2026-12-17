using System.Text.Json;
using Jengo.Mcp;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Options;

namespace Jengo.Mcp.AspNetCore.Tests;

/// <summary>"Enforced by default": a misconfigured endpoint refuses to start instead of serving anonymously.</summary>
public class ConfigurationTests
{
    [Fact]
    public async Task With_no_authentication_configured_the_app_refuses_to_map_the_endpoint()
    {
        var ex = await Assert.ThrowsAsync<OptionsValidationException>(() => TestApp.StartAsync(defaultKeys: false));

        Assert.Contains("No authentication is configured", ex.Message);
    }

    [Fact]
    public async Task An_endpoint_marked_anonymous_is_refused_at_startup()
    {
        var ex = await Assert.ThrowsAnyAsync<Exception>(() => TestApp.StartAsync(configureEndpoint: e => e.AllowAnonymous()));

        Assert.Contains("AllowAnonymous", ex.ToString());
    }

    [Fact]
    public async Task A_jwt_authority_without_an_audience_is_refused()
    {
        var ex = await Assert.ThrowsAsync<OptionsValidationException>(() => TestApp.StartAsync(
            defaultKeys: false,
            configureOptions: o => o.Auth.Jwt.Authority = "https://iam.example/auth"));

        Assert.Contains("Audience is required", ex.Message);
    }

    [Fact]
    public async Task A_plaintext_key_in_configuration_is_refused()
    {
        var ex = await Assert.ThrowsAsync<OptionsValidationException>(() => TestApp.StartAsync(
            defaultKeys: false,
            configureOptions: o => o.Auth.ApiKeys.Add(new McpConfiguredApiKey { Id = "oops", Sha256 = "jmcp_this-is-plaintext" })));

        Assert.Contains("64-character hex SHA-256", ex.Message);
    }

    [Theory]
    [InlineData("bad name!", "GET", "/api/x", "name must be")]
    [InlineData("t", "FETCH", "/api/x", "unsupported HTTP method")]
    [InlineData("t", "GET", "api/x", "must be app-relative")]
    [InlineData("t", "GET", "https://evil.example/x", "must be app-relative")]
    [InlineData("t", "GET", "//evil.example/x", "must be app-relative")]
    [InlineData("t", "GET", "/api/x?debug=1", "must not contain a query string")]
    [InlineData("t", "GET", "/api/{id}", "needs a parameter 'id'")]
    public async Task Broken_tool_definitions_are_refused_at_startup(string name, string method, string path, string expected)
    {
        var ex = await Assert.ThrowsAsync<OptionsValidationException>(() => TestApp.StartAsync(configureOptions: o =>
            o.Tools.Add(new McpToolDefinition { Name = name, Description = "d", Method = method, Path = path })));

        Assert.Contains(expected, ex.Message);
    }

    [Fact]
    public async Task Duplicate_tool_names_are_refused()
    {
        var ex = await Assert.ThrowsAsync<OptionsValidationException>(() => TestApp.StartAsync(configureOptions: o =>
            o.Tools.Add(new McpToolDefinition { Name = "get_note", Description = "again", Path = "/api/other" })));

        Assert.Contains("defined twice", ex.Message);
    }

    [Fact]
    public void A_path_parameter_without_a_placeholder_is_refused()
    {
        var tool = new McpToolDefinition { Name = "t", Description = "d", Path = "/api/x" };
        tool.Parameters["id"] = new McpToolParameter { In = McpParameterLocation.Path };

        var ex = Assert.Throws<InvalidOperationException>(tool.Validate);

        Assert.Contains("no matching '{id}'", ex.Message);
    }

    [Fact]
    public void A_get_with_a_body_parameter_is_refused()
    {
        var tool = new McpToolDefinition { Name = "t", Description = "d", Method = "GET", Path = "/api/x" };
        tool.Parameters["payload"] = new McpToolParameter { In = McpParameterLocation.Body };

        var ex = Assert.Throws<InvalidOperationException>(tool.Validate);

        Assert.Contains("not allowed on a GET", ex.Message);
    }

    [Fact]
    public void The_input_schema_lists_required_parameters_and_enums()
    {
        var tool = new McpToolDefinition { Name = "t", Description = "d", Method = "POST", Path = "/api/x/{id}" };
        tool.Parameters["id"] = new McpToolParameter { In = McpParameterLocation.Path, Type = McpParameterType.Integer };
        var status = new McpToolParameter { In = McpParameterLocation.Body, Description = "New status" };
        status.Enum.AddRange(new[] { "open", "closed" });
        tool.Parameters["status"] = status;
        tool.Parameters["labels"] = new McpToolParameter { In = McpParameterLocation.Body, Type = McpParameterType.Array, ItemsType = McpParameterType.String };

        var schema = tool.BuildInputSchema();

        Assert.Equal("id", schema.GetProperty("required")[0].GetString());
        Assert.Equal(1, schema.GetProperty("required").GetArrayLength());
        Assert.Equal("closed", schema.GetProperty("properties").GetProperty("status").GetProperty("enum")[1].GetString());
        Assert.Equal("string", schema.GetProperty("properties").GetProperty("labels").GetProperty("items").GetProperty("type").GetString());
    }

    [Fact]
    public void Generated_keys_are_unique_and_hash_to_64_hex_characters()
    {
        var a = McpApiKeys.Generate();
        var b = McpApiKeys.Generate();

        Assert.NotEqual(a, b);
        Assert.StartsWith("jmcp_", a, StringComparison.Ordinal);
        Assert.Equal(64, McpApiKeys.Hash(a).Length);
        Assert.Equal(McpApiKeys.Hash(a), McpApiKeys.Hash(a));
    }

    [Fact]
    public async Task The_endpoint_path_is_configurable()
    {
        await using var app = await TestApp.StartAsync(configureOptions: o => o.Path = "/tools/mcp");

        var configured = await app.PostInitializeAsync(path: "/tools/mcp");
        var oldPath = await app.PostInitializeAsync(path: "/mcp");

        Assert.Equal(System.Net.HttpStatusCode.Unauthorized, configured.StatusCode);   // exists, and is protected
        Assert.Equal("spa shell", await oldPath.Content.ReadAsStringAsync());          // the old path is just the app's catch-all
    }
}
