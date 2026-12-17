import os, re, struct
roots = [
    r'c:\Users\hanji\Downloads\Compressed\public-main',
    r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules\zCaptivityEvents',
    r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\bin\Win64_Shipping_Client\DmodeTools.dll',
    r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\云雨殇歌激活.exe',
]
url_re = re.compile(rb'(?:https?|wss?|ftp)://[A-Za-z0-9._~:/?#\[\]@!$&\'()*+,;=%-]{4,}', re.I)
domain_re = re.compile(rb'\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:com|net|org|cn|io|top|xyz|vip|link|club|site|online|cc|me|ru|tk)\b', re.I)
ip_re = re.compile(rb'\b(?:\d{1,3}\.){3}\d{1,3}(?::\d{1,5})?\b')

def scan_bytes(b, label):
    res = set()
    for m in url_re.finditer(b):
        res.add(('URL', m.group().decode('latin1','ignore')[:200]))
    for m in domain_re.finditer(b):
        res.add(('DOMAIN', m.group().decode('latin1','ignore')[:200]))
    for m in ip_re.finditer(b):
        s = m.group().decode('latin1','ignore')
        octs = [int(x) for x in s.split(':')[0].split('.')]
        if all(0<=x<=255 for x in octs):
            res.add(('IP', s))
    if res:
        print(f'=== {label} ===')
        for k,v in sorted(res):
            print(f'  {k}: {v}')

count=0
for root in roots:
    if os.path.isfile(root):
        files=[root]
    else:
        files=[]
        for dp,dn,fns in os.walk(root):
            dn[:] = [d for d in dn if d not in ('.vs','node_modules')]
            for fn in fns:
                fp=os.path.join(dp,fn)
                if os.path.getsize(fp) > 60*1024*1024: continue
                files.append(fp)
    for fp in files:
        try: b=open(fp,'rb').read()
        except: continue
        # Skip huge images to save time
        if b[:8]==b'\x89PNG\r\n\x1a\n': continue
        scan_bytes(b, os.path.relpath(fp, root) if os.path.isdir(root) else os.path.basename(fp))
        # UTF-16LE urls
        try:
            t=b.decode('utf-16le','ignore').encode('latin1','ignore')
            for m in url_re.finditer(t):
                print('  U16 URL:', m.group().decode('latin1','ignore')[:200])
        except: pass
        count+=1
print('scanned', count, 'files')
