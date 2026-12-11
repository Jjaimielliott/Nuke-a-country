# Build several faction weapons one after another (full: bake + export + reload video):
#   .\build_all.ps1 kd_shatter_rifle,vy_plasma_pistol
# Appends one summary line per weapon to renders\build_all_log.txt
param([string[]]$Modules, [string]$Mode = "full")
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$summary = Join-Path $here "renders\build_all_log.txt"
foreach ($m in $Modules) {
    $out = & (Join-Path $here "blend.ps1") $m $Mode 1500
    $status = if ($out -match '^DONE') { "OK" } else { "FAILED" }
    $tris = ($out | Select-String -Pattern 'game mesh tris (\d+)' | ForEach-Object { $_.Matches[0].Groups[1].Value }) -join ""
    $err = ($out | Select-String -Pattern 'Error|error:' | Select-Object -Last 1) -join ""
    Add-Content $summary ("{0} {1} {2} tris={3} {4}" -f (Get-Date -Format "HH:mm"), $m, $status, $tris, $err)
}
Add-Content $summary ("{0} batch done: {1}" -f (Get-Date -Format "HH:mm"), ($Modules -join ","))
