import os, shutil, re

SRC = r'D:\wode\runtime_logger\build'
MODULES_DIRS = [
    r'E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules',
    r'D:\wode\playtest\Modules_local',
]
LOG_DIRS = [
    r'E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules\zCENaoxiaoqi-crypt',
]

ZCE_SUBMODULE_BLOCK = '''  <SubModules>
    <SubModule>
      <Name value="Yunyu Runtime Logger" />
      <DLLName value="YunyuDiag.dll" />
      <SubModuleClassType value="YunyuDiag.RuntimeLoggerSubModule" />
      <Tags>
        <Tag key="DedicatedServerType" value="none" />
        <Tag key="IsNoRenderModeElement" value="false" />
      </Tags>
    </SubModule>
  </SubModules>'''

GUARD_SUBMODULE_BLOCK = '''\t\t<SubModule>
\t\t\t<Name value="Yunyu Popup Guard"/>
\t\t\t<DLLName value="YunyuDiag.dll"/>
\t\t\t<SubModuleClassType value="YunyuDiag.PopupGuardSubModule"/>
\t\t\t<Tags>
\t\t\t\t<Tag key="DedicatedServerType" value="none" />
\t\t\t\t<Tag key="IsNoRenderModeElement" value="false" />
\t\t\t</Tags>
\t\t</SubModule>
'''

for mods in MODULES_DIRS:
    # 1) zCENaoxiaoqi: logger submodule + dll + monitor exe
    zce = os.path.join(mods, 'zCENaoxiaoqi')
    bindir = os.path.join(zce, 'bin', 'Win64_Shipping_Client')
    os.makedirs(bindir, exist_ok=True)
    for fn in ['YunyuDiag.dll', 'YunyuCrashMonitor.exe']:
        shutil.copy2(os.path.join(SRC, fn), os.path.join(bindir, fn))
        print('copied', os.path.join(bindir, fn))
    sm = os.path.join(zce, 'SubModule.xml')
    with open(sm, 'r', encoding='utf-8-sig') as f:
        txt = f.read()
    if 'YunyuDiag.dll' not in txt:
        pat = re.compile(r'<SubModules>\s*</SubModules>', re.S)
        if pat.search(txt):
            txt = pat.sub(ZCE_SUBMODULE_BLOCK, txt, count=1)
        else:
            m = re.search(r'<SubModules>.*?</SubModules>', txt, re.S)
            if m:
                txt = txt[:m.end()] + '\n' + ZCE_SUBMODULE_BLOCK + txt[m.end():]
            else:
                idx = txt.find('<Xmls>')
                txt = txt[:idx] + ZCE_SUBMODULE_BLOCK + '\n\n' + txt[idx:]
        with open(sm, 'w', encoding='utf-8') as f:
            f.write(txt)
        print('updated SubModule.xml:', sm)
    else:
        print('SubModule.xml already has logger:', sm)

    # 2) HFor1.2: early popup guard submodule first + dll
    hf = os.path.join(mods, 'HFor1.2')
    hfbin = os.path.join(hf, 'bin', 'Win64_Shipping_Client')
    os.makedirs(hfbin, exist_ok=True)
    for fn in ['YunyuDiag.dll', 'YunyuCrashMonitor.exe']:
        shutil.copy2(os.path.join(SRC, fn), os.path.join(hfbin, fn))
        print('copied', os.path.join(hfbin, fn))
    hsm = os.path.join(hf, 'SubModule.xml')
    with open(hsm, 'r', encoding='utf-8-sig') as f:
        htxt = f.read()
    if 'PopupGuardSubModule' not in htxt:
        # backup once
        bak = hsm + '.yunyu_orig'
        if not os.path.exists(bak):
            shutil.copy2(hsm, bak)
        m = re.search(r'<SubModules>', htxt)
        if m:
            htxt = htxt[:m.end()] + '\n' + GUARD_SUBMODULE_BLOCK + htxt[m.end():]
        else:
            idx = htxt.find('<Xmls>')
            block = '<SubModules>\n' + GUARD_SUBMODULE_BLOCK + '\t</SubModules>\n\n'
            htxt = htxt[:idx] + block + htxt[idx:]
        with open(hsm, 'w', encoding='utf-8') as f:
            f.write(htxt)
        print('updated HFor1.2 SubModule.xml:', hsm)
    else:
        print('HFor1.2 SubModule.xml already has guard:', hsm)

for d in LOG_DIRS:
    os.makedirs(d, exist_ok=True)
    readme = os.path.join(d, '说明.txt')
    with open(readme, 'w', encoding='utf-8-sig') as f:
        f.write('本目录由《云雨殇歌》运行时日志组件自动使用。\n'
                '每次游戏启动都会自动新建 launch_YYYY-MM-DD_HH-mm-ss-fff.log（毫秒级时间戳）。\n'
                '日志内容包括：启动时间、游戏版本、启用的全部 MOD 列表及顺序、各 MOD 版本、\n'
                '游戏状态切换、存档加载/新战役、任务/战斗开始、心跳与卡顿、未处理异常与首次机会异常、\n'
                'RGL 引擎错误、进程退出码与崩溃转储文件位置。\n'
                'latest.txt 指向最近一次启动日志。rgl/ 子目录保存该次启动的 RGL 原始日志副本。\n')
    print('ensured log dir:', d)
