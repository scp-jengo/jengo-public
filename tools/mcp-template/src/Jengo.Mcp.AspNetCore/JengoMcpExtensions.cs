using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Routing;
using Microsoft.Extensions.DependencyInjection.Extensions;
using ModelContextProtocol.AspNetCore;
using ModelContextProtocol.AspNetCore.Authentication;
using ModelContextProtocol.Authentication;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

namespace Jengo.Mcp;

/// <summary>Well-known names used by the library.</summary>
public static class JengoMcpDefaults
{
    /// <summary>Authorization policy applied to the MCP endpoint.</summary>
    public const string PolicyName = "JengoMcp";
}

/// <summary>Registers the Jengo MCP server: streamable-http transport, credential authentication, tool providers.</summary>
public static class JengoMcpServiceCollectionExtensions
{
    /// <summary>
    /// Adds the MCP server, reading the <c>Mcp</c> configuration section (server name, path, auth, REST tools).
    /// Call <see cref="JengoMcpEndpointExtensions.MapJengoMcp"/> afterwards to expose it.
    /// </summary>
    public static IJengoMcpBuilder AddJengoMcp(
        this IServiceCollection services,
        IConfiguration configuration,
        Action<JengoMcpOptions>? configure = null)
    {
        var builder = AddCore(services);
        var optionsBuilder = services.AddOptions<JengoMcpOptions>().Bind(configuration.GetSection(JengoMcpOptions.SectionName));
        // Registered after the binder, so code-side configuration wins over the file.
        if (configure != null) optionsBuilder.Configure(configure);
        return builder;
    }

    /// <summary>Adds the MCP server configured in code only (no configuration section).</summary>
    public static IJengoMcpBuilder AddJengoMcp(this IServiceCollection services, Action<JengoMcpOptions> configure)
    {
        var builder = AddCore(services);
        services.AddOptions<JengoMcpOptions>().Configure(configure);
        return builder;
    }

    private static IJengoMcpBuilder AddCore(IServiceCollection services)
    {
        var existing = services.FirstOrDefault(d => d.ServiceType == typeof(JengoMcpRegistrations))?.ImplementationInstance as JengoMcpRegistrations;
        if (existing != null) return new JengoMcpBuilder(services, existing);

        var registrations = new JengoMcpRegistrations();
        services.AddSingleton(registrations);
        var builder = new JengoMcpBuilder(services, registrations);

        services.AddOptions<JengoMcpOptions>();
        services.AddSingleton<IValidateOptions<JengoMcpOptions>, JengoMcpOptionsValidator>();

        services.AddHttpContextAccessor();
        AddRestClient(services);
        AddAuthentication(services);

        services.AddScoped<IMcpApiKeyValidator, ConfiguredApiKeyValidator>();
        services.AddScoped<IMcpToolProvider, RestToolProvider>();

        services.AddMcpServer().WithHttpTransport();
        services.AddOptions<McpServerOptions>().Configure<IOptions<JengoMcpOptions>>((server, jengo) =>
        {
            server.ServerInfo = new Implementation { Name = jengo.Value.ServerName, Version = jengo.Value.ServerVersion };
            server.ServerInstructions = jengo.Value.Instructions;
            server.Handlers.ListToolsHandler = McpToolDispatcher.ListToolsAsync;
            server.Handlers.CallToolHandler = McpToolDispatcher.CallToolAsync;
        });
        services.AddOptions<HttpServerTransportOptions>().Configure<IOptions<JengoMcpOptions>>((transport, jengo) =>
        {
            transport.Stateless = jengo.Value.Stateless;
        });

        return builder;
    }

    private static void AddRestClient(IServiceCollection services)
    {
        services.AddHttpClient(JengoMcpRestOptions.HttpClientName)
            // Never follow redirects: a redirect could carry the caller's API key to another host.
            .ConfigurePrimaryHttpMessageHandler(() => new SocketsHttpHandler { AllowAutoRedirect = false });
    }

    private static void AddAuthentication(IServiceCollection services)
    {
        var auth = services.AddAuthentication();
        auth.AddScheme<AuthenticationSchemeOptions, McpCredentialAuthHandler>(McpCredentialAuthHandler.SchemeName, _ => { });
        auth.AddJwtBearer(McpCredentialAuthHandler.JwtSchemeName, _ => { });
        // The SDK's scheme answers unauthenticated calls with 401 + WWW-Authenticate resource_metadata (RFC 9728),
        // and authenticates by forwarding to our credential scheme.
        auth.AddMcp(options => options.ForwardAuthenticate = McpCredentialAuthHandler.SchemeName);

        services.AddOptions<JwtBearerOptions>(McpCredentialAuthHandler.JwtSchemeName)
            .Configure<IOptions<JengoMcpOptions>>((jwt, jengo) =>
            {
                var settings = jengo.Value.Auth.Jwt;
                if (!string.IsNullOrWhiteSpace(settings.Authority))
                {
                    jwt.Authority = settings.Authority;
                    jwt.Audience = settings.Audience;
                    jwt.RequireHttpsMetadata = settings.RequireHttpsMetadata;
                }
                jwt.MapInboundClaims = false;
                jwt.TokenValidationParameters.NameClaimType = "name";
                jwt.TokenValidationParameters.RoleClaimType = "role";
            });

        services.AddOptions<McpAuthenticationOptions>(McpAuthenticationDefaults.AuthenticationScheme)
            .Configure<IOptions<JengoMcpOptions>>((mcp, jengo) =>
            {
                mcp.Events.OnResourceMetadataRequest = ctx =>
                {
                    var auth = jengo.Value.Auth;
                    var servers = auth.ResourceMetadata.AuthorizationServers.Count > 0
                        ? auth.ResourceMetadata.AuthorizationServers
                        : (string.IsNullOrWhiteSpace(auth.Jwt.Authority) ? new List<string>() : new List<string> { auth.Jwt.Authority! });

                    var metadata = new ProtectedResourceMetadata();
                    foreach (var server in servers) metadata.AuthorizationServers.Add(server);
                    if (auth.ResourceMetadata.SelfIsAuthorizationServer)
                    {
                        var request = ctx.HttpContext.Request;
                        metadata.AuthorizationServers.Add($"{request.Scheme}://{request.Host}{request.PathBase}");
                    }
                    foreach (var scope in auth.ResourceMetadata.ScopesSupported) metadata.ScopesSupported.Add(scope);
                    ctx.ResourceMetadata = metadata;
                    return Task.CompletedTask;
                };
            });

        services.AddAuthorization(authorization => authorization.AddPolicy(JengoMcpDefaults.PolicyName, policy => policy
            .AddAuthenticationSchemes(McpAuthenticationDefaults.AuthenticationScheme)
            .RequireAuthenticatedUser()));
    }
}

/// <summary>Maps the MCP endpoint.</summary>
public static class JengoMcpEndpointExtensions
{
    /// <summary>
    /// Maps the streamable-http MCP endpoint (default <c>/mcp</c>) behind the Jengo MCP authorization policy.
    /// Authentication is enforced here, not opt-in: the endpoint requires an authenticated caller, the app
    /// refuses to start with no auth configured, and marking the endpoint anonymous fails at startup.
    /// The app must also call <c>UseAuthentication()</c> and <c>UseAuthorization()</c>.
    /// </summary>
    public static IEndpointConventionBuilder MapJengoMcp(this IEndpointRouteBuilder endpoints)
    {
        // Resolving the options runs validation, so a misconfigured server fails here rather than at first request.
        var options = endpoints.ServiceProvider.GetRequiredService<IOptions<JengoMcpOptions>>().Value;

        var builder = endpoints.MapMcp(options.Path).RequireAuthorization(JengoMcpDefaults.PolicyName);

        if (options.Stateless)
        {
            // Stateless streamable-http has no server-to-client stream (GET) and no session to end (DELETE), so the
            // SDK leaves them unmapped. In an app with a catch-all (SPA MapFallbackToFile, the norm for Jengo apps)
            // GET /mcp would then hit the catch-all and answer 404 or the SPA shell. MCP clients read that 404 as
            // "session gone" and stop before ever listing tools, so answer the 405 the transport spec asks for.
            endpoints.MapMethods(options.Path, new[] { "GET", "DELETE" }, (HttpContext context) =>
                {
                    context.Response.Headers.Allow = "POST";
                    return Results.StatusCode(StatusCodes.Status405MethodNotAllowed);
                })
                .RequireAuthorization(JengoMcpDefaults.PolicyName);
        }

        builder.Finally(endpoint =>
        {
            if (endpoint.Metadata.OfType<IAllowAnonymous>().Any())
                throw new InvalidOperationException("The Jengo MCP endpoint must not be marked AllowAnonymous.");
        });
        return builder;
    }
}

internal sealed class JengoMcpBuilder : IJengoMcpBuilder
{
    private readonly JengoMcpRegistrations _registrations;

    public JengoMcpBuilder(IServiceCollection services, JengoMcpRegistrations registrations)
    {
        Services = services;
        _registrations = registrations;
    }

    public IServiceCollection Services { get; }

    public IJengoMcpBuilder AddApiKeyValidator<TValidator>() where TValidator : class, IMcpApiKeyValidator
    {
        Services.AddScoped<IMcpApiKeyValidator, TValidator>();
        _registrations.ApiKeyValidators++;
        return this;
    }

    public IJengoMcpBuilder AddBearerTokenValidator<TValidator>() where TValidator : class, IMcpBearerTokenValidator
    {
        Services.AddScoped<IMcpBearerTokenValidator, TValidator>();
        _registrations.BearerValidators++;
        return this;
    }

    public IJengoMcpBuilder AddToolProvider<TProvider>() where TProvider : class, IMcpToolProvider
    {
        Services.AddScoped<IMcpToolProvider, TProvider>();
        _registrations.ToolProviders++;
        return this;
    }

    public IJengoMcpBuilder ConfigureRestRequests<TConfigurator>() where TConfigurator : class, IMcpRestRequestConfigurator
    {
        Services.AddScoped<IMcpRestRequestConfigurator, TConfigurator>();
        return this;
    }

    public IJengoMcpBuilder ConfigureJwtBearer(Action<JwtBearerOptions> configure)
    {
        _registrations.JwtConfigurators.Add(configure);
        Services.Configure(McpCredentialAuthHandler.JwtSchemeName, configure);
        return this;
    }
}
