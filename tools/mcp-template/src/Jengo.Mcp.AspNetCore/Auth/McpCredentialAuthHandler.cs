using System.Security.Claims;
using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Authentication;

namespace Jengo.Mcp;

/// <summary>
/// The single authentication scheme behind <c>/mcp</c>. It reads whatever credential the client sent and
/// hands it to the configured mechanisms: API key (<c>X-Api-Key</c> header, or bearer), app-specific opaque
/// bearer tokens, and OAuth2 JWT access tokens. Any mechanism accepting the credential authenticates the
/// call; a credential that no mechanism accepts is a failure, and no credential at all is a 401 challenge.
/// A validator that throws is treated as "rejected" (fail closed).
/// </summary>
internal sealed class McpCredentialAuthHandler : AuthenticationHandler<AuthenticationSchemeOptions>
{
    public const string SchemeName = "JengoMcp";
    public const string JwtSchemeName = "JengoMcp.Jwt";
    private const string BearerPrefix = "Bearer ";

    private readonly IOptions<JengoMcpOptions> _options;
    private readonly JengoMcpRegistrations _registrations;

    public McpCredentialAuthHandler(
        IOptionsMonitor<AuthenticationSchemeOptions> schemeOptions,
        ILoggerFactory logger,
        UrlEncoder encoder,
        IOptions<JengoMcpOptions> options,
        JengoMcpRegistrations registrations)
        : base(schemeOptions, logger, encoder)
    {
        _options = options;
        _registrations = registrations;
    }

    protected override async Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        var auth = _options.Value.Auth;
        var ct = Context.RequestAborted;

        // 1) Dedicated API-key header. A key that is present but wrong is a hard failure - we do not
        //    fall through to other mechanisms with a credential the client clearly meant as a key.
        if (Request.Headers.TryGetValue(auth.ApiKeyHeader, out var headerValues) && !string.IsNullOrWhiteSpace(headerValues.ToString()))
        {
            var principal = await ValidateApiKeyAsync(headerValues.ToString().Trim(), ct);
            return principal == null ? AuthenticateResult.Fail("Invalid API key.") : Success(principal);
        }

        // 2) Authorization: Bearer <token>
        var authorization = Request.Headers.Authorization.ToString();
        if (!authorization.StartsWith(BearerPrefix, StringComparison.OrdinalIgnoreCase))
            return AuthenticateResult.NoResult();

        var token = authorization[BearerPrefix.Length..].Trim();
        if (token.Length == 0) return AuthenticateResult.NoResult();

        var bearerPrincipal = await ValidateBearerAsync(token, ct);
        return bearerPrincipal == null ? AuthenticateResult.Fail("Invalid bearer token.") : Success(bearerPrincipal);
    }

    private AuthenticateResult Success(ClaimsPrincipal principal) =>
        AuthenticateResult.Success(new AuthenticationTicket(principal, SchemeName));

    private async Task<ClaimsPrincipal?> ValidateApiKeyAsync(string apiKey, CancellationToken ct)
    {
        foreach (var validator in Context.RequestServices.GetServices<IMcpApiKeyValidator>())
        {
            var principal = await RunAsync(() => validator.ValidateAsync(apiKey, Context, ct).AsTask(), validator.GetType());
            if (principal?.Identity?.IsAuthenticated == true) return principal;
        }
        return null;
    }

    private async Task<ClaimsPrincipal?> ValidateBearerAsync(string token, CancellationToken ct)
    {
        foreach (var validator in Context.RequestServices.GetServices<IMcpBearerTokenValidator>())
        {
            var principal = await RunAsync(() => validator.ValidateAsync(token, Context, ct).AsTask(), validator.GetType());
            if (principal?.Identity?.IsAuthenticated == true) return principal;
        }

        // JWT access token from the configured authority (only tokens shaped like a JWT are worth parsing).
        if (_registrations.JwtEnabled(_options.Value) && LooksLikeJwt(token))
        {
            var result = await Context.AuthenticateAsync(JwtSchemeName);
            if (result.Succeeded && result.Principal?.Identity?.IsAuthenticated == true) return result.Principal;
        }

        // Static API keys travel as bearer tokens for clients (e.g. ChatGPT) that cannot send a custom header.
        if (_options.Value.Auth.AcceptApiKeyAsBearer)
            return await ValidateApiKeyAsync(token, ct);

        return null;
    }

    private async Task<ClaimsPrincipal?> RunAsync(Func<Task<ClaimsPrincipal?>> validate, Type validatorType)
    {
        try
        {
            return await validate();
        }
        catch (OperationCanceledException) when (Context.RequestAborted.IsCancellationRequested)
        {
            throw;
        }
        catch (Exception ex)
        {
            // Never let a broken validator turn into "authenticated"; never log the credential itself.
            Logger.LogError(ex, "MCP credential validator {Validator} threw; rejecting the credential.", validatorType.Name);
            return null;
        }
    }

    private static bool LooksLikeJwt(string token)
    {
        var first = token.IndexOf('.', StringComparison.Ordinal);
        if (first <= 0) return false;
        var second = token.IndexOf('.', first + 1);
        return second > first + 1 && second < token.Length - 1;
    }
}
