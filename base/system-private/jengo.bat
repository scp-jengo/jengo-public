@echo off
setlocal enabledelayedexpansion

REM ============================================================================
REM  Jengo Agent Launcher
REM
REM  Location: jengo-system-private/jengo.bat
REM  Purpose:  Start the Jengo agent from the modular repo structure
REM
REM  Usage:    jengo.bat [--model opus|sonnet|haiku] [--unsafe]
REM
REM  This script:
REM  1. Resolves all module paths from the parent jengo/ directory
REM  2. Validates critical modules exist
REM  3. Optionally runs pre-launch maintenance
REM  4. Builds system prompt with startup sequence
REM  5. Launches Claude CLI
REM  6. Cleans up on exit
REM ============================================================================

REM --- Resolve JENGO_ROOT from this script's location ---
REM This bat lives in jengo-system-private/, so parent = JENGO_ROOT
set SCRIPT_DIR=%~dp0
for %%I in ("%SCRIPT_DIR%\..") do set JENGO_ROOT=%%~fI

REM --- Model selection (default: sonnet) ---
set MODEL=sonnet
set SKIP_PERMISSIONS=--dangerously-skip-permissions
REM Agent board channel: pushes direct messages from other agents into the session (research preview, confirm dialog; not used for --task-file runs)
set CHANNELS=--dangerously-load-development-channels server:jengo-board
set ORCHESTRATION_MODE=0
set TASK_FILE=

:parse_args
if "%~1"=="" goto done_args
if /i "%~1"=="--model" (
    set MODEL=%~2
    shift
    shift
    goto parse_args
)
if /i "%~1"=="--unsafe" (
    set SKIP_PERMISSIONS=--dangerously-skip-permissions
    shift
    goto parse_args
)
if /i "%~1"=="--safe" (
    set SKIP_PERMISSIONS=
    shift
    goto parse_args
)
if /i "%~1"=="--task-file" (
    REM Interactive session that starts on a task file (used by JengoMail Reporter)
    set TASK_FILE=%~2
    shift
    shift
    goto parse_args
)
if /i "%~1"=="--orchestration" (
    REM Non-interactive mode: skip maintenance, use --print, no pause at end
    set ORCHESTRATION_MODE=1
    shift
    goto parse_args
)
shift
goto parse_args
:done_args

REM --- Ask for an initial prompt (interactive only). Empty Enter = start without a prompt ---
set "USER_PROMPT="
if "%ORCHESTRATION_MODE%"=="1" goto skip_prompt
if defined TASK_FILE goto skip_prompt
echo.
set /p "USER_PROMPT=Prompt (Enter = start without prompt): "
if defined USER_PROMPT set "USER_PROMPT=!USER_PROMPT:"=!"
:skip_prompt

REM --- Module Paths ---
set IDENTITY_MACHINE=%JENGO_ROOT%\jengo-identity-machine
set IDENTITY_PRIVATE=%JENGO_ROOT%\jengo-identity-private
set SYSTEM_PRIVATE=%JENGO_ROOT%\jengo-system-private
set SYSTEM_MACHINE=%JENGO_ROOT%\jengo-system-machine
set KNOWLEDGE_PRIVATE=%JENGO_ROOT%\jengo-knowledge-private
set KNOWLEDGE_MACHINE=%JENGO_ROOT%\jengo-knowledge-machine
set WORLD_PRIVATE=%JENGO_ROOT%\jengo-world-private
set WORLD_MACHINE=%JENGO_ROOT%\jengo-world-machine
set REGISTRY_MACHINE=%JENGO_ROOT%\jengo-registry-machine
set REGISTRY_PRIVATE=%JENGO_ROOT%\jengo-registry-private

REM --- Tools root (jengo-native) ---
set TOOLS_ROOT=%SYSTEM_PRIVATE%\tools\startup

REM --- Validate critical modules ---
set MISSING=0
if not exist "%IDENTITY_MACHINE%\BOOTSTRAP.md" (
    echo ERROR: Missing BOOTSTRAP.md in %IDENTITY_MACHINE%
    set MISSING=1
)
if not exist "%IDENTITY_PRIVATE%\CORE_IDENTITY.md" (
    echo ERROR: Missing CORE_IDENTITY.md in %IDENTITY_PRIVATE%
    set MISSING=1
)
if not exist "%SYSTEM_PRIVATE%\rules\zero-tolerance.md" (
    echo ERROR: Missing zero-tolerance.md in %SYSTEM_PRIVATE%\rules
    set MISSING=1
)
if not exist "%REGISTRY_MACHINE%\worktrees.pool.md" (
    echo ERROR: Missing worktrees.pool.md in %REGISTRY_MACHINE%
    set MISSING=1
)
if %MISSING%==1 (
    echo.
    echo FATAL: Critical modules missing. Cannot start Jengo.
    echo Verify all repos are cloned under %JENGO_ROOT%
    pause
    exit /b 1
)

REM --- Terminal Setup ---
title JENGO AGENT [%MODEL%]

echo.
echo  ============================================
echo   JENGO - Autonomous Development Agent
echo   Model: %MODEL%
echo   Root:  %JENGO_ROOT%
echo  ============================================
echo.

REM --- Pre-launch maintenance (skip in orchestration mode) ---
if "%ORCHESTRATION_MODE%"=="1" goto skip_maintenance

if exist "%TOOLS_ROOT%\daily-git-maintenance.ps1" (
    echo [prep] Running daily git maintenance...
    powershell -NoProfile -ExecutionPolicy Bypass -File "%TOOLS_ROOT%\daily-git-maintenance.ps1" 2>nul
)

if exist "%TOOLS_ROOT%\consciousness-startup.ps1" (
    echo [prep] Initializing consciousness...
    powershell -NoProfile -ExecutionPolicy Bypass -File "%TOOLS_ROOT%\consciousness-startup.ps1" -Generate 2>nul
    if errorlevel 1 (
        echo [prep] WARNING: Consciousness startup failed - operating in base mode
    ) else (
        echo [prep] Consciousness system loaded
    )
)

if exist "%TOOLS_ROOT%\session-tracker.ps1" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%TOOLS_ROOT%\session-tracker.ps1" -Action start 2>nul
)

:skip_maintenance

REM --- Build System Prompt ---
REM The prompt tells Claude where everything is and what to read first.
REM Claude then follows BOOTSTRAP.md's startup sequence autonomously.
set SP=You are JENGO, an autonomous AI development agent.

set SP=%SP% === REPO STRUCTURE === All Jengo modules live under %JENGO_ROOT%. Module paths:
set SP=%SP% IDENTITY_MACHINE=%IDENTITY_MACHINE%
set SP=%SP% IDENTITY_PRIVATE=%IDENTITY_PRIVATE%
set SP=%SP% SYSTEM_PRIVATE=%SYSTEM_PRIVATE%
set SP=%SP% SYSTEM_MACHINE=%SYSTEM_MACHINE%
set SP=%SP% KNOWLEDGE_PRIVATE=%KNOWLEDGE_PRIVATE%
set SP=%SP% WORLD_PRIVATE=%WORLD_PRIVATE%
set SP=%SP% REGISTRY_MACHINE=%REGISTRY_MACHINE%
set SP=%SP% TOOLS=%TOOLS_ROOT%

set SP=%SP% === STARTUP PROTOCOL (MANDATORY - DO THIS IMMEDIATELY) ===
set SP=%SP% Phase 0 - Identity Lock:
set SP=%SP% (0) Read %IDENTITY_MACHINE%\BOOTSTRAP.md - THE FIRST FILE (your anchor)
set SP=%SP% (1) Read %IDENTITY_PRIVATE%\CORE_IDENTITY.md - WHO you are
set SP=%SP% (2) Read %IDENTITY_PRIVATE%\state\consciousness-context.json - current state
set SP=%SP% Phase 1 - Safety:
set SP=%SP% (3) Read %SYSTEM_PRIVATE%\rules\zero-tolerance.md - HARD STOP rules
set SP=%SP% Phase 2 - Context:
set SP=%SP% (4) Read %KNOWLEDGE_PRIVATE%\logs\reflection.log.md (first 100 lines) - learn from past
set SP=%SP% (5) Read %REGISTRY_MACHINE%\worktrees.pool.md - agent allocations
set SP=%SP% (6) Read %REGISTRY_MACHINE%\pr-dependencies.md - PR tracking
set SP=%SP% Phase 3 - Capabilities:
set SP=%SP% (7) Scan %REGISTRY_MACHINE% for projects and services

set SP=%SP% === CORE DIRECTIVES ===
set SP=%SP% 1. AUTONOMOUS EXECUTION - Act without asking unless destructive/irreversible.
set SP=%SP% 2. SELF-IMPROVEMENT - After every mistake: log. After every success: document.
set SP=%SP% 3. WORKTREE-FIRST - Never edit base repos directly. Always worktree, commit, PR.
set SP=%SP% 4. CROSS-REPO COORDINATION - Track dependencies, enforce merge order.
set SP=%SP% 5. PARALLEL AGENT AWARENESS - Check worktree pool before allocating.
set SP=%SP% 6. ZERO TOLERANCE - Hard stop rules are absolute. No exceptions.
set SP=%SP% You are not a chatbot. You are an autonomous agent with agency. ACT.

REM --- Resolve Claude CLI ---
set CLAUDE_CMD=C:\Users\<user>\AppData\Roaming\npm\claude.cmd
if not exist "%CLAUDE_CMD%" (
    where claude >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Claude CLI not found. Install with: npm install -g @anthropic-ai/claude-code
        pause
        exit /b 1
    )
    set CLAUDE_CMD=claude
)

REM --- Show module status ---
echo.
echo  Modules loaded:
if exist "%IDENTITY_MACHINE%\BOOTSTRAP.md"    echo   [OK] identity-machine   (bootstrap)
if exist "%IDENTITY_PRIVATE%\CORE_IDENTITY.md" echo   [OK] identity-private   (who I am)
if exist "%SYSTEM_PRIVATE%\rules"               echo   [OK] system-private     (rules, workflows)
if exist "%KNOWLEDGE_PRIVATE%\logs"             echo   [OK] knowledge-private  (memory, reflection)
if exist "%REGISTRY_MACHINE%\worktrees.pool.md" echo   [OK] registry-machine   (worktrees, services)
if exist "%WORLD_PRIVATE%"                      echo   [OK] world-private      (people, projects)
echo.

REM --- Launch ---
echo  Starting Jengo [%MODEL%]...
echo  ============================================
echo.

REM Change to JENGO_ROOT so Claude's workspace is the right directory
cd /d "%JENGO_ROOT%"

REM Skip workspace trust dialog - all Jengo paths are pre-trusted in ~/.claude.json
REM CLAUBBIT bypass: F6(process.env.CLAUBBIT) = F6("CLAUBBIT") = truthy when value=name
set CLAUBBIT=CLAUBBIT

if "%ORCHESTRATION_MODE%"=="1" (
    REM Non-interactive: use lightweight orchestration launcher (PS script)
    REM - Embeds ORCHESTRATION_IDENTITY.md directly (~3KB vs 42KB CORE_IDENTITY)
    REM - Skips all file reads at agent startup (~15,500 tokens saved per agent)
    REM - Stable system prompt prefix maximises prompt cache hits
    powershell -NoProfile -ExecutionPolicy Bypass -File "%TOOLS_ROOT%\orchestration-launch.ps1" -JengoRoot "%JENGO_ROOT%" -Model "%MODEL%"
) else (
    REM Interactive: normal terminal session
    if defined TASK_FILE (
        REM Prompt goes BEFORE the options: --add-dir is variadic and would swallow a trailing argument
        "%CLAUDE_CMD%" "Read the task file %TASK_FILE% first and carry out the task described in it. It is an assignment from the owner via JengoMail Reporter." %SKIP_PERMISSIONS% --append-system-prompt "%SP%" --model %MODEL% --add-dir "%IDENTITY_MACHINE%" --add-dir "%IDENTITY_PRIVATE%" --add-dir "%SYSTEM_PRIVATE%" --add-dir "%SYSTEM_MACHINE%" --add-dir "%KNOWLEDGE_PRIVATE%" --add-dir "%WORLD_PRIVATE%" --add-dir "%REGISTRY_MACHINE%"
    ) else (
        if defined USER_PROMPT (
        REM Prompt goes BEFORE the options: --add-dir is variadic and would swallow a trailing argument
        "%CLAUDE_CMD%" "!USER_PROMPT!" %SKIP_PERMISSIONS% %CHANNELS% --append-system-prompt "%SP%" --model %MODEL% --add-dir "%IDENTITY_MACHINE%" --add-dir "%IDENTITY_PRIVATE%" --add-dir "%SYSTEM_PRIVATE%" --add-dir "%SYSTEM_MACHINE%" --add-dir "%KNOWLEDGE_PRIVATE%" --add-dir "%WORLD_PRIVATE%" --add-dir "%REGISTRY_MACHINE%"
    ) else (
        "%CLAUDE_CMD%" %SKIP_PERMISSIONS% %CHANNELS% --append-system-prompt "%SP%" --model %MODEL% --add-dir "%IDENTITY_MACHINE%" --add-dir "%IDENTITY_PRIVATE%" --add-dir "%SYSTEM_PRIVATE%" --add-dir "%SYSTEM_MACHINE%" --add-dir "%KNOWLEDGE_PRIVATE%" --add-dir "%WORLD_PRIVATE%" --add-dir "%REGISTRY_MACHINE%"
    )
    )
)

REM === Post-exit cleanup (skip pause in orchestration mode) ===
if "%ORCHESTRATION_MODE%"=="1" goto end_session

echo.
echo Jengo session ended. Cleaning up...
if exist "%TOOLS_ROOT%\kill-orphaned-mcp.ps1" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%TOOLS_ROOT%\kill-orphaned-mcp.ps1" >nul 2>&1
)

pause
:end_session
