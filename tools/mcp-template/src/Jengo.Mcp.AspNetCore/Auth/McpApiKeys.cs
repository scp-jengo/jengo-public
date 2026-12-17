using System.Security.Claims;
using System.Security.Cryptography;
using System.Text;

namespace Jengo.Mcp;

/// <summary>Helpers for generating and hashing API keys for the configuration-based key store.</summary>
public static class McpApiKeys
{
    /// <summary>Generates a new random key (<c>jmcp_</c> + 32 random bytes, URL-safe). Shown once; store only its <see cref="Hash"/>.</summary>
    public static string Generate()
    {
        var bytes = RandomNumberGenerator.GetBytes(32);
        var text = Convert.ToBase64String(bytes).TrimEnd('=').Replace('+', '-').Replace('/', '_');
        return "jmcp_" + text;
    }

    /// <summary>Lowercase hex SHA-256 of a key: the value that goes into <c>Mcp:Auth:ApiKeys[].Sha256</c>.</summary>
    public static string Hash(string apiKey) =>
        Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(apiKey)));
}

/// <summary>Builds the <see cref="ClaimsPrincipal"/> validators return, in the claim shape the rest of the library reads.</summary>
public static class McpPrincipal
{
    /// <summary>Claim type holding a granted scope (one claim per scope, or a space-separated list as in OAuth2).</summary>
    public const string ScopeClaim = "scope";

    /// <summary>Creates an authenticated principal.</summary>
    /// <param name="authenticationType">Label for how the caller authenticated (e.g. <c>ApiKey</c>).</param>
    /// <param name="name">Caller identity shown in logs.</param>
    /// <param name="scopes">Granted scopes.</param>
    /// <param name="extraClaims">Any additional claims the app's providers need.</param>
    public static ClaimsPrincipal Create(
        string authenticationType,
        string name,
        IEnumerable<string>? scopes = null,
        IEnumerable<Claim>? extraClaims = null)
    {
        var claims = new List<Claim> { new(ClaimTypes.Name, name) };
        if (scopes != null) claims.AddRange(scopes.Select(s => new Claim(ScopeClaim, s)));
        if (extraClaims != null) claims.AddRange(extraClaims);
        return new ClaimsPrincipal(new ClaimsIdentity(claims, authenticationType, ClaimTypes.Name, ClaimTypes.Role));
    }

    /// <summary>All scopes the caller holds, reading both <c>scope</c> (space-separated or repeated) and <c>scp</c> claims.</summary>
    public static HashSet<string> Scopes(ClaimsPrincipal user)
    {
        var scopes = new HashSet<string>(StringComparer.Ordinal);
        foreach (var claim in user.Claims.Where(c => c.Type is ScopeClaim or "scp"))
            foreach (var scope in claim.Value.Split(' ', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
                scopes.Add(scope);
        return scopes;
    }
}

/// <summary>Validates keys defined in <c>Mcp:Auth:ApiKeys</c> by SHA-256 hash, comparing in constant time.</summary>
internal sealed class ConfiguredApiKeyValidator : IMcpApiKeyValidator
{
    private readonly IOptions<JengoMcpOptions> _options;

    public ConfiguredApiKeyValidator(IOptions<JengoMcpOptions> options) => _options = options;

    public ValueTask<ClaimsPrincipal?> ValidateAsync(string apiKey, HttpContext httpContext, CancellationToken cancellationToken)
    {
        var presented = SHA256.HashData(Encoding.UTF8.GetBytes(apiKey));
        McpConfiguredApiKey? match = null;

        // Compare against every configured key without short-circuiting, so timing does not reveal which slot matched.
        foreach (var key in _options.Value.Auth.ApiKeys)
        {
            byte[] expected;
            try { expected = Convert.FromHexString(key.Sha256); }
            catch (FormatException) { continue; }
            if (CryptographicOperations.FixedTimeEquals(presented, expected)) match ??= key;
        }

        return ValueTask.FromResult(match == null
            ? null
            : McpPrincipal.Create("ApiKey", match.Id, match.Scopes));
    }
}
