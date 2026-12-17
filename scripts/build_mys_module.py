import os, re, shutil, base64, xml.etree.ElementTree as ET, datetime

p = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\经典慕云殇'
src_mod = os.path.join(p, 'Modules', 'Cloud-RainRequiem_MYS-cryptx')
local_root = r'D:\wode\playtest\Modules_local'
dst_mod = os.path.join(local_root, 'Cloud-RainRequiem_MYS')

os.makedirs(os.path.join(dst_mod, 'ModuleData'), exist_ok=True)
os.makedirs(os.path.join(dst_mod, 'Shaders', 'D3D11'), exist_ok=True)
os.makedirs(os.path.join(dst_mod, 'AssetPackages'), exist_ok=True)

# 1) SubModule.xml: normalize dependency versions to v1.2.12
sub = open(os.path.join(src_mod, 'SubModule.xml'), 'rb').read().decode('utf-8-sig')
sub = re.sub(r'(<DependedModule\s+Id="(?:Native|SandBoxCore|Sandbox|CustomBattle|StoryMode)")[^>]*/>',
             r'\1 DependentVersion="v1.2.12" />', sub)
# fix stray leading spaces inside value for Sandbox? regex above handles whole tag
ET.fromstring(sub)
open(os.path.join(dst_mod, 'SubModule.xml'), 'w', encoding='utf-8').write(sub)
print('SubModule.xml written; content:')
print(sub)

# 2) items.xml decode (strip watermark after </Items>)
b = open(os.path.join(src_mod, 'ModuleData', 'items.xml'), 'rb').read()
raw = bytes(c ^ 0x80 for c in b)
cleaned = bytes(c for c in raw if c not in b'\r\n\t ')
pad = (-len(cleaned)) % 4
dec = base64.b64decode(cleaned + b'='*pad, validate=True)
idx = dec.rfind(b'</Items>')
assert idx > 0, 'closing Items tag not found'
xml_bytes = dec[:idx+8]
ET.fromstring(xml_bytes.decode('utf-8-sig'))
open(os.path.join(dst_mod, 'ModuleData', 'items.xml'), 'wb').write(xml_bytes)
print('items.xml decoded:', len(xml_bytes), 'bytes; trailing watermark stripped:', dec[idx+8:])

# 3) Shaders copy plain
for rel in ['Shaders/D3D11/compressed_shader_cache.sack', 'Shaders/D3D11/shader_mapping.bin']:
    src = os.path.join(src_mod, rel)
    dst = os.path.join(dst_mod, rel)
    shutil.copy2(src, dst)
    print('copied plain shader file:', rel, os.path.getsize(dst))

# 4) pack0.tpac already decoded earlier to dst_mod/AssetPackages/pack0.tpac; verify
tp = os.path.join(dst_mod, 'AssetPackages', 'pack0.tpac')
if os.path.exists(tp) and os.path.getsize(tp) == 318174907:
    head = open(tp,'rb').read(16)
    print('pack0.tpac verified:', os.path.getsize(tp), head[:8])
else:
    raise SystemExit('pack0.tpac missing or wrong size: ' + str(os.path.getsize(tp) if os.path.exists(tp) else None))

# 5) Deduplicate Cloud-RainRequiem_equipment fallback: remove items now provided by real module
real_ids = set(re.findall(r'id="([^"]+)"', xml_bytes.decode('utf-8-sig')))
print('real module item ids:', sorted(real_ids))
fb_dir = os.path.join(local_root, 'Cloud-RainRequiem_equipment')
fb_xml = os.path.join(fb_dir, 'ModuleData', 'hom_items.xml')
fb_text = open(fb_xml,'rb').read().decode('utf-8-sig')
# remove commented/Item blocks whose id is in real_ids
blocks = []
# split into item blocks by comments
pattern = re.compile(r'\s*<!--[^\n]*-->\s*<(Item|CraftedItem|Horse)\b.*?</\1>', re.S)
def remove_dup(text):
    out = []
    last = 0
    for m in pattern.finditer(text):
        block = m.group(0)
        idm = re.search(r'\bid="([^"]+)"', block)
        if idm and idm.group(1) in real_ids:
            out.append(text[last:m.start()])
            last = m.end()
    out.append(text[last:])
    return ''.join(out)
new_fb = remove_dup(fb_text)
if new_fb != fb_text:
    ET.fromstring(new_fb)
    open(fb_xml,'w',encoding='utf-8').write(new_fb)
    print('deduplicated Cloud-RainRequiem_equipment; remaining ids:', re.findall(r'id="([^"]+)"', new_fb))
else:
    print('no duplicates removed from fallback (check)')

# 6) Install to game Modules
game_mods = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
def copytree_clean(src, dst):
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src, dst)
copytree_clean(dst_mod, os.path.join(game_mods, 'Cloud-RainRequiem_MYS'))
copytree_clean(fb_dir, os.path.join(game_mods, 'Cloud-RainRequiem_equipment'))
print('installed Cloud-RainRequiem_MYS and updated Cloud-RainRequiem_equipment in game Modules')

# 7) Save decoded items to D:\wode\extracted
open(r'D:\wode\extracted\MYS_items_clean.xml','wb').write(xml_bytes)

# 8) Save doc text
doc_txt = '''将下载好的所有文件复制到游戏根目录，并选择覆盖（steam版通常目录为X:\\SteamLibrary\\steamapps\\common\\Mount & Blade II Bannerlord）

打开云雨殇歌激活程序，将激活码完整复制，并通过Fansky站内信发送给我，并注明您想要激活的MOD名称。例如：经典版慕云殇 XXXXXXXXXXXXXX

收到激活码后，将其填入图中位置并点击激活，成功后会弹出提示

保持激活程序运行，并运行游戏即可，后续运行游戏时请务必保持激活程序为打开状态，否则装备将失效，断网情况下也可以使用。

欢迎加入我的Discord获取剧情预告
https://discord.gg/qwwnz8SDbj

常见问题
不显示激活码
没有将所有文件覆盖

激活成功，并且保持激活程序运行，但依然不显示装备
将windows用户名改为英文，具体方法请查询视频网站教程

显示激活失败
请仔细核查激活码，采用复制粘贴的方式，并检查是否有遗漏或有空格等情况
'''
open(r'D:\wode\extracted\MYS_install_notes.txt','w',encoding='utf-8').write(doc_txt)
print('saved decoded items and install notes to D:\\wode\\extracted')
