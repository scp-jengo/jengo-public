# install-hooks.ps1 -- install the jengo secret-scan pre-commit hook into repos.
#
# PowerShell 5.1 compatible (no &&, no ternary, no ??).
#
# Usage:
#   .\install-hooks.ps1                          # repos from hook-repos.txt (next to this script)
#   .\install-hooks.ps1 -RepoPaths 'E:\projects\foo','E:\projects\bar'
#   .\install-hooks.ps1 -RepoListFile 'C:\somewhere\my-repos.txt'
#
# What it does per repo:
#   1. Resolves the real hooks directory via `git rev-parse --git-path hooks`
#      (works for normal repos, submodules and worktrees).
#   2. If an existing pre-commit hook is present and it is NOT ours, it is
#      preserved as `pre-commit.local` and chained AFTER the secret scan.
#   3. Writes a POSIX-sh shim `pre-commit` (LF, no BOM) that runs
#      pre-commit-secret-scan.py via `python` from PATH.
#   Idempotent: re-running just refreshes the shim; chaining happens once.

[CmdletBinding()]
param(
    [string[]]$RepoPaths,
    [string]$RepoListFile
)

$ErrorActionPreference = 'Stop'

$ShimMarker = 'JENGO-SECRET-SCAN-SHIM'

# Resolve scanner path (lives next to this script), forward slashes for sh
$ScannerPath = Join-Path $PSScriptRoot 'pre-commit-secret-scan.py'
if (-not (Test-Path $ScannerPath)) {
    Write-Error "Scanner not found: $ScannerPath"
    exit 1
}
$ScannerPathSh = (Resolve-Path $ScannerPath).Path -replace '\\', '/'

# Collect repo list
if (-not $RepoPaths -or $RepoPaths.Count -eq 0) {
    if (-not $RepoListFile) {
        $RepoListFile = Join-Path $PSScriptRoot 'hook-repos.txt'
    }
    if (-not (Test-Path $RepoListFile)) {
        Write-Error "No -RepoPaths given and repo list file not found: $RepoListFile"
        exit 1
    }
    $RepoPaths = @()
    foreach ($line in (Get-Content $RepoListFile)) {
        $trimmed = $line.Trim()
        if ($trimmed -ne '' -and -not $trimmed.StartsWith('#')) {
            $RepoPaths += $trimmed
        }
    }
}

function Write-ShFile {
    param([string]$Path, [string]$Content)
    # sh hooks need LF line endings and NO BOM (Out-File utf8 in PS 5.1 adds a BOM)
    $lf = $Content -replace "`r`n", "`n"
    $enc = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($Path, $lf, $enc)
}

$shimTemplate = @'
#!/bin/sh
# JENGO-SECRET-SCAN-SHIM v1 -- managed by install-hooks.ps1, do not edit by hand.
# Blocks commits containing secrets. See jengo-system-private/tools/hooks/README.md

python "__SCANNER__"
status=$?
if [ $status -ne 0 ]; then
    exit $status
fi

# Chain any pre-existing hook that was preserved during install
HOOKDIR=$(dirname "$0")
if [ -f "$HOOKDIR/pre-commit.local" ]; then
    sh "$HOOKDIR/pre-commit.local" "$@"
    exit $?
fi
exit 0
'@

$shimContent = $shimTemplate.Replace('__SCANNER__', $ScannerPathSh)

$ok = 0
$skipped = 0
foreach ($repo in $RepoPaths) {
    if (-not (Test-Path $repo)) {
        Write-Warning "SKIP (path not found): $repo"
        $skipped++
        continue
    }
    if (-not (Test-Path (Join-Path $repo '.git'))) {
        Write-Warning "SKIP (not a git repo): $repo"
        $skipped++
        continue
    }

    # Resolve hooks dir (handles submodule .git files and worktrees)
    $hooksRel = & git -C $repo rev-parse --git-path hooks
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "SKIP (git rev-parse failed): $repo"
        $skipped++
        continue
    }
    if ([System.IO.Path]::IsPathRooted($hooksRel)) {
        $hooksDir = $hooksRel
    } else {
        $hooksDir = Join-Path $repo $hooksRel
    }
    if (-not (Test-Path $hooksDir)) {
        New-Item -ItemType Directory -Force -Path $hooksDir | Out-Null
    }

    $hookPath = Join-Path $hooksDir 'pre-commit'
    $localPath = Join-Path $hooksDir 'pre-commit.local'

    if (Test-Path $hookPath) {
        $existing = [System.IO.File]::ReadAllText($hookPath)
        if ($existing.Contains($ShimMarker)) {
            # Ours already -- refresh in place (idempotent)
            Write-ShFile -Path $hookPath -Content $shimContent
            Write-Host "OK  (refreshed): $repo"
            $ok++
            continue
        }
        # Foreign hook: preserve and chain
        if (Test-Path $localPath) {
            Write-Warning "SKIP ($repo): both pre-commit and pre-commit.local exist and pre-commit is not ours. Resolve manually."
            $skipped++
            continue
        }
        Move-Item -Path $hookPath -Destination $localPath
        Write-Host "     preserved existing hook as pre-commit.local: $repo"
    }

    Write-ShFile -Path $hookPath -Content $shimContent
    Write-Host "OK  (installed): $repo"
    $ok++
}

Write-Host ""
Write-Host "Done. Installed/refreshed: $ok, skipped: $skipped."
if ($skipped -gt 0) {
    exit 1
}
exit 0
