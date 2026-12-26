# Removes expired JIT keys from administrators_authorized_keys.
# Runs ON THE PROD SERVER as an hourly scheduled task (ProdAccessKeyCleanup).
# Lines without a JIT: tag (permanent keys) are never touched.
$f = 'C:\ProgramData\ssh\administrators_authorized_keys'
if (-not (Test-Path $f)) { exit 0 }
$now = (Get-Date).ToUniversalTime()
$lines = @(Get-Content $f)
$keep = @()
foreach ($l in $lines) {
    if ($l -match 'JIT:[0-9a-f]+:expires=(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)') {
        try {
            $exp = [datetime]::ParseExact($Matches[1], "yyyy-MM-dd'T'HH:mm:ss'Z'", $null,
                [System.Globalization.DateTimeStyles]::AssumeUniversal -bor
                [System.Globalization.DateTimeStyles]::AdjustToUniversal)
        } catch { $exp = $now.AddDays(-1) }  # unparseable tag = treat as expired
        if ($exp -gt $now) { $keep += $l }
        else { Write-Output "removing expired: $l" }
    } else {
        $keep += $l
    }
}
if ($keep.Count -ne $lines.Count) {
    # ASCII, no BOM — sshd rejects the file otherwise. WriteAllLines preserves ACLs.
    [System.IO.File]::WriteAllLines($f, $keep, [System.Text.Encoding]::ASCII)
}
