import os, glob, uuid, struct

GM = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
HOM_MODS = [m for m in sorted(os.listdir(GM)) if m.startswith('Hom_')]

def u(b, o):
    return str(uuid.UUID(bytes_le=b[o:o+16])).upper()

# global map asset guid (offset 52) -> (module, file, size, rdc_exists, rdc_name)
global_assets = {}
module_assets = {}
for mod in HOM_MODS:
    root = os.path.join(GM, mod)
    assets = os.path.join(root, 'Assets')
    cache = os.path.join(root, 'RuntimeDataCache')
    rdcs = set(f[:-4].upper() for f in os.listdir(cache)) if os.path.isdir(cache) else set()
    m = {}
    for tp in glob.glob(os.path.join(assets, '**', '*.tpac'), recursive=True):
        b = open(tp, 'rb').read(128)
        if len(b) < 68:
            continue
        file_guid = u(b, 8)
        asset_guid = u(b, 52)
        bn = os.path.basename(tp)
        sz = os.path.getsize(tp)
        has_rdc = file_guid in rdcs
        info = (mod, bn, sz, has_rdc, file_guid)
        m[asset_guid] = info
        global_assets[asset_guid] = info
    module_assets[mod] = m

for mod in HOM_MODS:
    root = os.path.join(GM, mod)
    assets = os.path.join(root, 'Assets')
    amap = module_assets[mod]
    print(f'=== {mod} ===')
    for tp in sorted(glob.glob(os.path.join(assets, '**', '*_mtl.tpac'), recursive=True)):
        b = open(tp, 'rb').read()
        if len(b) > 2000:
            continue
        mtl_name = os.path.basename(tp).replace('_mtl.tpac', '')
        own_file_guid = u(b, 8)
        own_asset_guid = u(b, 52)
        # find GUID+index pairs: scan every position for 16-byte slice matching global_assets or pattern followed by uint32 <= 32
        refs = []
        missing = []
        i = 24
        while i <= len(b) - 20:
            # check if this 16-byte window is a known asset guid and next 4 bytes small int
            g = str(uuid.UUID(bytes_le=b[i:i+16])).upper()
            nxt = struct.unpack_from('<I', b, i+16)[0]
            if g in global_assets and nxt <= 32:
                info = global_assets[g]
                refs.append((info[0], info[1], info[2], info[3], nxt))
                i += 20
                continue
            # heuristic missing guid: next uint32 in 1..32 and current 16 bytes look random and not ascii/zero
            chunk = b[i:i+16]
            if 1 <= nxt <= 32 and len(set(chunk)) >= 8 and b'\x00' not in chunk:
                # require preceding 4 bytes also reasonable? Could be false positive; only accept if at position after another entry or a known marker
                missing.append((g, nxt, i))
                i += 20
                continue
            i += 1
        print(f'  MTL {mtl_name}:')
        print(f'    refs={[(r[1], r[3], r[4]) for r in refs]}')
        if missing:
            print(f'    candidate_missing={missing[:8]}')
