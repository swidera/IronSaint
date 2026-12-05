# Varrum look test: downloads CC0 assets from Poly Haven's official API (api.polyhaven.com / dl.polyhaven.org)
# into Art\ThirdParty\PolyHaven\ and writes SOURCES.md. Idempotent: skips files already present with the right size.
# Usage: powershell -File Tools\Editor\fetch_polyhaven.ps1 [-DryRun]
param([switch]$DryRun, [int]$CapMB = 600)
$ErrorActionPreference = "Stop"
$Root = "C:\Users\alext\IronSaint\Art\ThirdParty\PolyHaven"
$UA = @{ "User-Agent" = "VarrumLookTest/1.0" }

# id = resolution. Textures: diff/nor_dx/arm jpg. Models: fbx mesh + per-set diff/nor_dx/arm jpg + alpha png. HDRI: hdr.
$Textures = [ordered]@{
  cobblestone_floor_04 = "2k"; stony_dirt_path = "2k"; rustic_stone_wall_02 = "2k"; mossy_stone_wall = "2k"
  worn_mossy_plasterwall = "2k"; thatch_roof_angled = "2k"; clay_roof_tiles_02 = "2k"; weathered_planks = "2k"
  hessian_230 = "1k"; rusty_metal_02 = "1k"
}
$Models = [ordered]@{
  wine_barrel_01 = "1k"; wooden_barrels_01 = "1k"; wooden_crate_01 = "1k"; wooden_crate_02 = "1k"
  wooden_bucket_01 = "1k"; wicker_basket_01 = "1k"; wooden_stool_01 = "1k"; wooden_axe = "1k"
  stone_fire_pit = "1k"; wooden_lantern_01 = "1k"; spinning_wheel_01 = "1k"; jug_01 = "1k"
  shrub_01 = "1k"; shrub_02 = "1k"; grass_medium_01 = "1k"; fern_02 = "1k"; nettle_plant = "1k"
  boulder_01 = "1k"; rock_moss_set_01 = "1k"; island_tree_02 = "1k"; dead_tree_trunk = "1k"; mountainside = "1k"
}
$Hdris = [ordered]@{ hilly_terrain_01 = "2k"; belfast_sunset_puresky = "2k" }

function Get-Plan {
  $plan = New-Object System.Collections.ArrayList
  foreach ($id in $Textures.Keys) {
    $r = $Textures[$id]; $f = Invoke-RestMethod "https://api.polyhaven.com/files/$id" -Headers $UA
    foreach ($k in "Diffuse", "nor_dx", "arm") { $e = $f.$k.$r.jpg; [void]$plan.Add([pscustomobject]@{Id=$id;Type="texture";Map=$k;Url=$e.url;Size=$e.size}) }
  }
  foreach ($id in $Models.Keys) {
    $r = $Models[$id]; $f = Invoke-RestMethod "https://api.polyhaven.com/files/$id" -Headers $UA
    $e = $f.fbx.$r.fbx; [void]$plan.Add([pscustomobject]@{Id=$id;Type="model";Map="fbx";Url=$e.url;Size=$e.size})
    foreach ($p in $f.PSObject.Properties) {
      $n = $p.Name
      if ($n -match '(^Diffuse$|_diff$|^nor_dx$|_nor_dx$|^arm$|_arm$)') { $e = $p.Value.$r.jpg }
      elseif ($n -match '(^Alpha$|_alpha$)') { $e = $p.Value.$r.png }
      else { continue }
      if ($e) { [void]$plan.Add([pscustomobject]@{Id=$id;Type="model";Map=$n;Url=$e.url;Size=$e.size}) }
    }
  }
  foreach ($id in $Hdris.Keys) {
    $r = $Hdris[$id]; $f = Invoke-RestMethod "https://api.polyhaven.com/files/$id" -Headers $UA
    $e = $f.hdri.$r.hdr; [void]$plan.Add([pscustomobject]@{Id=$id;Type="hdri";Map="hdr";Url=$e.url;Size=$e.size})
  }
  return $plan
}

$plan = Get-Plan
$total = ($plan | Measure-Object Size -Sum).Sum
"{0} files, {1:N1} MB" -f $plan.Count, ($total / 1MB)
$plan | Group-Object Id | ForEach-Object { "{0,-26} {1,7:N1} MB" -f $_.Name, (($_.Group | Measure-Object Size -Sum).Sum / 1MB) }
if ($total / 1MB -gt $CapMB) { throw "Over the $CapMB MB cap" }
if ($DryRun) { return }

foreach ($p in $plan) {
  $dir = Join-Path $Root "$($p.Type)s\$($p.Id)"
  New-Item -ItemType Directory -Force $dir | Out-Null
  $out = Join-Path $dir ([IO.Path]::GetFileName(([Uri]$p.Url).AbsolutePath))
  $p | Add-Member -NotePropertyName Path -NotePropertyValue $out -Force
  if ((Test-Path $out) -and (Get-Item $out).Length -eq $p.Size) { continue }
  Invoke-WebRequest $p.Url -OutFile $out -Headers $UA -UseBasicParsing
}

$lines = @("# Poly Haven assets (CC0)", "",
  "Downloaded by Tools/Editor/fetch_polyhaven.ps1 for the look test (L_LookTest_Brannoc) on $(Get-Date -Format yyyy-MM-dd).",
  "Source: https://polyhaven.com (official API api.polyhaven.com, files from dl.polyhaven.org). License: CC0 1.0 (public domain) for every file. Raw files are git-ignored; rerun the script to restore them.",
  "", ("Total: {0} files, {1:N1} MB on disk in Art/ThirdParty/PolyHaven/." -f $plan.Count, ($total / 1MB)), "",
  "| Asset | Type | File | Size (KB) | URL | License |", "|---|---|---|---|---|---|")
foreach ($p in $plan) { $lines += "| $($p.Id) | $($p.Type) | $([IO.Path]::GetFileName($p.Path)) | $([int]($p.Size / 1KB)) | $($p.Url) | CC0 |" }
Set-Content -Path (Join-Path $Root "SOURCES.md") -Value $lines -Encoding utf8
"Done."

