import os, glob, uuid, re, json

SRC_BASE = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验'
MODULE_ROOTS = [
    ('fans', os.path.join(SRC_BASE, 'fans版前置装备包（必装）')),
    ('3in1', os.path.join(SRC_BASE, '三合一V2.0', 'Modules')),
]
GUIDS = re.compile(rb'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}')
summary = []
for label, root in MODULE_ROOTS:
    for mod in sorted(os.listdir(root)):
        mdir = os.path.join(root, mod)
        if not os.path.isdir(mdir):
            continue
        cache = os.path.join(mdir, 'RuntimeDataCache')
        if not os.path.isdir(cache):
            continue
        rdcs = {f[:-4].upper() for f in os.listdir(cache) if f.lower().endswith('.rdc')}
        tpacs = glob.glob(os.path.join(mdir, '**', '*.tpac'), recursive=True)
        tpac_guids = set()
        for t in tpacs:
            b = open(t, 'rb').read(4096)
            # search both string form and 16-byte little-endian GUID after TPAC header
            for m in GUIDS.finditer(b):
                tpac_guids.add(m.group(0).decode().upper())
            for i in range(8, min(len(b) - 15, 64)):
                try:
                    g = str(uuid.UUID(bytes_le=b[i:i+16])).upper()
                    if g in rdcs:
                        tpac_guids.add(g)
                except Exception:
                    pass
        matched = rdcs & tpac_guids
        summary.append({
            'group': label,
            'module': mod,
            'rdc_count': len(rdcs),
            'tpac_count': len(tpacs),
            'matched_rdc_to_tpac_guid': len(matched),
            'unmatched_rdc': sorted(rdcs - tpac_guids)[:3],
        })
for s in summary:
    print(s)
print('total rdc modules:', len(summary), 'all matched:', all(s['matched_rdc_to_tpac_guid'] == s['rdc_count'] for s in summary))
