using Microsoft.AspNetCore.Authentication.JwtBearer;

namespace Jengo.Mcp;

/// <summary>
/// Records what the app wired in through <see cref="IJengoMcpBuilder"/> (as opposed to configuration), so
/// startup validation can tell whether the endpoint has any way to authenticate a caller.
/// </summary>
internal sealed class JengoMcpRegistrations
{
    public int ApiKeyValidators { get; set; }
    public int BearerValidators { get; set; }
    public int ToolProviders { get; set; }
    public List<Action<JwtBearerOptions>> JwtConfigurators { get; } = new();

    /// <summary>JWT validation is on when an authority is configured or the app supplied its own JwtBearer setup.</summary>
    public bool JwtEnabled(JengoMcpOptions options) =>
        !string.IsNullOrWhiteSpace(options.Auth.Jwt.Authority) || JwtConfigurators.Count > 0;

    public bool AnyAuthMechanism(JengoMcpOptions options) =>
        ApiKeyValidators > 0 || BearerValidators > 0 || options.Auth.ApiKeys.Count > 0 || JwtEnabled(options);
}
