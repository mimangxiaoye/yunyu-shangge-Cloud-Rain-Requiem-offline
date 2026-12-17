$ErrorActionPreference = 'Stop'
$gameRoot = 'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord'
$modsDir = Join-Path $gameRoot 'Modules'
$localDir = 'D:\wode\playtest\Modules_local'
$localMods = @('zCEArenaFighterExpansion','zCEDefaults','zCENaoxiaoqi','zCENaoxiaoqiSponsor','Hom_SGJianKe','Hom_QinLiangYu','Hom_DaQiao','Hom_Beatrice','Hom_Tsarist','Cloud-RainRequiem_equipment','Hom_DFXFZhaoYun','Hom_NightFox','Hom_ZJArcher')

foreach($m in $localMods){
    $dst = Join-Path $modsDir $m
    if(Test-Path $dst){ Remove-Item -LiteralPath $dst -Recurse -Force }
    Copy-Item -LiteralPath (Join-Path $localDir $m) -Destination $dst -Recurse -Force
    Write-Host "installed $m"
}
Write-Host 'Game Modules now:'
Get-ChildItem $modsDir -Directory | Select-Object -ExpandProperty Name
