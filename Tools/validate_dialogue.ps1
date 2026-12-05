<#
.SYNOPSIS
  Validates Varrum dialogue data: ST_Dialogue_<Quest>.csv string tables against DT_Dialogue_<Quest>.csv dialogue tables.
.USAGE
  powershell -ExecutionPolicy Bypass -File Tools\validate_dialogue.ps1            # all quests found
  powershell -ExecutionPolicy Bypass -File Tools\validate_dialogue.ps1 -Quests P1,M1
  Exit code 0 = clean (warnings allowed), 1 = errors.
#>
param(
    [string]$Root = (Split-Path -Parent $PSScriptRoot),
    [string[]]$Quests
)

$StrDir = Join-Path $Root 'Content\Varrum\Data\Strings'
$DlgDir = Join-Path $Root 'Content\Varrum\Data\Dialogue'

$Speakers   = 'HALDEN','TEREN','TEREN_CHILD','WENNA','SAINT','GALLO','COLLECTOR','GUARD','CROWD','NARRATOR','TUTORIAL','VASSO','CORRAN'
$Emotions   = 'Neutral','Happy','Laugh','Sad','Grief','Angry','Fury','Fear','Surprise','Disgust','Determined','Tender'
$NonVerbals = 'Laugh','Chuckle','Grunt','Sigh','Gasp','Scoff','Sob','Hmm','Pain','Shout'
$Cameras    = 'Wide','Two','CloseA','CloseB','Hands','Crowd'
$DtHeader   = 'Name','SceneId','Speaker','Emotion','NonVerbal','AudioAsset','Next','Choices','SetFlag','RequireFlag','Camera','Direction'
$StHeader   = 'Key','SourceString','Comment'
$MaxLen = 170; $WarnLen = 160
# Voice guide bans (modern slang, mock-archaic) plus a few extra modern tells.
$Banned = 'okay','ok','cool','guys','awesome','thee','thou','thy','thine','verily','doth','hath','yeah','yep','hey','wow','dude','kid','kids','minute','minutes','o''clock','gonna','wanna'
# Teren can be either body preset, so no gendered words for the hero anywhere in these scripts.
$Gendered = 'son','daughter','boy','girl','lad','lass','laddie','lassie','sonny','missy'

$script:Errors = 0; $script:Warnings = 0; $script:NoDir = 0
function Err($m)  { $script:Errors++;   Write-Host "  ERROR  $m" -ForegroundColor Red }
function Warn($m) { $script:Warnings++; Write-Host "  WARN   $m" -ForegroundColor Yellow }

# Strict RFC 4180 reader: returns rows as string arrays and reports malformed quoting.
function Read-CsvStrict([string]$path) {
    $text = [IO.File]::ReadAllText($path, [Text.Encoding]::UTF8)
    if ($text.Length -gt 0 -and $text[0] -eq [char]0xFEFF) { $text = $text.Substring(1) }
    $rows = New-Object System.Collections.ArrayList
    $row = New-Object System.Collections.ArrayList
    $sb = New-Object System.Text.StringBuilder
    $inQ = $false; $i = 0; $n = $text.Length; $fieldStart = $true; $line = 1
    while ($i -lt $n) {
        $c = $text[$i]
        if ($inQ) {
            if ($c -eq '"') {
                if ($i + 1 -lt $n -and $text[$i+1] -eq '"') { [void]$sb.Append('"'); $i += 2; continue }
                $inQ = $false; $i++
                if ($i -lt $n -and $text[$i] -ne ',' -and $text[$i] -ne "`r" -and $text[$i] -ne "`n") { Err "$([IO.Path]::GetFileName($path)) line ${line}: text after closing quote" }
                continue
            }
            if ($c -eq "`n") { $line++ }
            [void]$sb.Append($c); $i++; continue
        }
        if ($c -eq '"') {
            if ($fieldStart) { $inQ = $true; $fieldStart = $false; $i++; continue }
            Err "$([IO.Path]::GetFileName($path)) line ${line}: bare quote inside unquoted field"
            [void]$sb.Append($c); $i++; continue
        }
        if ($c -eq ',') { [void]$row.Add($sb.ToString()); [void]$sb.Clear(); $fieldStart = $true; $i++; continue }
        if ($c -eq "`r") { $i++; continue }
        if ($c -eq "`n") {
            [void]$row.Add($sb.ToString()); [void]$sb.Clear()
            [void]$rows.Add(@($row.ToArray())); $row.Clear(); $fieldStart = $true; $line++; $i++; continue
        }
        $fieldStart = $false; [void]$sb.Append($c); $i++
    }
    if ($inQ) { Err "$([IO.Path]::GetFileName($path)): unterminated quoted field" }
    if ($sb.Length -gt 0 -or $row.Count -gt 0) { [void]$row.Add($sb.ToString()); [void]$rows.Add(@($row.ToArray())) }
    return ,$rows
}

function To-Records($rows, $header, $file) {
    $h = $rows[0]
    if (($h -join ',') -ne ($header -join ',')) { Err "${file}: header is '$($h -join ',')', expected '$($header -join ',')'" }
    $recs = @()
    for ($r = 1; $r -lt $rows.Count; $r++) {
        $f = $rows[$r]
        if ($f.Count -eq 1 -and $f[0] -eq '') { continue }
        if ($f.Count -ne $header.Count) { Err "$file row ${r}: $($f.Count) fields, expected $($header.Count)"; continue }
        $o = [ordered]@{}; for ($k = 0; $k -lt $header.Count; $k++) { $o[$header[$k]] = $f[$k] }
        $recs += [pscustomobject]$o
    }
    return $recs
}

if (-not $Quests) {
    $Quests = Get-ChildItem $DlgDir -Filter 'DT_Dialogue_*.csv' | % { $_.BaseName.Substring(12) }
}

$allNames = @{}; $allSet = @{}; $allReq = @{}; $allDt = @()
foreach ($q in $Quests) {
    $stPath = Join-Path $StrDir "ST_Dialogue_$q.csv"
    $dtPath = Join-Path $DlgDir "DT_Dialogue_$q.csv"
    Write-Host "== $q =="
    if (-not (Test-Path $stPath)) { Err "missing $stPath"; continue }
    if (-not (Test-Path $dtPath)) { Err "missing $dtPath"; continue }
    $st = To-Records (Read-CsvStrict $stPath) $StHeader "ST_Dialogue_$q.csv"
    $dt = To-Records (Read-CsvStrict $dtPath) $DtHeader "DT_Dialogue_$q.csv"

    $keys = @{}
    foreach ($s in $st) {
        if ($keys.ContainsKey($s.Key)) { Err "duplicate string key $($s.Key)" }
        $keys[$s.Key] = $s
    }
    $names = @{}
    foreach ($d in $dt) {
        if ($names.ContainsKey($d.Name)) { Err "duplicate dialogue Name $($d.Name)" }
        $names[$d.Name] = $d; $allNames[$d.Name] = $d; $allDt += $d
    }
    foreach ($k in $keys.Keys) { if (-not $names.ContainsKey($k)) { Err "string $k has no dialogue row" } }

    foreach ($d in $dt) {
        $id = $d.Name
        if ($id -notmatch "^${q}_S\d{2}_\d{3}$") { Err "${id}: Name does not follow <Quest>_<Scene>_<NNN>" }
        elseif ($id.Substring(0, $id.Length - 4) -ne $d.SceneId) { Err "${id}: SceneId '$($d.SceneId)' does not match" }
        if ($id -match '_(\d{3})$' -and ([int]$Matches[1] % 10) -ne 0) { Warn "${id}: not numbered in steps of 10" }
        if (-not $keys.ContainsKey($id)) { Err "${id}: no string table key"; continue }
        if ($Speakers -cnotcontains $d.Speaker) { Err "${id}: unknown speaker '$($d.Speaker)'" }
        if ($Emotions -cnotcontains $d.Emotion) { Err "${id}: invalid emotion '$($d.Emotion)'" }
        if ($d.NonVerbal -and ($NonVerbals -cnotcontains $d.NonVerbal)) { Err "${id}: invalid NonVerbal '$($d.NonVerbal)'" }
        if ($d.Camera -and ($Cameras -cnotcontains $d.Camera)) { Err "${id}: invalid Camera '$($d.Camera)'" }
        if ($d.AudioAsset) { Warn "${id}: AudioAsset already set ($($d.AudioAsset))" }
        if ($d.SetFlag) { $allSet[$d.SetFlag] = $id; if ($d.SetFlag -notmatch '^(Q_[A-Z]\d+_[A-Za-z0-9]+|CHOICE_[A-Za-z]+_[A-Za-z0-9]+)$') { Err "${id}: flag '$($d.SetFlag)' breaks Q_<id>_<state> naming" } }
        if ($d.RequireFlag) { $allReq[$d.RequireFlag] = $id; if ($d.RequireFlag -notmatch '^(Q_[A-Z]\d+_[A-Za-z0-9]+|CHOICE_[A-Za-z]+_[A-Za-z0-9]+)$') { Err "${id}: flag '$($d.RequireFlag)' breaks naming" } }
        if ($d.Choices -and $d.Next) { Warn "${id}: has both Choices and Next (Next is ignored)" }
        if (-not $d.Direction -and $d.Speaker -ne 'TUTORIAL') { $script:NoDir++ }
        if ($d.Speaker -ne 'TUTORIAL' -and -not $d.Camera) { Warn "${id}: no Camera cue" }

        $text = $keys[$id].SourceString
        if ([string]::IsNullOrWhiteSpace($text)) { Err "${id}: empty SourceString" }
        if ($text -ne $text.Trim()) { Err "${id}: leading or trailing whitespace" }
        if ($text.Length -gt $MaxLen) { Err "${id}: $($text.Length) chars (max $MaxLen)" }
        elseif ($text.Length -gt $WarnLen) { Warn "${id}: $($text.Length) chars (aim under $WarnLen)" }
        if (-not $keys[$id].Comment) { Warn "${id}: no translator/VO comment" }
        if ($text -match '[^\x20-\x7E]') { Warn "${id}: non-ASCII character in text" }
        $plain = $text -replace '\{[A-Za-z0-9]+\}', ''
        foreach ($w in $Banned)   { if ($plain -match "(?i)(?<![A-Za-z'])$([regex]::Escape($w))(?![A-Za-z'])") { Err "${id}: banned word '$w': $text" } }
        foreach ($w in $Gendered) { if ($plain -match "(?i)(?<![A-Za-z'])$w(?![A-Za-z'])") { Err "${id}: gendered word '$w' (Teren has two body presets): $text" } }
        if ($d.Speaker -ne 'TUTORIAL' -and $text -match '\{') { Err "${id}: input token in a spoken line" }
    }
    $n = @($dt).Count; Write-Host "  $n lines"
}

Write-Host "== Cross-checks =="
foreach ($d in $allDt) {
    if ($d.Next -and -not $allNames.ContainsKey($d.Next)) { Err "$($d.Name): Next '$($d.Next)' does not exist" }
    if ($d.Next -eq $d.Name) { Err "$($d.Name): Next points to itself" }
    if ($d.Choices) {
        foreach ($c in ($d.Choices -split '\|')) {
            if (-not $allNames.ContainsKey($c)) { Err "$($d.Name): choice '$c' does not exist" }
            elseif (-not $allNames[$c].Next) { Warn "$($d.Name): choice '$c' leads nowhere" }
        }
    }
}
foreach ($f in $allReq.Keys) { if (-not $allSet.ContainsKey($f)) { Err "flag '$f' is required by $($allReq[$f]) but never set" } }
foreach ($q in $Quests) {
    if (-not $allSet.ContainsKey("Q_${q}_Complete")) { Err "no line sets Q_${q}_Complete" }
}
if ($Quests -contains 'M1' -and -not (@($allDt | ? { $_.Name -like 'M1_*' -and $_.Choices }).Count)) { Err "M1 has no player choice" }
# Loops: follow Next chains and make sure every chain ends.
foreach ($d in $allDt) {
    $seen = @{}; $cur = $d
    while ($cur -and $cur.Next) {
        if ($seen.ContainsKey($cur.Name)) { Err "loop in Next chain starting at $($d.Name)"; break }
        $seen[$cur.Name] = $true; $cur = $allNames[$cur.Next]
    }
}

Write-Host ""
Write-Host "Lines with no stage direction (allowed, they inherit the scene staging): $script:NoDir"
Write-Host "Flags set: $((@($allSet.Keys) | Sort-Object) -join ', ')"
if ($script:Errors -eq 0) { Write-Host "RESULT: CLEAN ($script:Warnings warnings)" -ForegroundColor Green; exit 0 }
Write-Host "RESULT: $script:Errors errors, $script:Warnings warnings" -ForegroundColor Red; exit 1
