# Run a faction-weapon build headless and wait for it: .\blend.ps1 td_breach preview
param([string]$Module = "td_breach", [string]$Mode = "preview", [int]$TimeoutSec = 1500)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$log = Join-Path $here "renders\$($Module)_log.txt"
Remove-Item $log -ErrorAction SilentlyContinue
Start-Process "$env:LOCALAPPDATA\Microsoft\WindowsApps\blender-launcher.exe" -ArgumentList '-b','--factory-startup','--python',"`"$here\run.py`"",'--',$Module,$Mode -WindowStyle Hidden
$t = 0
while ($t -lt $TimeoutSec) {
    Start-Sleep 3; $t += 3
    if ((Test-Path $log) -and (Select-String -Path $log -Pattern '^(DONE|FAILED)' -Quiet)) { break }
}
if (Test-Path $log) { Get-Content $log } else { "no log after $t s" }
