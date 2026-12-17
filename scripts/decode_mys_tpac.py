import os, base64, time, hashlib, re
p = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\经典慕云殇'
src_tpac = os.path.join(p, 'Modules', 'Cloud-RainRequiem_MYS-cryptx', 'AssetPackages', 'pack0.tpac')
out_dir = r'D:\wode\playtest\Modules_local\Cloud-RainRequiem_MYS'
os.makedirs(os.path.join(out_dir, 'AssetPackages'), exist_ok=True)
dst_tpac = os.path.join(out_dir, 'AssetPackages', 'pack0.tpac')

TRANS = bytes(c ^ 0x80 for c in range(256))
t0 = time.time()
# scan for any byte < 0x80 / whitespace
size = os.path.getsize(src_tpac)
low = 0; ws = 0
with open(src_tpac, 'rb') as f:
    while True:
        chunk = f.read(1 << 22)
        if not chunk: break
        for c in (b'\r', b'\n', b'\t', b' '):
            ws += chunk.count(c)
        # count bytes < 0x80 using translate? quick sum
        low += sum(1 for x in chunk if x < 0x80)
print('tpac size:', size, 'ws:', ws, 'low(<0x80):', low, f'scan {time.time()-t0:.1f}s')

if ws == 0 and low == 0:
    h = hashlib.sha256()
    h_in = hashlib.sha256()
    rem = b''
    out = open(dst_tpac, 'wb')
    total_out = 0
    with open(src_tpac, 'rb') as f:
        while True:
            chunk = f.read(1 << 22)
            if not chunk: break
            h_in.update(chunk)
            data = chunk.translate(TRANS)
            data = rem + data
            cut = len(data) - (len(data) % 4)
            part, rem = data[:cut], data[cut:]
            dec = base64.b64decode(part, validate=True)
            out.write(dec)
            h.update(dec)
            total_out += len(dec)
    if rem:
        dec = base64.b64decode(rem + b'='*((-len(rem))%4), validate=True)
        out.write(dec); h.update(dec); total_out += len(dec)
    out.close()
    print('decoded tpac:', total_out, 'bytes', f'in {time.time()-t0:.1f}s', 'sha256:', h.hexdigest())
    print('src sha256:', h_in.hexdigest())
else:
    print('whitespace or low bytes present, need full transform')

# verify decoded TPAC
with open(dst_tpac, 'rb') as f:
    head = f.read(64)
    print('decoded head:', head[:16].hex(), head[:64])
    # search for crr_mys strings
    hits = set()
    data_all = f.read()
    for m in re.finditer(rb'crr_mys_[a-z0-9_]+', data_all):
        hits.add(m.group().decode())
    print('crr_mys strings found in tpac:', sorted(hits))
