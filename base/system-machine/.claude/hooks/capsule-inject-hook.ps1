# Claude Code Hook: UserPromptSubmit (SYNCHRONOUS)
# Fires on every user message BEFORE Claude processes it.
# If an active task capsule exists, injects it into context every INJECT_EVERY turns.
# Stdout output is prepended to Claude's context window for this turn.

$ErrorActionPreference = "SilentlyContinue"

$capsuleDir  = "<jengo-root>\jengo-knowledge-private\tasks\active"
$stateFile   = "<jengo-root>\jengo-knowledge-private\tasks\active\.session-state.json"
$injectEvery = 15

# --- Load state ---
$turnCount        = 0
$lastInjectedTurn = -999
$capsuleFile      = ""

if (Test-Path $stateFile) {
    try {
        $s = Get-Content $stateFile -Raw | ConvertFrom-Json
        $turnCount        = [int]$s.turn_count
        $lastInjectedTurn = [int]$s.last_injected_turn
        $capsuleFile      = [string]$s.capsule_file
    } catch {}
}

# --- Increment turn ---
$turnCount++

# --- Find newest active capsule ---
$newest = Get-ChildItem "$capsuleDir\*.capsule.md" -ErrorAction SilentlyContinue |
          Sort-Object LastWriteTime -Descending |
          Select-Object -First 1

if ($newest) {
    $capsuleFile = $newest.FullName

    # --- Inject if due ---
    if (($turnCount - $lastInjectedTurn) -ge $injectEvery) {
        $content = Get-Content $capsuleFile -Raw -ErrorAction SilentlyContinue
        if ($content) {
            $basename = Split-Path $capsuleFile -Leaf
            Write-Output ""
            Write-Output "=== TASK CAPSULE RE-INJECTION (turn $turnCount) — $basename ==="
            Write-Output $content
            Write-Output "=== END TASK CAPSULE ==="
            Write-Output ""
            $lastInjectedTurn = $turnCount
        }
    }
}

# --- Save state ---
$newState = [PSCustomObject]@{
    turn_count        = $turnCount
    last_injected_turn = $lastInjectedTurn
    capsule_file      = $capsuleFile
}
$newState | ConvertTo-Json | Out-File -FilePath $stateFile -Encoding UTF8 -Force

exit 0
