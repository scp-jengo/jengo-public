# Jengo installer wrapper for Windows PowerShell. Example: .\install.ps1 --tenant acme --name "Acme" --agent both
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
foreach ($py in @("python", "py")) {
    if (Get-Command $py -ErrorAction SilentlyContinue) {
        & $py -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)"
        if ($LASTEXITCODE -eq 0) { & $py "$here\jengo.py" install @args; exit $LASTEXITCODE }
    }
}
Write-Error "Python 3.10 or newer is required (https://www.python.org/downloads/)"
exit 1
