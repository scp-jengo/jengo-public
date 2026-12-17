using System.Globalization;
using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using ModelContextProtocol.Protocol;

namespace Jengo.Mcp;

/// <summary>
/// Turns the declarative <see cref="McpToolDefinition"/> list into MCP tools: builds the REST request
/// from the tool arguments, sends it to the app's own REST API with the caller's credentials, and hands
/// the response back to the model. The app writes no per-tool code.
/// </summary>
internal sealed class RestToolProvider : IMcpToolProvider
{
    private readonly IOptions<JengoMcpOptions> _options;
    private readonly IHttpClientFactory _httpClientFactory;
    private readonly IEnumerable<IMcpRestRequestConfigurator> _configurators;
    private readonly ILogger<RestToolProvider> _logger;

    public RestToolProvider(
        IOptions<JengoMcpOptions> options,
        IHttpClientFactory httpClientFactory,
        IEnumerable<IMcpRestRequestConfigurator> configurators,
        ILogger<RestToolProvider> logger)
    {
        _options = options;
        _httpClientFactory = httpClientFactory;
        _configurators = configurators;
        _logger = logger;
    }

    public ValueTask<IReadOnlyList<Tool>> ListToolsAsync(McpToolContext context, CancellationToken cancellationToken)
    {
        var granted = McpPrincipal.Scopes(context.User);
        var tools = _options.Value.Tools
            .Where(def => IsPermitted(def, granted))
            .Select(ToTool)
            .ToList();
        return ValueTask.FromResult<IReadOnlyList<Tool>>(tools);
    }

    public async ValueTask<CallToolResult?> TryCallToolAsync(
        McpToolContext context,
        string toolName,
        IReadOnlyDictionary<string, JsonElement> arguments,
        CancellationToken cancellationToken)
    {
        var def = _options.Value.Tools.FirstOrDefault(t => string.Equals(t.Name, toolName, StringComparison.Ordinal));
        if (def == null) return null;

        // A tool the caller may not use behaves exactly like a tool that does not exist.
        if (!IsPermitted(def, McpPrincipal.Scopes(context.User))) return null;

        RestRequestPlan plan;
        try
        {
            plan = BuildRequestPlan(def, arguments);
        }
        catch (McpArgumentException ex)
        {
            return Error(ex.Message);
        }

        return await SendAsync(def, plan, context, cancellationToken);
    }

    private static bool IsPermitted(McpToolDefinition def, HashSet<string> granted) =>
        def.RequiredScopes.All(granted.Contains);

    private static Tool ToTool(McpToolDefinition def)
    {
        var method = def.NormalizedMethod;
        return new Tool
        {
            Name = def.Name,
            Description = def.Description,
            InputSchema = def.BuildInputSchema(),
            Annotations = new ToolAnnotations
            {
                ReadOnlyHint = def.ReadOnly ?? method is "GET" or "HEAD",
                DestructiveHint = def.Destructive ?? method == "DELETE",
                IdempotentHint = method is "GET" or "HEAD" or "PUT" or "DELETE",
                OpenWorldHint = false,
            },
        };
    }

    // --- request building -------------------------------------------------------------------------

    internal sealed record RestRequestPlan(
        string Method,
        string RelativeUri,
        List<KeyValuePair<string, string>> Headers,
        JsonObject? Body);

    internal static RestRequestPlan BuildRequestPlan(McpToolDefinition def, IReadOnlyDictionary<string, JsonElement> arguments)
    {
        foreach (var name in arguments.Keys)
        {
            if (!def.Parameters.ContainsKey(name))
                throw new McpArgumentException($"Unknown argument '{name}'. Accepted arguments: {AcceptedList(def)}.");
        }

        var path = new StringBuilder(def.Path);
        var query = new List<string>();
        var headers = new List<KeyValuePair<string, string>>();
        JsonObject? body = null;

        foreach (var (name, parameter) in def.Parameters)
        {
            if (!arguments.TryGetValue(name, out var value) || value.ValueKind is JsonValueKind.Null or JsonValueKind.Undefined)
            {
                if (parameter.IsRequired) throw new McpArgumentException($"Missing required argument '{name}'.");
                continue;
            }

            switch (parameter.In)
            {
                case McpParameterLocation.Path:
                    path.Replace("{" + name + "}", EncodePathSegment(name, ScalarText(name, parameter, value)));
                    break;
                case McpParameterLocation.Query:
                    if (parameter.Type == McpParameterType.Array)
                    {
                        foreach (var item in ArrayItems(name, parameter, value))
                            query.Add($"{Uri.EscapeDataString(name)}={Uri.EscapeDataString(item)}");
                    }
                    else
                    {
                        query.Add($"{Uri.EscapeDataString(name)}={Uri.EscapeDataString(ScalarText(name, parameter, value))}");
                    }
                    break;
                case McpParameterLocation.Header:
                    headers.Add(new(name, HeaderValue(name, ScalarText(name, parameter, value))));
                    break;
                case McpParameterLocation.Body:
                    body ??= new JsonObject();
                    body[name] = BodyValue(name, parameter, value);
                    break;
            }
        }

        var uri = query.Count == 0 ? path.ToString() : path.ToString() + "?" + string.Join('&', query);
        return new RestRequestPlan(def.NormalizedMethod, uri, headers, body);
    }

    private static string AcceptedList(McpToolDefinition def) =>
        def.Parameters.Count == 0 ? "none" : string.Join(", ", def.Parameters.Keys);

    private static string EncodePathSegment(string name, string value)
    {
        // A path value must stay ONE segment: no separators, no dot-segments. Otherwise a model (or a prompt
        // injection) could steer a tool aimed at /api/notes/{id} onto /api/admin/... with the caller's credentials.
        if (value.Length == 0 || value is "." or ".." || value.Contains('/') || value.Contains('\\'))
            throw new McpArgumentException($"Argument '{name}' is not a valid path value.");
        return Uri.EscapeDataString(value);
    }

    private static string HeaderValue(string name, string value)
    {
        // A header value from the model must stay one header: a line break would let it smuggle in further headers.
        if (value.AsSpan().IndexOfAny('\r', '\n') >= 0)
            throw new McpArgumentException($"Argument '{name}' is not a valid header value.");
        return value;
    }

    private static string ScalarText(string name, McpToolParameter parameter, JsonElement value)
    {
        string text;
        switch (parameter.Type)
        {
            case McpParameterType.Integer:
                if (value.ValueKind == JsonValueKind.Number && value.TryGetInt64(out var l)) text = l.ToString(CultureInfo.InvariantCulture);
                else if (value.ValueKind == JsonValueKind.String && long.TryParse(value.GetString(), NumberStyles.Integer, CultureInfo.InvariantCulture, out l)) text = l.ToString(CultureInfo.InvariantCulture);
                else throw new McpArgumentException($"Argument '{name}' must be an integer.");
                break;
            case McpParameterType.Number:
                if (value.ValueKind == JsonValueKind.Number && value.TryGetDouble(out var d)) text = d.ToString("R", CultureInfo.InvariantCulture);
                else if (value.ValueKind == JsonValueKind.String && double.TryParse(value.GetString(), NumberStyles.Float, CultureInfo.InvariantCulture, out d)) text = d.ToString("R", CultureInfo.InvariantCulture);
                else throw new McpArgumentException($"Argument '{name}' must be a number.");
                break;
            case McpParameterType.Boolean:
                if (value.ValueKind == JsonValueKind.True) text = "true";
                else if (value.ValueKind == JsonValueKind.False) text = "false";
                else if (value.ValueKind == JsonValueKind.String && bool.TryParse(value.GetString(), out var b)) text = b ? "true" : "false";
                else throw new McpArgumentException($"Argument '{name}' must be true or false.");
                break;
            default:
                text = value.ValueKind switch
                {
                    JsonValueKind.String => value.GetString() ?? "",
                    JsonValueKind.Number or JsonValueKind.True or JsonValueKind.False => value.GetRawText(),
                    _ => throw new McpArgumentException($"Argument '{name}' must be a string."),
                };
                break;
        }

        if (parameter.Enum.Count > 0 && !parameter.Enum.Contains(text, StringComparer.Ordinal))
            throw new McpArgumentException($"Argument '{name}' must be one of: {string.Join(", ", parameter.Enum)}.");
        return text;
    }

    private static IEnumerable<string> ArrayItems(string name, McpToolParameter parameter, JsonElement value)
    {
        if (value.ValueKind != JsonValueKind.Array)
            throw new McpArgumentException($"Argument '{name}' must be an array.");
        var itemParameter = new McpToolParameter { Type = parameter.ItemsType };
        foreach (var item in value.EnumerateArray())
            yield return ScalarText(name, itemParameter, item);
    }

    private static JsonNode? BodyValue(string name, McpToolParameter parameter, JsonElement value)
    {
        switch (parameter.Type)
        {
            case McpParameterType.Object:
                if (value.ValueKind != JsonValueKind.Object) throw new McpArgumentException($"Argument '{name}' must be an object.");
                break;
            case McpParameterType.Array:
                if (value.ValueKind != JsonValueKind.Array) throw new McpArgumentException($"Argument '{name}' must be an array.");
                break;
            default:
                // Validates type/enum; the body keeps the JSON value as the model sent it.
                _ = ScalarText(name, parameter, value);
                break;
        }
        return JsonNode.Parse(value.GetRawText());
    }

    // --- sending ------------------------------------------------------------------------------------

    private async ValueTask<CallToolResult> SendAsync(
        McpToolDefinition def,
        RestRequestPlan plan,
        McpToolContext context,
        CancellationToken ct)
    {
        var rest = _options.Value.Rest;
        var baseUrl = string.IsNullOrWhiteSpace(rest.BaseUrl)
            ? $"{context.HttpContext.Request.Scheme}://{context.HttpContext.Request.Host}{context.HttpContext.Request.PathBase}"
            : rest.BaseUrl!;
        var uri = new Uri(baseUrl.TrimEnd('/') + plan.RelativeUri, UriKind.Absolute);

        using var request = new HttpRequestMessage(new HttpMethod(plan.Method), uri);
        request.Headers.Accept.Add(new MediaTypeWithQualityHeaderValue("application/json"));
        if (plan.Body != null)
            request.Content = new StringContent(plan.Body.ToJsonString(), Encoding.UTF8, "application/json");
        foreach (var (name, value) in plan.Headers)
            request.Headers.TryAddWithoutValidation(name, value);

        if (rest.ForwardCallerCredentials) ForwardCredentials(request, context.HttpContext);
        foreach (var configurator in _configurators)
            await configurator.ConfigureAsync(request, context, ct);

        using var timeout = CancellationTokenSource.CreateLinkedTokenSource(ct);
        timeout.CancelAfter(TimeSpan.FromSeconds(rest.TimeoutSeconds));

        try
        {
            var client = _httpClientFactory.CreateClient(JengoMcpRestOptions.HttpClientName);
            using var response = await client.SendAsync(request, HttpCompletionOption.ResponseHeadersRead, timeout.Token);
            var (text, truncated) = await ReadBodyAsync(response, rest.MaxResponseBytes, timeout.Token);

            if (truncated) text += $"\n[response truncated at {rest.MaxResponseBytes} bytes]";
            if (response.IsSuccessStatusCode)
            {
                if (text.Length == 0) text = $"OK ({(int)response.StatusCode} {response.ReasonPhrase})";
                return new CallToolResult { Content = [new TextContentBlock { Text = text }] };
            }

            _logger.LogInformation("MCP tool {Tool} got HTTP {Status} from {Method} {Path}.", def.Name, (int)response.StatusCode, plan.Method, def.Path);
            var detail = text.Length == 0 ? "" : ": " + text;
            return Error($"The REST API answered {(int)response.StatusCode} {response.ReasonPhrase}{detail}");
        }
        catch (OperationCanceledException) when (!ct.IsCancellationRequested)
        {
            return Error($"The REST API did not answer within {rest.TimeoutSeconds} seconds.");
        }
        catch (HttpRequestException ex)
        {
            _logger.LogWarning(ex, "MCP tool {Tool} could not reach the REST API at {Path}.", def.Name, def.Path);
            return Error("The REST API could not be reached.");
        }
    }

    private void ForwardCredentials(HttpRequestMessage request, HttpContext http)
    {
        var apiKeyHeader = _options.Value.Auth.ApiKeyHeader;
        if (http.Request.Headers.TryGetValue(apiKeyHeader, out var key) && !string.IsNullOrEmpty(key))
            request.Headers.TryAddWithoutValidation(apiKeyHeader, key.ToString());
        if (http.Request.Headers.TryGetValue("Authorization", out var authorization) && !string.IsNullOrEmpty(authorization))
            request.Headers.TryAddWithoutValidation("Authorization", authorization.ToString());
    }

    private static async Task<(string Text, bool Truncated)> ReadBodyAsync(HttpResponseMessage response, int maxBytes, CancellationToken ct)
    {
        await using var stream = await response.Content.ReadAsStreamAsync(ct);
        using var buffer = new MemoryStream();
        var chunk = new byte[8192];
        var truncated = false;
        int read;
        while ((read = await stream.ReadAsync(chunk, ct)) > 0)
        {
            var room = maxBytes - (int)buffer.Length;
            if (read > room)
            {
                buffer.Write(chunk, 0, Math.Max(room, 0));
                truncated = true;
                break;
            }
            buffer.Write(chunk, 0, read);
        }
        return (Encoding.UTF8.GetString(buffer.GetBuffer(), 0, (int)buffer.Length), truncated);
    }

    private static CallToolResult Error(string message) =>
        new() { IsError = true, Content = [new TextContentBlock { Text = message }] };

    /// <summary>A problem with the model-supplied arguments, reported back to the model as a tool error.</summary>
    internal sealed class McpArgumentException(string message) : Exception(message);
}
