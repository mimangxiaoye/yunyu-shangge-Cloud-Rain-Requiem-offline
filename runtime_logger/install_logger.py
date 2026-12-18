import os, shutil, re

SRC = r'D:\wode\runtime_logger\build'
TARGETS = [
    r'E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules\zCENaoxiaoqi',
    r'D:\wode\playtest\Modules_local\zCENaoxiaoqi',
]
LOG_DIRS = [
    r'E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules\zCENaoxiaoqi-crypt',
]

SUBMODULE_XML_BLOCK = '''  <SubModules>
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

for mod in TARGETS:
    bindir = os.path.join(mod, 'bin', 'Win64_Shipping_Client')
    os.makedirs(bindir, exist_ok=True)
    for fn in ['YunyuDiag.dll', 'YunyuCrashMonitor.exe']:
        shutil.copy2(os.path.join(SRC, fn), os.path.join(bindir, fn))
        print('copied', os.path.join(bindir, fn))
    sm = os.path.join(mod, 'SubModule.xml')
    with open(sm, 'r', encoding='utf-8-sig') as f:
        txt = f.read()
    if 'YunyuDiag.dll' in txt:
        print('SubModule.xml already has logger:', sm)
    else:
        # replace empty <SubModules>...</SubModules> or insert block before <Xmls>
        pat = re.compile(r'<SubModules>\s*</SubModules>', re.S)
        if pat.search(txt):
            txt = pat.sub(SUBMODULE_XML_BLOCK, txt, count=1)
        else:
            m = re.search(r'<SubModules>.*?</SubModules>', txt, re.S)
            if m:
                txt = txt[:m.end()] + '\n' + SUBMODULE_XML_BLOCK + txt[m.end():]
            else:
                idx = txt.find('<Xmls>')
                txt = txt[:idx] + SUBMODULE_XML_BLOCK + '\n\n' + txt[idx:]
        with open(sm, 'w', encoding='utf-8') as f:
            f.write(txt)
        print('updated SubModule.xml:', sm)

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
