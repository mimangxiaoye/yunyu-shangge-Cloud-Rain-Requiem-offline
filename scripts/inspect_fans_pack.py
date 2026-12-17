import os, re, subprocess
base = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\fans版前置装备包（必装）'

print('=== Hom_* ModuleData files ===')
for d in sorted(os.listdir(base)):
    if not d.startswith('Hom_'): continue
    mdd = os.path.join(base, d, 'ModuleData')
    if not os.path.isdir(mdd): continue
    files = []
    for dp, dn, fns in os.walk(mdd):
        for fn in fns:
            files.append(os.path.relpath(os.path.join(dp, fn), mdd))
    print(f'--- {d} ---', files)

print('\n=== search HFor/HighHeels/MixAndMatch in XML/text ===')
for dp, dn, fns in os.walk(base):
    dn[:] = [x for x in dn if x != 'RuntimeDataCache']
    for fn in fns:
        fp = os.path.join(dp, fn)
        if os.path.splitext(fn)[1].lower() not in ('.xml', '.txt', '.json'): continue
        try: t = open(fp, 'rb').read().decode('utf-8-sig', 'ignore')
        except Exception: continue
        for kw in ['HFor', 'HighHeels', 'MixAndMatch']:
            if kw.lower() in t.lower():
                print(' ', os.path.relpath(fp, base), kw)

print('\n=== strings in HFor1.2 DLLs ===')
for dll in ['HighHeels.dll', 'MixAndMatchWeaponPack.dll', 'Hom.dll']:
    p = os.path.join(base, 'HFor1.2', 'bin', 'Win64_Shipping_Client', dll)
    r = subprocess.run(['strings.exe', '-n', '6', p], capture_output=True, text=True, errors='ignore')
    hits = [l for l in r.stdout.splitlines() if any(k.lower() in l.lower() for k in ['HighHeels','MixAndMatch','SubModule','Heel','clothing','cloth','Body','Harmony','Hom.dll','Hom_WE'])]
    print(f'--- {dll} ({os.path.getsize(p)} B) ---')
    for h in hits[:25]: print('  ', h[:160])

# Compare Hom.dll in HFor1.2 vs Hom_* modules
for d in ['HFor1.2', 'Hom_ZJArcher', 'Hom_Tsarist', 'Hom_QinLiangYu']:
    p = os.path.join(base, d, 'bin', 'Win64_Shipping_Client', 'Hom.dll')
    r = subprocess.run(['strings.exe', '-n', '6', p], capture_output=True, text=True, errors='ignore')
    hits = [l for l in r.stdout.splitlines() if any(k.lower() in l.lower() for k in ['HFor','1.2','HighHeels','MixAndMatch','Hom_WE','SubModule'])]
    print(f'=== {d} Hom.dll ({os.path.getsize(p)} B) vs-key: {hits[:15]}')

# Check 三合一 modules cloth_bodies vs fans pack
print('\n=== check fans pack items for missing hom_* ids ===')
ids = set()
for dp, dn, fns in os.walk(base):
    dn[:] = [x for x in dn if x != 'RuntimeDataCache']
    for fn in fns:
        if fn.endswith('.xml'):
            fp = os.path.join(dp, fn)
            t = open(fp, 'rb').read().decode('utf-8-sig', 'ignore')
            for m in re.finditer(r'<(?:Item|CraftedItem|Horse)\b[^>]*\bid="([^"]+)"', t):
                ids.add(m.group(1).lower())
print('total item ids in fans pack:', len(ids))
for probe in ['hom_sgjinake','hom_sgjinake1','hom_sgjianke_head','hom_qinliangyu_head','hom_qinliangyu_body','hom_daqiao_head','hom_beatrice_body','hom_tsarist_horse','hom_dfxfzhaoyun_body','hom_nightfox_body','hom_zhanjibower_shortbow','nxq_wuqi_fangtianhuaji']:
    print(' ', probe, probe in ids)
