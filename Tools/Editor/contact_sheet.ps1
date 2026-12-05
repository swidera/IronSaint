# Varrum: tile PNGs into one labelled contact sheet. Usage: contact_sheet.ps1 -Files a.png,b.png -Out sheet.png [-Cols 4] [-Cell 384]
param([Parameter(Mandatory = $true)][string[]]$Files, [Parameter(Mandatory = $true)][string]$Out, [int]$Cols = 4, [int]$Cell = 384)
Add-Type -AssemblyName System.Drawing
$Files = @($Files | ForEach-Object { $_ -split ',' } | Where-Object { Test-Path $_ })
$rows = [math]::Ceiling($Files.Count / $Cols)
$first = [System.Drawing.Image]::FromFile($Files[0]); $ch = [int]($Cell * $first.Height / $first.Width); $first.Dispose()
$bmp = New-Object System.Drawing.Bitmap ($Cols * $Cell), ($rows * $ch)
$g = [System.Drawing.Graphics]::FromImage($bmp); $g.InterpolationMode = 'HighQualityBicubic'; $g.Clear([System.Drawing.Color]::Black)
$font = New-Object System.Drawing.Font 'Arial', 14, ([System.Drawing.FontStyle]::Bold)
for ($i = 0; $i -lt $Files.Count; $i++) {
    $im = [System.Drawing.Image]::FromFile($Files[$i]); $x = ($i % $Cols) * $Cell; $y = [math]::Floor($i / $Cols) * $ch
    $g.DrawImage($im, $x, $y, $Cell, $ch); $im.Dispose()
    $label = [IO.Path]::GetFileNameWithoutExtension($Files[$i])
    $g.FillRectangle([System.Drawing.Brushes]::Black, $x, $y, $Cell, 22); $g.DrawString($label, $font, [System.Drawing.Brushes]::White, $x + 3, $y + 2)
}
$bmp.Save($Out); $g.Dispose(); $bmp.Dispose(); Write-Host "Sheet: $Out"
