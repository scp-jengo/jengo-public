@echo off
rem One-command repo inventory (task 4979). Read-only: only reads git metadata, never fetches, never writes into a repo.
rem Usage:  run-inventory.cmd <machine-name> [--root PATH] [--root PATH2]
rem   e.g.  run-inventory.cmd a team member-pc
rem         run-inventory.cmd the owner-pc --root E:\projects --root <jengo-root>
rem Result: <machine-name>-<date>.json in this folder. Send that one file back (see README.md).
setlocal
set HERE=%~dp0
if "%~1"=="" (
  echo Usage: run-inventory.cmd ^<machine-name^> [--root PATH ...]
  exit /b 1
)
set MACHINE=%~1
shift
set SCRIPT=%HERE%..\repo-inventory.py
if not exist "%SCRIPT%" set SCRIPT=%HERE%repo-inventory.py
if not exist "%SCRIPT%" (
  echo repo-inventory.py not found next to or above this file.
  exit /b 1
)
where git >nul 2>nul
if errorlevel 1 (
  echo git is not on PATH. Install Git for Windows first.
  exit /b 1
)
rem "%HERE%." (not "%HERE%") so the closing quote is not escaped by the trailing backslash
where python >nul 2>nul
if not errorlevel 1 (
  python "%SCRIPT%" --machine %MACHINE% --worktree-state --json "%HERE%." %1 %2 %3 %4 %5 %6 %7 %8 %9
  exit /b %errorlevel%
)
where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%SCRIPT%" --machine %MACHINE% --worktree-state --json "%HERE%." %1 %2 %3 %4 %5 %6 %7 %8 %9
  exit /b %errorlevel%
)
echo Python 3.8 or newer is required: https://www.python.org/downloads/
exit /b 1
