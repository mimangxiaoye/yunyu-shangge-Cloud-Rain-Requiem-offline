import os, glob, uuid, re, struct

GM = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
HOM_MODS = [m for m in sorted(os.listdir(GM)) if m.startswith('Hom_')]

def get_uuid(b, off):
    try:
        return str(uuid.UUID(bytes_le=b[off:off+16])).upper()
    except Exception:
        return None

for mod in HOM_MODS:
    root = os.path.join(GM, mod)
    assets = os.path.join(root, 'Assets')
    tpacs = sorted(glob.glob(os.path.join(assets, '**', '*.tpac'), recursive=True))
    guid2file = {}
    file2guid = {}
    for tp in tpacs:
        b = open(tp, 'rb').read(64)
        g = get_uuid(b, 8)
        if g:
            guid2file[g] = os.path.basename(tp)
            file2guid[os.path.basename(tp)] = g
    print(f'=== {mod} (tpacs={len(tpacs)}, unique_guids={len(guid2file)}) ===')
    # parse each mtl: extract uuids from offset 24 onward (skip own guid)
    for tp in sorted(glob.glob(os.path.join(assets, '**', '*_mtl.tpac'), recursive=True)):
        b = open(tp, 'rb').read()
        if len(b) > 2000:
            continue
        own = get_uuid(b, 8)
        uuids = []
        for i in range(24, len(b) - 15):
            g = str(uuid.UUID(bytes_le=b[i:i+16])).upper()
            # only add if looks like guid (not all zero / all ff)
            if g != '00000000-0000-0000-0000-000000000000' and g != 'FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF':
                # avoid duplicate overlapping
                if not any(g == x[1] for x in uuids):
                    uuids.append((i, g))
        # filter to those found in guid2file or likely referenced guids: the material has repeated GUIDs (same guid for 2 entries) in some mtl
        # Let's print all unique guids and whether found
        resolved = []
        missing = []
        for i, g in uuids:
            # heuristic: only consider guids that appear in file's guid list; overlapping scans produce many random slices, so instead parse aligned uuid occurrences from known pattern
            pass
        # Better: find UUIDs that are exactly present in guid2file (existing assets) by scanning bytes
        found_existing = []
        for g, fn in guid2file.items():
            if uuid.UUID(g).bytes_le in b[24:]:
                found_existing.append(fn)
        # find candidate uuid-looking sequences: use regex on known text? Instead list all tpac files by prefix and guess missing counterparts
        print(f'  MTL {os.path.basename(tp)} size={len(b)} own={own} resolved_assets={found_existing}')
    # For each real texture/geo tpac, print guid mapping
    print('  GUID map (non-stub >1000B or mtl):')
    for fn, g in sorted(file2guid.items()):
        sz = os.path.getsize(os.path.join(assets, fn)) if False else None
    # Compute which materials use which textures by checking presence of texture GUID bytes in mtl
    tex_by_stem = {}
    for tp in tpacs:
        bn = os.path.basename(tp)
        if '_tex.tpac' in bn:
            g = file2guid.get(bn)
            tex_by_stem[bn.replace('_tex.tpac','')] = g
    # For each mtl, list all uuids found in file that are in any module's guid map? just in this module
    for tp in sorted(glob.glob(os.path.join(assets, '**', '*_mtl.tpac'), recursive=True)):
        b = open(tp, 'rb').read()
        if len(b) > 2000: continue
        refs = [fn for g, fn in guid2file.items() if g != get_uuid(b,8) and uuid.UUID(g).bytes_le in b[24:]]
        # also list all candidate 16-byte aligned blocks? skip
        # determine likely missing texture names: material name + _d/_n/_s not in tex_by_stem
        mtl_name = os.path.basename(tp).replace('_mtl.tpac','')
        expected = [mtl_name+'_d_tex.tpac', mtl_name+'_n_tex.tpac', mtl_name+'_s_tex.tpac', mtl_name+'_tex.tpac']
        print(f'    {os.path.basename(tp):40s} refs={refs} expected_tex_exists={[e for e in expected if e in file2guid]}')
    print()
