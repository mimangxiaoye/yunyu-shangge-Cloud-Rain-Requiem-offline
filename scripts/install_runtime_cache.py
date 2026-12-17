import os, shutil, sys, time

SRC_BASE = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验'
FANS = os.path.join(SRC_BASE, 'fans版前置装备包（必装）')
THREE = os.path.join(SRC_BASE, '三合一V2.0', 'Modules')
DSTS = [
    r'D:\wode\playtest\Modules_local',
    r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules',
]

jobs = []
for name in sorted(os.listdir(FANS)):
    if not os.path.isdir(os.path.join(FANS, name)):
        continue
    cache = os.path.join(FANS, name, 'RuntimeDataCache')
    if os.path.isdir(cache):
        jobs.append((cache, name))
for name in sorted(os.listdir(THREE)):
    if not os.path.isdir(os.path.join(THREE, name)):
        continue
    cache = os.path.join(THREE, name, 'RuntimeDataCache')
    if os.path.isdir(cache):
        dest_name = name[:-len('-cryptx')] if name.endswith('-cryptx') else name
        jobs.append((cache, dest_name))

print('jobs:', len(jobs))
total_files = 0
total_bytes = 0
for src_cache, mod_name in jobs:
    files = [os.path.join(dp, fn) for dp, _, fns in os.walk(src_cache) for fn in fns if fn.lower().endswith('.rdc')]
    size = sum(os.path.getsize(f) for f in files)
    print(f'{mod_name}: {len(files)} rdc, {size/1024/1024:.1f} MB')
    for dst_root in DSTS:
        dst_mod = os.path.join(dst_root, mod_name)
        if not os.path.isdir(dst_mod):
            print('  WARN missing dest module dir:', dst_mod)
            continue
        dst_cache = os.path.join(dst_mod, 'RuntimeDataCache')
        os.makedirs(dst_cache, exist_ok=True)
        copied = 0
        for f in files:
            target = os.path.join(dst_cache, os.path.basename(f))
            if not os.path.exists(target) or os.path.getsize(target) != os.path.getsize(f):
                shutil.copy2(f, target)
                copied += 1
        print(f'  -> {dst_mod}: copied/updated {copied} files (total rdc={len(os.listdir(dst_cache))})')
    total_files += len(files)
    total_bytes += size

print(f'TOTAL: {total_files} rdc, {total_bytes/1024/1024:.1f} MB per destination')
