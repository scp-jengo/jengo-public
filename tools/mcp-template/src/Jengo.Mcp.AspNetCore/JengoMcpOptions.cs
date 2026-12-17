namespace Jengo.Mcp;

/// <summary>
/// Everything a Jengo app configures to stand up its <c>/mcp</c> endpoint. Bound from the
/// <c>Mcp</c> configuration section (see <see cref="SectionName"/>), so a thin adapter needs no C#
/// beyond <c>AddJengoMcp</c> + <c>MapJengoMcp</c>.
/// </summary>
public sealed class JengoMcpOptions
{
    /// <summary>Default configuration section the options bind from.</summary>
    public const string SectionName = "Mcp";

    /// <summary>Name advertised to MCP clients in the <c>initialize</c> handshake.</summary>
    public string ServerName { get; set; } = "Jengo MCP Server";

    /// <summary>Version advertised to MCP clients in the <c>initialize</c> handshake.</summary>
    public string ServerVersion { get; set; } = "1.0.0";

    /// <summary>Optional free-text hint clients show to the model (what this server is for).</summary>
    public string? Instructions { get; set; }

    /// <summary>Route the streamable-http endpoint is mapped on.</summary>
    public string Path { get; set; } = "/mcp";

    /// <summary>
    /// Stateless streamable-http (default): every request stands alone, no server-side session, so
    /// the endpoint scales out and survives restarts. Turn off only when a tool needs server-initiated
    /// messages (sampling, notifications).
    /// </summary>
    public bool Stateless { get; set; } = true;

    /// <summary>Authentication for the endpoint. At least one mechanism must be configured.</summary>
    public JengoMcpAuthOptions Auth { get; } = new();

    /// <summary>How declarative REST tools call back into the app's REST API.</summary>
    public JengoMcpRestOptions Rest { get; } = new();

    /// <summary>Declarative REST-endpoint-to-tool mappings (see <see cref="McpToolDefinition"/>).</summary>
    public List<McpToolDefinition> Tools { get; } = new();
}

/// <summary>Authentication options for the <c>/mcp</c> endpoint.</summary>
public sealed class JengoMcpAuthOptions
{
    /// <summary>Header carrying an API key (default <c>X-Api-Key</c>).</summary>
    public string ApiKeyHeader { get; set; } = "X-Api-Key";

    /// <summary>
    /// Also accept an API key presented as <c>Authorization: Bearer &lt;key&gt;</c>. MCP clients such as
    /// ChatGPT can only send a static credential as a bearer token, so this defaults to on. It only has
    /// an effect when at least one API-key validator is registered.
    /// </summary>
    public bool AcceptApiKeyAsBearer { get; set; } = true;

    /// <summary>
    /// API keys defined in configuration (hashed, never plaintext). Convenient for small apps that have
    /// no key store yet; apps with a key table register an <see cref="IMcpApiKeyValidator"/> instead.
    /// </summary>
    public List<McpConfiguredApiKey> ApiKeys { get; } = new();

    /// <summary>OAuth2 bearer (JWT) validation against an OpenID Connect / OAuth2 authority such as the Jengo IAM.</summary>
    public McpJwtOptions Jwt { get; } = new();

    /// <summary>RFC 9728 protected-resource metadata, so MCP clients can discover the authorization server.</summary>
    public McpResourceMetadataOptions ResourceMetadata { get; } = new();
}

/// <summary>An API key defined in configuration. The plaintext key is never stored.</summary>
public sealed class McpConfiguredApiKey
{
    /// <summary>Stable identifier for the key (becomes the caller's name claim). Not secret.</summary>
    public string Id { get; set; } = "";

    /// <summary>Lowercase hex SHA-256 of the key (see <see cref="McpApiKeys.Hash"/>).</summary>
    public string Sha256 { get; set; } = "";

    /// <summary>Scopes granted to the key; checked against a tool's <see cref="McpToolDefinition.RequiredScopes"/>.</summary>
    public List<string> Scopes { get; } = new();
}

/// <summary>JWT bearer validation settings (OAuth2 access tokens).</summary>
public sealed class McpJwtOptions
{
    /// <summary>OpenID Connect authority (issuer base URL). Setting this switches JWT validation on.</summary>
    public string? Authority { get; set; }

    /// <summary>Expected <c>aud</c> claim. Required whenever <see cref="Authority"/> is set, so a token minted for another API is rejected.</summary>
    public string? Audience { get; set; }

    /// <summary>Require an https metadata endpoint. Leave on outside local development.</summary>
    public bool RequireHttpsMetadata { get; set; } = true;
}

/// <summary>RFC 9728 protected-resource metadata advertised at <c>/.well-known/oauth-protected-resource</c>.</summary>
public sealed class McpResourceMetadataOptions
{
    /// <summary>
    /// Authorization servers a client can obtain tokens from. Defaults to the JWT authority when one is
    /// configured; set it explicitly when the app runs its own authorization server.
    /// </summary>
    public List<string> AuthorizationServers { get; } = new();

    /// <summary>
    /// The app hosts its own OAuth2 authorization server: advertise the origin the client reached
    /// (scheme + host + path base) as an authorization server, in addition to <see cref="AuthorizationServers"/>.
    /// </summary>
    public bool SelfIsAuthorizationServer { get; set; }

    /// <summary>Scopes the resource understands (advertised only; enforcement is per tool).</summary>
    public List<string> ScopesSupported { get; } = new();
}

/// <summary>How declarative REST tools reach the app's REST API.</summary>
public sealed class JengoMcpRestOptions
{
    /// <summary>Name of the <see cref="System.Net.Http.IHttpClientFactory"/> client the REST tools use.</summary>
    public const string HttpClientName = "Jengo.Mcp.Rest";

    /// <summary>
    /// Base URL the tool paths are appended to (include any path base, e.g. <c>http://localhost:5100/api-host</c>).
    /// Empty means "this app, as the caller reached it" (scheme + host of the incoming MCP request).
    /// Prefer a loopback URL in production so tool calls do not leave the machine.
    /// </summary>
    public string? BaseUrl { get; set; }

    /// <summary>
    /// Forward the caller's own credential (<c>Authorization</c> and the API-key header) to the REST API
    /// (default). The REST API then authorizes every tool call as the actual caller, so MCP can never
    /// reach more than the caller could reach directly. Turn off only when supplying credentials through
    /// <see cref="IJengoMcpBuilder.ConfigureRestRequests"/>.
    /// </summary>
    public bool ForwardCallerCredentials { get; set; } = true;

    /// <summary>Per-call timeout for the REST request, in seconds.</summary>
    public int TimeoutSeconds { get; set; } = 30;

    /// <summary>Largest response body handed back to the model; the rest is cut and flagged.</summary>
    public int MaxResponseBytes { get; set; } = 256 * 1024;
}
