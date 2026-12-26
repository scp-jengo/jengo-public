# update-project-registry.ps1
# Scant E:\projects en schrijft PROJECTS.md bij in jengo-registry-machine

$PROJECTS_DIR = "F:\projects"
$OUTPUT_FILE  = "<jengo-root>\jengo-registry-machine\projects\PROJECTS.md"
$CUTOFF_ACTIVE = (Get-Date).AddDays(-30)

$SKIP = @('_archive','node_modules','uploads','seo-god-worktrees','seo-god-pr255',
          'seo-god-review-pr-231','a client-platform-openai-refactor','jengo-agi-autonomous',
          'jengo-knowledge-commons','p_eff')

$dirs = Get-ChildItem $PROJECTS_DIR -Directory |
        Where-Object { $SKIP -notcontains $_.Name } |
        Sort-Object Name

$active   = New-Object System.Collections.ArrayList
$inactive = New-Object System.Collections.ArrayList

foreach ($dir in $dirs) {
    $path     = $dir.FullName
    $name     = $dir.Name
    $modified = $dir.LastWriteTime

    # GitHub remote
    $github = ""
    if (Test-Path "$path\.git") {
        $remote = & git -C $path remote get-url origin 2>$null
        if ($remote -match "github") {
            $github = $remote -replace '\.git$','' -replace 'git@github\.com:','https://github.com/'
        }
    }

    # Beschrijving: package.json > README > mapnaam
    $desc = ""
    $pkgPath = "$path\package.json"
    if (Test-Path $pkgPath) {
        try {
            $pkg = Get-Content $pkgPath -Raw -Encoding UTF8 | ConvertFrom-Json -ErrorAction Stop
            if ($pkg.description) { $desc = $pkg.description }
            elseif ($pkg.name)    { $desc = $pkg.name }
        } catch {}
    }
    if (-not $desc) {
        $readmePath = "$path\README.md"
        if (-not (Test-Path $readmePath)) { $readmePath = "$path\readme.md" }
        if (Test-Path $readmePath) {
            $lines = Get-Content $readmePath -Encoding UTF8 | Where-Object { $_ -match '\S' } | Select-Object -First 5
            $noHeader = $lines | Where-Object { $_ -notmatch '^\s*#' } | Select-Object -First 1
            if ($noHeader) { $desc = $noHeader.Trim() }
            else           { $desc = ($lines | Select-Object -First 1) -replace '^\s*#+\s*','' }
        }
    }
    if (-not $desc) { $desc = $name -replace '[-_]',' ' }
    if ($desc.Length -gt 80) { $desc = $desc.Substring(0,77) + "..." }
    $desc = $desc -replace '\|','-'  # pipe breekt markdown tabel

    $status = if ($modified -gt $CUTOFF_ACTIVE) { "actief" } else { "inactief" }

    $entry = [PSCustomObject]@{
        Name     = $name
        GitHub   = $github
        Desc     = $desc
        Modified = $modified.ToString("yyyy-MM-dd")
        Status   = $status
    }

    if ($status -eq "actief") { $null = $active.Add($entry) }
    else                       { $null = $inactive.Add($entry) }
}

# Bouw output
$now = Get-Date -Format "yyyy-MM-dd HH:mm"
$out = New-Object System.Text.StringBuilder

$null = $out.AppendLine("# Project Registry")
$null = $out.AppendLine("**Bijgewerkt:** $now  ")
$null = $out.AppendLine("**Bron:** F:\projects ($($dirs.Count) projecten, $($active.Count) actief)**")
$null = $out.AppendLine("")
$null = $out.AppendLine("---")
$null = $out.AppendLine("")
$null = $out.AppendLine("## Actief (afgelopen 30 dagen)")
$null = $out.AppendLine("")
$null = $out.AppendLine("| Project | Omschrijving | GitHub | Gewijzigd |")
$null = $out.AppendLine("|---------|-------------|--------|-----------|")

foreach ($e in ($active | Sort-Object Modified -Descending)) {
    $gh  = if ($e.GitHub) { "[link]($($e.GitHub))" } else { "-" }
    $row = "| **$($e.Name)** | $($e.Desc) | $gh | $($e.Modified) |"
    $null = $out.AppendLine($row)
}

$null = $out.AppendLine("")
$null = $out.AppendLine("---")
$null = $out.AppendLine("")
$null = $out.AppendLine("## Inactief (> 30 dagen)")
$null = $out.AppendLine("")
$null = $out.AppendLine("| Project | Omschrijving | GitHub | Gewijzigd |")
$null = $out.AppendLine("|---------|-------------|--------|-----------|")

foreach ($e in ($inactive | Sort-Object Modified -Descending)) {
    $gh  = if ($e.GitHub) { "[link]($($e.GitHub))" } else { "-" }
    $row = "| $($e.Name) | $($e.Desc) | $gh | $($e.Modified) |"
    $null = $out.AppendLine($row)
}

[System.IO.File]::WriteAllText($OUTPUT_FILE, $out.ToString(), [System.Text.Encoding]::UTF8)
Write-Host "Registry bijgewerkt: $OUTPUT_FILE"
Write-Host "Actief: $($active.Count)  Inactief: $($inactive.Count)  Totaal: $($dirs.Count)"
