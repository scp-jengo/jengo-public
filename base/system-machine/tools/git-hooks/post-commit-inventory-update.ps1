# Git Post-Commit Hook: Update Inventory
# This hook updates the project inventory when commits are made

$RepoPath = git rev-parse --show-toplevel
$RepoName = Split-Path $RepoPath -Leaf
$InventoryPath = "<jengo-root>\jengo-registry-machine\PC_INVENTORY.md"

# Quick update: just update timestamp for this specific repo
if (Test-Path $InventoryPath) {
    $Content = Get-Content $InventoryPath -Raw
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

    # Log the commit
    $LogEntry = "[$Timestamp] Commit detected in: $RepoName"
    Add-Content -Path "<jengo-root>\jengo-knowledge-private\logs\inventory-updates.log" -Value $LogEntry

    # Optionally trigger full scan if significant changes
    $ChangedFiles = git diff-tree --no-commit-id --name-only -r HEAD | Measure-Object | Select-Object -ExpandProperty Count
    if ($ChangedFiles -gt 10) {
        Add-Content -Path "<jengo-root>\jengo-knowledge-private\logs\inventory-updates.log" -Value "  -> Large commit detected ($ChangedFiles files), full scan recommended"
    }
}
