import os, re, base64, hashlib
p = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\经典慕云殇'
mod = os.path.join(p, 'Modules', 'Cloud-RainRequiem_MYS-cryptx')

# 1) decode items.xml and print
b = open(os.path.join(mod, 'ModuleData', 'items.xml'), 'rb').read()
raw = bytes(c ^ 0x80 for c in b)
cleaned = bytes(c for c in raw if c not in b'\r\n\t ')
pad = (-len(cleaned)) % 4
dec = base64.b64decode(cleaned + b'='*pad, validate=True)
idx = dec.rfind(b'</Items>')
print('items decoded before watermark len:', idx+8, 'tail_after:', dec[idx+8:])
xml = dec[:idx+8]
print(xml.decode('utf-8'))
open(r'D:\wode\extracted\MYS_items_clean.xml','wb').write(xml)

# 2) Compare bundled DLLs hashes vs installed
game_bin = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\bin\Win64_Shipping_Client'
print('\n=== bundled DLL diffs ===')
for fn in sorted(os.listdir(os.path.join(p,'bin','Win64_Shipping_Client'))):
    fp=os.path.join(p,'bin','Win64_Shipping_Client',fn)
    inst=os.path.join(game_bin, fn if fn!='Runcheck.dll' else 'TaleWorlds.Native.dll')
    h1=hashlib.sha256(open(fp,'rb').read()).hexdigest()
    if os.path.exists(inst):
        h2=hashlib.sha256(open(inst,'rb').read()).hexdigest()
        print(f'{fn:55s} same={h1==h2} pkg={os.path.getsize(fp)} inst={os.path.getsize(inst)}')
    else:
        print(f'{fn:55s} NO_INSTALLED pkg={os.path.getsize(fp)}')

# 3) new exe dll strings
exe=os.path.join(p,'云雨殇歌激活.exe')
d=open(exe,'rb').read()
dlls=sorted(set(m.group().decode() for m in re.finditer(rb'[A-Za-z0-9_\-]+\.dll', d)))
print('\nnew exe dll strings:', dlls)
# check strings around 0x? list app strings
for kw in [b'Cmode', b'Dmode', b'Dpublic', b'Runcheck', b'cryptx', b'Crypt', '激活'.encode('utf-8'), b'MOD']:
    idx=[m.start() for m in re.finditer(re.escape(kw), d)]
    print(kw, len(idx), [hex(x) for x in idx[:8]])
# utf-8 chinese strings in new exe
u8=re.findall(rb'(?:[\xe4-\xe9][\x80-\xbf]{2}|[\x20-\x7e]){4,}', d)
seen=set(); cnt=0
print('\nnew exe UTF8 CJK strings:')
for m in u8:
    try:
        s=m.decode('utf-8')
        if any('\u4e00'<=c<='\u9fff' for c in s) and s not in seen and len(s)>=3:
            seen.add(s); print(' ', s[:160]); cnt+=1
            if cnt>60: break
    except: pass
