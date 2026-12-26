using ClaudeHealthMonitor;
using Serilog;
using Serilog.Events;

var builder = Host.CreateApplicationBuilder(args);

// Configure settings
builder.Services.Configure<MonitorSettings>(
    builder.Configuration.GetSection("ClaudeHealthMonitor"));

// Get log file path from configuration
var logFilePath = builder.Configuration.GetSection("ClaudeHealthMonitor:LogFilePath").Value
                  ?? "C:\\scripts\\logs\\claude-health-monitor.log";

// Ensure log directory exists
var logDir = Path.GetDirectoryName(logFilePath);
if (!string.IsNullOrEmpty(logDir) && !Directory.Exists(logDir))
{
    Directory.CreateDirectory(logDir);
}

// Configure Serilog for file-based logging (NO console, NO popups)
Log.Logger = new LoggerConfiguration()
    .MinimumLevel.Information()
    .MinimumLevel.Override("Microsoft", LogEventLevel.Warning)
    .MinimumLevel.Override("Microsoft.Hosting.Lifetime", LogEventLevel.Information)
    .Enrich.FromLogContext()
    .WriteTo.File(
        logFilePath,
        rollingInterval: RollingInterval.Day,
        rollOnFileSizeLimit: true,
        fileSizeLimitBytes: 10 * 1024 * 1024, // 10 MB per file
        retainedFileCountLimit: 7, // Keep last 7 days
        outputTemplate: "{Timestamp:yyyy-MM-dd HH:mm:ss.fff} [{Level:u3}] {Message:lj}{NewLine}{Exception}")
    .CreateLogger();

builder.Services.AddSerilog();

// Register worker service
builder.Services.AddHostedService<Worker>();

// Windows Service support
builder.Services.AddWindowsService(options =>
{
    options.ServiceName = "ClaudeHealthMonitor";
});

try
{
    Log.Information("Starting Claude Health Monitor service");
    var host = builder.Build();
    await host.RunAsync();
}
catch (Exception ex)
{
    Log.Fatal(ex, "Application failed to start");
}
finally
{
    await Log.CloseAndFlushAsync();
}
