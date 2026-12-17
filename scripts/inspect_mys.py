import os, base64, re, struct
p = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\经典慕云殇'
mod = os.path.join(p, 'Modules', 'Cloud-RainRequiem_MYS-cryptx')

# Decode items.xml fully
b = open(os.path.join(mod, 'ModuleData', 'items.xml'), 'rb').read()
raw = bytes(c ^ 0x80 for c in b)
print('items.xml raw head:', raw[:80])
cleaned = bytes(c for c in raw if c not in b'\r\n\t ')
pad = (-len(cleaned)) % 4
dec = base64.b64decode(cleaned + b'='*pad, validate=True)
print('items.xml decoded len:', len(dec), 'head:', dec[:200])
print('items.xml tail:', dec[-200:])
open(r'D:\wode\extracted\MYS_items_decoded.xml','wb').write(dec)

# Check pack0.tpac raw head/tail
tp = open(os.path.join(mod, 'AssetPackages', 'pack0.tpac'), 'rb')
size = os.path.getsize(os.path.join(mod, 'AssetPackages', 'pack0.tpac'))
head = tp.read(4096)
tp.seek(-256, 2)
tail = tp.read(256)
tp.close()
print('tpac size:', size, 'first/last bytes', head[:4].hex(), tail[-8:].hex())
all_hi_first = all(c >= 0x80 for c in head)
print('tpac first 4KB all >=0x80:', all_hi_first)
rhead = bytes(c ^ 0x80 for c in head)
print('tpac xor80 head:', rhead[:64])
rclean = bytes(c for c in rhead if c not in b'\r\n\t ')
print('tpac base64 chars sample:', rclean[:60])
# expected decoded size
print('approx decoded size:', size*3//4)

# Check .doc strings
doc = open(os.path.join(p, '必看安装说明.doc'), 'rb').read()
# try UTF-16 Chinese and ascii printable
ws = re.findall(rb'(?:[\x20-\x7e]\x00){4,}', doc)
print('doc wide ascii:', [x.decode('utf-16le') for x in ws[:30]])
# also try gbk runs
gb = re.findall(rb'(?:[\x81-\xfe][\x40-\xfe]|[\x20-\x7e]){4,}', doc)
shown=0
for m in gb:
    try:
        s=m.decode('gbk')
        if any('\u4e00'<=ch<='\u9fff' for ch in s) and len(s)>=3:
            print('DOC GBK:', repr(s[:200])); shown+=1
            if shown>30: break
    except: pass

# Check new exe strings for API names
exe = os.path.join(p, '云雨殇歌激活.exe')
d = open(exe,'rb').read()
print('\nnew exe size:', len(d))
for kw in [b'DmodeTools', b'CmodeTools', b'Dpublic', b'Runcheck', b'VerifyActivateLicense', b'MachineUUIDtoGUI', b'EncryptAllModfiles', b'GenerateActivationCode', b'AutoCryptTPACFile', b'cryptx', b'-crypt', b'Modules', b'InitializationFile', b'HandleModsFile', b'DecryptTPACFile', b'fansky', b'http']:
    print('  ', kw, d.count(kw))
# list app-specific strings region
strs = re.findall(rb'[\x20-\x7e]{5,}', d)
app = [s.decode('latin1') for s in strs if any(k in s for k in [b'crypt',b'Crypt',b'License',b'Activate',b'CDK',b'UUID',b'Modules',b'tpac',b'Dpublic',b'Runcheck',b'Initialization',b'HandleMods',b'Plugins',b'zCrypt',b'fansky'])]
print('app ascii hits:', len(app))
for s in app[:120]: print('  ', s[:160])
