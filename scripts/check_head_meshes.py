import os, re, glob

GM = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'

def read_xml(p):
    raw = open(p, 'rb').read()
    try:
        return raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        return raw.decode('gbk', 'ignore')

print('=== HEAD/ACCESSORY ITEM -> MESH -> TPAC CHECK ===')
for mod in sorted(os.listdir(GM)):
    root = os.path.join(GM, mod)
    if not os.path.isdir(root):
        continue
    if not (mod.startswith('Hom_') or mod.startswith('Cloud-RainRequiem')):
        continue
    # read items
    items = []
    for dp, dn, fns in os.walk(root):
        for fn in fns:
            if not fn.endswith('.xml') or 'Languages' in dp:
                continue
            p = os.path.join(dp, fn)
            t = read_xml(p)
            if '<Item' not in t:
                continue
            for mm in re.finditer(r'<Item\b.*?</Item>', t, re.S):
                b = mm.group(0)
                idm = re.search(r'\bid\s*=\s*"([^"]+)"', b)
                nm = re.search(r'\bname\s*=\s*"([^"]+)"', b)
                ms = re.search(r'\bmesh\s*=\s*"([^"]+)"', b)
                ty = re.search(r'\bType\s*=\s*"([^"]+)"', b)
                if idm and ms:
                    items.append((idm.group(1), nm.group(1) if nm else '', ms.group(1), ty.group(1) if ty else '?'))
    if not items:
        continue
    # load all tpac data once
    tpacs = sorted(glob.glob(os.path.join(root, '**', '*.tpac'), recursive=True))
    tp_data = [(os.path.relpath(tp, root), os.path.getsize(tp), open(tp, 'rb').read()) for tp in tpacs]
    rdc_names = set(f[:-4].upper() for f in (os.listdir(os.path.join(root, 'RuntimeDataCache')) if os.path.isdir(os.path.join(root, 'RuntimeDataCache')) else []))
    print(f'\n--- {mod} (items={len(items)}, tpacs={len(tpacs)}) ---')
    for idm, name, mesh, typ in items:
        mb = mesh.encode('latin1')
        hits = [(rel, sz) for rel, sz, data in tp_data if mb in data]
        # only print head-related or missing-mesh items
        if not hits or any(k in name for k in ['头', '头饰', '面具', '妆容', '披风', '经典']):
            print(f'  ITEM {idm} | {name} | mesh={mesh} | Type={typ} | tpac_hits={hits[:4]}')
    # print stub tpacs (size<1000) and whether they have rdc
    print('  small tpac stubs:')
    for rel, sz, data in tp_data:
        if sz < 1000:
            # get first 16 bytes guid from offset 8
            import uuid
            g = str(uuid.UUID(bytes_le=data[8:24])).upper() if len(data) >= 24 else ''
            print(f'    {rel} size={sz} guid={g} has_rdc={g in rdc_names}')
