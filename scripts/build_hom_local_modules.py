import os, re, shutil, xml.etree.ElementTree as ET, json, datetime

game_root = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord'
modules_dir = os.path.join(game_root, 'Modules')
dec_root = r'D:\wode\extracted\Modules_decrypted'
local_root = r'D:\wode\playtest\Modules_local'
vanilla_items_dir = os.path.join(modules_dir, 'SandBoxCore', 'ModuleData', 'items')

# clean local root and recopy original decoded modules
if os.path.exists(local_root):
    shutil.rmtree(local_root)
os.makedirs(local_root, exist_ok=True)
base_mods = ['zCEArenaFighterExpansion', 'zCEDefaults', 'zCENaoxiaoqi', 'zCENaoxiaoqiSponsor']
for m in base_mods:
    shutil.copytree(os.path.join(dec_root, m), os.path.join(local_root, m))
print('restored original decoded modules to local:', base_mods)

# load all vanilla item blocks
def load_item_blocks():
    blocks = {}
    for fn in os.listdir(vanilla_items_dir):
        if not fn.lower().endswith('.xml'): continue
        t = open(os.path.join(vanilla_items_dir, fn), 'rb').read().decode('utf-8-sig')
        # find opening tags <Item ...> or <CraftedItem ...> or <Horse ...>
        for m in re.finditer(r'<(Item|CraftedItem|Horse)\b', t):
            tag = m.group(1)
            start = m.start()
            # find end of opening tag '>'
            oe = t.find('>', m.end())
            if oe < 0: continue
            opening = t[start:oe+1]
            if opening.endswith('/>'):
                block = opening; end = oe+1
            else:
                close = '</' + tag + '>'
                ce = t.find(close, oe)
                if ce < 0: continue
                block = t[start:ce+len(close)]
                end = ce+len(close)
            idm = re.search(r'\bid="([^"]+)"', opening)
            if idm:
                blocks.setdefault(idm.group(1).lower(), block)
    return blocks

vanilla_blocks = load_item_blocks()
print('vanilla item blocks:', len(vanilla_blocks))

# mapping: module -> {target_id_exact: source_vanilla_id}
module_items = {
    'Hom_SGJianKe': {
        'Hom_sgjinake': 'aserai_sword_1_t2',
        'Hom_sgjinake1': 'aserai_sword_1_t2',
        'hom_sgjianke_head': 'empire_cape_a',
    },
    'Hom_QinLiangYu': {
        'hom_qinliangyu_capes': 'battania_earmuff_helmet_a',
        'hom_qinliangyu_head': 'empire_cape_a',
        'hom_qinliangyu_body': 'khuzait_dress',
        'hom_qinliangyu_hands': 'leather_gloves',
        'hom_qinliangyu_legs': 'khuzait_curved_boots',
    },
    'Hom_DaQiao': {
        'hom_daqiao_capes': 'battania_earmuff_helmet_a',
        'hom_daqiao_head': 'empire_cape_a',
    },
    'Hom_Beatrice': {
        'hom_beatrice_cloth': 'empire_dress',
        'hom_beatrice_body': 'khuzait_dress',
    },
    'Hom_Tsarist': {
        'hom_tsarist_horse': 'noble_horse',
    },
    'Cloud-RainRequiem_equipment': {
        'crr_mys_jingdian_body': 'empire_dress',
        'crr_mys_jingdian_cep': 'empire_cape_a',
        'crr_mys_jingdian_hands': 'leather_gloves',
        'crr_mys_jingdian_head': 'battania_earmuff_helmet_a',
        'crr_mys_jingdian_legs': 'khuzait_curved_boots',
        'NXQ_wuqi_fangtianhuaji': 'northern_spear_1_t2',
    },
    'Hom_DFXFZhaoYun': {
        'hom_dfxfzhaoyun_capes': 'brass_aserai_helmet_open',
        'hom_dfxfzhaoyun_body': 'battania_brass_plate_armor',
        'hom_dfxfzhaoyun_hands1': 'leather_gloves',
        'hom_dfxfzhaoyun_legs': 'decorated_imperial_boots',
    },
    'Hom_NightFox': {
        'hom_nightfox_head': 'empire_cape_a',
        'hom_nightfox_body': 'khuzait_dress',
    },
    'Hom_ZJArcher': {
        'hom_zhanjibower_shortbow': 'composite_steppe_bow',
        'hom_zhanjibower_arrow': 'steppe_arrows',
        'hom_zhanjibower_capes': 'battania_earmuff_helmet_a',
        'hom_zhanjibower_body': 'khuzait_dress',
        'hom_zhanjibower_hands': 'leather_gloves',
        'hom_zhanjibower_shoes': 'khuzait_curved_boots',
    },
}

# Validate all source ids exist
missing_src = []
for mod, items in module_items.items():
    for tgt, src in items.items():
        if src.lower() not in vanilla_blocks:
            missing_src.append((mod, tgt, src))
print('missing vanilla source blocks:', missing_src)

def clone_block(src_id, target_id):
    block = vanilla_blocks[src_id.lower()]
    # replace id in opening tag only
    m = re.match(r'^(<(?:Item|CraftedItem|Horse)\b[^>]*?)(\bid=")' + re.escape(src_id) + r'(")', block, flags=re.I)
    if not m:
        # find opening tag
        oe = block.find('>')+1
        opening = block[:oe]
        m2 = re.search(r'\bid="' + re.escape(src_id) + r'"', opening)
        if not m2:
            raise RuntimeError(f'id attr not found in block {src_id}')
        opening = opening[:m2.start()] + f'id="{target_id}"' + opening[m2.end():]
        # replace name
        if re.search(r'\bname="[^"]*"', opening):
            opening = re.sub(r'\bname="[^"]*"', f'name="{{={target_id}}}{target_id}"', opening, count=1)
        return opening + block[oe:]
    opening_end = block.find('>')+1
    opening = block[:opening_end]
    opening = re.sub(r'\bid="' + re.escape(src_id) + r'"', f'id="{target_id}"', opening, count=1, flags=re.I)
    if re.search(r'\bname="[^"]*"', opening):
        opening = re.sub(r'\bname="[^"]*"', f'name="{{={target_id}}}{target_id}"', opening, count=1)
    return opening + block[opening_end:]

def make_submodule_xml(name, has_items):
    xmls = ''
    if has_items:
        xmls = f'''
  <Xmls>
    <XmlNode>
      <XmlName id="Items" path="hom_items" />
      <IncludedGameTypes>
        <GameType value="Campaign" />
        <GameType value="CampaignStoryMode" />
        <GameType value="CustomGame" />
      </IncludedGameTypes>
    </XmlNode>
  </Xmls>'''
    return f'''<?xml version="1.0" encoding="utf-8"?>
<Module>
  <Name value="{name}" />
  <Id value="{name}" />
  <Version value="v1.2.8.1110" />
  <SingleplayerModule value="true" />
  <MultiplayerModule value="false" />
  <DependedModules>
    <DependedModule Id="Native" />
    <DependedModule Id="SandBoxCore" />
    <DependedModule Id="Sandbox" />
    <DependedModule Id="CustomBattle" />
    <DependedModule Id="StoryMode" />
  </DependedModules>
  <SubModules />
  {xmls}
</Module>
'''

for mod, items in module_items.items():
    md = os.path.join(local_root, mod)
    os.makedirs(os.path.join(md, 'ModuleData'), exist_ok=True)
    subxml = make_submodule_xml(mod, bool(items))
    ET.fromstring(subxml)
    open(os.path.join(md, 'SubModule.xml'), 'w', encoding='utf-8').write(subxml)
    if items:
        parts = ['<?xml version="1.0" encoding="utf-8"?>', '<Items>']
        for tgt, src in items.items():
            parts.append('  <!-- ' + mod + ': ' + tgt + ' (cloned from vanilla ' + src + ') -->')
            blk = clone_block(src, tgt)
            # indent block lines by 2 spaces
            for line in blk.splitlines():
                parts.append('  ' + line)
        parts.append('</Items>')
        content = '\n'.join(parts) + '\n'
        ET.fromstring(content)
        open(os.path.join(md, 'ModuleData', 'hom_items.xml'), 'w', encoding='utf-8').write(content)
    print('created local module', mod, 'items:', len(items))

# Validate all XML in local_root
bad = []
xml_count = 0
for dp, dn, fns in os.walk(local_root):
    for fn in fns:
        if fn.lower().endswith('.xml'):
            fp = os.path.join(dp, fn)
            xml_count += 1
            try:
                ET.fromstring(open(fp,'rb').read().decode('utf-8-sig'))
            except Exception as e:
                bad.append((os.path.relpath(fp, local_root), str(e)))
print('local XML validated:', xml_count, 'bad:', len(bad), bad[:5])

# Validate all item references in local_root against vanilla blocks + generated items
known = {k for k in vanilla_blocks}
for mod, items in module_items.items():
    for tgt in items:
        known.add(tgt.lower())
missing = {}
item_contexts = ['ItemToGive','ItemToRemove','ReqCaptorPartyHaveItem','ReqHeroPartyHaveItem','ReqCaptorHaveItem','ItemRequired']
def add_miss(tok, rel, kind):
    tok = tok.strip()
    if not tok or '{' in tok: return
    key = tok.lower()
    norm = key[5:] if key.startswith('item.') else key
    if norm not in known:
        missing.setdefault(tok, set()).add((rel, kind))
for dp, dn, fns in os.walk(local_root):
    for fn in fns:
        if not fn.lower().endswith('.xml'): continue
        fp = os.path.join(dp, fn); rel = os.path.relpath(fp, local_root)
        t = open(fp,'rb').read().decode('utf-8-sig','ignore')
        for m in re.finditer(r'<equipment\b[^>]*\bid="([^"]+)"', t):
            add_miss(m.group(1), rel, 'equipment')
        for tag in item_contexts:
            for m in re.finditer(r'<'+tag+r'>\s*([^<]+?)\s*</'+tag+r'>', t):
                val = m.group(1).strip()
                for part in re.split(r'[,;\s]+', val):
                    add_miss(part, rel, tag)
print('missing item refs after local modules:', len(missing))
for k,v in sorted(missing.items()):
    print('  MISSING', k, list(v)[:3])

# Validate all DependedModule IDs across all installed/local modules
all_mod_ids = set()
for root in [modules_dir, local_root]:
    if root == modules_dir:
        for d in os.listdir(root):
            sp = os.path.join(root, d, 'SubModule.xml')
            if os.path.exists(sp):
                try:
                    t = open(sp,'rb').read().decode('utf-8-sig')
                    m = re.search(r'<Id\s+value="([^"]+)"', t)
                    if m: all_mod_ids.add(m.group(1))
                except: pass
    else:
        for d in os.listdir(root):
            sp = os.path.join(root, d, 'SubModule.xml')
            if os.path.exists(sp):
                t = open(sp,'rb').read().decode('utf-8-sig')
                m = re.search(r'<Id\s+value="([^"]+)"', t)
                if m: all_mod_ids.add(m.group(1))
print('known module ids:', sorted(all_mod_ids))
dep_missing = []
for dp, dn, fns in os.walk(local_root):
    for fn in fns:
        if fn == 'SubModule.xml':
            fp=os.path.join(dp,fn)
            t=open(fp,'rb').read().decode('utf-8-sig')
            for m in re.finditer(r'<DependedModule\s+Id="([^"]+)"', t):
                did = m.group(1)
                if did not in all_mod_ids:
                    dep_missing.append((os.path.relpath(fp,local_root), did))
print('unresolved DependedModule IDs:', len(dep_missing), dep_missing[:20])

# Save build report
with open(r'D:\wode\playtest\local_modules_build_report_v2.txt','w',encoding='utf-8') as f:
    f.write(f'built: {datetime.datetime.now()}\n')
    f.write(f'base original modules restored: {base_mods}\n')
    f.write(f'local fallback modules added: {list(module_items.keys())}\n')
    f.write(f'generated item defs: {sum(len(v) for v in module_items.values())}\n')
    for mod, items in module_items.items():
        f.write(f'  {mod}: {list(items.keys())}\n')
    f.write(f'xml validated: {xml_count}, bad: {len(bad)}\n')
    f.write(f'missing item refs: {len(missing)}\n')
    f.write(f'unresolved deps: {len(dep_missing)}\n')
print('done')
