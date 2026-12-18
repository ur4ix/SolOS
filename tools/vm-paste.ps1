# Types the Windows clipboard into a running VirtualBox VM, line by line,
# pressing Enter after each line. Works without Guest Additions.
# Usage:  powershell -ExecutionPolicy Bypass -File vm-paste.ps1 [-VmName "SolOS"]
param([string]$VmName)

$vbox = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
if (-not (Test-Path $vbox)) { Write-Error "VBoxManage.exe not found at $vbox"; exit 1 }

if (-not $VmName) {
    $running = & $vbox list runningvms
    if (-not $running) { Write-Error "No running VirtualBox VM found"; exit 1 }
    $VmName = ([regex]'"(.+?)"').Match(($running | Select-Object -First 1)).Groups[1].Value
}

$text = Get-Clipboard -Raw
if (-not $text) { Write-Error "Clipboard is empty - copy the commands first"; exit 1 }

# Old PowerShell drops inner double quotes when calling .exe files - escape them there
$legacy = $PSVersionTable.PSVersion -lt [version]'7.3'

Write-Host "Typing into VM '$VmName' in 3 seconds..."
Start-Sleep -Seconds 3
foreach ($line in ($text -split "`r?`n")) {
    if ($line.Trim() -eq "") { continue }
    $arg = if ($legacy) { $line -replace '"', '\"' } else { $line }
    & $vbox controlvm $VmName keyboardputstring $arg
    & $vbox controlvm $VmName keyboardputscancode 1c 9c   # Enter
    Start-Sleep -Milliseconds 400
}
Write-Host "Done."
