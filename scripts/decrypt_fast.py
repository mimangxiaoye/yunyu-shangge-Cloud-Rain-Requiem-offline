import os, base64, concurrent.futures, time, collections
root = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord'
src_mods = os.path.join(root, 'Modules')
out_root = r'D:\wode\extracted\Modules_decrypted'
os.makedirs(out_root, exist_ok=True)

TRANS = bytes((c ^ 0x80) for c in range(256))
TRANS_AND = bytes((c & 0x7f) for c in range(256))

enc_dirs = [d for d in os.listdir(src_mods) if d.endswith('-crypt')]
jobs = []
for d in enc_dirs:
    dd = os.path.join(src_mods, d)
    od = os.path.join(out_root, d[:-6])
    for dirpath, dirnames, files in os.walk(dd):
        dirnames[:] = [x for x in dirnames if x != '.vs']
        for fn in files:
            fp = os.path.join(dirpath, fn)
            rel = os.path.relpath(fp, dd)
            dst = os.path.join(od, rel)
            jobs.append((d, fp, dst, rel))

print('total files:', len(jobs))

def process(job):
    d, fp, dst, rel = job
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    b = open(fp, 'rb').read()
    if not b:
        open(dst, 'wb').write(b)
        return (d, 'empty', rel, 0)
    head = b[:4096]
    if all(c >= 0x80 for c in head):
        try:
            raw = b.translate(TRANS)
            cleaned = raw.strip()
            if any(x in cleaned for x in (b'\r', b'\n', b'\t', b' ')):
                cleaned = bytes(c for c in cleaned if c not in b'\r\n\t ')
            pad = (-len(cleaned)) % 4
            dec = base64.b64decode(cleaned + b'='*pad, validate=True)
            open(dst, 'wb').write(dec)
            return (d, 'decoded', rel, len(dec))
        except Exception as e1:
            try:
                raw = b.translate(TRANS_AND)
                cleaned = bytes(c for c in raw if c not in b'\r\n\t ')
                pad = (-len(cleaned)) % 4
                dec = base64.b64decode(cleaned + b'='*pad, validate=True)
                open(dst, 'wb').write(dec)
                return (d, 'decoded_and7f', rel, len(dec))
            except Exception as e2:
                open(dst, 'wb').write(b)
                return (d, 'FAIL:'+str(e1)+' / '+str(e2), rel, len(b))
    else:
        open(dst, 'wb').write(b)
        return (d, 'plain', rel, len(b))

t0 = time.time()
stats = collections.Counter()
fails = []
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
    for i, res in enumerate(ex.map(process, jobs)):
        d, status, rel, sz = res
        stats[(d, status)] += 1
        if status.startswith('FAIL'):
            fails.append(res)
        if (i+1) % 500 == 0:
            print('progress', i+1, '/', len(jobs), f'{time.time()-t0:.1f}s', flush=True)
print('done', len(jobs), 'in', f'{time.time()-t0:.1f}s')
for k, v in sorted(stats.items()):
    print(' ', k, v)
for f in fails[:20]:
    print('  FAIL', f)

magics = collections.Counter()
bad = []
for d, fp, dst, rel in jobs:
    if not os.path.exists(dst): continue
    b = open(dst,'rb').read(16)
    if b[:8] == b'\x89PNG\r\n\x1a\n': k='PNG'
    elif b[:4] == b'OggS': k='OGG'
    elif b[:5] == b'<?xml' or b[:3] == b'\xef\xbb\xbf': k='XML'
    elif b[:4] in (b'Rar!', b'PK\x03\x04'): k='ARCHIVE'
    else:
        k = 'OTHER:' + b[:8].hex()
        bad.append((os.path.relpath(dst, out_root), b[:16].hex(), os.path.getsize(dst)))
    magics[k] += 1
print('magic summary:', dict(magics))
print('non-recognized count:', len(bad))
for x in bad[:30]: print('  ', x)
