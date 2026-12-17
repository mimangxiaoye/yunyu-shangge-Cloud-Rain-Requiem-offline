import os, re, base64, shutil, time, hashlib, xml.etree.ElementTree as ET, json

src_base = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验'
fans_pack = os.path.join(src_base, 'fans版前置装备包（必装）')
three_in_one = os.path.join(src_base, '三合一V2.0', 'Modules')
game_mods = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
local_root = r'D:\wode\playtest\Modules_local'
backup_root = r'D:\wode\backup'

TRANS = bytes(c ^ 0x80 for c in range(256))

def copytree_no_cache(src, dst):
    if os.path.exists(dst): shutil.rmtree(dst)
    for dp, dn, fns in os.walk(src):
        dn[:] = [d for d in dn if d != 'RuntimeDataCache']
        rel = os.path.relpath(dp, src)
        outdir = dst if rel == '.' else os.path.join(dst, rel)
        os.makedirs(outdir, exist_ok=True)
        for fn in fns:
            shutil.copy2(os.path.join(dp, fn), os.path.join(outdir, fn))

def normalize_submodule(path, target_ver='v1.2.12'):
    t = open(path, 'rb').read().decode('utf-8-sig')
    # replace any DependentVersion in DependedModule tags with target_ver
    def repl(m):
        tag = m.group(0)
        if 'DependentVersion' in tag:
            return re.sub(r'DependentVersion="[^"]*"', f'DependentVersion="{target_ver}"', tag)
        return tag
    t2 = re.sub(r'<DependedModule\b[^>]*/>', repl, t)
    try:
        ET.fromstring(t2)
    except Exception as e:
        print('  WARN SubModule not well-formed after normalize?', path, e)
    open(path, 'w', encoding='utf-8').write(t2)
    return t != t2

# 0) Backups
print('[0] backups...')
stub_names = ['Hom_Beatrice','Hom_DaQiao','Hom_DFXFZhaoYun','Hom_NightFox','Hom_QinLiangYu','Hom_SGJianKe','Hom_Tsarist','Hom_ZJArcher','Cloud-RainRequiem_equipment']
stub_bak = os.path.join(backup_root, 'stub_modules_backup')
os.makedirs(stub_bak, exist_ok=True)
for name in stub_names:
    for src in [os.path.join(local_root, name), os.path.join(game_mods, name)]:
        if os.path.exists(src):
            dst = os.path.join(stub_bak, name)
            if not os.path.exists(dst):
                copytree_no_cache(src, dst)
                print('  backed up stub:', name, 'from', src)
            break

old_mys_bak = os.path.join(backup_root, 'Cloud-RainRequiem_MYS_经典慕云殇_decoded_old')
if os.path.exists(os.path.join(local_root, 'Cloud-RainRequiem_MYS')) and not os.path.exists(old_mys_bak):
    print('  backing up old decoded MYS (经典慕云殇)...')
    copytree_no_cache(os.path.join(local_root, 'Cloud-RainRequiem_MYS'), old_mys_bak)

# Backup original fans pack & 三合一 source (no RuntimeDataCache)
fans_bak = os.path.join(backup_root, 'fans版前置装备包_原始')
if not os.path.exists(fans_bak):
    print('  backing up fans pack source (no cache)...')
    copytree_no_cache(fans_pack, fans_bak)
t3_bak = os.path.join(backup_root, '三合一V2.0_Modules_原始')
if not os.path.exists(t3_bak):
    print('  backing up 三合一V2.0 Modules source (no cache)...')
    copytree_no_cache(three_in_one, t3_bak)

# 1) Copy real prerequisite modules from fans pack
print('[1] installing real prerequisite modules from fans pack...')
fans_mods = sorted([d for d in os.listdir(fans_pack) if os.path.isdir(os.path.join(fans_pack, d)) and d != 'HFor1.2'])
# include HFor1.2 too
fans_mods = ['HFor1.2'] + fans_mods
for name in fans_mods:
    src = os.path.join(fans_pack, name)
    dst = os.path.join(local_root, name)
    copytree_no_cache(src, dst)
    if name.startswith('Hom_'):
        normalize_submodule(os.path.join(dst, 'SubModule.xml'))
    print('  copied real module:', name, 'files=', sum(len(f) for _,_,f in os.walk(dst)))

# 2) Build 3-in-1 decoded modules
print('[2] decoding 三合一V2.0 modules...')
t0 = time.time()
for src_name in sorted(os.listdir(three_in_one)):
    src_dir = os.path.join(three_in_one, src_name)
    if not os.path.isdir(src_dir): continue
    mod_id = src_name[:-len('-cryptx')] if src_name.endswith('-cryptx') else src_name
    dst_dir = os.path.join(local_root, mod_id)
    if os.path.exists(dst_dir): shutil.rmtree(dst_dir)
    os.makedirs(os.path.join(dst_dir, 'ModuleData'), exist_ok=True)
    os.makedirs(os.path.join(dst_dir, 'AssetPackages'), exist_ok=True)
    os.makedirs(os.path.join(dst_dir, 'Shaders', 'D3D11'), exist_ok=True)

    # SubModule.xml normalized
    shutil.copy2(os.path.join(src_dir, 'SubModule.xml'), os.path.join(dst_dir, 'SubModule.xml'))
    normalize_submodule(os.path.join(dst_dir, 'SubModule.xml'))

    # plain ModuleData files (cloth_bodies.xml, cloth_materials.xml)
    for fn in os.listdir(os.path.join(src_dir, 'ModuleData')):
        fp = os.path.join(src_dir, 'ModuleData', fn)
        if not os.path.isfile(fp): continue
        if fn == 'items.xml': continue
        shutil.copy2(fp, os.path.join(dst_dir, 'ModuleData', fn))

    # decode items.xml
    b = open(os.path.join(src_dir, 'ModuleData', 'items.xml'), 'rb').read()
    raw = bytes(c ^ 0x80 for c in b)
    cleaned = bytes(c for c in raw if c not in b'\r\n\t ')
    dec = base64.b64decode(cleaned + b'=' * ((-len(cleaned)) % 4), validate=True)
    idx = dec.rfind(b'</Items>')
    xml = dec[:idx+8] if idx > 0 else dec
    ET.fromstring(xml.decode('utf-8-sig'))
    open(os.path.join(dst_dir, 'ModuleData', 'items.xml'), 'wb').write(xml)

    # copy plain shaders
    sh_src = os.path.join(src_dir, 'Shaders', 'D3D11')
    if os.path.isdir(sh_src):
        for fn in os.listdir(sh_src):
            fp = os.path.join(sh_src, fn)
            if os.path.isfile(fp):
                shutil.copy2(fp, os.path.join(dst_dir, 'Shaders', 'D3D11', fn))

    # decode pack0.tpac (streaming)
    tp_src = os.path.join(src_dir, 'AssetPackages', 'pack0.tpac')
    tp_dst = os.path.join(dst_dir, 'AssetPackages', 'pack0.tpac')
    rem = b''
    total_out = 0
    h = hashlib.sha256()
    with open(tp_src, 'rb') as f, open(tp_dst, 'wb') as out:
        while True:
            chunk = f.read(1 << 22)
            if not chunk: break
            data = rem + chunk.translate(TRANS)
            cut = len(data) - (len(data) % 4)
            part, rem = data[:cut], data[cut:]
            d = base64.b64decode(part, validate=True)
            out.write(d); h.update(d); total_out += len(d)
        if rem:
            d = base64.b64decode(rem + b'=' * ((-len(rem)) % 4), validate=True)
            out.write(d); h.update(d); total_out += len(d)
    head = open(tp_dst, 'rb').read(8)
    print(f'  module {mod_id}: items={len(xml)} tpac={total_out} ({time.time()-t0:.1f}s) head={head.hex()} sha256={h.hexdigest()[:16]}')
    t0 = time.time()

# 3) install into game Modules
print('[3] installing to game Modules...')
# remove old stub modules and old MYS from game Modules
for name in stub_names + ['Cloud-RainRequiem_MYS']:
    p = os.path.join(game_mods, name)
    if os.path.exists(p):
        shutil.rmtree(p)
        print('  removed old game module:', name)
new_mods = ['HFor1.2','Cloud-RainRequiem_equipment','Cloud-RainRequiem_MYS','Cloud-RainRequiem_SHaoEn','Cloud-RainRequiem_YYT',
            'Hom_Beatrice','Hom_DaQiao','Hom_DFXFZhaoYun','Hom_NightFox','Hom_QinLiangYu','Hom_SGJianKe','Hom_Tsarist','Hom_ZJArcher']
for name in new_mods:
    src = os.path.join(local_root, name)
    dst = os.path.join(game_mods, name)
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src, dst)
    print('  installed game module:', name)
print('BUILD DONE')
