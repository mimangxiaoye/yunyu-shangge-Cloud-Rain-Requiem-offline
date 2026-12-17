import os, shutil, hashlib, struct, datetime, json

src = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\云雨殇歌激活.exe'
out_dir = r'D:\wode\patched'
os.makedirs(out_dir, exist_ok=True)
dst = os.path.join(out_dir, '云雨殇歌激活_patched.exe')
data = bytearray(open(src,'rb').read())

patches = [
    # (VA, file_offset, old_hex, new_hex, desc)
    (0x140066449, 0x65849, '74', 'EB', '初始化失败检查跳过: je 0x140066466 -> jmp 0x140066466'),
    (0x140067056, 0x66456, '74', 'EB', '激活码校验分支强制成功: je 0x14006705F -> jmp 0x14006705F'),
]
for va, fo, old, new, desc in patches:
    cur = data[fo:fo+1].hex().upper()
    assert cur == old, f'mismatch @ {hex(fo)}: expected {old}, got {cur}'
    data[fo] = int(new, 16)
    print(f'patched @ file 0x{fo:X} (VA 0x{va:X}): {old} -> {new}  {desc}')

open(dst,'wb').write(data)
print('written', dst, len(data), 'sha256:', hashlib.sha256(data).hexdigest())

# verify context
for va, fo, old, new, desc in patches:
    print('context after:', hex(fo), open(dst,'rb').read()[fo-8:fo+8].hex())

# manifest of D:\wode files
base = r'D:\wode'
rows = []
for dp, dn, fns in os.walk(base):
    for fn in sorted(fns):
        fp = os.path.join(dp, fn)
        rel = os.path.relpath(fp, base)
        sz = os.path.getsize(fp)
        h = hashlib.md5()
        with open(fp,'rb') as f:
            for chunk in iter(lambda: f.read(1<<20), b''): h.update(chunk)
        rows.append((rel, sz, h.hexdigest()))
rows.sort()
with open(r'D:\wode\manifest.tsv','w',encoding='utf-8') as f:
    f.write('relative_path\tsize_bytes\tmd5\n')
    for rel, sz, h in rows:
        f.write(f'{rel}\t{sz}\t{h}\n')
print('manifest rows:', len(rows), 'total bytes:', sum(r[1] for r in rows))
