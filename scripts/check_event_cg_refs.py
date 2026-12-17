import os, re, glob

GAME_MODS = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
mods = ['zCENaoxiaoqi', 'zCENaoxiaoqiSponsor', 'zCEDefaults', 'zCEArenaFighterExpansion', 'zCaptivityEvents']

# Gather all files in each module for case-insensitive lookup by basename and relpath
all_files = {}
for m in mods:
    root = os.path.join(GAME_MODS, m)
    for dp, dn, fns in os.walk(root):
        for fn in fns:
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, root).replace('\\', '/')
            all_files.setdefault(m, {})[rel.lower()] = full
            all_files[m].setdefault('__base__', {})
            all_files[m]['__base__'].setdefault(fn.lower(), []).append(full)

img_ext = ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.dds')
refs_total = 0
missing = []
ext_counts = {}
missing_by_mod = {}
event_files = 0
url_hits = []
video_hits = []
loading_hits = []

pat_img = re.compile(r'[A-Za-z0-9_\-\\/\.\u4e00-\u9fff]+\.(?:png|jpg|jpeg|gif|bmp|webp)', re.IGNORECASE)
pat_url = re.compile(r'https?://[^\s"\'<>]+', re.IGNORECASE)
pat_video = re.compile(r'(?:video|\.bik|\.ivf|\.mp4|\.webm|\.ogv|cutscene|\bcg\b)', re.IGNORECASE)
pat_loading = re.compile(r'loading_screen|load_screen|LoadingScreen', re.IGNORECASE)

for m in mods:
    root = os.path.join(GAME_MODS, m)
    m_missing = 0
    bases = all_files[m]['__base__']
    for dp, dn, fns in os.walk(root):
        for fn in fns:
            if not fn.lower().endswith(('.xml', '.json', '.txt', '.mbproj')):
                continue
            full = os.path.join(dp, fn)
            if 'ModeData' in full or 'module_strings' in fn.lower() or 'Languages' in full:
                pass
            raw = open(full, 'rb').read()
            txt = raw.decode('utf-8-sig', 'ignore')
            if '\\Events\\' in full or '\\Events/' in full or os.path.basename(dp).lower() == 'events':
                event_files += 1
            for um in pat_url.finditer(txt):
                url_hits.append((m, os.path.relpath(full, root), um.group(0)))
            for lm in pat_loading.finditer(txt):
                loading_hits.append((m, os.path.relpath(full, root), lm.group(0)))
            for vm in pat_video.finditer(txt):
                video_hits.append((m, os.path.relpath(full, root), txt[max(0, vm.start()-40):vm.end()+40].replace('\n', ' ')))
            # image references: only look in Events
            if not ('\\Events' in full):
                continue
            for im in pat_img.finditer(txt):
                ref = im.group(0).replace('\\', '/')
                ext_counts[os.path.splitext(ref)[1].lower()] = ext_counts.get(os.path.splitext(ref)[1].lower(), 0) + 1
                refs_total += 1
                base = os.path.basename(ref).lower()
                # try direct relative resolution within same mod and check basename existence anywhere in that mod
                if base not in bases:
                    m_missing += 1
                    if len(missing) < 200:
                        missing.append((m, os.path.relpath(full, root), ref))
    missing_by_mod[m] = m_missing

print('event_files:', event_files)
print('total image refs in Events:', refs_total)
print('ext_counts:', ext_counts)
print('missing refs count by mod:', missing_by_mod)
for x in missing[:60]:
    print('MISSING:', x)
print('--- URL hits (first 30) ---')
for x in url_hits[:30]:
    print(x)
print('total url hits:', len(url_hits))
print('--- loading hits (first 30) ---')
for x in loading_hits[:30]:
    print(x)
print('total loading hits:', len(loading_hits))
print('--- video hits (first 30) ---')
for x in video_hits[:30]:
    print(x)
print('total video hits:', len(video_hits))
