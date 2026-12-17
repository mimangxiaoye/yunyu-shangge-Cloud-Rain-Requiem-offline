import os, re, xml.etree.ElementTree as ET, struct, hashlib, datetime

base = r'D:\wode\extracted\Modules_decrypted'
mods = sorted(os.listdir(base))
print('decoded modules:', mods)
summary = []
xml_ok = xml_bad = png_ok = png_bad = ogg_ok = 0
bad_files = []
total_bytes = 0
for m in mods:
    md = os.path.join(base, m)
    files = []
    size = 0
    for dp, dn, fns in os.walk(md):
        for fn in fns:
            fp = os.path.join(dp, fn)
            files.append(fp)
            size += os.path.getsize(fp)
    total_bytes += size
    exts = {}
    for fp in files:
        ext = os.path.splitext(fp)[1].lower()
        exts[ext] = exts.get(ext,0)+1
        b = open(fp,'rb').read()
        if ext == '.xml':
            try:
                # strip BOM
                ET.fromstring(b.decode('utf-8-sig'))
                xml_ok += 1
            except Exception as e:
                xml_bad += 1
                if len(bad_files) < 20: bad_files.append((os.path.relpath(fp, base), 'XML:'+str(e)[:80]))
        elif ext == '.png':
            if b[:8] == b'\x89PNG\r\n\x1a\n' and b[12:16] == b'IHDR':
                png_ok += 1
            else:
                png_bad += 1
                if len(bad_files) < 20: bad_files.append((os.path.relpath(fp, base), 'PNG'))
        elif ext == '.ogg':
            if b[:4] == b'OggS': ogg_ok += 1
    print(f'{m}: {len(files)} files, {size/1024/1024:.1f} MB, exts={exts}')
    summary.append((m, len(files), size, exts))
print(f'TOTAL: {sum(x[1] for x in summary)} files, {total_bytes/1024/1024:.1f} MB')
print(f'XML ok={xml_ok} bad={xml_bad}; PNG ok={png_ok} bad={png_bad}; OGG ok={ogg_ok}')
print('bad samples:', bad_files[:20])

# Scan entire Modules dir for any still-encoded files (all first bytes >= 0x80)
root = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
still = []
for dp, dn, fns in os.walk(root):
    dn[:] = [x for x in dn if x != '.vs']
    for fn in fns:
        if fn.endswith(('.dll','.exe','.pdb','.tpac','.bank','.dds','.bik')): continue
        fp = os.path.join(dp, fn)
        try:
            with open(fp,'rb') as f: head = f.read(64)
        except: continue
        if head and all(c >= 0x80 for c in head):
            still.append(os.path.relpath(fp, root))
print('still-encoded-looking files in Modules:', len(still), still[:10])

# Sample decoded content
fp = os.path.join(base, 'zCEDefaults', 'Events', 'DefaultArenaFighterFemale.xml')
print('sample xml head:', open(fp,'rb').read(220))
fp = os.path.join(base, 'zCEArenaFighterExpansion', 'Images', 'NSFW', 'Arena', 'FightingPit01.png')
b = open(fp,'rb').read(32)
print('sample png head:', b[:8], 'IHDR size:', struct.unpack('>II', b[16:24]))
# Check the OGG files
for dp, dn, fns in os.walk(base):
    for fn in fns:
        if fn.endswith('.ogg'):
            fp = os.path.join(dp, fn)
            print('ogg:', os.path.relpath(fp, base), os.path.getsize(fp), open(fp,'rb').read(16))
