import os, re, xml.etree.ElementTree as ET

GAME_MODS = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
mods = ['zCENaoxiaoqi', 'zCENaoxiaoqiSponsor', 'zCEDefaults', 'zCEArenaFighterExpansion', 'zCaptivityEvents']
img_index = {}
all_files = {}
for m in mods:
    root = os.path.join(GAME_MODS, m)
    for dp, dn, fns in os.walk(root):
        for fn in fns:
            full = os.path.join(dp, fn)
            all_files.setdefault(m, []).append(full)
            if fn.lower().endswith(('.png','.jpg','.jpeg','.gif','.bmp','.webp')):
                stem = os.path.splitext(fn)[0].lower()
                img_index.setdefault(stem, []).append(full)

missing_ctx = []
for m in mods:
    root = os.path.join(GAME_MODS, m)
    ev_dir = os.path.join(root, 'Events')
    if not os.path.isdir(ev_dir): continue
    for fn in sorted(os.listdir(ev_dir)):
        if not fn.endswith('.xml'): continue
        txt = open(os.path.join(ev_dir, fn), 'rb').read().decode('utf-8-sig', 'ignore')
        # find animation blocks and their spans
        spans = [(mm.start(), mm.end()) for mm in re.finditer(r'<BackgroundAnimation>.*?</BackgroundAnimation>', txt, re.S)]
        for mm in re.finditer(r'<BackgroundName>([^<]+)</BackgroundName>', txt):
            n = mm.group(1).strip()
            if n.lower() in img_index: continue
            in_anim = any(a <= mm.start() < b for a, b in spans)
            # search in own module + all mods for any file whose name starts with n (case-insensitive) or contains
            candidates = [f for f in all_files.get(m, []) if n.lower() in os.path.basename(f).lower()][:5]
            missing_ctx.append((m, fn, n, 'ANIM' if in_anim else 'BG', candidates))
for x in missing_ctx:
    print(x)
print('total missing:', len(missing_ctx), 'in anim:', sum(1 for x in missing_ctx if x[3]=='ANIM'))
