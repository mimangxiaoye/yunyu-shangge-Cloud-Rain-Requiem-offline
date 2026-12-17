import os, base64, struct, re
p = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\经典慕云殇'
mod = os.path.join(p, 'Modules', 'Cloud-RainRequiem_MYS-cryptx')

# 1 item tail exact
b = open(os.path.join(mod, 'ModuleData', 'items.xml'), 'rb').read()
raw = bytes(c ^ 0x80 for c in b)
print('items raw len:', len(raw), 'last 80 raw:', raw[-80:])
cleaned = bytes(c for c in raw if c not in b'\r\n\t ')
print('cleaned len:', len(cleaned), 'mod4:', len(cleaned)%4, 'tail:', cleaned[-40:])
pad = (-len(cleaned)) % 4
dec = base64.b64decode(cleaned + b'='*pad, validate=True)
print('dec len:', len(dec), 'tail hex:', dec[-40:].hex(), 'tail repr:', dec[-40:])
idx = dec.find(b'</Items>')
print('</Items> at', idx, 'after:', dec[idx+8:])

# 2 bundled TaleWorlds versions vs installed
game_bin = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\bin\Win64_Shipping_Client'
for fn in sorted(os.listdir(os.path.join(p, 'bin', 'Win64_Shipping_Client'))):
    fp = os.path.join(p, 'bin', 'Win64_Shipping_Client', fn)
    sz = os.path.getsize(fp)
    inst = os.path.join(game_bin, fn)
    if fn == 'Runcheck.dll':
        # check version info
        import subprocess
        r = subprocess.run(['powershell','-NoProfile','-Command', f"[System.Reflection.AssemblyName]::GetAssemblyName('{fp}').Version"], capture_output=True, text=True)
        print(fn, sz, 'asm:', r.stdout.strip(), 'installed same name?', os.path.exists(inst))
    elif fn == 'Dpublic.dll':
        print(fn, sz, 'msdia140?')
    elif fn == 'DmodeTools.dll':
        print(fn, sz, 'installed:', os.path.getsize(inst) if os.path.exists(inst) else None)
    else:
        try:
            r = subprocess.run(['powershell','-NoProfile','-Command', f"try{{[System.Reflection.AssemblyName]::GetAssemblyName('{fp}').Version}}catch{{'ERR'}}"], capture_output=True, text=True)
            ri = subprocess.run(['powershell','-NoProfile','-Command', f"try{{[System.Reflection.AssemblyName]::GetAssemblyName('{inst}').Version}}catch{{'MISSING'}}"], capture_output=True, text=True) if os.path.exists(inst) else None
            print(f'{fn} pkg={sz} asm={r.stdout.strip()} inst_size={os.path.getsize(inst) if os.path.exists(inst) else None} inst_asm={ri.stdout.strip() if ri else None}')
        except Exception as e:
            print(fn, 'err', e)

# 3 new DmodeTools exports
import subprocess
r = subprocess.run(['dumpbin','/EXPORTS', os.path.join(p,'bin','Win64_Shipping_Client','DmodeTools.dll')], capture_output=True, text=True)
print('--- new DmodeTools exports ---')
for line in r.stdout.splitlines():
    if 'ordinal' in line or re.match(r'\s+\d+\s+[0-9A-F]+\s+[0-9A-F]+\s+', line):
        print(line)
