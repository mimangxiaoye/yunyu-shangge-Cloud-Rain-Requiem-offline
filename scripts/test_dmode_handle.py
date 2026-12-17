import ctypes, sys, os, re
dll = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验\经典慕云殇\bin\Win64_Shipping_Client\DmodeTools.dll'
if len(sys.argv) > 1 and sys.argv[1] == 'strings':
    d = open(dll,'rb').read()
    for kw in [b'HandleModsFile', b'Crypt', b'crypt', b'Decrypt', b'Encrypt', b'TPAC', b'MachineUUID', b'VerifyActivate', b'InitializationFile']:
        pos=[m.start() for m in re.finditer(re.escape(kw), d)]
        print(kw, len(pos), [hex(x) for x in pos[:10]])
    sys.exit(0)

enc = sys.argv[1] if len(sys.argv)>1 else 'ansi'
teststr = sys.argv[2] if len(sys.argv)>2 else r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules\zCEDefaults\Events\DefaultCaptiveEventsCommon.xml'
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.LoadLibraryW.argtypes=[ctypes.c_wchar_p]; k32.LoadLibraryW.restype=ctypes.c_void_p
h = k32.LoadLibraryW(dll)
print('LoadLibrary ->', hex(h) if h else None, 'err', ctypes.get_last_error(), flush=True)
if not h: sys.exit(1)
k32.GetProcAddress.argtypes=[ctypes.c_void_p, ctypes.c_char_p]; k32.GetProcAddress.restype=ctypes.c_void_p
proc = k32.GetProcAddress(ctypes.c_void_p(h), b'HandleModsFile')
print('HandleModsFile ->', hex(proc) if proc else None, flush=True)
if not proc: sys.exit(1)
if enc == 'ansi':
    buf = ctypes.create_string_buffer(teststr.encode('mbcs'))
else:
    buf = ctypes.create_unicode_buffer(teststr)
addr = ctypes.addressof(buf)
f = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p)(proc)
print('calling with', enc, repr(teststr), 'ptr', hex(addr), flush=True)
ret = f(ctypes.c_void_p(addr))
print('return ptr:', hex(ret) if ret else None, 'same?', ret == addr, flush=True)
if ret:
    try:
        if enc == 'ansi':
            print('ret ansi:', ctypes.string_at(ret, 200))
        else:
            print('ret utf16:', ctypes.wstring_at(ret, 200))
    except Exception as e:
        print('read err', e)
