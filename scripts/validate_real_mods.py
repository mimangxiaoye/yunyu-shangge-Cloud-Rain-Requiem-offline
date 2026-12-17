import os, re, xml.etree.ElementTree as ET

game_mods = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
local_root = r'D:\wode\playtest\Modules_local'

# 1) XML validation all modules we manage
bad=[]; cnt=0
for root in [local_root]:
    for dp,dn,fns in os.walk(root):
        for fn in fns:
            if fn.lower().endswith('.xml'):
                cnt+=1
                fp=os.path.join(dp,fn)
                try: ET.fromstring(open(fp,'rb').read().decode('utf-8-sig'))
                except Exception as e: bad.append((os.path.relpath(fp,root), str(e)))
print('local modules xml:', cnt, 'bad:', len(bad), bad[:5])

# 2) module IDs and dep check (including workshop)
ws = r'e:\SteamLibrary\steamapps\workshop\content\261550'
all_ids = set()
for root in [game_mods, ws]:
    if not os.path.exists(root): continue
    for d in os.listdir(root):
        sp=os.path.join(root,d,'SubModule.xml')
        if os.path.exists(sp):
            t=open(sp,'rb').read().decode('utf-8-sig','ignore')
            m=re.search(r'<Id\s+value="([^"]+)"', t)
            if m: all_ids.add(m.group(1))
print('module ids count:', len(all_ids))
# also add bannerlord.harmony etc from workshop ids are already included
unresolved=[]
for d in os.listdir(game_mods):
    sp=os.path.join(game_mods,d,'SubModule.xml')
    if not os.path.exists(sp): continue
    t=open(sp,'rb').read().decode('utf-8-sig','ignore')
    for m in re.finditer(r'<DependedModule\s+Id="([^"]+)"', t):
        did=m.group(1)
        if did not in all_ids and did not in ('Bannerlord.MBOptionScreen',):
            unresolved.append((d,did))
print('unresolved deps:', unresolved)

# 3) item defs and refs
known=set()
for m in os.listdir(game_mods):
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
print('known item defs (game):', len(known))
contexts=['ItemToGive','ItemToRemove','ReqCaptorPartyHaveItem','ReqHeroPartyHaveItem','ReqCaptorHaveItem','ItemRequired']
missing={}
def addmiss(tok, rel, kind):
    tok=tok.strip()
    if not tok or '{' in tok: return
    k=tok.lower(); norm=k[5:] if k.startswith('item.') else k
    if norm not in known: missing.setdefault(tok,set()).add((rel,kind))
for m in ['zCEArenaFighterExpansion','zCEDefaults','zCENaoxiaoqi','zCENaoxiaoqiSponsor','Cloud-RainRequiem_MYS','Cloud-RainRequiem_SHaoEn','Cloud-RainRequiem_YYT','Cloud-RainRequiem_equipment']:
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
print('missing item refs:', len(missing), list(missing.items())[:10])

# 4) encrypted check across all Modules
enc=[]
for dp,dn,fns in os.walk(game_mods):
    dn[:] = [d for d in dn if d not in ('.vs',)]
    for fn in fns:
        if os.path.splitext(fn)[1].lower() not in ('.xml','.tpac'): continue
        fp=os.path.join(dp,fn)
        try: b=open(fp,'rb').read(64)
        except: continue
        if b and all(c>=0x80 for c in b):
            enc.append(os.path.relpath(fp, game_mods))
print('still encrypted files in game Modules:', len(enc), enc[:10])

# 5) tpac asset checks
for mod, kw in [('Cloud-RainRequiem_MYS', b'crr_mys_jingdian_body'), ('Cloud-RainRequiem_SHaoEn', b'crr_shaoen_jingdian_body'), ('Cloud-RainRequiem_YYT', b'crr_yt_jingdian_body')]:
    tp = os.path.join(game_mods, mod, 'AssetPackages', 'pack0.tpac')
    print(f'--- {mod} pack0.tpac size={os.path.getsize(tp)} ---')
    found=0; other=set()
    with open(tp,'rb') as f:
        data=f.read()
    print('  has', kw.decode(), kw in data, 'head:', data[:8].hex())
    for m in re.finditer(rb'crr_[a-z0-9_]+', data):
        other.add(m.group().decode())
    print('  crr_* names count:', len(other), 'sample:', sorted(other)[:8])
    # free big data
    del data

# 6) list game modules and local modules
print('\ngame Modules:', sorted(os.listdir(game_mods)))
print('local Modules:', sorted(os.listdir(local_root)))
