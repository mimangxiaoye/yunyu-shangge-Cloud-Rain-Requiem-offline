import os, shutil, re, xml.etree.ElementTree as ET, json

dec_root = r'D:\wode\extracted\Modules_decrypted'
out_root = r'D:\wode\playtest\Modules_local'
if os.path.exists(out_root):
    shutil.rmtree(out_root)
os.makedirs(out_root, exist_ok=True)

mods = ['zCEArenaFighterExpansion', 'zCEDefaults', 'zCENaoxiaoqi', 'zCENaoxiaoqiSponsor']
for m in mods:
    shutil.copytree(os.path.join(dec_root, m), os.path.join(out_root, m))
print('copied modules:', mods)

# 1) Patch SubModule.xml: remove missing DependedModule, fix dependent version on zCaptivityEvents
missing_deps = {
    'zCENaoxiaoqi': ['Hom_SGJianKe','Hom_QinLiangYu','Hom_DaQiao','Hom_Beatrice','Hom_Tsarist','Cloud-RainRequiem_equipment'],
    'zCENaoxiaoqiSponsor': ['Hom_DFXFZhaoYun','Hom_NightFox','Hom_ZJArcher'],
}
for m in mods:
    sp = os.path.join(out_root, m, 'SubModule.xml')
    t = open(sp, 'r', encoding='utf-8-sig').read()
    removed = []
    for dep in missing_deps.get(m, []):
        pat = re.compile(r'\s*<DependedModule\s+[^>]*Id="' + re.escape(dep) + r'"[^>]*/>\s*', re.I)
        new_t, n = pat.subn('\n', t)
        if n:
            removed.append((dep, n))
        t = new_t
    # normalize zCaptivityEvents DependentVersion to actual current mod version
    t = re.sub(r'(<DependedModule\s+Id="zCaptivityEvents")\s+DependentVersion="[^"]*"', r'\1 DependentVersion="v1.2.12.1122"', t)
    # ensure well-formed XML
    ET.fromstring(t)
    open(sp, 'w', encoding='utf-8').write(t)
    print(f'patched {m}/SubModule.xml removed_missing={removed}')

# 2) Replace missing hom_* equipment ids with vanilla items
mapping = {
    'Hom_sgjinake': 'aserai_sword_1_t2',
    'Hom_sgjinake1': 'aserai_sword_1_t2',
    'hom_qinliangyu_capes': 'battania_earmuff_helmet_a',
    'hom_qinliangyu_head': 'empire_cape_a',
    'hom_qinliangyu_body': 'khuzait_dress',
    'hom_qinliangyu_hands': 'leather_gloves',
    'hom_qinliangyu_legs': 'khuzait_curved_boots',
    'hom_daqiao_capes': 'battania_earmuff_helmet_a',
    'hom_daqiao_head': 'empire_cape_a',
    'hom_beatrice_cloth': 'empire_dress',
    'hom_beatrice_body': 'khuzait_dress',
    'hom_zhanjibower_shortbow': 'composite_steppe_bow',
    'hom_zhanjibower_arrow': 'steppe_arrows',
    'hom_zhanjibower_capes': 'battania_earmuff_helmet_a',
    'hom_nightfox_head': 'empire_cape_a',
    'hom_zhanjibower_body': 'khuzait_dress',
    'hom_zhanjibower_hands': 'leather_gloves',
    'hom_zhanjibower_shoes': 'khuzait_curved_boots',
    'hom_nightfox_body': 'khuzait_dress',
    'hom_dfxfzhaoyun_capes': 'brass_aserai_helmet_open',
    'hom_sgjianke_head': 'empire_cape_a',
    'hom_dfxfzhaoyun_body': 'battania_brass_plate_armor',
    'hom_dfxfzhaoyun_hands1': 'leather_gloves',
    'hom_dfxfzhaoyun_legs': 'decorated_imperial_boots',
}
low_map = {k.lower(): v for k,v in mapping.items()}
replace_log = []
for dp, dn, fns in os.walk(out_root):
    for fn in fns:
        if not fn.lower().endswith('.xml'): continue
        fp = os.path.join(dp, fn)
        t = open(fp, 'rb').read().decode('utf-8-sig')
        def repl(m):
            raw = m.group(1)
            key = raw.lower()
            if key in low_map:
                replace_log.append((os.path.relpath(fp, out_root), raw, low_map[key]))
                return 'id="' + low_map[key] + '"'
            return m.group(0)
        t2 = re.sub(r'id="(hom_[^"]+)"', repl, t, flags=re.I)
        if t2 != t:
            open(fp, 'w', encoding='utf-8').write(t2)
print('equipment replacements:', len(replace_log))
for x in replace_log[:40]: print('  ', x)

# 3) Validate all XML files well-formed
bad = []
xml_count = 0
for dp, dn, fns in os.walk(out_root):
    for fn in fns:
        if fn.lower().endswith('.xml'):
            fp = os.path.join(dp, fn)
            xml_count += 1
            try:
                ET.fromstring(open(fp,'rb').read().decode('utf-8-sig'))
            except Exception as e:
                bad.append((os.path.relpath(fp, out_root), str(e)))
print('xml files validated:', xml_count, 'bad:', len(bad), bad[:5])
# write build report
with open(r'D:\wode\playtest\local_modules_build_report.txt','w',encoding='utf-8') as f:
    f.write(f'modules: {mods}\n')
    f.write(f'xml validated: {xml_count}, bad: {len(bad)}\n')
    f.write('removed missing dependencies:\n')
    for m,deps in missing_deps.items(): f.write(f'  {m}: {deps}\n')
    f.write('equipment replacements:\n')
    for rel,a,b in replace_log: f.write(f'  {rel}: {a} -> {b}\n')
print('done')
