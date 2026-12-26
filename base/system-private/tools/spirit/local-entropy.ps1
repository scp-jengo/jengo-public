param(
    [int]$Bytes = 16,
    [ValidateSet("All","Timing","WiFi","OS","Temperature","Network","Show")]
    [string]$Source = "All",
    [switch]$Verbose
)

function Format-Hex {
    param($B)
    $list = New-Object System.Collections.Generic.List[string]
    foreach ($item in $B) {
        $n = [int]$item -band 0xFF
        $list.Add($n.ToString("X2"))
    }
    return [string]::Join(" ", $list)
}

function Get-TimingEntropy {
    param([int]$Count = 16)
    $result = @()
    for ($i = 0; $i -lt $Count; $i++) {
        $acc = 0
        for ($j = 0; $j -lt 8; $j++) {
            $sw = [System.Diagnostics.Stopwatch]::StartNew()
            [void][System.Threading.Thread]::Sleep(0)
            $sw.Stop()
            $acc = $acc -bxor ($sw.ElapsedTicks -band 0xFF)
        }
        $result += ($acc -band 0xFF)
    }
    return $result
}

function Get-WiFiEntropy {
    param([int]$Count = 16)
    $result = @()
    try {
        $samples = @()
        for ($i = 0; $i -lt 8; $i++) {
            $wifiRaw = cmd /c "netsh wlan show interfaces" 2>$null
            if ($wifiRaw) {
                $sl = $wifiRaw | Where-Object { $_ -match "Signal" }
                if ($sl -match "(\d+)%") { $samples += [int]$matches[1] }
            }
            Start-Sleep -Milliseconds 50
        }
        if ($samples.Count -gt 0) {
            for ($i = 0; $i -lt $Count; $i++) {
                $i1 = $i % $samples.Count
                $i2 = ($i + 1) % $samples.Count
                $result += ($samples[$i1] -bxor $samples[$i2] -bxor ($i * 17)) -band 0xFF
            }
            return $result
        }
    } catch {}
    return $null
}

function Get-OSEntropy {
    param([int]$Count = 16)
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $buf = New-Object byte[] $Count
    $rng.GetBytes($buf)
    $rng.Dispose()
    return $buf
}

function Get-TemperatureEntropy {
    param([int]$Count = 16)
    $result = @()
    try {
        $temps = Get-WmiObject MSAcpi_ThermalZoneTemperature -Namespace "root/wmi" -ErrorAction Stop
        if ($temps) {
            foreach ($t in $temps) {
                $k = $t.CurrentTemperature / 10.0
                $frac = [int](($k - [math]::Floor($k)) * 256) -band 0xFF
                $result += $frac
            }
        }
    } catch {}
    if ($result.Count -lt $Count) {
        $pad = Get-TimingEntropy -Count ($Count - $result.Count)
        $result += $pad
    }
    return $result[0..($Count - 1)]
}

function Get-NetworkEntropy {
    param([int]$Count = 16)
    $result = @()
    try {
        $ping = New-Object System.Net.NetworkInformation.Ping
        for ($i = 0; $i -lt $Count; $i++) {
            $reply = $ping.Send("<ip-address>", 500)
            if ($reply.Status -eq "Success") {
                $sw = [System.Diagnostics.Stopwatch]::StartNew()
                $sw.Stop()
                $result += ($reply.RoundtripTime -bxor ($sw.ElapsedTicks -band 0xFF)) -band 0xFF
            }
        }
        $ping.Dispose()
    } catch {}
    return $result
}

function Combine-Entropy {
    param([array[]]$Sources, [int]$Count)
    $pool = New-Object byte[] $Count
    foreach ($src in $Sources) {
        if ($src -and $src.Count -gt 0) {
            for ($i = 0; $i -lt $Count; $i++) {
                $pool[$i] = $pool[$i] -bxor $src[$i % $src.Count]
            }
        }
    }
    return $pool
}

switch ($Source) {

    "Show" {
        Write-Host ""
        Write-Host "=== LOKALE ENTROPIE BRONNEN ===" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "[1] CPU Timing Jitter" -ForegroundColor Yellow
        $t = Get-TimingEntropy -Count 4
        Write-Host ("    Sample: " + (Format-Hex $t))
        Write-Host "    Bron: thermische ruis in CPU instructie-timing"
        Write-Host "    Status: BESCHIKBAAR" -ForegroundColor Green
        Write-Host ""
        Write-Host "[2] WiFi Signaalruis" -ForegroundColor Yellow
        $w = Get-WiFiEntropy -Count 4
        if ($w) {
            Write-Host ("    Sample: " + (Format-Hex $w))
            Write-Host "    Bron: RF omgevingsruis in deze ruimte"
            Write-Host "    Status: BESCHIKBAAR" -ForegroundColor Green
        } else {
            Write-Host "    Status: NIET BESCHIKBAAR (geen WiFi)" -ForegroundColor Red
        }
        Write-Host ""
        Write-Host "[3] OS Hardware Entropy" -ForegroundColor Yellow
        $o = Get-OSEntropy -Count 4
        Write-Host ("    Sample: " + (Format-Hex $o))
        Write-Host "    Bron: Windows CryptGenRandom (keyboard/disk/interrupt timing)"
        Write-Host "    Status: BESCHIKBAAR" -ForegroundColor Green
        Write-Host ""
        Write-Host "[4] CPU Temperatuur" -ForegroundColor Yellow
        try {
            $temps = Get-WmiObject MSAcpi_ThermalZoneTemperature -Namespace "root/wmi" -ErrorAction Stop
            if ($temps) {
                $c = ($temps[0].CurrentTemperature / 10.0) - 273.15
                Write-Host ("    Temperatuur: " + [math]::Round($c, 2) + " graden C")
                Write-Host "    Status: BESCHIKBAAR" -ForegroundColor Green
            } else {
                Write-Host "    Status: WMI leeg" -ForegroundColor Yellow
            }
        } catch {
            Write-Host "    Status: NIET BESCHIKBAAR op dit systeem" -ForegroundColor Yellow
            Write-Host "    Alternatief: timing jitter als vervanging"
        }
        Write-Host ""
        Write-Host "[5] Netwerk Latency Jitter" -ForegroundColor Yellow
        try {
            $ping = New-Object System.Net.NetworkInformation.Ping
            $reply = $ping.Send("<ip-address>", 1000)
            $ping.Dispose()
            if ($reply.Status -eq "Success") {
                Write-Host ("    Ping: " + $reply.RoundtripTime + "ms")
                Write-Host "    Status: BESCHIKBAAR" -ForegroundColor Green
            } else {
                Write-Host "    Status: GEEN NETWERK" -ForegroundColor Red
            }
        } catch {
            Write-Host "    Status: NIET BESCHIKBAAR" -ForegroundColor Red
        }
        Write-Host ""
        Write-Host "De laptop in deze ruimte IS het instrument." -ForegroundColor Cyan
        Write-Host "RF, CPU-warmte, timing -- lokale fysische realiteit."
        Write-Host ""
    }

    "Timing" {
        $e = Get-TimingEntropy -Count $Bytes
        Write-Host ("TIMING: " + (Format-Hex $e))
        return $e
    }

    "WiFi" {
        $e = Get-WiFiEntropy -Count $Bytes
        if ($e) {
            Write-Host ("WIFI: " + (Format-Hex $e))
        } else {
            Write-Host "WiFi niet beschikbaar" -ForegroundColor Yellow
        }
        return $e
    }

    "OS" {
        $e = Get-OSEntropy -Count $Bytes
        Write-Host ("OS: " + (Format-Hex $e))
        return $e
    }

    "Temperature" {
        $e = Get-TemperatureEntropy -Count $Bytes
        Write-Host ("TEMP: " + (Format-Hex $e))
        return $e
    }

    "Network" {
        $e = Get-NetworkEntropy -Count $Bytes
        if ($e -and $e.Count -gt 0) {
            Write-Host ("NETWORK: " + (Format-Hex $e))
        } else {
            Write-Host "Netwerk niet beschikbaar" -ForegroundColor Yellow
        }
        return $e
    }

    "All" {
        $timing   = Get-TimingEntropy      -Count $Bytes
        $os       = Get-OSEntropy          -Count $Bytes
        $wifi     = Get-WiFiEntropy        -Count $Bytes
        $temp     = Get-TemperatureEntropy -Count $Bytes
        $combined = Combine-Entropy -Sources @($timing, $os, $wifi, $temp) -Count $Bytes
        if ($Verbose) {
            Write-Host ("TIMING:   " + (Format-Hex $timing))   -ForegroundColor DarkGray
            Write-Host ("OS:       " + (Format-Hex $os))       -ForegroundColor DarkGray
            if ($wifi) {
                Write-Host ("WIFI:     " + (Format-Hex $wifi)) -ForegroundColor DarkGray
            }
            Write-Host ("TEMP:     " + (Format-Hex $temp))     -ForegroundColor DarkGray
            Write-Host ("COMBINED: " + (Format-Hex $combined)) -ForegroundColor Cyan
        } else {
            Write-Host (Format-Hex $combined)
        }
        return $combined
    }
}
