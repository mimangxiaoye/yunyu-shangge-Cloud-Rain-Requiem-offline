import os, base64, re

def decode_file(path):
    b = open(path,'rb').read()
    if b and all(c >= 0x80 for c in b[:1024]):
        raw = bytes(c ^ 0x80 for c in b)
        cleaned = bytes(c for c in raw if c not in b'\r\n\t ')
        pad = (-len(cleaned)) % 4
        return base64.b64decode(cleaned + b'='*pad, validate=True)
    return b

patch_root = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\大型剧情模组适配包'
mod_root = r'D:\wode\extracted\Modules_decrypted'

# decode 原版补丁 files and save previews to D:\wode\playtest\patches
out = r'D:\wode\playtest\patches'
os.makedirs(out, exist_ok=True)
for dp, dn, fns in os.walk(patch_root):
    for fn in fns:
        fp = os.path.join(dp, fn)
        rel = os.path.relpath(fp, patch_root)
        if '原版' not in rel: continue
        if not fn.endswith('.xml'): continue
        dec = decode_file(fp)
        dst = os.path.join(out, rel.replace('\\','__'))
        open(dst,'wb').write(dec)
        print(f'decoded {rel} -> {dst} len={len(dec)}')

# inspect XML IDs / references in sponsor module and 适配 patches
def summarize_xml(path):
    try:
        t = open(path, 'rb').read().decode('utf-8-sig')
    except Exception as e:
        print('  decode err', path, e); return
    ids = re.findall(r'id="([^"]+)"', t)
    refs = set(re.findall(r'(?:culture|cultureId)="([^"]+)"', t))
    hero_refs = set(re.findall(r'HeroId="([^"]+)"', t))
    print(f'--- {path} len={len(t)} ids={len(ids)} sample={ids[:12]} cultures={sorted(refs)[:15]} heroRefs={sorted(hero_refs)[:10]}')
    # print first 500 chars if small
    if len(t) < 1500:
        print(t[:1500])

print('\n=== sponsor decoded module ModuleData ===')
for fn in ['NXQ_heros.xml','zanzhubanNPC.xml']:
    fp = os.path.join(mod_root, 'zCENaoxiaoqiSponsor', 'ModuleData', fn)
    if os.path.exists(fp): summarize_xml(fp)
print('\n=== zCENaoxiaoqi ModuleData xinzengNPC_teshu.xml ===')
fp = os.path.join(mod_root, 'zCENaoxiaoqi', 'ModuleData', 'xinzengNPC_teshu.xml')
if os.path.exists(fp): summarize_xml(fp)
print('\n=== 适配包解码后 ===')
for fn in sorted(os.listdir(out)):
    print('---', fn)
    summarize_xml(os.path.join(out, fn))
