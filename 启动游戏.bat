@echo off
setlocal
set "ROOT=%~dp0"
if not exist "%ROOT%bin\Win64_Shipping_Client\Bannerlord.exe" (
  set "ROOT=E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\"
)
cd /d "%ROOT%bin\Win64_Shipping_Client"
start "" "Bannerlord.exe" /singleplayer _MODULES_*Bannerlord.Harmony*Bannerlord.ButterLib*Bannerlord.UIExtenderEx*Bannerlord.MBOptionScreen*HFor1.2+*Native*SandBoxCore*Sandbox*StoryMode*CustomBattle*BirthAndDeath*zCaptivityEvents*Hom_SGJianKe*Hom_QinLiangYu*Hom_DaQiao*Hom_Beatrice*Hom_Tsarist*Cloud-RainRequiem_equipment*Cloud-RainRequiem_MYS*Cloud-RainRequiem_SHaoEn*Cloud-RainRequiem_YYT*Hom_DFXFZhaoYun*Hom_NightFox*Hom_ZJArcher*zCEArenaFighterExpansion*zCEDefaults*zCENaoxiaoqi*zCENaoxiaoqiSponsor*_MODULES_
