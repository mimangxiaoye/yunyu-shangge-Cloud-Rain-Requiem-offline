import os, re
base = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\fans版前置装备包（必装）'
print('=== module dirs & file counts ===')
for d in sorted(os.listdir(base)):
    p = os.path.join(base, d)
    if os.path.isdir(p):
        cnt = 0; tot = 0; exts = {}
        for dp, dn, fns in os.walk(p):
            for fn in fns:
                fp = os.path.join(dp, fn); cnt += 1; tot += os.path.getsize(fp)
                e = os.path.splitext(fn)[1].lower(); exts[e] = exts.get(e, 0) + 1
        print(f'{d:32s} files={cnt:4d} size={tot/1e6:8.2f}MB exts={exts}')
print()
for d in sorted(os.listdir(base)):
    sp = os.path.join(base, d, 'SubModule.xml')
    if not os.path.exists(sp): continue
    t = open(sp, 'rb').read().decode('utf-8-sig')
    mid = re.search(r'<Id\s+value="([^"]+)"', t)
    deps = re.findall(r'<DependedModule\s+Id="([^"]+)"', t)
    xmls = re.findall(r'<XmlName\s+id="([^"]+)"\s+path="([^"]+)"', t)
    print(f'--- {d} --- Id={mid.group(1) if mid else None}')
    print('  deps:', deps)
    print('  xmls:', xmls)

base3 = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\三合一V2.0\Modules'
print('\n=== 三合一V2.0 ===')
for d in sorted(os.listdir(base3)):
    sp = os.path.join(base3, d, 'SubModule.xml')
    t = open(sp, 'rb').read().decode('utf-8-sig')
    print(f'--- {d} ---')
    print(t)
