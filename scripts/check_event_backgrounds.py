import os, re, xml.etree.ElementTree as ET

GAME_MODS = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules'
mods = ['zCENaoxiaoqi', 'zCENaoxiaoqiSponsor', 'zCEDefaults', 'zCEArenaFighterExpansion', 'zCaptivityEvents']

# Build global index of image basenames (lowercase stem -> list of paths)
img_index = {}
for m in mods:
    root = os.path.join(GAME_MODS, m)
    for dp, dn, fns in os.walk(root):
        for fn in fns:
            if fn.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp')):
                stem = os.path.splitext(fn)[0].lower()
                img_index.setdefault(stem, []).append(os.path.join(dp, fn))

print('total indexed images:', sum(len(v) for v in img_index.values()), 'unique stems:', len(img_index))

total_events = 0
total_bg_refs = 0
missing_bg = []
anim_events = 0
anim_frames_total = 0
missing_anim = []
per_mod = {}

for m in mods:
    root = os.path.join(GAME_MODS, m)
    ev_dir = os.path.join(root, 'Events')
    if not os.path.isdir(ev_dir):
        continue
    m_events = 0
    m_missing = 0
    for fn in sorted(os.listdir(ev_dir)):
        if not fn.lower().endswith('.xml'):
            continue
        fp = os.path.join(ev_dir, fn)
        try:
            raw = open(fp, 'rb').read()
            txt = raw.decode('utf-8-sig', 'ignore')
            # fix bare ampersand issues safely? try parse
            root_el = ET.fromstring(txt)
        except Exception as e:
            # fallback regex
            names = re.findall(r'<BackgroundName>([^<]+)</BackgroundName>', txt)
            m_events += len(re.findall(r'<CEEvent>', txt))
            total_events += len(re.findall(r'<CEEvent>', txt))
            for n in names:
                n = n.strip()
                total_bg_refs += 1
                if n.lower() not in img_index:
                    m_missing += 1
                    if len(missing_bg) < 50:
                        missing_bg.append((m, fn, n))
            anims = re.findall(r'<BackgroundAnimation>(.*?)</BackgroundAnimation>', txt, re.S)
            for a in anims:
                anim_events += 1
                frames = re.findall(r'<BackgroundName>([^<]+)</BackgroundName>', a)
                anim_frames_total += len(frames)
            print('parse fallback', m, fn, type(e).__name__)
            continue
        for ev in root_el.iter('CEEvent'):
            m_events += 1
            total_events += 1
            for bn in ev.iter('BackgroundName'):
                if bn.text and bn.text.strip():
                    n = bn.text.strip()
                    total_bg_refs += 1
                    if n.lower() not in img_index:
                        m_missing += 1
                        if len(missing_bg) < 50:
                            missing_bg.append((m, fn, n))
            for anim in ev.iter('BackgroundAnimation'):
                anim_events += 1
                frames = [x.text.strip() for x in anim.iter('BackgroundName') if x.text and x.text.strip()]
                anim_frames_total += len(frames)
    per_mod[m] = (m_events, m_missing)

print('events total:', total_events, 'per mod:', per_mod)
print('BackgroundName refs total:', total_bg_refs)
print('missing BackgroundName count:', len(missing_bg), 'sample:', missing_bg[:20])
print('BackgroundAnimation blocks:', anim_events, 'total frames:', anim_frames_total)
