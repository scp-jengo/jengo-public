@echo off
REM Jengo Business - OpenAI Codex Launcher
REM Launches Jengo with OpenAI Codex integration

echo ========================================
echo Jengo Business - Codex Mode
echo ========================================
echo.

REM Check for OpenAI API key
if "%OPENAI_API_KEY%"=="" (
    echo ERROR: OPENAI_API_KEY not set
    echo.
    echo Set environment variable:
    echo   set OPENAI_API_KEY=your-key-here
    echo.
    echo Or add to: %USERPROFILE%\.jengo\config.yaml
    pause
    exit /b 1
)

REM Check for configuration
if not exist "%USERPROFILE%\.jengo\config.yaml" (
    echo ERROR: Jengo not configured
    echo Please run: setup-wizard.bat onboarding
    pause
    exit /b 1
)

REM Load identity
echo Loading identity and knowledge...
set "PYTHONPATH=%~dp0..\src;%PYTHONPATH%"
python -m tools.inheritance_loader --load

REM Get identity info
for /f "delims=" %%i in ('python startup\get-identity.py name') do set IDENTITY_NAME=%%i
for /f "delims=" %%i in ('python startup\get-identity.py layer') do set IDENTITY_LAYER=%%i

echo.
echo Identity: %IDENTITY_NAME%
echo Layer: %IDENTITY_LAYER%
echo.
echo.

REM Launch Codex integration
echo Starting Codex session...
echo.
where codex >nul 2>nul
if errorlevel 1 (
    echo ERROR: the Codex CLI ^(codex^) is not installed or not on PATH
    pause
    exit /b 1
)
codex

echo.
echo Session ended.
pause
