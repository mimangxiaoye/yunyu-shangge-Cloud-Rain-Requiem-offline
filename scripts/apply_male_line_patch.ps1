$ErrorActionPreference = 'Stop'
# 将 zCENaoxiaoqiSponsor 切换为 男主线专用（慕云殇）版本
# 默认安装为女主线（叶雨棠）版本; 本脚本覆盖 ModuleData 下 2 个文件为男主线补丁
$gameRoot = 'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord'
$targets = @(
    @{ src = 'D:\wode\playtest\patches\男主线专用__原版游戏适配补丁__zCENaoxiaoqiSponsor-crypt__ModuleData__NXQ_heros.xml';   dstRel = 'zCENaoxiaoqiSponsor\ModuleData\NXQ_heros.xml' },
    @{ src = 'D:\wode\playtest\patches\男主线专用__原版游戏适配补丁__zCENaoxiaoqiSponsor-crypt__ModuleData__zanzhubanNPC.xml'; dstRel = 'zCENaoxiaoqiSponsor\ModuleData\zanzhubanNPC.xml' }
)
foreach($t in $targets){
    if(-not (Test-Path $t.src)){ throw "missing source: $($t.src)" }
    $dstGame = Join-Path (Join-Path $gameRoot 'Modules') $t.dstRel
    $dstLocal = Join-Path 'D:\wode\playtest\Modules_local' $t.dstRel
    Copy-Item -LiteralPath $t.src -Destination $dstGame -Force
    Copy-Item -LiteralPath $t.src -Destination $dstLocal -Force
    Write-Host "applied -> $dstGame"
}
Write-Host '男主线补丁已应用（NXQ_heros.xml / zanzhubanNPC.xml）。'
