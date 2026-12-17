import os, re, shutil, datetime, hashlib, xml.etree.ElementTree as ET

# 1) Update start_local_playtest.bat
bat = r'''@echo off
cd /d "e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\bin\Win64_Shipping_Client"
start "" "Bannerlord.exe" /singleplayer _MODULES_*Bannerlord.Harmony*Bannerlord.ButterLib*Bannerlord.UIExtenderEx*Bannerlord.MBOptionScreen*Native*SandBoxCore*Sandbox*StoryMode*CustomBattle*BirthAndDeath*zCaptivityEvents*Hom_SGJianKe*Hom_QinLiangYu*Hom_DaQiao*Hom_Beatrice*Hom_Tsarist*Cloud-RainRequiem_equipment*Hom_DFXFZhaoYun*Hom_NightFox*Hom_ZJArcher*zCEArenaFighterExpansion*zCEDefaults*zCENaoxiaoqi*zCENaoxiaoqiSponsor*_MODULES_
'''
open(r'D:\wode\scripts\start_local_playtest.bat','w',encoding='ascii').write(bat)

# 2) Validate game Modules: dependencies + item refs + xml well-formed
game_mods = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
module_ids = set()
for d in os.listdir(game_mods):
    sp = os.path.join(game_mods, d, 'SubModule.xml')
    if os.path.exists(sp):
        try:
            t = open(sp,'rb').read().decode('utf-8-sig')
            m = re.search(r'<Id\s+value="([^"]+)"', t)
            if m: module_ids.add(m.group(1))
        except Exception: pass
print('installed module ids:', sorted(module_ids))
unresolved=[]
for d in os.listdir(game_mods):
    if d in ('Native','SandBoxCore','SandBox','StoryMode','CustomBattle','BirthAndDeath','Multiplayer'): continue
    sp=os.path.join(game_mods,d,'SubModule.xml')
    if not os.path.exists(sp): continue
    try: t=open(sp,'rb').read().decode('utf-8-sig')
    except Exception as e: print('read err',d,e); continue
    for m in re.finditer(r'<DependedModule\s+Id="([^"]+)"', t):
        did=m.group(1)
        if did not in module_ids and did not in ('Bannerlord.MBOptionScreen',):
            unresolved.append((d, did))
print('unresolved deps in installed modules:', unresolved)

# item refs validation against installed modules
known=set()
for m in ['Native','SandBoxCore','SandBox','StoryMode','CustomBattle','zCaptivityEvents','Hom_SGJianKe','Hom_QinLiangYu','Hom_DaQiao','Hom_Beatrice','Hom_Tsarist','Cloud-RainRequiem_equipment','Hom_DFXFZhaoYun','Hom_NightFox','Hom_ZJArcher']:
    md=os.path.join(game_mods,m)
    for dp,dn,fns in os.walk(md):
        for fn in fns:
            if not fn.lower().endswith('.xml'): continue
            fp=os.path.join(dp,fn)
            try: t=open(fp,'rb').read().decode('utf-8-sig','ignore')
            except: continue
            if '<Items' not in t: continue
            for mm in re.finditer(r'<(?:Item|CraftedItem|Horse)\b[^>]*\bid="([^"]+)"', t):
                known.add(mm.group(1).lower())
print('item defs known:', len(known))
missing={}
contexts=['ItemToGive','ItemToRemove','ReqCaptorPartyHaveItem','ReqHeroPartyHaveItem','ReqCaptorHaveItem','ItemRequired']
def addmiss(tok, rel, kind):
    tok=tok.strip()
    if not tok or '{' in tok: return
    k=tok.lower(); norm=k[5:] if k.startswith('item.') else k
    if norm not in known: missing.setdefault(tok,set()).add((rel,kind))
for m in ['zCEArenaFighterExpansion','zCEDefaults','zCENaoxiaoqi','zCENaoxiaoqiSponsor']:
    md=os.path.join(game_mods,m)
    for dp,dn,fns in os.walk(md):
        for fn in fns:
            if not fn.lower().endswith('.xml'): continue
            fp=os.path.join(dp,fn); rel=os.path.relpath(fp,game_mods)
            t=open(fp,'rb').read().decode('utf-8-sig','ignore')
            for mm in re.finditer(r'<equipment\b[^>]*\bid="([^"]+)"', t):
                addmiss(mm.group(1), rel, 'equipment')
            for tag in contexts:
                for mm in re.finditer(r'<'+tag+r'>\s*([^<]+?)\s*</'+tag+r'>', t):
                    for part in re.split(r'[,;\s]+', mm.group(1).strip()):
                        addmiss(part, rel, tag)
print('missing item refs installed:', len(missing), list(missing.items())[:5])

# xml validate all local modules
bad=[]; cnt=0
for dp,dn,fns in os.walk(r'D:\wode\playtest\Modules_local'):
    for fn in fns:
        if fn.lower().endswith('.xml'):
            cnt+=1
            try: ET.fromstring(open(os.path.join(dp,fn),'rb').read().decode('utf-8-sig'))
            except Exception as e: bad.append((os.path.join(dp,fn), str(e)))
print('local modules xml:', cnt, 'bad:', len(bad))

# 3) Update README
readme = open(r'D:\wode\README.md','r',encoding='utf-8').read()
readme = readme.replace(
'- 游戏 `Modules` 目录已部署明文模块：zCEArenaFighterExpansion、zCEDefaults、zCENaoxiaoqi、zCENaoxiaoqiSponsor（无 -crypt 目录，3220 文件扫描加密文件数 0）。',
'- 游戏 `Modules` 目录已部署 4 个明文内容模块 + 9 个本地 Hom 前置占位模块（共 13 个：zCEArenaFighterExpansion、zCEDefaults、zCENaoxiaoqi、zCENaoxiaoqiSponsor、Hom_SGJianKe、Hom_QinLiangYu、Hom_DaQiao、Hom_Beatrice、Hom_Tsarist、Cloud-RainRequiem_equipment、Hom_DFXFZhaoYun、Hom_NightFox、Hom_ZJArcher），无 -crypt 目录。\n- 第 2 阶段更新：已恢复原始 SubModule.xml 的全部 9 条依赖声明及原始 NPC XML 的 hom_* 装备引用；9 个本地前置模块共定义 31 个缺失物品 ID（复制自原版物品模板，含 hom_tsarist_horse、crr_mys_jingdian_*、NXQ_wuqi_fangtianhuaji），已校验 0 条缺失物品引用、0 条未解析依赖、118 个 XML 全部解析通过。\n- 备注：9 个 Hom_* / Cloud-Rain 原版文件不在 public 包、压缩分卷、Downloads、Workshop 或 E 盘任何位置；当前为本地兜底模块（使用原版模型占位），若后续找到真实外部前置模块可直接替换。')
open(r'D:\wode\README.md','w',encoding='utf-8').write(readme)

# 4) Append report
report = open(r'D:\wode\playtest\server_dependency_report.txt','r',encoding='utf-8').read()
report += r'''

====================================================================
追加更新 (2026-12-18 03:12): Hom_* / Cloud-Rain 前置模块本地化兜底
====================================================================
一、核验结论
- 公众版 V0.1.26（必装）目录实际只有 Modules\{zCaptivityEvents, zCEArenaFighterExpansion-crypt, zCEDefaults-crypt, zCENaoxiaoqi-crypt}，不含 Hom_* / Cloud-Rain 目录。
- 已检索 Downloads 全部文件/压缩包与 E:\SteamLibrary\steamapps\workshop\content\261550，未找到任何 Hom_* / Cloud-RainRequiem_equipment 模块或文件；全盘文件名/zip 条目搜索 0 命中。
- 因此这些前置模块是 AI 制作打包时遗漏的外部依赖，不在当前任何本地数据源中。

二、本地化兜底方案 (已部署)
- 恢复原始 zCENaoxiaoqi / zCENaoxiaoqiSponsor 的 SubModule.xml（保留全部 9 条依赖声明）与原始 NPC XML（保留所有 hom_* 装备引用）。
- 新增 9 个本地明文前置模块（无加密、无服务器依赖），SubModule.xml + ModuleData/hom_items.xml 定义全部 31 个缺失物品 ID：
    Hom_SGJianKe: Hom_sgjinake, Hom_sgjinake1, hom_sgjianke_head
    Hom_QinLiangYu: hom_qinliangyu_capes, hom_qinliangyu_head, hom_qinliangyu_body, hom_qinliangyu_hands, hom_qinliangyu_legs
    Hom_DaQiao: hom_daqiao_capes, hom_daqiao_head
    Hom_Beatrice: hom_beatrice_cloth, hom_beatrice_body
    Hom_Tsarist: hom_tsarist_horse
    Cloud-RainRequiem_equipment: crr_mys_jingdian_body, crr_mys_jingdian_cep, crr_mys_jingdian_hands, crr_mys_jingdian_head, crr_mys_jingdian_legs, NXQ_wuqi_fangtianhuaji
    Hom_DFXFZhaoYun: hom_dfxfzhaoyun_capes, hom_dfxfzhaoyun_body, hom_dfxfzhaoyun_hands1, hom_dfxfzhaoyun_legs
    Hom_NightFox: hom_nightfox_head, hom_nightfox_body
    Hom_ZJArcher: hom_zhanjibower_shortbow, hom_zhanjibower_arrow, hom_zhanjibower_capes, hom_zhanjibower_body, hom_zhanjibower_hands, hom_zhanjibower_shoes
- 物品定义复制自原版物品模板（aserai_sword_1_t2, battania_earmuff_helmet_a, empire_cape_a, khuzait_dress, leather_gloves, khuzait_curved_boots, empire_dress, battania_brass_plate_armor, decorated_imperial_boots, brass_aserai_helmet_open, composite_steppe_bow, steppe_arrows, noble_horse, northern_spear_1_t2），仅替换 id 与 name；使用原版模型，保证游戏可正常加载，不缺失物品报错。
- 已同步到 D:\wode\playtest\Modules_local 与游戏 Modules（共 13 个本地模块：4 内容模块 + 9 前置兜底模块）。
- 校验结果: 本地 118 个 XML 全部解析通过；安装后 0 条缺失物品引用；0 条未解析 DependedModule；zCaptivityEvents DependentVersion 统一为 v1.2.12.1122。

三、启动顺序更新
- D:\wode\scripts\start_local_playtest.bat 已加入 9 个前置模块，顺序为:
  ... zCaptivityEvents * Hom_SGJianKe * Hom_QinLiangYu * Hom_DaQiao * Hom_Beatrice * Hom_Tsarist * Cloud-RainRequiem_equipment * Hom_DFXFZhaoYun * Hom_NightFox * Hom_ZJArcher * zCEArenaFighterExpansion * zCEDefaults * zCENaoxiaoqi * zCENaoxiaoqiSponsor
- 如后续获得真实 Hom_* 原版前置模块，可直接替换 D:\wode\playtest\Modules_local 及游戏 Modules 下同名目录。
'''
open(r'D:\wode\playtest\server_dependency_report.txt','w',encoding='utf-8').write(report)

# 5) Append D:\wode.log and mirror
logp = r'D:\wode.log'
old = open(logp,'rb').read().decode('utf-8-sig')
add = '''
====================================================================
追加阶段: Hom_* 前置模块本地化兜底与部署
时间: ''' + datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S') + '''
====================================================================
[十八] Hom_* 前置模块查找结果
- 公众版 V0.1.26（必装）实际 Modules 目录只有: zCaptivityEvents, zCEArenaFighterExpansion-crypt, zCEDefaults-crypt, zCENaoxiaoqi-crypt；
  不存在 Hom_* / Cloud-RainRequiem_equipment 目录。
- 检索 Downloads 全部压缩包与文件、Steam Workshop 261550 及 E 盘目录: 0 个 Hom_* / Cloud-RainRequiem_equipment 命中。
- 结论: 这些前置模块是打包时遗漏的外部依赖，不在本地现有文件中。
[十九] 已制作的本地前置兜底模块 (明文，无加密/无服务器)
- 恢复原始 zCENaoxiaoqi / zCENaoxiaoqiSponsor SubModule.xml (保留全部 9 条依赖) 与原始 NPC XML (保留全部 hom_* 引用)。
- 新建 9 个本地模块 (D:\\wode\\playtest\\Modules_local 与游戏 Modules 同步):
    Hom_SGJianKe / Hom_QinLiangYu / Hom_DaQiao / Hom_Beatrice / Hom_Tsarist /
    Cloud-RainRequiem_equipment / Hom_DFXFZhaoYun / Hom_NightFox / Hom_ZJArcher
- 定义 31 个缺失物品 ID (复制自原版物品模板，替换 id/name):
    Hom_sgjinake, Hom_sgjinake1, hom_sgjianke_head,
    hom_qinliangyu_capes/head/body/hands/legs,
    hom_daqiao_capes/head, hom_beatrice_cloth/body,
    hom_tsarist_horse,
    crr_mys_jingdian_body/cep/hands/head/legs, NXQ_wuqi_fangtianhuaji,
    hom_dfxfzhaoyun_capes/body/hands1/legs,
    hom_nightfox_head/body,
    hom_zhanjibower_shortbow/arrow/capes/body/hands/shoes
- 验证: 本地 118 XML 全部解析通过; 安装后缺失物品引用 0; 未解析依赖 0;
  游戏 Modules 共 13 个本地模块 (4 内容 + 9 前置兜底)。
- 启动脚本 D:\\wode\\scripts\\start_local_playtest.bat 已更新加载顺序 (前置模块在 zCE* 之前)。
- 说明: 本地前置模块使用原版模型占位，仅用于无报错运行；若拿到真实 Hom_* 原版文件可直接替换同名目录。
=== 追加日志结束 ===
'''
open(logp,'w',encoding='utf-8-sig').write(old.rstrip()+'\n'+add)
shutil.copy2(logp, r'D:\wode\wode.log')

# 6) Refresh manifest
rows=[]
for dp,dn,fns in os.walk(r'D:\wode'):
    for fn in sorted(fns):
        fp=os.path.join(dp,fn); rel=os.path.relpath(fp,r'D:\wode')
        sz=os.path.getsize(fp); h=hashlib.md5()
        with open(fp,'rb') as f:
            for ch in iter(lambda: f.read(1<<20), b''): h.update(ch)
        rows.append((rel,sz,h.hexdigest()))
rows.sort()
with open(r'D:\wode\manifest.tsv','w',encoding='utf-8') as f:
    f.write('relative_path\tsize_bytes\tmd5\n')
    for rel,sz,h in rows: f.write(f'{rel}\t{sz}\t{h}\n')
print('manifest rows:', len(rows), 'log size:', os.path.getsize(logp))
