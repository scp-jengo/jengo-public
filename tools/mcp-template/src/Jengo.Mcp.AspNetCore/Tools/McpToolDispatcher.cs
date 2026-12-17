using System.Text.Json;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

namespace Jengo.Mcp;

/// <summary>
/// The <c>tools/list</c> and <c>tools/call</c> handlers wired into the MCP server. They fan out to every
/// registered <see cref="IMcpToolProvider"/> (the declarative REST tools plus any app-specific providers),
/// always with the authenticated caller, so a tool list and a tool call are scoped identically.
/// </summary>
internal static class McpToolDispatcher
{
    public static async ValueTask<ListToolsResult> ListToolsAsync(RequestContext<ListToolsRequestParams> request, CancellationToken cancellationToken)
    {
        var context = CreateContext(request.Services, request.User);
        var tools = new List<Tool>();
        var seen = new HashSet<string>(StringComparer.Ordinal);

        foreach (var provider in context.Services.GetServices<IMcpToolProvider>())
        {
            foreach (var tool in await provider.ListToolsAsync(context, cancellationToken))
            {
                // First provider wins on a name clash, so a tool name always resolves to one implementation.
                if (seen.Add(tool.Name)) tools.Add(tool);
            }
        }

        return new ListToolsResult { Tools = tools };
    }

    public static async ValueTask<CallToolResult> CallToolAsync(RequestContext<CallToolRequestParams> request, CancellationToken cancellationToken)
    {
        var name = request.Params?.Name ?? throw new McpProtocolException("Missing tool name.", McpErrorCode.InvalidParams);
        var context = CreateContext(request.Services, request.User);
        IReadOnlyDictionary<string, JsonElement> arguments =
            (IReadOnlyDictionary<string, JsonElement>?)request.Params!.Arguments ?? new Dictionary<string, JsonElement>();

        foreach (var provider in context.Services.GetServices<IMcpToolProvider>())
        {
            var result = await provider.TryCallToolAsync(context, name, arguments, cancellationToken);
            if (result != null) return result;
        }

        throw new McpProtocolException($"Unknown tool: '{name}'.", McpErrorCode.InvalidParams);
    }

    private static McpToolContext CreateContext(IServiceProvider? services, System.Security.Claims.ClaimsPrincipal? user)
    {
        if (services == null) throw new InvalidOperationException("MCP request has no service provider.");
        var http = services.GetRequiredService<IHttpContextAccessor>().HttpContext
            ?? throw new InvalidOperationException("Jengo MCP tools need an HTTP request; use the streamable-http transport.");
        return new McpToolContext(http, user ?? http.User, services);
    }
}
