using System.Security.Claims;
using System.Text.Json;
using ModelContextProtocol.Protocol;

namespace Jengo.Mcp;

/// <summary>
/// Validates an API key presented to <c>/mcp</c> (<c>X-Api-Key</c> header, or as a bearer token when
/// <see cref="JengoMcpAuthOptions.AcceptApiKeyAsBearer"/> is on). Implement this over the app's existing
/// key store so MCP and the REST API accept exactly the same keys. Registered as scoped, so it may
/// take a DbContext.
/// </summary>
public interface IMcpApiKeyValidator
{
    /// <summary>Returns the caller's principal when the key is valid and active, or <c>null</c> when it is not.</summary>
    ValueTask<ClaimsPrincipal?> ValidateAsync(string apiKey, HttpContext httpContext, CancellationToken cancellationToken);
}

/// <summary>
/// Validates an OAuth2 bearer token that is not a JWT the configured authority issued - typically an
/// opaque access token from an authorization server the app hosts itself. Registered as scoped.
/// Return <c>null</c> for "not mine / not valid" so the next validator (or the JWT check) gets a turn.
/// </summary>
public interface IMcpBearerTokenValidator
{
    /// <summary>Returns the caller's principal when the token is valid, or <c>null</c> when it is not.</summary>
    ValueTask<ClaimsPrincipal?> ValidateAsync(string bearerToken, HttpContext httpContext, CancellationToken cancellationToken);
}

/// <summary>What a tool provider knows about the current call.</summary>
/// <param name="HttpContext">The HTTP request carrying the MCP message.</param>
/// <param name="User">The authenticated caller.</param>
/// <param name="Services">Request-scoped services.</param>
public sealed record McpToolContext(HttpContext HttpContext, ClaimsPrincipal User, IServiceProvider Services);

/// <summary>
/// A source of MCP tools. The declarative REST tools are one provider; implement this to expose
/// tools that are not a plain REST call (in-process services, per-caller tool lists). Registered as scoped.
/// </summary>
public interface IMcpToolProvider
{
    /// <summary>Tools visible to this caller. Called on every <c>tools/list</c>, so it may differ per caller.</summary>
    ValueTask<IReadOnlyList<Tool>> ListToolsAsync(McpToolContext context, CancellationToken cancellationToken);

    /// <summary>
    /// Runs <paramref name="toolName"/> if this provider owns it and the caller may use it, otherwise
    /// returns <c>null</c> so the next provider is asked.
    /// </summary>
    ValueTask<CallToolResult?> TryCallToolAsync(
        McpToolContext context,
        string toolName,
        IReadOnlyDictionary<string, JsonElement> arguments,
        CancellationToken cancellationToken);
}

/// <summary>Adjusts the outgoing REST request of a declarative tool (extra headers, on-behalf-of, service credentials).</summary>
public interface IMcpRestRequestConfigurator
{
    /// <summary>Called after the tool's own headers and the forwarded caller credentials are applied.</summary>
    ValueTask ConfigureAsync(HttpRequestMessage request, McpToolContext context, CancellationToken cancellationToken);
}

/// <summary>Builder returned by <c>AddJengoMcp</c> for wiring app-specific pieces.</summary>
public interface IJengoMcpBuilder
{
    /// <summary>The service collection being configured.</summary>
    IServiceCollection Services { get; }

    /// <summary>Accept API keys checked by <typeparamref name="TValidator"/> (the app's own key store).</summary>
    IJengoMcpBuilder AddApiKeyValidator<TValidator>() where TValidator : class, IMcpApiKeyValidator;

    /// <summary>Accept opaque bearer tokens checked by <typeparamref name="TValidator"/> (an app-hosted authorization server).</summary>
    IJengoMcpBuilder AddBearerTokenValidator<TValidator>() where TValidator : class, IMcpBearerTokenValidator;

    /// <summary>Add a tool source beyond the declarative REST tools.</summary>
    IJengoMcpBuilder AddToolProvider<TProvider>() where TProvider : class, IMcpToolProvider;

    /// <summary>Customise the outgoing REST request of declarative tools.</summary>
    IJengoMcpBuilder ConfigureRestRequests<TConfigurator>() where TConfigurator : class, IMcpRestRequestConfigurator;

    /// <summary>Tweak the underlying JwtBearer handler (custom metadata address, signing keys in tests, extra validation).</summary>
    IJengoMcpBuilder ConfigureJwtBearer(Action<Microsoft.AspNetCore.Authentication.JwtBearer.JwtBearerOptions> configure);
}
