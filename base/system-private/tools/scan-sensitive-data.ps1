<#
.SYNOPSIS
    Scans files for sensitive data before publishing to public repositories.

.DESCRIPTION
    Reads pattern definitions from sensitive-data-patterns.json and scans
    files/directories for matches. Returns findings with category, severity,
    line number, matched content, and replacement suggestions.

.PARAMETER Path
    File or directory to scan.

.PARAMETER Recursive
    Scan subdirectories recursively.

.PARAMETER IncludeFilePaths
    Also scan file paths themselves for sensitive patterns.

.PARAMETER FailOnFindings
    Return exit code 1 if any findings detected.

.PARAMETER Json
    Output findings as JSON for programmatic consumption.

.PARAMETER ConfigFile
    Override default patterns config file path.

.PARAMETER MinSeverity
    Minimum severity to report: CRITICAL, HIGH, MEDIUM. Default: MEDIUM.

.EXAMPLE
    .\scan-sensitive-data.ps1 -Path "<jengo-root>\jengo-system-private" -Recursive
    .\scan-sensitive-data.ps1 -Path ".\README.md" -FailOnFindings -Json
#>

param(
    [Parameter(Mandatory = $true)]
    [string]$Path,

    [switch]$Recursive,

    [switch]$IncludeFilePaths,

    [switch]$FailOnFindings,

    [switch]$Json,

    [string]$ConfigFile = "",

    [ValidateSet("CRITICAL", "HIGH", "MEDIUM")]
    [string]$MinSeverity = "MEDIUM"
)

$ErrorActionPreference = "Stop"

# Resolve config file
if (-not $ConfigFile) {
    $ConfigFile = Join-Path $PSScriptRoot "config\sensitive-data-patterns.json"
}

if (-not (Test-Path $ConfigFile)) {
    Write-Error "Config file not found: $ConfigFile"
    exit 2
}

# Load patterns
$config = Get-Content $ConfigFile -Raw | ConvertFrom-Json

# Severity ordering
$severityOrder = @{ "CRITICAL" = 3; "HIGH" = 2; "MEDIUM" = 1 }
$minSeverityValue = $severityOrder[$MinSeverity]

# Collect files to scan
$files = @()
if (Test-Path $Path -PathType Leaf) {
    $files += Get-Item $Path
} elseif (Test-Path $Path -PathType Container) {
    $getChildParams = @{
        Path   = $Path
        File   = $true
    }
    if ($Recursive) {
        $getChildParams.Recurse = $true
    }
    $files += Get-ChildItem @getChildParams | Where-Object {
        # Skip binary files, git internals, and node_modules
        $ext = $_.Extension.ToLower()
        $skip = @('.exe', '.dll', '.bin', '.obj', '.pdb', '.zip', '.tar', '.gz',
                  '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg', '.woff', '.woff2',
                  '.ttf', '.eot', '.mp3', '.mp4', '.avi', '.mov', '.pdf',
                  '.db', '.sqlite', '.mmap', '.lock')
        $ext -notin $skip -and
        $_.FullName -notmatch '[\\/]\.git[\\/]' -and
        $_.FullName -notmatch '[\\/]node_modules[\\/]' -and
        $_.FullName -notmatch '[\\/]bin[\\/]' -and
        $_.FullName -notmatch '[\\/]obj[\\/]'
    }
} else {
    Write-Error "Path not found: $Path"
    exit 2
}

# Results collection
$findings = [System.Collections.ArrayList]::new()

function Test-Exception {
    param(
        [string]$Text,
        [array]$Exceptions
    )
    foreach ($exc in $Exceptions) {
        if ($Text -match $exc) {
            return $true
        }
    }
    return $false
}

function Scan-Content {
    param(
        [string]$Content,
        [string]$FilePath,
        [int]$LineNumber,
        [object]$Category
    )

    $categoryFindings = @()

    # Check regex patterns
    foreach ($pattern in $Category.patterns) {
        if (-not $pattern) { continue }
        try {
            $matches = [regex]::Matches($Content, $pattern)
            foreach ($m in $matches) {
                $matched = $m.Value
                if (-not (Test-Exception -Text $matched -Exceptions $Category.exceptions)) {
                    # Truncate match for display
                    $displayMatch = if ($matched.Length -gt 80) { $matched.Substring(0, 77) + "..." } else { $matched }
                    $categoryFindings += @{
                        category       = $Category.name
                        severity       = $Category.severity
                        file           = $FilePath
                        line           = $LineNumber
                        matchType      = "pattern"
                        matched        = $displayMatch
                        suggestion     = $Category.replacementHint
                    }
                }
            }
        } catch {
            # Skip invalid regex silently
        }
    }

    # Check keyword matches
    foreach ($keyword in $Category.keywords) {
        if (-not $keyword) { continue }
        if ($Content -like "*$keyword*") {
            # Check if the full line is an exception
            if (-not (Test-Exception -Text $Content -Exceptions $Category.exceptions)) {
                $categoryFindings += @{
                    category       = $Category.name
                    severity       = $Category.severity
                    file           = $FilePath
                    line           = $LineNumber
                    matchType      = "keyword"
                    matched        = $keyword
                    suggestion     = $Category.replacementHint
                }
            }
        }
    }

    return $categoryFindings
}

# Process each file
$fileCount = 0
$totalFindings = 0

foreach ($file in $files) {
    $fileCount++

    # Scan file path if requested
    if ($IncludeFilePaths) {
        foreach ($category in $config.categories) {
            if ($severityOrder[$category.severity] -lt $minSeverityValue) { continue }
            $pathFindings = Scan-Content -Content $file.FullName -FilePath $file.FullName -LineNumber 0 -Category $category
            foreach ($f in $pathFindings) {
                $f.matchType = "filepath"
                [void]$findings.Add($f)
            }
        }
    }

    # Read file content line by line
    try {
        $lines = [System.IO.File]::ReadAllLines($file.FullName)
    } catch {
        # Skip files that can't be read (encoding issues, locked, etc.)
        continue
    }

    for ($i = 0; $i -lt $lines.Count; $i++) {
        $line = $lines[$i]
        if ([string]::IsNullOrWhiteSpace($line)) { continue }

        foreach ($category in $config.categories) {
            if ($severityOrder[$category.severity] -lt $minSeverityValue) { continue }
            $lineFindings = Scan-Content -Content $line -FilePath $file.FullName -LineNumber ($i + 1) -Category $category
            foreach ($f in $lineFindings) {
                [void]$findings.Add($f)
            }
        }
    }
}

# Deduplicate: same file + line + category + matched = one finding
$dedupKey = @{}
$uniqueFindings = [System.Collections.ArrayList]::new()
foreach ($f in $findings) {
    $key = "$($f.file)|$($f.line)|$($f.category)|$($f.matched)"
    if (-not $dedupKey.ContainsKey($key)) {
        $dedupKey[$key] = $true
        [void]$uniqueFindings.Add($f)
    }
}

# Sort by severity (CRITICAL first), then file, then line
$sortedFindings = $uniqueFindings | Sort-Object @{Expression={$severityOrder[$_.severity]}; Descending=$true}, file, line

# Output
if ($Json) {
    $output = @{
        scanDate     = (Get-Date -Format "yyyy-MM-ddTHH:mm:ss")
        path         = $Path
        filesScanned = $fileCount
        totalFindings = $sortedFindings.Count
        findings     = @($sortedFindings)
        summary      = @{
            CRITICAL = @($sortedFindings | Where-Object { $_.severity -eq "CRITICAL" }).Count
            HIGH     = @($sortedFindings | Where-Object { $_.severity -eq "HIGH" }).Count
            MEDIUM   = @($sortedFindings | Where-Object { $_.severity -eq "MEDIUM" }).Count
        }
    }
    $output | ConvertTo-Json -Depth 5
} else {
    # Human-readable output
    if ($sortedFindings.Count -eq 0) {
        Write-Host "`n  PASS - No sensitive data found" -ForegroundColor Green
        Write-Host "  Scanned $fileCount files in $Path`n"
    } else {
        Write-Host "`n  FINDINGS: $($sortedFindings.Count) sensitive data match(es) detected" -ForegroundColor Red
        Write-Host "  Scanned $fileCount files in $Path`n"

        # Group by severity
        foreach ($sev in @("CRITICAL", "HIGH", "MEDIUM")) {
            $sevFindings = @($sortedFindings | Where-Object { $_.severity -eq $sev })
            if ($sevFindings.Count -eq 0) { continue }

            $color = switch ($sev) {
                "CRITICAL" { "Red" }
                "HIGH"     { "Yellow" }
                "MEDIUM"   { "Cyan" }
            }

            Write-Host "  [$sev] ($($sevFindings.Count) findings)" -ForegroundColor $color
            foreach ($f in $sevFindings) {
                $relPath = $f.file
                try { $relPath = [System.IO.Path]::GetRelativePath($Path, $f.file) } catch {}
                $lineInfo = if ($f.line -gt 0) { ":$($f.line)" } else { "" }
                Write-Host "    $relPath$lineInfo" -ForegroundColor White -NoNewline
                Write-Host " [$($f.category)]" -ForegroundColor DarkGray -NoNewline
                Write-Host " $($f.matched)" -ForegroundColor $color
                Write-Host "      -> Replace with: $($f.suggestion)" -ForegroundColor DarkGray
            }
            Write-Host ""
        }

        Write-Host "  Summary: CRITICAL=$(@($sortedFindings | Where-Object { $_.severity -eq 'CRITICAL' }).Count) HIGH=$(@($sortedFindings | Where-Object { $_.severity -eq 'HIGH' }).Count) MEDIUM=$(@($sortedFindings | Where-Object { $_.severity -eq 'MEDIUM' }).Count)" -ForegroundColor White
        Write-Host ""
    }
}

# Exit code
if ($FailOnFindings -and $sortedFindings.Count -gt 0) {
    exit 1
}
exit 0
