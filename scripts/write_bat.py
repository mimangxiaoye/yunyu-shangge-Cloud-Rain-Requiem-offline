bat = '@echo off\r\ncd /d "e:\\SteamLibrary\\steamapps\\common\\Mount & Blade II Bannerlord\\bin\\Win64_Shipping_Client"\r\nstart "" "Bannerlord.exe" /singleplayer _MODULES_*Bannerlord.Harmony*Bannerlord.ButterLib*Bannerlord.UIExtenderEx*Bannerlord.MBOptionScreen*HFor1.2+*Native*SandBoxCore*Sandbox*StoryMode*CustomBattle*BirthAndDeath*zCaptivityEvents*Hom_SGJianKe*Hom_QinLiangYu*Hom_DaQiao*Hom_Beatrice*Hom_Tsarist*Cloud-RainRequiem_equipment*Cloud-RainRequiem_MYS*Cloud-RainRequiem_SHaoEn*Cloud-RainRequiem_YYT*Hom_DFXFZhaoYun*Hom_NightFox*Hom_ZJArcher*zCEArenaFighterExpansion*zCEDefaults*zCENaoxiaoqi*zCENaoxiaoqiSponsor*_MODULES_\r\n'
open(r'D:\wode\scripts\start_local_playtest.bat', 'w', encoding='ascii', newline='').write(bat)
print(bat)

mods = ('Bannerlord.Harmony*Bannerlord.ButterLib*Bannerlord.UIExtenderEx*Bannerlord.MBOptionScreen*HFor1.2+*Native*SandBoxCore*Sandbox*StoryMode*CustomBattle*BirthAndDeath*'
        'zCaptivityEvents*Hom_SGJianKe*Hom_QinLiangYu*Hom_DaQiao*Hom_Beatrice*Hom_Tsarist*Cloud-RainRequiem_equipment*Cloud-RainRequiem_MYS*Cloud-RainRequiem_SHaoEn*Cloud-RainRequiem_YYT*Hom_DFXFZhaoYun*Hom_NightFox*Hom_ZJArcher*'
        'zCEArenaFighterExpansion*zCEDefaults*zCENaoxiaoqi*zCENaoxiaoqiSponsor')
args = f'/singleplayer _MODULES_*{mods}*_MODULES_'
cmd = f'cd /d "e:\\SteamLibrary\\steamapps\\common\\Mount & Blade II Bannerlord\\bin\\Win64_Shipping_Client" && start "" "Bannerlord.exe" {args}'
open(r'D:\wode\scripts\_launch_test.bat', 'w', encoding='ascii', newline='').write('@echo off\r\n' + cmd + '\r\n')
print('launcher written')
