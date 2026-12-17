import os, re, glob

GM = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'

print('=== ALL ITEMS WITH 头饰/云雨殇歌/经典/慕云殇/韶恩/雨棠 ===')
for mod in ['Cloud-RainRequiem_MYS', 'Cloud-RainRequiem_SHaoEn', 'Cloud-RainRequiem_YYT',
            'Cloud-RainRequiem_equipment', 'Hom_SGJianKe', 'Hom_QinLiangYu', 'Hom_DaQiao',
            'Hom_Beatrice', 'Hom_Tsarist', 'Hom_DFXFZhaoYun', 'Hom_NightFox', 'Hom_ZJArcher']:
    root = os.path.join(GM, mod)
    if not os.path.isdir(root):
        continue
    for dp, dn, fns in os.walk(root):
        for fn in fns:
            if not fn.endswith('.xml'):
                continue
            p = os.path.join(dp, fn)
            raw = open(p, 'rb').read()
            # decode gbk or utf-8
            try:
                t = raw.decode('utf-8-sig')
            except UnicodeDecodeError:
                t = raw.decode('gbk', 'ignore')
            if '<Item ' not in t and '<Item\t' not in t and '<Item>' not in t:
                continue
            for mm in re.finditer(r'<Item\b.*?</Item>', t, re.S):
                b = mm.group(0)
                idm = re.search(r'\bid\s*=\s*"([^"]+)"', b)
                nm = re.search(r'\bname\s*=\s*"([^"]+)"', b)
                ms = re.search(r'\bmesh\s*=\s*"([^"]+)"', b)
                ty = re.search(r'\bType\s*=\s*"([^"]+)"', b)
                sb = re.search(r'\bsubtype\s*=\s*"([^"]+)"', b)
                name = nm.group(1) if nm else ''
                if any(k in name for k in ['头饰', '经典', '云雨', '慕云殇', '韶恩', '雨棠', '面具']):
                    print(f'{mod} | {idm.group(1) if idm else "?"} | {name} | mesh={ms.group(1) if ms else "?"} | Type={ty.group(1) if ty else "?"} | subtype={sb.group(1) if sb else "?"}')

print('\n=== ALL TPAC/RDC ASSET NAMES FOR HOM MODULES (matching head/hair/etc) ===')
for mod in sorted(os.listdir(GM)):
    if not mod.startswith('Hom_'):
        continue
    root = os.path.join(GM, mod)
    assets = os.path.join(root, 'Assets')
    if not os.path.isdir(assets):
        continue
    print('---', mod, '---')
    for tp in sorted(glob.glob(os.path.join(assets, '**', '*.tpac'), recursive=True)):
        sz = os.path.getsize(tp)
        b = open(tp, 'rb').read(4096)
        # mesh-like strings
        names = sorted(set(x.decode('latin1') for x in re.findall(rb'[A-Za-z0-9_]{5,}', b)))
        if sz < 200:
            pass
        if any(k in os.path.basename(tp).lower() for k in ['head', 'hair', 'mask', 'geo']):
            print(f'  {os.path.relpath(tp, root)} size={sz} names={names[:12]}')
