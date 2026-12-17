using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Jengo.Mcp;

/// <summary>
/// Declarative mapping of one REST endpoint to one MCP tool. Written in configuration (the
/// <c>Mcp:Tools</c> array) or built in code; no per-tool C# is needed.
/// </summary>
/// <example>
/// <code>
/// { "Name": "get_note", "Description": "Fetch one note by id.",
///   "Method": "GET", "Path": "/api/notes/{id}",
///   "Parameters": { "id": { "In": "path", "Type": "integer", "Description": "Note id" } } }
/// </code>
/// </example>
public sealed class McpToolDefinition
{
    /// <summary>Tool name shown to the model: letters, digits, <c>_</c> and <c>-</c>, max 64 characters.</summary>
    public string Name { get; set; } = "";

    /// <summary>What the tool does and when to use it. This is the model's only documentation, so write it for the model.</summary>
    public string Description { get; set; } = "";

    /// <summary>HTTP method of the REST endpoint (GET, POST, PUT, PATCH, DELETE).</summary>
    public string Method { get; set; } = "GET";

    /// <summary>App-relative endpoint path, e.g. <c>/api/notes/{id}</c>. Must start with <c>/</c>; absolute URLs are rejected.</summary>
    public string Path { get; set; } = "";

    /// <summary>Tool arguments and where each one goes in the REST request. Keyed by argument name.</summary>
    public Dictionary<string, McpToolParameter> Parameters { get; } = new(StringComparer.Ordinal);

    /// <summary>
    /// Scopes the caller must hold (all of them). A tool the caller lacks scope for is hidden from
    /// <c>tools/list</c> and rejected on call. Empty means any authenticated caller.
    /// </summary>
    public List<string> RequiredScopes { get; } = new();

    /// <summary>Override the read-only hint (default: true for GET/HEAD).</summary>
    public bool? ReadOnly { get; set; }

    /// <summary>Override the destructive hint (default: true for DELETE).</summary>
    public bool? Destructive { get; set; }

    private static readonly Regex NamePattern = new("^[a-zA-Z0-9_-]{1,64}$", RegexOptions.Compiled | RegexOptions.CultureInvariant);
    private static readonly Regex PlaceholderPattern = new(@"\{([^{}/]+)\}", RegexOptions.Compiled | RegexOptions.CultureInvariant);
    private static readonly string[] AllowedMethods = { "GET", "HEAD", "POST", "PUT", "PATCH", "DELETE" };

    /// <summary>The upper-cased HTTP method.</summary>
    internal string NormalizedMethod => Method.Trim().ToUpperInvariant();

    /// <summary>Names of the <c>{placeholders}</c> in <see cref="Path"/>, in order of appearance.</summary>
    internal IEnumerable<string> PathPlaceholders =>
        PlaceholderPattern.Matches(Path).Select(m => m.Groups[1].Value);

    /// <summary>Throws <see cref="InvalidOperationException"/> naming the tool and the problem when the definition is unusable.</summary>
    public void Validate()
    {
        string Fail(string why) => $"MCP tool '{Name}': {why}";

        if (!NamePattern.IsMatch(Name))
            throw new InvalidOperationException(Fail("name must be 1-64 characters of letters, digits, '_' or '-'."));
        if (string.IsNullOrWhiteSpace(Description))
            throw new InvalidOperationException(Fail("a description is required - it is the model's only documentation for the tool."));
        if (!AllowedMethods.Contains(NormalizedMethod, StringComparer.Ordinal))
            throw new InvalidOperationException(Fail($"unsupported HTTP method '{Method}'."));
        if (!Path.StartsWith('/') || Path.StartsWith("//", StringComparison.Ordinal) || Path.Contains("://", StringComparison.Ordinal))
            throw new InvalidOperationException(Fail("path must be app-relative and start with a single '/' (absolute URLs would send the caller's credentials to another host)."));
        if (Path.Contains('?', StringComparison.Ordinal) || Path.Contains('#', StringComparison.Ordinal))
            throw new InvalidOperationException(Fail("path must not contain a query string; declare query arguments under Parameters."));

        var placeholders = PathPlaceholders.ToList();
        foreach (var placeholder in placeholders)
        {
            if (!Parameters.TryGetValue(placeholder, out var p) || p.In != McpParameterLocation.Path)
                throw new InvalidOperationException(Fail($"path placeholder '{{{placeholder}}}' needs a parameter '{placeholder}' with \"In\": \"path\"."));
        }
        foreach (var (name, parameter) in Parameters)
        {
            if (name.Length == 0)
                throw new InvalidOperationException(Fail("parameter names must not be empty."));
            if (parameter.In == McpParameterLocation.Path && !placeholders.Contains(name, StringComparer.Ordinal))
                throw new InvalidOperationException(Fail($"path parameter '{name}' has no matching '{{{name}}}' in the path."));
            if (parameter.In == McpParameterLocation.Body && (NormalizedMethod is "GET" or "HEAD"))
                throw new InvalidOperationException(Fail($"body parameter '{name}' is not allowed on a {NormalizedMethod} request."));
            if (parameter.Type == McpParameterType.Object && parameter.In != McpParameterLocation.Body)
                throw new InvalidOperationException(Fail($"parameter '{name}': object values can only be sent in the body."));
            if (parameter.Type == McpParameterType.Array && parameter.In == McpParameterLocation.Path)
                throw new InvalidOperationException(Fail($"parameter '{name}': path parameters cannot be arrays."));
        }
    }

    /// <summary>The JSON Schema advertised as the tool's <c>inputSchema</c>.</summary>
    public JsonElement BuildInputSchema()
    {
        var properties = new JsonObject();
        var required = new JsonArray();
        foreach (var (name, parameter) in Parameters)
        {
            properties[name] = parameter.BuildSchema();
            if (parameter.IsRequired) required.Add(name);
        }

        var schema = new JsonObject
        {
            ["type"] = "object",
            ["properties"] = properties,
            ["additionalProperties"] = false,
        };
        if (required.Count > 0) schema["required"] = required;
        return JsonSerializer.SerializeToElement(schema);
    }
}

/// <summary>Where a tool argument is placed in the REST request.</summary>
public enum McpParameterLocation
{
    /// <summary>Substituted into a <c>{placeholder}</c> in the path (always required).</summary>
    Path,
    /// <summary>Appended to the query string.</summary>
    Query,
    /// <summary>Sent as a request header.</summary>
    Header,
    /// <summary>Becomes a property of the JSON request body.</summary>
    Body,
}

/// <summary>JSON type of a tool argument.</summary>
public enum McpParameterType
{
    String,
    Integer,
    Number,
    Boolean,
    Array,
    Object,
}

/// <summary>One argument of a declarative REST tool.</summary>
public sealed class McpToolParameter
{
    /// <summary>Where the value goes in the REST request.</summary>
    public McpParameterLocation In { get; set; } = McpParameterLocation.Query;

    /// <summary>JSON type of the value.</summary>
    public McpParameterType Type { get; set; } = McpParameterType.String;

    /// <summary>What the argument means; shown to the model.</summary>
    public string? Description { get; set; }

    /// <summary>Whether the model must supply it. Path parameters are always required.</summary>
    public bool Required { get; set; }

    /// <summary>Allowed values (strings only).</summary>
    public List<string> Enum { get; } = new();

    /// <summary>Element type when <see cref="Type"/> is <see cref="McpParameterType.Array"/>.</summary>
    public McpParameterType ItemsType { get; set; } = McpParameterType.String;

    /// <summary>True when the argument must be supplied.</summary>
    public bool IsRequired => Required || In == McpParameterLocation.Path;

    internal static string SchemaTypeName(McpParameterType type) => type switch
    {
        McpParameterType.String => "string",
        McpParameterType.Integer => "integer",
        McpParameterType.Number => "number",
        McpParameterType.Boolean => "boolean",
        McpParameterType.Array => "array",
        McpParameterType.Object => "object",
        _ => "string",
    };

    internal JsonNode BuildSchema()
    {
        var schema = new JsonObject { ["type"] = SchemaTypeName(Type) };
        if (!string.IsNullOrWhiteSpace(Description)) schema["description"] = Description;
        if (Enum.Count > 0) schema["enum"] = new JsonArray(Enum.Select(e => (JsonNode?)JsonValue.Create(e)).ToArray());
        if (Type == McpParameterType.Array) schema["items"] = new JsonObject { ["type"] = SchemaTypeName(ItemsType) };
        return schema;
    }
}
