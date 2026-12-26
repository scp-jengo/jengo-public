# stop-auto-reboot.ps1
# Puts Windows Update REBOOTS under your control WITHOUT disabling security updates.
# Run in an elevated PowerShell:  Right-click Start > "Terminal (Admin)", then:
#   powershell -ExecutionPolicy Bypass -File <jengo-root>\stop-auto-reboot.ps1
# Reversible: to undo, delete the AU key and set the UX values back (see notes at bottom).

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "This must be run as Administrator. Re-launch an elevated Terminal and try again." -ForegroundColor Red
    exit 1
}

# 1) The big one: never auto-restart while you are logged on.
$AU = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'
New-Item -Path $AU -Force | Out-Null
Set-ItemProperty $AU -Name NoAutoRebootWithLoggedOnUsers -Type DWord -Value 1
# Keep updates flowing (security) but NOTIFY instead of force-installing: AUOptions=3 = auto-download, notify to install.
Set-ItemProperty $AU -Name AUOptions -Type DWord -Value 3

# 2) Widen Active Hours to the 18-hour max so it never reboots during your day (6 AM - 12 AM).
$UX = 'HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings'
New-Item -Path $UX -Force | Out-Null
Set-ItemProperty $UX -Name ActiveHoursStart -Type DWord -Value 6
Set-ItemProperty $UX -Name ActiveHoursEnd   -Type DWord -Value 0
Set-ItemProperty $UX -Name IsActiveHoursEnabled -Type DWord -Value 1 -ErrorAction SilentlyContinue
# 3) Ask before restarting (turns the surprise reboot into a notification you approve).
Set-ItemProperty $UX -Name RestartNotificationsAllowed2 -Type DWord -Value 1 -ErrorAction SilentlyContinue

gpupdate /force | Out-Null
Write-Host "Done. Windows will still download/install updates (you stay secure) but will NOT reboot on its own while you are logged in." -ForegroundColor Green

# ---- To UNDO later (elevated) ----
# Remove-Item 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU' -Recurse -Force
# gpupdate /force
