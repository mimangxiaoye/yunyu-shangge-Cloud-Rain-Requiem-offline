import os, re, base64, time
base3 = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\三合一V2.0\Modules'
for d in sorted(os.listdir(base3)):
    md = os.path.join(base3, d)
    ip = os.path.join(md, 'ModuleData', 'items.xml')
    b = open(ip, 'rb').read()
    raw = bytes(c ^ 0x80 for c in b)
    print(f'=== {d} items.xml ===')
    print('enc len:', len(b), 'raw head:', raw[:50])
    cleaned = bytes(c for c in raw if c not in b'\r\n\t ')
    pad = (-len(cleaned)) % 4
    dec = base64.b64decode(cleaned + b'='*pad, validate=True)
    idx = dec.rfind(b'</Items>')
    print('dec len:', len(dec), 'last </Items> at', idx, 'tail after:', dec[idx+8:][:60])
    xml = dec[:idx+8]
    txt = xml.decode('utf-8', 'ignore')
    ids = re.findall(r'id="([^"]+)"', txt)
    names = re.findall(r'name="([^"]+)"', txt)
    print('item ids:', [x for x in ids if not x in ('Armor',)][:40])
    print('names:', names[:20])
    open(os.path.join(r'D:\wode\extracted', f'三合一V2_{d}_items_decoded.xml'), 'wb').write(xml)
    # also print plain cloth_bodies head
    cb = os.path.join(md, 'ModuleData', 'cloth_bodies.xml')
    if os.path.exists(cb):
        print('cloth_bodies.xml len:', os.path.getsize(cb))
    # submodule xml
    sub = open(os.path.join(md, 'SubModule.xml'), 'rb').read().decode('utf-8-sig')
    print('SubModule Id:', re.search(r'<Id value="([^"]+)"', sub).group(1))
