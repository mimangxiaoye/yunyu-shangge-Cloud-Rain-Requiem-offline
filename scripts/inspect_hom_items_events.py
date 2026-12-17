import os, re, glob

GM = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'

def read_text(p):
    raw = open(p, 'rb').read()
    for enc in ('utf-8-sig', 'gbk', 'utf-16'):
        try:
            return raw.decode(enc)
        except Exception:
            pass
    return raw.decode('latin1', 'ignore')

print('=== ALL ITEMS IN HOM AND CLOUD MODULES ===')
for mod in sorted(os.listdir(GM)):
    if not (mod.startswith('Hom_') or mod.startswith('Cloud-RainRequiem')):
        continue
    root = os.path.join(GM, mod)
    items = []
    for dp, dn, fns in os.walk(root):
        for fn in fns:
            if not fn.endswith('.xml') or 'Languages' in dp:
                continue
            p = os.path.join(dp, fn)
            t = read_text(p)
            if '<Item' not in t:
                continue
            for mm in re.finditer(r'<Item\b.*?</Item>', t, re.S):
                b = mm.group(0)
                idm = re.search(r'\bid\s*=\s*"([^"]+)"', b)
                nm = re.search(r'\bname\s*=\s*"([^"]+)"', b)
                ms = re.search(r'\bmesh\s*=\s*"([^"]+)"', b)
                ty = re.search(r'\bType\s*=\s*"([^"]+)"', b)
                sb = re.search(r'\bsubtype\s*=\s*"([^"]+)"', b)
                if idm and ms:
                    items.append((idm.group(1), nm.group(1) if nm else '', ms.group(1), ty.group(1) if ty else '', sb.group(1) if sb else ''))
    if not items:
        continue
    tpacs = sorted(glob.glob(os.path.join(root, '**', '*.tpac'), recursive=True))
    tp_data = [(os.path.relpath(tp, root), os.path.getsize(tp), open(tp, 'rb').read()) for tp in tpacs]
    print(f'\n--- {mod} ---')
    for idm, name, mesh, typ, sub in items:
        mb = mesh.encode('latin1')
        hits = [(rel, sz) for rel, sz, data in tp_data if mb in data and sz >= 1000]
        print(f'  {idm} | {name} | mesh={mesh} | Type={typ} | subtype={sub} | geo/tpac_hits={hits[:3]}')

print('\n=== EVENTS / XMl REFERENCES TO CLASSIC / OUTFIT / TAILOR ===')
for mod in ['zCENaoxiaoqi', 'zCEDefaults', 'zCENaoxiaoqiSponsor', 'zCEArenaFighterExpansion']:
    root = os.path.join(GM, mod)
    for dp, dn, fns in os.walk(root):
        if 'Events' not in dp:
            continue
        for fn in fns:
            if not fn.endswith('.xml'):
                continue
            p = os.path.join(dp, fn)
            t = read_text(p)
            if any(k in t for k in ['裁缝', '经典', '换装', '服装', 'qinliangyu', 'crr_mys', 'jingdian']):
                lines = t.splitlines()
                for i, l in enumerate(lines, 1):
                    if any(k in l for k in ['裁缝', '经典', '换装', '服装', 'qinliangyu', 'crr_mys', 'jingdian']):
                        print(f'{mod}/{fn}:{i}: {l.strip()[:220]}')
