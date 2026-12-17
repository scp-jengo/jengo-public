using System.Globalization;

namespace Jengo.Mcp;

/// <summary>
/// Fails fast, at startup, on a configuration that would leave <c>/mcp</c> unauthenticated or broken.
/// "Fail closed" is the whole point: an app that forgets to configure auth does not start, rather than
/// serving its data to anyone.
/// </summary>
internal sealed class JengoMcpOptionsValidator : IValidateOptions<JengoMcpOptions>
{
    private readonly JengoMcpRegistrations _registrations;

    public JengoMcpOptionsValidator(JengoMcpRegistrations registrations) => _registrations = registrations;

    public ValidateOptionsResult Validate(string? name, JengoMcpOptions options)
    {
        var errors = new List<string>();

        if (!_registrations.AnyAuthMechanism(options))
            errors.Add("No authentication is configured for the MCP endpoint. Configure at least one of: Mcp:Auth:ApiKeys, " +
                       "Mcp:Auth:Jwt:Authority (+Audience), AddApiKeyValidator<T>(), AddBearerTokenValidator<T>(). " +
                       "The endpoint is never served unauthenticated.");

        if (!options.Path.StartsWith('/'))
            errors.Add($"Mcp:Path '{options.Path}' must start with '/'.");
        if (string.IsNullOrWhiteSpace(options.Auth.ApiKeyHeader))
            errors.Add("Mcp:Auth:ApiKeyHeader must not be empty.");

        var jwt = options.Auth.Jwt;
        if (!string.IsNullOrWhiteSpace(jwt.Authority) && string.IsNullOrWhiteSpace(jwt.Audience))
            errors.Add("Mcp:Auth:Jwt:Audience is required when Mcp:Auth:Jwt:Authority is set, otherwise a token minted for a different API would be accepted.");

        var ids = new HashSet<string>(StringComparer.Ordinal);
        for (var i = 0; i < options.Auth.ApiKeys.Count; i++)
        {
            var key = options.Auth.ApiKeys[i];
            if (string.IsNullOrWhiteSpace(key.Id)) errors.Add($"Mcp:Auth:ApiKeys[{i.ToString(CultureInfo.InvariantCulture)}].Id is required.");
            else if (!ids.Add(key.Id)) errors.Add($"Mcp:Auth:ApiKeys contains the id '{key.Id}' twice.");
            if (key.Sha256.Length != 64 || !key.Sha256.All(Uri.IsHexDigit))
                errors.Add($"Mcp:Auth:ApiKeys[{i.ToString(CultureInfo.InvariantCulture)}].Sha256 must be the 64-character hex SHA-256 of the key (never the plaintext key).");
        }

        if (!string.IsNullOrWhiteSpace(options.Rest.BaseUrl)
            && !(Uri.TryCreate(options.Rest.BaseUrl, UriKind.Absolute, out var baseUri) && baseUri.Scheme is "http" or "https"))
            errors.Add("Mcp:Rest:BaseUrl must be an absolute http(s) URL.");
        if (options.Rest.TimeoutSeconds <= 0) errors.Add("Mcp:Rest:TimeoutSeconds must be positive.");
        if (options.Rest.MaxResponseBytes <= 0) errors.Add("Mcp:Rest:MaxResponseBytes must be positive.");

        var toolNames = new HashSet<string>(StringComparer.Ordinal);
        foreach (var tool in options.Tools)
        {
            try { tool.Validate(); }
            catch (InvalidOperationException ex) { errors.Add(ex.Message); continue; }
            if (!toolNames.Add(tool.Name)) errors.Add($"MCP tool '{tool.Name}' is defined twice.");
        }

        return errors.Count == 0 ? ValidateOptionsResult.Success : ValidateOptionsResult.Fail(errors);
    }
}
