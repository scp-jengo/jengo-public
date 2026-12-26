<#
.SYNOPSIS
    Jengo Orchestration Launcher — lightweight, cache-optimised Claude Code invocation.

.DESCRIPTION
    Embeds ORCHESTRATION_IDENTITY.md directly in the system prompt (~3KB vs 42KB
    CORE_IDENTITY.md). CLAUDE.md and zero-tolerance.md are referenced by path so
    the agent can read them via --add-dir without bloating the command line.

    Token savings vs full startup: ~15,000 tokens per agent.

.PARAMETERS
    -JengoRoot      Path to <jengo-root>
    -Model          Claude model (sonnet/opus/haiku)
#>
param(
    [Parameter(Mandatory=$true)] [string] $JengoRoot,
    [Parameter(Mandatory=$true)] [string] $Model
)

# ── Paths ─────────────────────────────────────────────────────────────────────
$IdentityMachine  = Join-Path $JengoRoot "jengo-identity-machine"
$IdentityPrivate  = Join-Path $JengoRoot "jengo-identity-private"
$SystemPrivate    = Join-Path $JengoRoot "jengo-system-private"
$SystemMachine    = Join-Path $JengoRoot "jengo-system-machine"
$KnowledgePrivate = Join-Path $JengoRoot "jengo-knowledge-private"
$WorldPrivate     = Join-Path $JengoRoot "jengo-world-private"
$RegistryMachine  = Join-Path $JengoRoot "jengo-registry-machine"

# ── Read orchestration identity (~3KB, replaces 42KB CORE_IDENTITY.md) ────────
$orchestrationIdentityPath = Join-Path $IdentityPrivate "ORCHESTRATION_IDENTITY.md"
if (-not (Test-Path $orchestrationIdentityPath)) {
    Write-Error "ORCHESTRATION_IDENTITY.md not found at $orchestrationIdentityPath"
    exit 1
}
$orchestrationIdentity = Get-Content $orchestrationIdentityPath -Raw

# ── Read task prompt from stdin ────────────────────────────────────────────────
# Use [Console]::In.ReadToEnd() — works when stdin is piped from cmd.exe/C# process
$taskPrompt = [Console]::In.ReadToEnd()

# ── Build system prompt (keep short — only embed identity, reference rest) ─────
# STABLE PREFIX (cached): identity + paths. Variable content (task) = user message.
$systemPrompt = @"
$orchestrationIdentity

---

## Repo Paths

JENGO_ROOT=$JengoRoot
IDENTITY_MACHINE=$IdentityMachine
IDENTITY_PRIVATE=$IdentityPrivate
SYSTEM_PRIVATE=$SystemPrivate
SYSTEM_MACHINE=$SystemMachine
KNOWLEDGE_PRIVATE=$KnowledgePrivate
WORLD_PRIVATE=$WorldPrivate
REGISTRY_MACHINE=$RegistryMachine

---

## Additional Context (read when relevant)

- Operational manual  : $SystemPrivate\CLAUDE.md
- Hard rules          : $SystemPrivate\rules\zero-tolerance.md
- Worktree pool       : $RegistryMachine\worktrees.pool.md
- PR dependencies     : $RegistryMachine\pr-dependencies.md

---

You are running in AUTONOMOUS ORCHESTRATION MODE (--print, non-interactive).
Your task is provided as the user message. Execute it completely. Report outcome when done.
"@

# ── Locate Claude CLI ──────────────────────────────────────────────────────────
$claudeCmd = Join-Path $env:APPDATA "npm\claude.cmd"
if (-not (Test-Path $claudeCmd)) { $claudeCmd = "claude" }

# ── Build args ─────────────────────────────────────────────────────────────────
# --output-format stream-json --verbose (task 1013): emits one JSON event per line instead of
# plain text, ending in a "result" event carrying the real Claude Code session_id. jengo-agi's
# AgentCoordinator.ExtractResultSessionId parses that last line to populate AgentInstance.SessionId
# for CLI-mode agents, so a completed task's session can be resumed later via
# POST /api/agents/{id}/chat ("chat with completed agents"). --verbose is REQUIRED by the CLI
# whenever --print is combined with --output-format=stream-json (it refuses to start otherwise).
# This is purely additive to what a plain-text --print run already did: every existing
# rate-limit/instant-death/auth-failure string-match in AgentCoordinator keeps working unchanged,
# since those substrings still appear verbatim inside the JSON text; only a coordinator built
# BEFORE this change (i.e. not yet redeployed) will show a raw JSON blob instead of a clean
# message in its dashboard error-hint field for a same-session short-output failure — cosmetic
# only, not a functional break.
$claudeArgs = @(
    "--dangerously-skip-permissions",
    "--append-system-prompt", $systemPrompt,
    "--model", $Model,
    "--effort", "xhigh",
    "--print",
    "--output-format", "stream-json",
    "--verbose",
    "--add-dir", $IdentityMachine,
    "--add-dir", $IdentityPrivate,
    "--add-dir", $SystemPrivate,
    "--add-dir", $SystemMachine,
    "--add-dir", $KnowledgePrivate,
    "--add-dir", $WorldPrivate,
    "--add-dir", $RegistryMachine
)

# ── Write task to temp file and pipe to claude ─────────────────────────────────
$tempInput = [System.IO.Path]::GetTempFileName()
try {
    [System.IO.File]::WriteAllText($tempInput, $taskPrompt, [System.Text.Encoding]::UTF8)
    Get-Content $tempInput | & $claudeCmd @claudeArgs
    $exitCode = $LASTEXITCODE
} finally {
    Remove-Item $tempInput -ErrorAction SilentlyContinue
}

exit $exitCode
