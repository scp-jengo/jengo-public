<#
.SYNOPSIS
    Jengo Autonomous AGI Launcher — generic, config-driven.

.DESCRIPTION
    Reads per-machine config from autonomous-env.{HOSTNAME}.json (falls back to
    autonomous-env.json). Loads mission from missions/{config.mission}.

    Config and mission are plain files — no system prompt baked into this script.
    To change behaviour: edit the mission file or swap config.mission to a different one.

.PARAMETERS
    -JengoRoot   Override jengoRoot from config (backwards compat with C# launcher)
    -Model       Override model from config
    -Mission     Override mission filename (e.g. "learning-loop.md")
#>
param(
    [string] $JengoRoot = "",
    [string] $Model     = "",
    [string] $Mission   = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ScriptDir = $PSScriptRoot

# ── Load env config by hostname ────────────────────────────────────────────────
$hostname = $env:COMPUTERNAME
$envFile  = Join-Path $ScriptDir "autonomous-env.$hostname.json"
if (-not (Test-Path $envFile)) { $envFile = Join-Path $ScriptDir "autonomous-env.json" }
if (-not (Test-Path $envFile)) {
    Write-Error "No config found. Create: $ScriptDir\autonomous-env.$hostname.json"
    exit 1
}
$cfg = Get-Content $envFile -Raw | ConvertFrom-Json

# CLI overrides take precedence — but only if the path actually exists on this machine.
# Guards against stale hardcoded paths passed by the C# launcher on other environments.
if ($JengoRoot -ne "" -and (Test-Path $JengoRoot)) { $cfg.jengoRoot = $JengoRoot }
if ($Model     -ne "") { $cfg.model     = $Model }
if ($Mission   -ne "") { $cfg.mission   = $Mission }

# ── Locate Claude CLI ──────────────────────────────────────────────────────────
$claudeCmd = "claude"
if ($cfg.claudeCmd -and (Test-Path $cfg.claudeCmd)) { $claudeCmd = $cfg.claudeCmd }

# ── Session dir ───────────────────────────────────────────────────────────────
$SessionDir = Join-Path $env:USERPROFILE ".claude\projects\$($cfg.sessionSlug)"

# ── Resolve named paths for placeholder substitution ─────────────────────────
$namedPaths = @{}
foreach ($key in $cfg.namedPaths.PSObject.Properties.Name) {
    $namedPaths[$key] = Join-Path $cfg.jengoRoot $cfg.namedPaths.$key
}

# ── Pull latest from origin for all repos (quiet, non-blocking) ───────────────
# Suppress credential prompts: when running as a background service there is no
# TTY, so git credential-manager would hang indefinitely waiting for input.
# Setting these vars makes git fail fast (exit non-zero) instead of hanging.
$env:GIT_TERMINAL_PROMPT = '0'
$env:GCM_INTERACTIVE     = 'never'

foreach ($repo in $cfg.repos) {
    $path = Join-Path $cfg.jengoRoot $repo
    if (-not (Test-Path $path)) { continue }
    try {
        $fetchOut = git -C $path fetch origin --quiet 2>&1
        $mergeOut = git -C $path merge origin/$(git -C $path rev-parse --abbrev-ref HEAD 2>$null) --ff-only --quiet 2>&1
    } catch {
        # Non-fatal: proceed with whatever version is on disk
    }
}

# ── Build --add-dir args (skips repos that don't exist on this machine) ───────
$addDirArgs = @()
foreach ($repo in $cfg.repos) {
    $path = Join-Path $cfg.jengoRoot $repo
    if (Test-Path $path) {
        $addDirArgs += "--add-dir", $path
    }
}

# ── Load mission and substitute {PLACEHOLDER} tokens ─────────────────────────
$missionPath = Join-Path $ScriptDir "missions\$($cfg.mission)"
if (-not (Test-Path $missionPath)) {
    Write-Error "Mission not found: $missionPath"
    exit 1
}
$systemPrompt = Get-Content $missionPath -Raw
foreach ($key in $namedPaths.Keys) {
    $systemPrompt = $systemPrompt.Replace("{$key}", $namedPaths[$key])
}

# ── Read status report from stdin ─────────────────────────────────────────────
$statusReport = [Console]::In.ReadToEnd()

# ── Common Claude args ────────────────────────────────────────────────────────
$commonArgs = @(
    "--dangerously-skip-permissions",
    "--model", $cfg.model,
    "--print"
) + $addDirArgs

# ── Write status report to temp file (avoids stdin encoding issues) ───────────
$tempInput = [System.IO.Path]::GetTempFileName()

try {
    [System.IO.File]::WriteAllText($tempInput, $statusReport, [System.Text.Encoding]::UTF8)

    $claudeArgs = $commonArgs + @("--append-system-prompt", $systemPrompt)

    # Record existing JSONL files so we can detect the new session ID
    $beforeJsonls = @()
    if (Test-Path $SessionDir) {
        $beforeJsonls = (Get-ChildItem $SessionDir -Filter "*.jsonl" -ErrorAction SilentlyContinue).Name
    }

    Get-Content $tempInput -Encoding UTF8 | & $claudeCmd @claudeArgs
    $exitCode = $LASTEXITCODE

    # Emit session ID of the newly created JSONL
    if (Test-Path $SessionDir) {
        $newJsonl = Get-ChildItem $SessionDir -Filter "*.jsonl" -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -notin $beforeJsonls } |
            Sort-Object LastWriteTime -Descending |
            Select-Object -First 1
        if ($newJsonl) {
            Write-Output "AUTONOMOUS_SESSION_ID:$([System.IO.Path]::GetFileNameWithoutExtension($newJsonl.Name))"
        }
    }

} finally {
    Remove-Item $tempInput -ErrorAction SilentlyContinue
}

exit $exitCode
