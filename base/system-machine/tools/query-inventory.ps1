# Quick Inventory Query Tool
param(
    [string]$Search,
    [switch]$Git,
    [switch]$Active,
    [switch]$Stale
)

$InventoryPath = "<jengo-root>\jengo-registry-machine\PC_INVENTORY.md"

if (!(Test-Path $InventoryPath)) {
    Write-Host "Inventory not found. Run scan-pc-inventory.ps1 first." -ForegroundColor Red
    exit 1
}

$Content = Get-Content $InventoryPath -Raw

if ($Search) {
    Write-Host "Searching for: $Search" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match $Search } | ForEach-Object {
        Write-Host $_ -ForegroundColor Yellow
    }
}
elseif ($Git) {
    Write-Host "Git repositories:" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match "\[GIT\]" } | ForEach-Object {
        Write-Host $_ -ForegroundColor Green
    }
}
elseif ($Active) {
    Write-Host "Active projects:" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match "\[ACTIVE\]" } | ForEach-Object {
        Write-Host $_ -ForegroundColor Green
    }
}
elseif ($Stale) {
    Write-Host "Stale projects:" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match "\[STALE\]" } | ForEach-Object {
        Write-Host $_ -ForegroundColor Gray
    }
}
else {
    # Show summary
    Write-Host "=== INVENTORY SUMMARY ===" -ForegroundColor Cyan
    $Content -split "`n" | Where-Object { $_ -match "^-.*Total Projects" -or $_ -match "^-.*Git Repositories" -or $_ -match "^-.*Active" -or $_ -match "^-.*Stale" } | ForEach-Object {
        Write-Host $_ -ForegroundColor Yellow
    }
    Write-Host ""
    Write-Host "Usage:" -ForegroundColor Cyan
    Write-Host "  query-inventory.ps1 -Search 'jengo'" -ForegroundColor Gray
    Write-Host "  query-inventory.ps1 -Git" -ForegroundColor Gray
    Write-Host "  query-inventory.ps1 -Active" -ForegroundColor Gray
    Write-Host "  query-inventory.ps1 -Stale" -ForegroundColor Gray
}
