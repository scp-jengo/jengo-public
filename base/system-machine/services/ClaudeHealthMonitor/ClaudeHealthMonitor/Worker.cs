using Microsoft.Extensions.Options;

namespace ClaudeHealthMonitor;

public class Worker : BackgroundService
{
    private readonly ILogger<Worker> _logger;
    private readonly MonitorSettings _settings;

    public Worker(ILogger<Worker> logger, IOptions<MonitorSettings> settings)
    {
        _logger = logger;
        _settings = settings.Value;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        _logger.LogInformation("Claude Health Monitor started at {time}", DateTimeOffset.Now);
        _logger.LogInformation("Check interval: {interval} seconds", _settings.CheckIntervalSeconds);
        _logger.LogInformation("Auto-rotate: {autoRotate}", _settings.AutoRotate);
        _logger.LogInformation("Warning threshold: {warning} events", _settings.WarningThreshold);
        _logger.LogInformation("Critical threshold: {critical} events", _settings.CriticalThreshold);

        while (!stoppingToken.IsCancellationRequested)
        {
            try
            {
                await PerformHealthCheck();
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error during health check");
            }

            await Task.Delay(TimeSpan.FromSeconds(_settings.CheckIntervalSeconds), stoppingToken);
        }

        _logger.LogInformation("Claude Health Monitor stopped at {time}", DateTimeOffset.Now);
    }

    private async Task PerformHealthCheck()
    {
        if (!File.Exists(_settings.HistoryFilePath))
        {
            _logger.LogWarning("History file not found: {path}", _settings.HistoryFilePath);
            return;
        }

        // Count events in history.jsonl
        var eventCount = await CountEventsAsync(_settings.HistoryFilePath);
        var fileInfo = new FileInfo(_settings.HistoryFilePath);
        var sizeMB = fileInfo.Length / (1024.0 * 1024.0);

        // Calculate health score
        var healthScore = CalculateHealthScore(eventCount);

        // Check for 429 errors in debug logs
        var has429Errors = await Check429ErrorsAsync();

        _logger.LogInformation(
            "Health check: {events} events, {size:F2} MB, health score: {score}/100, 429 errors: {errors}",
            eventCount, sizeMB, healthScore, has429Errors);

        // Determine status
        if (has429Errors || eventCount >= _settings.CriticalThreshold)
        {
            _logger.LogWarning("CRITICAL: Event queue at {events} events or 429 errors detected", eventCount);

            if (_settings.AutoRotate)
            {
                await RotateQueueAsync(eventCount, sizeMB);
            }
            else
            {
                _logger.LogWarning("Auto-rotate disabled. Manual intervention required.");
            }
        }
        else if (eventCount >= _settings.WarningThreshold)
        {
            _logger.LogWarning("WARNING: Event queue at {events} events (threshold: {threshold})",
                eventCount, _settings.WarningThreshold);

            if (_settings.AutoRotate)
            {
                _logger.LogInformation("Auto-rotate triggered at warning threshold");
                await RotateQueueAsync(eventCount, sizeMB);
            }
        }
        else
        {
            _logger.LogDebug("Health check OK: {events} events, health score {score}/100",
                eventCount, healthScore);
        }
    }

    private async Task<int> CountEventsAsync(string filePath)
    {
        try
        {
            var lines = await File.ReadAllLinesAsync(filePath);
            return lines.Count(line => !string.IsNullOrWhiteSpace(line));
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error counting events in {path}", filePath);
            return 0;
        }
    }

    private async Task<bool> Check429ErrorsAsync()
    {
        try
        {
            if (!Directory.Exists(_settings.DebugLogPath))
                return false;

            var debugFiles = Directory.GetFiles(_settings.DebugLogPath, "*.txt")
                .OrderByDescending(f => new FileInfo(f).LastWriteTime)
                .Take(3); // Check last 3 debug files

            foreach (var file in debugFiles)
            {
                var content = await File.ReadAllTextAsync(file);
                if (content.Contains("status=429") || content.Contains("code=ERR_BAD_REQUEST"))
                {
                    _logger.LogWarning("429 errors detected in {file}", Path.GetFileName(file));
                    return true;
                }
            }

            return false;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error checking for 429 errors");
            return false;
        }
    }

    private int CalculateHealthScore(int eventCount)
    {
        if (eventCount < _settings.WarningThreshold)
            return 100;

        if (eventCount < _settings.CriticalThreshold)
        {
            // Linear interpolation between warning and critical
            var range = _settings.CriticalThreshold - _settings.WarningThreshold;
            var position = eventCount - _settings.WarningThreshold;
            return 100 - (int)((position / (double)range) * 50); // 100 -> 50
        }

        // Above critical threshold
        return Math.Max(0, 50 - (eventCount - _settings.CriticalThreshold) / 100);
    }

    private async Task RotateQueueAsync(int eventCount, double sizeMB)
    {
        try
        {
            var timestamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
            var backupFile = Path.Combine(_settings.BackupPath, $"history.jsonl.{timestamp}.bak");

            _logger.LogInformation("Rotating queue: {events} events ({size:F2} MB) -> {backup}",
                eventCount, sizeMB, Path.GetFileName(backupFile));

            // Move current history to backup
            File.Move(_settings.HistoryFilePath, backupFile);

            // Create empty history file
            await File.WriteAllTextAsync(_settings.HistoryFilePath, string.Empty);

            _logger.LogInformation("Queue rotation completed successfully. Backup: {backup}", backupFile);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to rotate queue");
        }
    }
}

public class MonitorSettings
{
    public int CheckIntervalSeconds { get; set; } = 300;
    public string HistoryFilePath { get; set; } = string.Empty;
    public string DebugLogPath { get; set; } = string.Empty;
    public string BackupPath { get; set; } = string.Empty;
    public string LogFilePath { get; set; } = string.Empty;
    public int WarningThreshold { get; set; } = 5000;
    public int CriticalThreshold { get; set; } = 10000;
    public bool AutoRotate { get; set; } = true;
    public int MaxLogFileSizeMB { get; set; } = 10;
}
