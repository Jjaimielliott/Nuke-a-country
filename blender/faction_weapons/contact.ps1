# Grid of <module>_game_34.png thumbnails with labels: .\contact.ps1 out.png mod1,mod2,...
param([string]$Out, [string[]]$Modules, [int]$Cols = 3)
Add-Type -AssemblyName System.Drawing
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$w = 600; $h = 333
$rows = [math]::Ceiling($Modules.Count / $Cols)
$bmp = New-Object System.Drawing.Bitmap ($w * $Cols), ($h * $rows)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(12, 13, 15))
$font = New-Object System.Drawing.Font "Segoe UI", 14, ([System.Drawing.FontStyle]::Bold)
for ($i = 0; $i -lt $Modules.Count; $i++) {
    $p = Join-Path $here "renders\$($Modules[$i])_game_34.png"
    $x = ($i % $Cols) * $w; $y = [math]::Floor($i / $Cols) * $h
    if (Test-Path $p) { $im = [System.Drawing.Image]::FromFile($p); $g.DrawImage($im, $x, $y, $w, $h); $im.Dispose() }
    $g.DrawString($Modules[$i], $font, [System.Drawing.Brushes]::White, $x + 8, $y + 6)
}
$bmp.Save($Out); $g.Dispose(); $bmp.Dispose()
