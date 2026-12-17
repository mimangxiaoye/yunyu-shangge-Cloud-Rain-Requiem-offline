import os, re

root = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
base_mods = ['Native','SandBoxCore','SandBox','StoryMode','CustomBattle','BirthAndDeath']
vanilla = set()
for m in base_mods:
    md = os.path.join(root, m)
    for dp, dn, fns in os.walk(md):
        for fn in fns:
            if not fn.lower().endswith('.xml'): continue
            fp = os.path.join(dp, fn)
            if 'items' not in fp.lower() and 'weapon' not in fn.lower(): continue
            t = open(fp,'rb').read().decode('utf-8-sig','ignore')
            if '<Items' not in t and '<Item ' not in t and '<CraftedItem' not in t:
                continue
            for mm in re.finditer(r'<(?:Item|CraftedItem|Horse|Weapon|Piece)[^>]*\bid="([^"]+)"', t):
                vanilla.add(mm.group(1).lower())
            for mm in re.finditer(r'\bid="([^"]+)"[^>]*', t):
                pass
print('vanilla items:', len(vanilla))
# also scan all ModuleData xml for Item definitions (to include CE custom items etc)
for dp, dn, fns in os.walk(os.path.join(root,'zCaptivityEvents')):
    for fn in fns:
        if fn.lower().endswith('.xml'):
            t=open(os.path.join(dp,fn),'rb').read().decode('utf-8-sig','ignore')
            for mm in re.finditer(r'<(?:Item|CraftedItem)[^>]*\bid="([^"]+)"', t):
                vanilla.add(mm.group(1).lower())

base = r'D:\wode\extracted\Modules_decrypted'
missing = {}
total_equip = 0
for mod in sorted(os.listdir(base)):
    md = os.path.join(base, mod)
    for dp, dn, fns in os.walk(md):
        for fn in fns:
            if not fn.lower().endswith('.xml'): continue
            fp = os.path.join(dp, fn)
            t = open(fp,'rb').read().decode('utf-8-sig','ignore')
            for mm in re.finditer(r'<equipment\s+[^>]*id="([^"]+)"', t):
                total_equip += 1
                raw = mm.group(1)
                iid = raw
                norm = raw.lower()
                if norm.startswith('item.'): norm = norm[5:]
                if norm not in vanilla:
                    missing.setdefault(raw, set()).add(os.path.relpath(fp, base))
print('total equip entries:', total_equip, 'missing distinct:', len(missing))
for k,v in sorted(missing.items()):
    print(f'  {k}: {sorted(v)}')

# sample vanilla items for mapping
for kw in ['sword','bow','arrow','boot','shoe','armor','helmet','glove','cape','dress','tunic','scarf','shoulder']:
    s=sorted(x for x in vanilla if kw in x and not x.startswith('mp_'))
    print(kw, len(s), s[:20])
