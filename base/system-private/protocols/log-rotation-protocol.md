# Log Rotation Protocol

**Version:** 1.0
**Status:** ACTIVE
**Trigger:** Discovered during token optimization investigation (2026-04-05)
**Context:** work-tracking.log grew to 1.4MB, causing token consumption spike

---

## Purpose

Prevent unbounded log file growth in files that are loaded at every tool call or startup. Large log files create massive token overhead when loaded recursively into LLM context.

---

## Scope

**Files Requiring Rotation:**
1. `jengo-system-machine/logs/work-tracking.log` - Loaded at every tool call
2. `jengo-identity-private/state/bridge-activity.jsonl` - Loaded by consciousness bridge
3. `jengo-identity-private/state/goal-transduction.jsonl` - Loaded by consciousness bridge
4. `jengo-identity-private/state/outcome-tracking.jsonl` - Loaded by consciousness bridge
5. `jengo-identity-private/state/persuadability-assessments.jsonl` - Loaded by consciousness bridge
6. `jengo-identity-private/state/skills-usage-log.jsonl` - Loaded at startup

**Threshold:** Any file loaded at startup or tool call must stay under 100KB

---

## Rotation Rules

### work-tracking.log
- **Max Lines:** 1,000 (currently ~70KB)
- **Rotation:** When exceeds 1,000 lines
- **Archive Pattern:** `work-tracking-YYYYMMDD.log`
- **Retention:** 30 days

### Consciousness Bridge JSONL Files
- **Max Lines:** 500 per file
- **Rotation:** When exceeds 500 lines
- **Archive Pattern:** `{filename}-YYYYMMDD.jsonl`
- **Retention:** 30 days

### Skills Usage Log
- **Max Lines:** 1,000
- **Rotation:** Weekly
- **Archive Pattern:** `skills-usage-log-YYYYMMDD.jsonl`
- **Retention:** 90 days

---

## Manual Rotation Procedure

### For work-tracking.log

```bash
# Backup current file
cp _machine/logs/work-tracking.log _machine/logs/work-tracking-$(date +%Y%m%d).log

# Keep only last 1000 lines
tail -1000 _machine/logs/work-tracking.log > _machine/logs/work-tracking.log.tmp
mv _machine/logs/work-tracking.log.tmp _machine/logs/work-tracking.log

# Archive old backups
mkdir -p _machine/archive/logs-$(date +%Y-%m)
mv _machine/logs/work-tracking-*.log _machine/archive/logs-$(date +%Y-%m)/
```

### For Consciousness Bridge Files

```bash
# For each JSONL file in agentidentity/state/
cd $JENGO_ROOT/jengo-identity-private/state

# Archive directory
mkdir -p archive/rotation-$(date +%Y-%m-%d-%H%M%S)

# Rotate each file
for file in bridge-activity.jsonl goal-transduction.jsonl outcome-tracking.jsonl persuadability-assessments.jsonl; do
    # Backup
    cp $file archive/rotation-$(date +%Y-%m-%d-%H%M%S)/$file

    # Keep last 500 lines
    tail -500 $file > ${file}.tmp
    mv ${file}.tmp $file
done
```

---

## Automated Rotation (Future Implementation)

### Proposed: rotate-logs.ps1

```powershell
# jengo-system-private/tools/startup/state-log-rotation.ps1
param(
    [string]$LogFile,
    [int]$MaxLines = 1000,
    [string]$ArchiveDir = "$env:JENGO_ROOT\jengo-system-machine\archive"
)

function Rotate-Log {
    param($Path, $MaxLines, $ArchiveDir)

    $lineCount = (Get-Content $Path | Measure-Object -Line).Lines

    if ($lineCount -gt $MaxLines) {
        $timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
        $filename = Split-Path $Path -Leaf
        $archivePath = Join-Path $ArchiveDir "logs-$(Get-Date -Format 'yyyy-MM')"

        # Create archive directory
        if (-not (Test-Path $archivePath)) {
            New-Item -ItemType Directory -Path $archivePath | Out-Null
        }

        # Backup full file
        $backupFile = Join-Path $archivePath "$($filename.Replace('.log', ''))-$timestamp.log"
        Copy-Item $Path $backupFile

        # Keep only last N lines
        Get-Content $Path -Tail $MaxLines | Set-Content "${Path}.tmp"
        Move-Item "${Path}.tmp" $Path -Force

        Write-Host "✓ Rotated $filename ($lineCount → $MaxLines lines)"
        Write-Host "  Backup: $backupFile"
    }
}

# Rotate work-tracking.log
Rotate-Log -Path "$env:JENGO_ROOT\jengo-system-machine\logs\work-tracking.log" `
           -MaxLines 1000 `
           -ArchiveDir "$env:JENGO_ROOT\jengo-system-machine\archive"

# Rotate consciousness bridge files
$stateFiles = @(
    "$env:JENGO_ROOT\jengo-identity-private\state\bridge-activity.jsonl",
    "$env:JENGO_ROOT\jengo-identity-private\state\goal-transduction.jsonl",
    "$env:JENGO_ROOT\jengo-identity-private\state\outcome-tracking.jsonl",
    "$env:JENGO_ROOT\jengo-identity-private\state\persuadability-assessments.jsonl",
    "$env:JENGO_ROOT\jengo-identity-private\state\skills-usage-log.jsonl"
)

foreach ($file in $stateFiles) {
    Rotate-Log -Path $file `
               -MaxLines 500 `
               -ArchiveDir "$env:JENGO_ROOT\jengo-identity-private\state\archive"
}
```

### Integration with Startup

Add to `consciousness-startup.ps1`:

```powershell
# Log rotation check (weekly)
$lastRotation = Get-Content "$env:JENGO_ROOT\jengo-system-machine\last-rotation.txt" -ErrorAction SilentlyContinue
$daysSince = if ($lastRotation) {
    ((Get-Date) - [DateTime]$lastRotation).Days
} else { 999 }

if ($daysSince -ge 7) {
    Write-Host "`n[Rotating logs...]" -ForegroundColor Yellow
    & "$env:JENGO_ROOT\jengo-system-private\tools\startup\state-log-rotation.ps1"
    Get-Date | Set-Content "$env:JENGO_ROOT\jengo-system-machine\last-rotation.txt"
}
```

---

## Monitoring

### Size Check Script

```powershell
# jengo-system-private/tools/startup/check-log-sizes.ps1

$criticalFiles = @{
    "work-tracking.log" = "$env:JENGO_ROOT\jengo-system-machine\logs\work-tracking.log"
    "bridge-activity" = "$env:JENGO_ROOT\jengo-identity-private\state\bridge-activity.jsonl"
    "goal-transduction" = "$env:JENGO_ROOT\jengo-identity-private\state\goal-transduction.jsonl"
    "outcome-tracking" = "$env:JENGO_ROOT\jengo-identity-private\state\outcome-tracking.jsonl"
}

$threshold = 100KB

Write-Host "`n=== Log File Size Check ===" -ForegroundColor Cyan

foreach ($name in $criticalFiles.Keys) {
    $path = $criticalFiles[$name]
    if (Test-Path $path) {
        $size = (Get-Item $path).Length
        $sizeKB = [math]::Round($size / 1KB, 1)

        $status = if ($size -gt $threshold) {
            "⚠️ NEEDS ROTATION"
        } else {
            "✓ OK"
        }

        Write-Host "  $name : ${sizeKB}KB $status" -ForegroundColor $(
            if ($size -gt $threshold) { "Yellow" } else { "Green" }
        )
    }
}
```

### Add to Daily Health Check

```powershell
# Run as part of morning health check
& "$env:JENGO_ROOT\jengo-system-private\tools\startup\check-log-sizes.ps1"
```

---

## Archive Retention

### Cleanup Policy

**Monthly Archives:**
- Keep all archives for current month
- Keep monthly archives for 3 months
- Delete archives older than 90 days

**Implementation:**

```powershell
# jengo-system-private/tools/startup/cleanup-old-archives.ps1

$archiveRoot = "$env:JENGO_ROOT\jengo-system-machine\archive"
$retentionDays = 90

Get-ChildItem $archiveRoot -Directory | Where-Object {
    $_.Name -match '^logs-\d{4}-\d{2}$' -and
    ((Get-Date) - $_.CreationTime).Days -gt $retentionDays
} | ForEach-Object {
    Write-Host "Deleting old archive: $($_.Name)" -ForegroundColor Yellow
    Remove-Item $_.FullName -Recurse -Force
}
```

---

## Incident Response

**If Token Consumption Spikes:**

1. **Check Log Sizes:**
   ```bash
   powershell -File "$env:JENGO_ROOT\jengo-system-private\tools\startup\check-log-sizes.ps1"
   ```

2. **Identify Culprit:**
   - Look for files > 100KB
   - Check recent modification dates
   - Review line counts

3. **Emergency Rotation:**
   ```bash
   # For work-tracking.log
   tail -1000 work-tracking.log > work-tracking.log.tmp
   mv work-tracking.log.tmp work-tracking.log
   ```

4. **Document:**
   - Add to token-optimization-investigation doc
   - Update this protocol if new patterns found

---

## History

### 2026-04-05: Initial Protocol
- **Trigger:** work-tracking.log grew to 1.4MB (20,466 lines)
- **Impact:** Token consumption exceeded limits
- **Resolution:** Manual rotation to 1,000 lines (70KB)
- **Lesson:** Files loaded at every tool call must stay under 100KB

### Future Updates
- Document any new rotation incidents
- Refine thresholds based on actual performance
- Add automated rotation scripts

---

## References

- Token Optimization Investigation: `docs/token-optimization-investigation-2026-04-05.md`
- Pattern 226: Measurement Theater Elimination
- Pattern 157-159: State File Bloat
- Efficiency Fix Archive: `agentidentity/state/archive/efficiency-fix-2026-04-05/`

---

**Protocol Owner:** Jengo System
**Review Frequency:** Quarterly or after token consumption incidents
**Last Updated:** 2026-04-05
