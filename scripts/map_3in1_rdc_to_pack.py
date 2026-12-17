import os, re, uuid, struct

GM = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
for mod in ['Cloud-RainRequiem_MYS', 'Cloud-RainRequiem_SHaoEn', 'Cloud-RainRequiem_YYT']:
    root = os.path.join(GM, mod)
    pk = open(os.path.join(root, 'AssetPackages', 'pack0.tpac'), 'rb').read()
    cache = os.path.join(root, 'RuntimeDataCache')
    rdcs = sorted(f for f in os.listdir(cache) if f.endswith('.rdc'))
    print(f'=== {mod}: rdc={len(rdcs)} pack={len(pk)} ===')
    mapped = []
    for fn in rdcs:
        b = open(os.path.join(cache, fn), 'rb').read(64)
        g = b[20:36]  # GUID bytes at offset 20 (little-endian form of UUID at 20)
        # Search occurrences of this GUID in pack0
        occ = []
        i = 0
        while True:
            j = pk.find(g, i)
            if j < 0: break
            occ.append(j); i = j + 1
        # Look for a printable asset name within +/- 200 bytes near first occurrence
        name = '?'
        if occ:
            o = occ[0]
            seg = pk[max(0, o-80):o+220]
            # names are length-prefixed uint32; extract ASCII tokens
            toks = [x.decode('latin1') for x in re.findall(rb'[A-Za-z_][A-Za-z0-9_]{4,}', seg)]
            toks = [t for t in toks if not t.startswith('Modules') and t not in ('BASE','AssetSources','Cloud-RainRequiem_MYS','Cloud-RainRequiem_SHaoEn','Cloud-RainRequiem_YYT')]
            name = toks[:4]
        mapped.append((fn, len(open(os.path.join(cache, fn),'rb').read()), len(occ), name))
    for x in mapped:
        print(' ', x[0], x[1], 'occ=', x[2], 'near=', x[3])
