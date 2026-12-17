$ErrorActionPreference = 'Stop'
$gameRoot = 'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord'
$modsDir = Join-Path $gameRoot 'Modules'
$backupDir = 'D:\wode\backup\Modules_crypt_original'
$plainMods = @('zCEArenaFighterExpansion','zCEDefaults','zCENaoxiaoqi','zCENaoxiaoqiSponsor')
$cryptMods = @('zCEArenaFighterExpansion-crypt','zCEDefaults-crypt','zCENaoxiaoqi-crypt','zCENaoxiaoqiSponsor-crypt')
foreach($p in $plainMods){
    $d = Join-Path $modsDir $p
    if(Test-Path $d){ Remove-Item -LiteralPath $d -Recurse -Force }
}
foreach($c in $cryptMods){
    $src = Join-Path $backupDir $c
    $dst = Join-Path $modsDir $c
    if(Test-Path $src){
        robocopy $src $dst /E /NFL /NDL /NJH /NJS /NP | Out-Null
    }
}
Write-Host 'Rollback done. Restored -crypt modules from D:\wode\backup\Modules_crypt_original'
