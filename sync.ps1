# Syncs this project with the Black Ops III Mod Tools and the game.
#   where          show the folders it found, and change nothing
#   import         first time only: copy the new template map into this project
#   from-game      copy the Radiant .map file into this project (run after saving in Radiant)
#   to-game        check, then copy scripts, zone files, generated blocks and our own art to the Mod Tools (run before building)
#   map-to-game    copy the .map file to the Mod Tools (close Radiant first; keeps a .bak)
#   build          the same as the Launcher's Build button: Compile (Full), Light (Low) and Link (close Radiant first)
#   built-to-game  copy the built map to the game, ready to play (run after building)
#   save-build     keep a copy of the version in the game and of the newest build, each in a folder named by version, date and time
#   builds         list the saved versions
#   load-build     put a saved version back in the game, by its number in that list or its version:  sync.ps1 load-build 0.1
#   share          put a zip of the version in the game in the folder named in share-path.txt
#   release        create a GitHub release for the newest built version in CHANGELOG.md (notes only, no map files)
# Steam may put the Mod Tools in the game's folder or in a folder of their own. This finds either.
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('where', 'import', 'from-game', 'to-game', 'map-to-game', 'build', 'built-to-game', 'save-build', 'builds', 'load-build', 'share', 'release')]
    [string]$Action,
    [string]$Which
)
$ErrorActionPreference = 'Stop'
$MapName = 'zm_zvonov'
$Title = 'Castle Zvonov'
$Repo = $PSScriptRoot
$Steam = 'C:\Program Files (x86)\Steam'
foreach ($dir in @('C:\Program Files\Git\cmd', 'C:\Program Files\GitHub CLI')) {
    if ((Test-Path -LiteralPath $dir) -and ($env:Path -notlike "*$dir*")) { $env:Path = "$dir;$env:Path" }
}

function Find-App($id) {
    $vdf = "$Steam\steamapps\libraryfolders.vdf"
    if (-not (Test-Path -LiteralPath $vdf)) { return }
    foreach ($m in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw), '"path"\s+"([^"]+)"')) {
        $apps = $m.Groups[1].Value.Replace('\\', '\') + '\steamapps'
        if (-not (Test-Path -LiteralPath "$apps\appmanifest_$id.acf")) { continue }
        $info = Get-Content -LiteralPath "$apps\appmanifest_$id.acf" -Raw
        $installed = ($info -match '"StateFlags"\s+"(\d+)"') -and ([int]$Matches[1] -band 4)
        if ($installed -and $info -match '"installdir"\s+"([^"]+)"') { return "$apps\common\$($Matches[1])" }
    }
}

$cfg = "$Repo\game-path.txt"
if (Test-Path -LiteralPath $cfg) {
    $set = @(Get-Content -LiteralPath $cfg | ForEach-Object { $_.Trim().Replace('/', '\').TrimEnd('\') } | Where-Object { $_ })
    foreach ($p in $set) {
        if (-not (Test-Path -LiteralPath $p)) { throw "game-path.txt points to a folder that does not exist: $p" }
    }
    $Game = $set[0]
    $Tools = $set[-1]
}
else {
    $Game = Find-App 311210
    $Tools = Find-App 455130
}
if (-not $Game) { throw 'Black Ops III was not found. Install it, or put its full folder path in game-path.txt.' }

$ToolsUser = "$Tools\usermaps\$MapName"
$ToolsMap = "$Tools\map_source\zm\$MapName.map"
$ToolsBlocks = "$Tools\map_source\_prefabs\zm\$MapName"
$GameUser = "$Game\usermaps\$MapName"
$RepoUser = "$Repo\usermap"
$RepoMap = "$Repo\map\$MapName.map"
$RepoBlocks = "$Repo\map\prefabs"
$RepoFreeModels = "$Repo\tools\free_models.py"
$RepoFit = "$Repo\tools\fit.py"
$RepoArt = "$Repo\tools\art.py"
$BuildOutput = '^(zone|english|sound\\zone|zone_source\\[^\\]+)\\'

function Need($path, $hint) {
    if (-not (Test-Path -LiteralPath $path)) { throw "Missing: $path. $hint" }
}

function Copy-Folder($from, $to, $skip) {
    $from = (Get-Item -LiteralPath $from).FullName
    foreach ($f in Get-ChildItem -LiteralPath $from -Recurse -File -Force) {
        $name = $f.FullName.Substring($from.Length + 1)
        if ($skip -and $name -match $skip) { continue }
        New-Item -ItemType Directory -Force -Path (Split-Path "$to\$name") | Out-Null
        Copy-Item -LiteralPath $f.FullName -Destination "$to\$name" -Force
    }
}

$History = "$Repo\CHANGELOG.md"
$Waiting = '*Being made*'

function Get-Versions {
    if (-not (Test-Path -LiteralPath $History)) { return }
    $text = [IO.File]::ReadAllText($History).Replace("`r`n", "`n")
    foreach ($m in [regex]::Matches($text, '(?ms)^## (\d+\.\d+(?:\.\d+)?): ([^\n]+)\n+(\*[^*\n]+\*)\n(.*?)(?=^## |\z)')) {
        [pscustomobject]@{ Number = $m.Groups[1].Value; Name = $m.Groups[2].Value.Trim(); Built = $m.Groups[3].Value -ne $Waiting; Notes = $m.Groups[4].Value.Trim() }
    }
}

function Get-BuiltLine($when) { "Built $($when.ToString('dddd, MMMM d, yyyy, h:mm tt', $English))" }

function Get-Version($folder) {
    $when, $about = (Get-BuildTime $folder), (Get-Item -LiteralPath "$folder\about.txt" -ErrorAction SilentlyContinue)
    if (-not $when -or -not $about -or [Math]::Abs(($about.LastWriteTime - $when).TotalSeconds) -ge 2) { return }
    Get-Content -LiteralPath $about.FullName -Encoding utf8 -TotalCount 1 | Where-Object { $_ -match '^\d+\.\d+(\.\d+)?: ' }
}

function Set-Version($folder, $version, $stamp) {
    $when = Get-BuildTime $folder
    Set-Content -LiteralPath "$folder\about.txt" -Encoding utf8 -Value @("$($version.Number): $($version.Name)", (Get-BuiltLine $when), '', $version.Notes)
    (Get-Item -LiteralPath "$folder\about.txt").LastWriteTime = $when
    if (-not $stamp -or $version.Built) { return }
    $text = [IO.File]::ReadAllText($History)
    $at = $text.IndexOf($Waiting)
    [IO.File]::WriteAllText($History, $text.Remove($at, $Waiting.Length).Insert($at, "*$($when.ToString('d MMMM yyyy, h:mm tt', $English))*"))
}

function Set-MenuVersion($folder) {
    $file, $version = "$folder\usermap.info", (Get-Version $folder)
    if (-not (Test-Path -LiteralPath $file)) { return }
    $number = if ($version) { ' ' + $version.Split(':')[0] }
    [IO.File]::WriteAllText($file, [regex]::Replace([IO.File]::ReadAllText($file), '(?m)^(title "[^"\r\n]*?)( \d+\.\d+(\.\d+)?)?"', "`${1}$number`""))
}

$Builds = (Split-Path -Qualifier $Game) + '\Castle Zvonov builds'
$English = [Globalization.CultureInfo]::InvariantCulture

function Get-BuildTime($folder) {
    $ff = Get-Item -LiteralPath "$folder\zone\$MapName.ff" -ErrorAction SilentlyContinue
    if ($ff) { $ff.LastWriteTime }
}

function Get-Builds {
    @(Get-ChildItem -LiteralPath $Builds -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -notlike '*(not finished)' -and (Get-BuildTime $_.FullName) } | Sort-Object { Get-BuildTime $_.FullName } -Descending)
}

function Assert-GameClosed {
    foreach ($f in Get-ChildItem -Path "$GameUser\zone\*" -Include *.ff, *.xpak -File -ErrorAction SilentlyContinue) {
        try { ([IO.File]::Open($f.FullName, 'Open', 'ReadWrite', 'None')).Close() }
        catch { throw "The game has the map open, so its files can't be replaced yet. Close Black Ops III and run this again. Nothing was changed." }
    }
}

function Save-Build($from) {
    $when = Get-BuildTime $from
    if (-not $when) { return }
    $kept = Get-Builds | Where-Object { [Math]::Abs(((Get-BuildTime $_.FullName) - $when).TotalSeconds) -lt 3 } | Select-Object -First 1
    if ($kept) { return $kept.Name }
    $version = Get-Version $from
    $name = $when.ToString('yyyy-MM-dd h.mm tt', $English)
    if ($version) { $name = "$($version.Split(':')[0]) ($name)" }
    $size = (Get-ChildItem -LiteralPath $from -Recurse -File | Measure-Object Length -Sum).Sum
    $room = (Get-PSDrive -Name $Builds.Substring(0, 1)).Free
    if ($room -lt $size + 1GB) { throw ("There isn't room to save this version. It needs {0:N1} GB and {1} has {2:N1} GB free. Delete an old folder from {3} first." -f ($size / 1GB), $Builds.Substring(0, 2), ($room / 1GB), $Builds) }
    $part = "$Builds\$name (not finished)"
    New-Item -ItemType Directory -Force -Path $part | Out-Null
    Copy-Folder $from $part
    Add-MenuFile $part
    foreach ($f in Get-ChildItem -LiteralPath "$from\zone" -File) {
        if ((Get-Item -LiteralPath "$part\zone\$($f.Name)").Length -ne $f.Length) { throw "$($f.Name) didn't copy in full, so this version was not saved." }
    }
    if (-not $version) {
        $about = @(Get-BuiltLine $when)
        if (Get-Command git -ErrorAction SilentlyContinue) {
            $about += @(& git -C $Repo log -1 --no-merges "--before=$($when.ToString('yyyy-MM-ddTHH:mm:ss', $English))" '--format=%s (%h)' -- map usermap tools)
        }
        Set-Content -LiteralPath "$part\about.txt" -Encoding utf8 -Value $about
    }
    Set-MenuVersion $part
    Rename-Item -LiteralPath $part -NewName $name
    $name
}

function Add-MenuFile($folder) {
    if (Test-Path -LiteralPath "$folder\usermap.info") { return }
    if (Test-Path -LiteralPath "$GameUser\usermap.info") { Copy-Item -LiteralPath "$GameUser\usermap.info" -Destination "$folder\usermap.info"; return }
    Set-Content -LiteralPath "$folder\usermap.info" -Encoding ascii -Value @(
        "mapName `"$MapName`"", "title `"$Title`"", 'description "An original haunted castle in medieval Bohemia."',
        'isZombieMap 1', 'maxPlayers 4', 'isModMap 0')
}

$ShareSet = "$Repo\share-path.txt"

function Share-Build {
    $to = Get-Content -LiteralPath $ShareSet -Encoding utf8 | ForEach-Object { $_.Trim().TrimEnd('\') } | Where-Object { $_ } | Select-Object -First 1
    if (-not $to -or -not (Test-Path -LiteralPath $to)) { throw "The folder in share-path.txt can't be found: $to." }
    $when = Get-BuildTime $GameUser
    if (-not $when) { throw 'There is no built map in the game yet, so there is nothing to share.' }
    $version = Get-Version $GameUser
    $name = if ($version) { "version $($version.Split(':')[0])" } else { "the build from $($when.ToString('d MMMM yyyy, h:mm tt', $English))" }
    $zip = Get-Item -LiteralPath "$to\CastleZvonov.zip" -ErrorAction SilentlyContinue
    if ($zip -and [Math]::Abs(($zip.LastWriteTime - $when).TotalSeconds) -lt 3) { return "Already shared: $name is in $to" }
    Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
    $part = Join-Path ([IO.Path]::GetTempPath()) "CastleZvonov-$PID.zip"
    try {
        $out = [IO.Compression.ZipFile]::Open($part, 'Create')
        try {
            $files = @(Get-ChildItem -LiteralPath "$GameUser\zone" -Recurse -File) + @(Get-Item -LiteralPath "$GameUser\usermap.info" -ErrorAction SilentlyContinue)
            foreach ($f in $files) {
                $inside = "$MapName/" + $f.FullName.Substring($GameUser.Length + 1).Replace('\', '/')
                $entry = $out.CreateEntry($inside, [IO.Compression.CompressionLevel]::Fastest)
                $entry.LastWriteTime = $f.LastWriteTime
                $read = [IO.File]::Open($f.FullName, 'Open', 'Read', 'ReadWrite')
                try { $write = $entry.Open(); try { $read.CopyTo($write) } finally { $write.Dispose() } } finally { $read.Dispose() }
            }
        }
        finally { $out.Dispose() }
        (Get-Item -LiteralPath $part).LastWriteTime = $when
        Copy-Item -LiteralPath $part -Destination "$to\CastleZvonov.zip" -Force
    }
    finally { Remove-Item -LiteralPath $part -Force -ErrorAction SilentlyContinue }
    Set-Content -LiteralPath "$to\How to install Castle Zvonov.txt" -Encoding utf8 -Value @(
        "CastleZvonov.zip has $name.", (Get-BuiltLine $when), '',
        'You need Black Ops III on Steam, with Zombies. Everybody who plays together needs the same version.', '',
        '1. Close Black Ops III, and download CastleZvonov.zip.',
        '2. In Steam, right-click Black Ops III, then choose Manage > Browse local files.',
        '3. Open the usermaps folder there. If there is none, make one with exactly that name.',
        "4. If it has an older $MapName folder in it, delete that folder.",
        "5. Unzip CastleZvonov.zip into usermaps. You should end up with usermaps\$MapName\zone",
        "6. Start the game, go to Zombies, and pick $Title.")
    "Shared $name in $to."
}

if ($Action -eq 'where') {
    $tell = if (-not $Tools) { 'not installed, or still downloading' } elseif ($Tools -eq $Game) { 'inside the game folder' } else { $Tools }
    $made = if ($Tools -and (Test-Path -LiteralPath $ToolsMap)) { $ToolsMap } else { 'not created yet' }
    Write-Host "Game:      $Game"
    Write-Host "Mod Tools: $tell"
    Write-Host "Your map:  $made"
    $kept = Get-Builds
    if ($kept) { Write-Host "Saved:     $($kept.Count) in $Builds" }
    if (Test-Path -LiteralPath $ShareSet) { Write-Host "Shared in: $(Get-Content -LiteralPath $ShareSet -Encoding utf8 -TotalCount 1)" }
    return
}
if ($Action -eq 'share') {
    if (-not (Test-Path -LiteralPath $ShareSet)) { throw 'Make a file called share-path.txt in this folder first, with the full path of the folder to share in.' }
    Write-Host 'Zipping the map. It can take a minute or two...'
    Write-Host (Share-Build)
    return
}
if ($Action -eq 'save-build') {
    $from = @($GameUser, $ToolsUser) | Where-Object { Get-BuildTime $_ } | Select-Object -Unique
    if (-not $from) { throw 'Nothing has been built yet, so there is nothing to save.' }
    Write-Host 'Saving. Each version is about 2 GB, so this can take a minute or two...'
    $from | ForEach-Object { Save-Build $_ } | Select-Object -Unique | ForEach-Object { Write-Host "Saved in $Builds\$_" }
    return
}
if ($Action -eq 'builds' -or ($Action -eq 'load-build' -and -not $Which)) {
    $now, $n = (Get-BuildTime $GameUser), 0
    $kept = Get-Builds
    if (-not $kept) { Write-Host "Nothing is saved yet. Run:  powershell -ExecutionPolicy Bypass -File sync.ps1 save-build"; return }
    Write-Host "Saved in $Builds, newest first:"
    foreach ($b in $kept) {
        $n++
        $when = Get-BuildTime $b.FullName
        $version = Get-Version $b.FullName
        $note = if ($version) { $version -replace '^\S+ ' } else { Get-Content -LiteralPath "$($b.FullName)\about.txt" -Encoding utf8 -ErrorAction SilentlyContinue | Select-Object -Skip 1 -First 1 }
        Write-Host ('{0,3}.  {1,-28} {2}{3}' -f $n, $b.Name, $(if ($now -and [Math]::Abs(($when - $now).TotalSeconds) -lt 3) { '[in the game now]  ' }), $note)
    }
    return
}
if ($Action -eq 'load-build') {
    $kept = Get-Builds
    $ask = $Which.Trim().TrimStart('v')
    $pick = if ($ask -match '^\d{1,3}$') { $kept | Select-Object -Skip ([int]$ask - 1) -First 1 } else { $kept | Where-Object { $_.Name -eq $ask -or $_.Name.StartsWith("$ask (") } | Select-Object -First 1 }
    if (-not $pick -or $ask -eq '0') { throw "There is no saved version called '$Which'. Run sync.ps1 builds to see them." }
    Assert-GameClosed
    $was = Save-Build $GameUser
    Copy-Folder $pick.FullName $GameUser $(if (Test-Path -LiteralPath "$GameUser\usermap.info") { '^usermap\.info$' })
    Set-MenuVersion $GameUser
    Write-Host "Loaded $($pick.Name) into the game."
    if ($was -and $was -ne $pick.Name) { Write-Host "The version it replaced is saved as $was" }
    return
}

if ($Action -eq 'release') {
    if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'GitHub CLI (gh) was not found. Install it from cli.github.com and run: gh auth login' }
    $newest = Get-Versions | Where-Object Built | Select-Object -First 1
    if (-not $newest) { throw 'No version in CHANGELOG.md has been marked ready yet.' }
    $tag = "v$($newest.Number)"
    Push-Location $Repo
    try {
        & git fetch -q --tags
        if (& git status --porcelain -- CHANGELOG.md) { throw 'CHANGELOG.md has uncommitted changes. Commit and push them first.' }
        $commit = (& git rev-parse HEAD).Trim()
        if ($commit -ne (& git rev-parse '@{upstream}').Trim()) { throw 'Latest commits are not pushed to GitHub yet. Push them first.' }
        if (& gh release list --limit 200 --json tagName --jq '.[].tagName' | Where-Object { $_ -eq $tag }) { Write-Host "$tag is on the Releases page already."; return }
        $url = (& gh repo view --json url --jq .url).Trim()
        $branch = (& git rev-parse --abbrev-ref HEAD).Trim()
        $file = New-TemporaryFile
        try {
            [IO.File]::WriteAllText($file.FullName, "$($newest.Notes)`n`n---`n`nNo built map or game files are attached. Full version history is in [CHANGELOG.md]($url/blob/$branch/CHANGELOG.md).`n")
            & gh release create $tag --title "$($newest.Number): $($newest.Name)" --notes-file $file.FullName --target $commit
            if ($LASTEXITCODE) { throw 'GitHub refused to create the release. See message above.' }
            Write-Host "Created GitHub release $tag ($($newest.Number): $($newest.Name))."
        }
        finally { Remove-Item -LiteralPath $file.FullName -Force -ErrorAction SilentlyContinue }
    }
    finally { Pop-Location }
    return
}

if (-not $Tools) {
    throw 'The Mod Tools are not installed, or are still downloading.'
}
$hintNew = "Create $MapName in the Mod Tools Launcher first."

switch ($Action) {
    'import' {
        if (Test-Path -LiteralPath $RepoUser) { throw 'Already imported. Use from-game or to-game.' }
        Need $ToolsUser $hintNew
        Need $ToolsMap $hintNew
        Copy-Folder $ToolsUser $RepoUser $BuildOutput
        New-Item -ItemType Directory -Force -Path (Split-Path $RepoMap) | Out-Null
        Copy-Item -LiteralPath $ToolsMap -Destination $RepoMap -Force
    }
    'from-game' {
        Need $RepoUser 'Run import first.'
        Need $ToolsMap $hintNew
        Copy-Item -LiteralPath $ToolsMap -Destination $RepoMap -Force
    }
    'to-game' {
        Need $RepoUser 'Run import first.'
        Need $ToolsUser $hintNew
        if (Test-Path -LiteralPath $RepoFreeModels) {
            & py $RepoFreeModels
            if ($LASTEXITCODE) { throw 'The free models could not be made ready, so nothing was sent.' }
        }
        else { Write-Host 'Skipped free_models.py (not added yet).' }
        & py "$Repo\tools\check_scripts.py" $Tools
        if ($LASTEXITCODE) { throw 'A script asks for something the game does not have, so nothing was sent.' }
        if (Test-Path -LiteralPath $RepoFit) {
            & py $RepoFit $Tools
            if ($LASTEXITCODE) { throw 'fit.py reported issues, so nothing was sent.' }
        }
        else { Write-Host 'Skipped fit.py (not added yet).' }
        Copy-Folder $RepoUser $ToolsUser $BuildOutput
        if (Test-Path -LiteralPath $RepoBlocks) { Copy-Folder $RepoBlocks $ToolsBlocks }
        if (Test-Path -LiteralPath $RepoArt) {
            & py $RepoArt $Tools
            if ($LASTEXITCODE) { throw 'Our art could not be made.' }
        }
        else { Write-Host 'Skipped art.py (not added yet).' }
    }
    'map-to-game' {
        Need $RepoMap 'Run import first.'
        Need $ToolsMap $hintNew
        Copy-Item -LiteralPath $ToolsMap -Destination "$ToolsMap.bak" -Force
        Copy-Item -LiteralPath $RepoMap -Destination $ToolsMap -Force
    }
    'build' {
        Need $ToolsMap $hintNew
        if (Get-Process radiant_modtools -ErrorAction SilentlyContinue) { throw 'Radiant is open. Save your work, close it, and run this again.' }
        $keep, $new = $true, (Get-Versions | Select-Object -First 1)
        if ($keep -and (-not $new -or $new.Built -and (Get-Builds | Where-Object { $_.Name.StartsWith("$($new.Number) (") }))) {
            throw "There is no new version to build. Add one at the top of CHANGELOG.md first."
        }
        if ($new) { Write-Host "Building $($new.Number): $($new.Name)" }
        $env:TA_GAME_PATH = "$Tools\"
        $env:TA_TOOLS_PATH = "$Tools\"
        $env:TA_LOCAL_ASSET_CACHE = "$Tools\share\assetconvert\"
        $log = "$Repo\build.log"
        Set-Content -LiteralPath $log -Encoding utf8 -Value "Build started $(Get-Date)"
        $steps = @(
            @('List  ', 'gdtdb\gdtdb.exe', '/update'),
            @('Compile', 'bin\cod2map64.exe', '-platform', 'pc', '-navmesh', '-navvolume', '-loadFrom', $ToolsMap, "$Tools\share\raw\maps\zm\$MapName.d3dbsp"),
            @('Light ', 'bin\radiant_modtools.exe', '-ledSilent', '+low', '+localprobes', '+forceclean', '+recompute', $ToolsMap),
            @('Link  ', 'bin\linker_modtools.exe', '-language', 'english', '-modsource', $MapName))
        foreach ($s in $steps) {
            $exe = "$Tools\$($s[1])"
            $with = $s[2..($s.Count - 1)] | ForEach-Object { if ($_ -match ' ') { "`"$_`"" } else { $_ } }
            $clock = [Diagnostics.Stopwatch]::StartNew()
            $p = Start-Process -FilePath $exe -ArgumentList $with -WorkingDirectory (Split-Path $exe) -NoNewWindow -PassThru -RedirectStandardOutput "$log.part" -RedirectStandardError "$log.err"
            $null = $p.Handle
            # When something is wrong, Light shows an error window and waits for a click. Three minutes without doing anything means that.
            $idle = 0; $was = 0
            while (-not $p.WaitForExit(5000)) {
                if ($s[0] -ne 'Light ') { continue }
                $p.Refresh()
                $now = $p.TotalProcessorTime.TotalSeconds
                $idle = if ($now - $was -lt 0.05) { $idle + 1 } else { 0 }
                $was = $now
                if ($idle -ge 36) {
                    Write-Host '    Light is waiting at an error window. Open the map in Radiant and run Light there to read it.'
                    $p.Kill(); $p.WaitForExit()
                }
            }
            $said = @(Get-Content -LiteralPath "$log.part", "$log.err" -ErrorAction SilentlyContinue)
            Add-Content -LiteralPath $log -Encoding utf8 -Value (@('', "=== $($s[0].Trim())") + $said)
            Remove-Item -LiteralPath "$log.part", "$log.err" -ErrorAction SilentlyContinue
            $failed = $p.ExitCode
            if ($s[0] -eq 'Link  ') {
                $made = Get-Item -LiteralPath "$ToolsUser\zone\$MapName.ff" -ErrorAction SilentlyContinue
                $failed = -not ($made -and $made.LastWriteTime -gt (Get-Date).Subtract($clock.Elapsed))
            }
            Write-Host ('{0}  {1,4:N0} s  {2}' -f $s[0], $clock.Elapsed.TotalSeconds, $(if ($failed) { "stopped with code $($p.ExitCode)" } else { 'done' }))
            $said | Where-Object { $_ -match '^(\^1|ERROR)' } | Select-Object -Unique -First 8 | ForEach-Object { Write-Host "    $_" }
            if ($failed) {
                $said | Where-Object { $_ -match 'error' } | Select-Object -First 5 | ForEach-Object { Write-Host "    $_" }
                throw "The build stopped at $($s[0].Trim()). Everything it said is in build.log."
            }
        }
        if ($new) { Set-Version $ToolsUser $new $keep }
        if ($keep) {
            Write-Host 'Saving this version. It can take a minute or two...'
            Write-Host "Saved in $Builds\$(Save-Build $ToolsUser)"
        }
    }
    'built-to-game' {
        if ($Tools -eq $Game) {
            Write-Host 'Nothing to do: the Mod Tools are inside the game folder, so the game already sees your map.'
            return
        }
        Need $ToolsUser $hintNew
        if (-not (Get-ChildItem -Path "$ToolsUser\zone\*.ff" -ErrorAction SilentlyContinue)) {
            throw 'The map has not been built yet.'
        }
        Assert-GameClosed
        $keep = $true
        if ($keep) { $was = Save-Build $GameUser }
        Copy-Folder $ToolsUser $GameUser
        Add-MenuFile $GameUser
        Set-MenuVersion $GameUser
        Write-Host "Copied to $GameUser"
        if ($keep) {
            if ($was) { Write-Host "The version it replaced is saved as $was" }
            Write-Host "This one is saved as $(Save-Build $ToolsUser)"
        }
        if (Test-Path -LiteralPath $ShareSet) {
            Write-Host 'Zipping the map to share it. It can take a minute or two...'
            try { Write-Host (Share-Build) } catch { Write-Host "NOT SHARED: $($_.Exception.Message)" }
        }
    }
}
Write-Host "Done: $Action (Mod Tools folder: $Tools)"
