using System.Net;
using System.Security.Claims;
using System.Text;
using System.Text.Json;
using Jengo.Mcp;
using Microsoft.AspNetCore.Http;
using Microsoft.IdentityModel.JsonWebTokens;
using Microsoft.IdentityModel.Tokens;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

namespace Jengo.Mcp.AspNetCore.Tests;

public class AuthTests
{
    // --- API key ------------------------------------------------------------------------------------

    [Fact]
    public async Task A_missing_credential_is_rejected_with_a_401_challenge_pointing_at_the_resource_metadata()
    {
        await using var app = await TestApp.StartAsync();

        var response = await app.PostInitializeAsync();

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
        var challenge = string.Join(" ", response.Headers.WwwAuthenticate.Select(h => h.ToString()));
        Assert.Contains("Bearer", challenge);
        Assert.Contains("resource_metadata", challenge);
    }

    [Theory]
    [InlineData("jmcp_wrong")]
    [InlineData("")]
    [InlineData("jmcp_full-access-key ")] // trailing space is trimmed, so this one is the only valid-looking variant
    public async Task A_wrong_api_key_is_rejected(string key)
    {
        await using var app = await TestApp.StartAsync();
        var trimmedIsValid = key.Trim() == TestApp.FullKey;

        var response = await app.PostInitializeAsync(new() { ["X-Api-Key"] = key });

        Assert.Equal(trimmedIsValid ? HttpStatusCode.OK : HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task A_valid_api_key_header_connects_a_real_mcp_client()
    {
        await using var app = await TestApp.StartAsync();

        await using var client = await app.ConnectAsync(TestApp.FullKey);

        Assert.Equal("Test notes app", client.ServerInfo.Name);
    }

    [Fact]
    public async Task A_client_with_a_wrong_key_cannot_connect()
    {
        await using var app = await TestApp.StartAsync();

        await Assert.ThrowsAnyAsync<Exception>(() => app.ConnectAsync("jmcp_wrong"));
    }

    [Fact]
    public async Task A_key_that_is_a_valid_key_of_another_shape_is_not_accepted()
    {
        // The stored value is a hash; presenting the hash itself must not authenticate.
        await using var app = await TestApp.StartAsync();

        var response = await app.PostInitializeAsync(new() { ["X-Api-Key"] = McpApiKeys.Hash(TestApp.FullKey) });

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task An_api_key_can_travel_as_a_bearer_token_for_clients_that_only_send_authorization()
    {
        await using var app = await TestApp.StartAsync();

        var response = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer " + TestApp.FullKey });

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
    }

    [Fact]
    public async Task Bearer_api_keys_can_be_switched_off()
    {
        await using var app = await TestApp.StartAsync(configureOptions: o => o.Auth.AcceptApiKeyAsBearer = false);

        var response = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer " + TestApp.FullKey });

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task A_non_bearer_authorization_scheme_is_not_a_credential()
    {
        await using var app = await TestApp.StartAsync();

        var response = await app.PostInitializeAsync(new() { ["Authorization"] = "Basic " + Convert.ToBase64String(Encoding.UTF8.GetBytes("a:b")) });

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task A_custom_api_key_header_name_is_honoured()
    {
        await using var app = await TestApp.StartAsync(configureOptions: o => o.Auth.ApiKeyHeader = "X-Tenant-Key");

        var wrongHeader = await app.PostInitializeAsync(new() { ["X-Api-Key"] = TestApp.FullKey });
        var rightHeader = await app.PostInitializeAsync(new() { ["X-Tenant-Key"] = TestApp.FullKey });

        Assert.Equal(HttpStatusCode.Unauthorized, wrongHeader.StatusCode);
        Assert.Equal(HttpStatusCode.OK, rightHeader.StatusCode);
    }

    [Fact]
    public async Task An_app_supplied_key_store_is_consulted_via_the_validator_interface()
    {
        await using var app = await TestApp.StartAsync(
            configureMcp: mcp => mcp.AddApiKeyValidator<DatabaseKeyValidator>(),
            defaultKeys: false);

        var ok = await app.PostInitializeAsync(new() { ["X-Api-Key"] = "db-key" });
        var wrong = await app.PostInitializeAsync(new() { ["X-Api-Key"] = "other" });

        Assert.Equal(HttpStatusCode.OK, ok.StatusCode);
        Assert.Equal(HttpStatusCode.Unauthorized, wrong.StatusCode);
    }

    private sealed class DatabaseKeyValidator : IMcpApiKeyValidator
    {
        public ValueTask<ClaimsPrincipal?> ValidateAsync(string apiKey, HttpContext httpContext, CancellationToken cancellationToken) =>
            ValueTask.FromResult<ClaimsPrincipal?>(apiKey == "db-key" ? McpPrincipal.Create("ApiKey", "db-user", new[] { "notes:read" }) : null);
    }

    // --- OAuth2 bearer: JWT ---------------------------------------------------------------------

    private const string Issuer = "https://iam.test";
    private const string Audience = "notes-mcp";
    private static readonly SymmetricSecurityKey SigningKey = new(Encoding.UTF8.GetBytes("0123456789-0123456789-0123456789-01"));

    private static Task<TestApp> StartWithJwtAsync(Action<JengoMcpOptions>? configureOptions = null) =>
        TestApp.StartAsync(
            configureMcp: mcp => mcp.ConfigureJwtBearer(jwt =>
            {
                jwt.TokenValidationParameters.ValidIssuer = Issuer;
                jwt.TokenValidationParameters.ValidAudience = Audience;
                jwt.TokenValidationParameters.IssuerSigningKey = SigningKey;
            }),
            configureOptions: configureOptions);

    private static string Jwt(
        string audience = Audience,
        string issuer = Issuer,
        SecurityKey? key = null,
        DateTime? expires = null,
        string? scope = "notes:read")
    {
        var claims = new Dictionary<string, object> { ["sub"] = "user-42", ["name"] = "Ada" };
        if (scope != null) claims["scope"] = scope;
        return new JsonWebTokenHandler().CreateToken(new SecurityTokenDescriptor
        {
            Issuer = issuer,
            Audience = audience,
            Claims = claims,
            NotBefore = DateTime.UtcNow.AddMinutes(-10),
            Expires = expires ?? DateTime.UtcNow.AddMinutes(10),
            SigningCredentials = new SigningCredentials(key ?? SigningKey, SecurityAlgorithms.HmacSha256),
        });
    }

    [Fact]
    public async Task A_valid_oauth2_access_token_connects_and_its_scopes_drive_tool_visibility()
    {
        await using var app = await StartWithJwtAsync();

        await using var client = await app.ConnectWithHeadersAsync(new() { ["Authorization"] = "Bearer " + Jwt(scope: "notes:read") });

        var names = (await client.ListToolsAsync()).Select(t => t.Name).ToList();
        Assert.Contains("get_note", names);
        Assert.DoesNotContain("create_note", names);
    }

    [Fact]
    public async Task The_access_token_is_forwarded_to_the_rest_api_as_the_callers_credential()
    {
        await using var app = await StartWithJwtAsync();
        var token = Jwt();
        await using var client = await app.ConnectWithHeadersAsync(new() { ["Authorization"] = "Bearer " + token });

        var result = await client.CallToolAsync("whoami", new Dictionary<string, object?>());

        using var body = JsonDocument.Parse(string.Concat(result.Content.OfType<TextContentBlock>().Select(c => c.Text)));
        Assert.Equal("Bearer " + token, body.RootElement.GetProperty("authorization").GetString());
    }

    [Fact]
    public async Task A_token_for_a_different_audience_is_rejected()
    {
        await using var app = await StartWithJwtAsync();

        var response = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer " + Jwt(audience: "some-other-api") });

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task A_token_from_a_different_issuer_is_rejected()
    {
        await using var app = await StartWithJwtAsync();

        var response = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer " + Jwt(issuer: "https://evil.test") });

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task A_token_signed_with_another_key_is_rejected()
    {
        await using var app = await StartWithJwtAsync();
        var otherKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes("a-completely-different-key-of-32-bytes!"));

        var response = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer " + Jwt(key: otherKey) });

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task An_expired_token_is_rejected()
    {
        await using var app = await StartWithJwtAsync();
        var expired = Jwt(expires: DateTime.UtcNow.AddMinutes(-5));

        var response = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer " + expired });

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task A_malformed_token_is_rejected()
    {
        await using var app = await StartWithJwtAsync();

        var response = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer aaa.bbb.ccc" });

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task Jwt_and_api_keys_can_be_offered_side_by_side()
    {
        await using var app = await StartWithJwtAsync();

        var withKey = await app.PostInitializeAsync(new() { ["X-Api-Key"] = TestApp.FullKey });
        var withJwt = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer " + Jwt() });

        Assert.Equal(HttpStatusCode.OK, withKey.StatusCode);
        Assert.Equal(HttpStatusCode.OK, withJwt.StatusCode);
    }

    // --- OAuth2 bearer: app-hosted authorization server (opaque tokens) --------------------------

    [Fact]
    public async Task Opaque_tokens_from_an_app_hosted_authorization_server_are_checked_by_the_apps_validator()
    {
        await using var app = await TestApp.StartAsync(
            configureMcp: mcp => mcp.AddBearerTokenValidator<OpaqueTokenValidator>(),
            defaultKeys: false);

        var ok = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer opaque-good" });
        var bad = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer opaque-revoked" });

        Assert.Equal(HttpStatusCode.OK, ok.StatusCode);
        Assert.Equal(HttpStatusCode.Unauthorized, bad.StatusCode);
    }

    private sealed class OpaqueTokenValidator : IMcpBearerTokenValidator
    {
        public ValueTask<ClaimsPrincipal?> ValidateAsync(string bearerToken, HttpContext httpContext, CancellationToken cancellationToken) =>
            ValueTask.FromResult<ClaimsPrincipal?>(bearerToken == "opaque-good" ? McpPrincipal.Create("OAuth", "opaque-user", new[] { "notes:read" }) : null);
    }

    [Fact]
    public async Task A_validator_that_throws_fails_closed()
    {
        await using var app = await TestApp.StartAsync(
            configureMcp: mcp => mcp.AddBearerTokenValidator<ThrowingValidator>(),
            defaultKeys: false);

        var response = await app.PostInitializeAsync(new() { ["Authorization"] = "Bearer anything" });

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    private sealed class ThrowingValidator : IMcpBearerTokenValidator
    {
        public ValueTask<ClaimsPrincipal?> ValidateAsync(string bearerToken, HttpContext httpContext, CancellationToken cancellationToken) =>
            throw new InvalidOperationException("database is down");
    }

    // --- discovery ------------------------------------------------------------------------------

    [Fact]
    public async Task Protected_resource_metadata_names_the_configured_authorization_server()
    {
        await using var app = await TestApp.StartAsync(configureOptions: o =>
        {
            o.Auth.ResourceMetadata.AuthorizationServers.Add("https://iam.example/auth");
            o.Auth.ResourceMetadata.ScopesSupported.Add("notes:read");
        });

        var response = await app.Http.GetAsync("/.well-known/oauth-protected-resource");

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        using var body = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
        Assert.Equal("https://iam.example/auth", body.RootElement.GetProperty("authorization_servers")[0].GetString());
        Assert.Equal("notes:read", body.RootElement.GetProperty("scopes_supported")[0].GetString());
    }

    [Fact]
    public async Task An_app_that_hosts_its_own_authorization_server_advertises_its_own_origin()
    {
        await using var app = await TestApp.StartAsync(configureOptions: o => o.Auth.ResourceMetadata.SelfIsAuthorizationServer = true);

        var response = await app.Http.GetAsync("/.well-known/oauth-protected-resource");

        using var body = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
        Assert.Equal("http://localhost", body.RootElement.GetProperty("authorization_servers")[0].GetString());
    }

    [Theory]
    [InlineData("GET")]
    [InlineData("DELETE")]
    public async Task Stateless_endpoint_answers_405_instead_of_leaking_into_an_spa_catch_all(string method)
    {
        await using var app = await TestApp.StartAsync();

        using var request = new HttpRequestMessage(new HttpMethod(method), "/mcp");
        request.Headers.TryAddWithoutValidation("X-Api-Key", TestApp.FullKey);
        request.Headers.Accept.ParseAdd("text/event-stream");
        var response = await app.Http.SendAsync(request);

        Assert.Equal(HttpStatusCode.MethodNotAllowed, response.StatusCode);
        Assert.Contains("POST", response.Content.Headers.Allow);
    }

    [Fact]
    public async Task The_405_for_get_is_also_behind_authentication()
    {
        await using var app = await TestApp.StartAsync();

        var response = await app.Http.GetAsync("/mcp");

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }
}
