$ErrorActionPreference = 'Stop'
$gameRoot = 'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord'
$modsDir = Join-Path $gameRoot 'Modules'
$localDir = 'D:\wode\playtest\Modules_local'
$backupDir = 'D:\wode\backup\Modules_crypt_original'
New-Item -ItemType Directory -Force -Path $backupDir | Out-Null

$cryptMods = @('zCEArenaFighterExpansion-crypt','zCEDefaults-crypt','zCENaoxiaoqi-crypt','zCENaoxiaoqiSponsor-crypt')
$plainMods = @('zCEArenaFighterExpansion','zCEDefaults','zCENaoxiaoqi','zCENaoxiaoqiSponsor')

foreach($c in $cryptMods){
    $src = Join-Path $modsDir $c
    if(Test-Path $src){
        $dst = Join-Path $backupDir $c
        if(-not (Test-Path $dst)){
            Write-Host "Backing up $c -> $dst"
            Move-Item -LiteralPath $src -Destination $dst
        } else {
            Write-Host "Backup already exists, removing original from Modules: $c"
            Remove-Item -LiteralPath $src -Recurse -Force
        }
    }
}
foreach($p in $plainMods){
    $src = Join-Path $localDir $p
    $dst = Join-Path $modsDir $p
    if(Test-Path $dst){ Remove-Item -LiteralPath $dst -Recurse -Force }
    Write-Host "Installing $p"
    Copy-Item -LiteralPath $src -Destination $dst -Recurse -Force
}
Write-Host 'Install done. Modules now:'
Get-ChildItem $modsDir -Directory | Select-Object -ExpandProperty Name
