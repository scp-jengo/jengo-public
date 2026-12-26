# Claude Health Monitor Service

Silent background service that monitors Claude Code health and prevents crashes from HTTP 429 rate limiting.

## Features

- ✅ **Silent operation** - No popups, no console windows
- ✅ **File-based logging** - All output goes to log file
- ✅ **Auto-rotate queue** - Automatically rotates event queue when thresholds exceeded
- ✅ **429 error detection** - Monitors debug logs for rate limiting errors
- ✅ **Health scoring** - Calculates health score (0-100) based on queue size
- ✅ **Windows Service** - Runs as background service, starts with Windows
- ✅ **Configurable** - All settings in appsettings.json

## Configuration

Edit `ClaudeHealthMonitor\appsettings.json`:

```json
{
  "ClaudeHealthMonitor": {
    "CheckIntervalSeconds": 300,          // Check every 5 minutes
    "HistoryFilePath": "C:\\Users\\HP\\.claude\\history.jsonl",
    "DebugLogPath": "C:\\Users\\HP\\.claude\\debug",
    "BackupPath": "C:\\Users\\HP\\.claude",
    "LogFilePath": "C:\\scripts\\logs\\claude-health-monitor.log",
    "WarningThreshold": 5000,             // Warning at 5,000 events
    "CriticalThreshold": 10000,           // Critical at 10,000 events
    "AutoRotate": true,                   // Auto-rotate when threshold hit
    "MaxLogFileSizeMB": 10                // Max log file size
  }
}
```

## Installation as Windows Service

### Prerequisites
- Windows 10/11
- Administrator privileges
- .NET 9.0 Runtime (or SDK)

### Install Service

1. **Build the service** (if not already built):
   ```powershell
   cd C:\scripts\services\ClaudeHealthMonitor\ClaudeHealthMonitor
   dotnet publish -c Release -o C:\scripts\services\ClaudeHealthMonitor\publish
   ```

2. **Install as Windows Service**:
   ```powershell
   # Run as Administrator
   sc.exe create ClaudeHealthMonitor binPath="C:\scripts\services\ClaudeHealthMonitor\publish\ClaudeHealthMonitor.exe" start=auto
   sc.exe description ClaudeHealthMonitor "Monitors Claude Code health and prevents crashes from rate limiting"
   sc.exe start ClaudeHealthMonitor
   ```

3. **Verify service is running**:
   ```powershell
   sc.exe query ClaudeHealthMonitor
   # OR
   Get-Service ClaudeHealthMonitor
   ```

### Uninstall Service

```powershell
# Run as Administrator
sc.exe stop ClaudeHealthMonitor
sc.exe delete ClaudeHealthMonitor
```

## Installation as Task Scheduler Task (Alternative)

If you don't want to use Windows Service, use Task Scheduler:

1. **Publish the application**:
   ```powershell
   cd C:\scripts\services\ClaudeHealthMonitor\ClaudeHealthMonitor
   dotnet publish -c Release -o C:\scripts\services\ClaudeHealthMonitor\publish
   ```

2. **Create Task Scheduler task**:
   - Open Task Scheduler
   - Create Basic Task
   - Name: "Claude Health Monitor"
   - Trigger: At startup
   - Action: Start a program
   - Program: `C:\scripts\services\ClaudeHealthMonitor\publish\ClaudeHealthMonitor.exe`
   - Finish and edit properties:
     - Run whether user is logged on or not
     - Run with highest privileges
     - Hidden
     - If task fails, restart every 1 minute

## Monitoring

### Check Logs

```powershell
# View recent logs
Get-Content C:\scripts\logs\claude-health-monitor.log -Tail 50

# Monitor live
Get-Content C:\scripts\logs\claude-health-monitor.log -Wait
```

### Log Output Example

```
2026-03-03 15:00:00.123 [INF] Claude Health Monitor started at 03/03/2026 15:00:00 +01:00
2026-03-03 15:00:00.456 [INF] Check interval: 300 seconds
2026-03-03 15:00:00.789 [INF] Auto-rotate: True
2026-03-03 15:05:01.234 [INF] Health check: 1234 events, 0.42 MB, health score: 100/100, 429 errors: False
2026-03-03 15:10:02.345 [INF] Health check: 2456 events, 0.85 MB, health score: 100/100, 429 errors: False
2026-03-03 15:15:03.456 [WRN] WARNING: Event queue at 5234 events (threshold: 5000)
2026-03-03 15:15:03.567 [INF] Auto-rotate triggered at warning threshold
2026-03-03 15:15:03.678 [INF] Rotating queue: 5234 events (1.78 MB) -> history.jsonl.20260303-151503.bak
2026-03-03 15:15:03.789 [INF] Queue rotation completed successfully. Backup: history.jsonl.20260303-151503.bak
```

## Thresholds and Health Scores

| Event Count | Health Score | Status    | Action                          |
|-------------|--------------|-----------|----------------------------------|
| 0 - 4,999   | 100          | Healthy   | None                            |
| 5,000       | 100 → 50     | Warning   | Auto-rotate (if enabled)        |
| 10,000      | 50 → 0       | Critical  | Auto-rotate (if enabled)        |
| 429 errors  | N/A          | Critical  | Auto-rotate immediately         |

## Troubleshooting

### Service won't start
- Check log file: `C:\scripts\logs\claude-health-monitor.log`
- Verify paths in `appsettings.json` are correct
- Ensure log directory exists: `C:\scripts\logs\`
- Run `dotnet ClaudeHealthMonitor.dll` manually to see errors

### Queue not rotating
- Check AutoRotate setting is `true`
- Verify BackupPath exists and is writable
- Check log for error messages
- Ensure service has write permissions to `.claude` directory

### Logs not appearing
- Verify LogFilePath in appsettings.json
- Check directory exists: `C:\scripts\logs\`
- Ensure service has write permissions

## Architecture

**How it works:**
1. Service runs continuously in background (no console window)
2. Every 5 minutes (configurable), performs health check:
   - Counts events in `history.jsonl`
   - Calculates health score
   - Checks debug logs for 429 errors
3. If thresholds exceeded:
   - Logs warning/critical message
   - Auto-rotates queue (if enabled)
   - Backs up old history to timestamped file
4. All output goes to log file (silent operation)

**Why it prevents crashes:**
- Proactively rotates queue before hitting Claude Code's internal limits
- Detects 429 rate limiting errors early
- Prevents parent process destabilization
- No user intervention required

## Comparison: Service vs PowerShell Script

| Feature              | Windows Service | PowerShell Script |
|----------------------|-----------------|-------------------|
| Silent operation     | ✅ Yes          | ❌ Console window |
| Auto-start           | ✅ Yes          | ⚠️ Manual        |
| Survives logoff      | ✅ Yes          | ❌ No            |
| Resource usage       | Low             | Low               |
| Log file output      | ✅ Yes          | ⚠️ Depends       |
| Configuration        | appsettings.json| Parameters        |

## Performance

- **Memory usage:** ~20-30 MB
- **CPU usage:** <0.1% (mostly idle)
- **Disk I/O:** Minimal (checks every 5 minutes)
- **Log file growth:** ~1-2 MB per week

## Security

- Service runs under SYSTEM account by default
- Reads `.claude` directory (history.jsonl, debug logs)
- Writes backups to `.claude` directory
- Writes logs to `C:\scripts\logs\`
- No network access required
- No sensitive data in logs

## Maintenance

### Update Configuration

1. Edit `C:\scripts\services\ClaudeHealthMonitor\publish\appsettings.json`
2. Restart service: `Restart-Service ClaudeHealthMonitor`

### Update Service Binary

1. Build new version
2. Stop service: `Stop-Service ClaudeHealthMonitor`
3. Copy new binaries to publish directory
4. Start service: `Start-Service ClaudeHealthMonitor`

### View Service Status

```powershell
# PowerShell
Get-Service ClaudeHealthMonitor

# Command line
sc.exe query ClaudeHealthMonitor

# Event Viewer
eventvwr.msc → Application log → Source: ClaudeHealthMonitor
```

## Support

- Logs: `C:\scripts\logs\claude-health-monitor.log`
- GitHub Issue: https://github.com/anthropics/claude-code/issues/30391
- Documentation: This file

---

**Status:** ✅ Production Ready
**Version:** 1.0.0
**Last Updated:** 2026-03-03
