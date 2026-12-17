import os, hashlib, struct, re, datetime, json

exe = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\云雨殇歌激活.exe'
out_dir = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\云雨殇歌激活_extracted'
log_path = r'D:\wode.log'
disasm_path = r'C:\Users\hanji\.gemini\antigravity\brain\a5e517d8-395d-40fd-9457-31028b3e624a\scratch\exe_disasm.txt'

data = open(exe, 'rb').read()
def sha256(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        for chunk in iter(lambda: f.read(1<<20), b''): h.update(chunk)
    return h.hexdigest()
def md5(p):
    h = hashlib.md5()
    with open(p,'rb') as f:
        for chunk in iter(lambda: f.read(1<<20), b''): h.update(chunk)
    return h.hexdigest()

lines = []
A = lines.append

A('====================================================================')
A('云雨殇歌激活.exe 逆向提取完整成果日志 (持久化备份: D:\\wode.log)')
A('生成时间: ' + datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
A('目标路径: ' + exe)
A('目标大小: %d 字节 (0x%X)' % (len(data), len(data)))
A('SHA256: ' + sha256(exe))
A('MD5: ' + md5(exe))
A('====================================================================')

# PE headers
pe_off = struct.unpack_from('<I', data, 0x3c)[0]
machine, nsec, ts, ptr_sym, nsym, opt_sz, chars = struct.unpack_from('<HHIIIHH', data, pe_off+4)
opt_off = pe_off + 24
magic = struct.unpack_from('<H', data, opt_off)[0]
ep = struct.unpack_from('<I', data, opt_off+16)[0]
imgbase = struct.unpack_from('<Q', data, opt_off+24)[0]
sec_off = opt_off + opt_sz
secs = []
for i in range(nsec):
    off = sec_off + i*40
    name = data[off:off+8].rstrip(b'\0').decode('latin1')
    vsize, vaddr, rsize, roff, _, _, _, _, schars = struct.unpack_from('<IIIIIIHHI', data, off+8)
    secs.append((name, vaddr, vsize, roff, rsize))

A('')
A('[一] PE 结构')
A(f'架构: x86-64 (PE32+), Machine=0x{machine:04X}, SectionCount={nsec}, OptionalHeaderSize=0x{opt_sz:X}')
A(f'ImageBase: 0x{imgbase:X}, EntryPoint RVA: 0x{ep:X} (VA: 0x{imgbase+ep:X})')
A('节表:')
for name, vaddr, vsize, roff, rsize in secs:
    A(f'  {name:8s} VAddr=0x{vaddr:06X} VSize=0x{vsize:06X} ROff=0x{roff:06X} RSize=0x{rsize:06X} EndFile=0x{roff+rsize:06X}')
A('Overlay: 无 (max section end == file size 0x%X)' % len(data))
A('加壳检测: 无 UPX/Themida/VMProtect/Enigma/ASPack/PyInstaller/AU3/NSIS/Inno 特征; 为 MSVC C++ 编译的原生 x64 程序')

A('')
A('[二] 内嵌字库 (MaoKenTangYuan / 猫啃网糖圆体)')
A('文件偏移: 0xAB9D0 (VA 0x1400ACDD0), 连续长度: 0x2A9520 = 2,790,688 字节')
A('格式: TrueType Collection? 否, 单 TTF 0x00010000, 18 个表')
A('  表目录: DSIG/GDEF/GPOS/GSUB/OS/2/cmap/cvt /gasp/glyf/head/hhea/hmtx/loca/maxp/name/post/vhea/vmtx')
A('名称: MaoKenTangYuan (beta) / 猫啃网糖圆体 (测试版)')
A('版本: Version 0.13; August 24, 2022; FontCreator 12.0.0.2563 64-bit / 中文名版本 0.12测试版; 20210702')
A('作者/版权: Maoken & NFSL2001 / 猫啃网 & 夜煞之乐2001, http://www.maoken.com')
A('授权: SIL Open Font License Version 1.1 (http://scripts.sil.org/OFL)')
A('字形数(numGlyphs): 7544')
A('已提取: %s\\embedded_font.ttf' % out_dir)

A('')
A('[三] 内嵌 PE 资源 (.rsrc)')
A('资源树:')
A('  RT_ICON (类型3)/ID 1/语言 2052: 文件偏移 0x3704F0, 大小 0x4228 (16936 字节) 64x64 32bpp DIB')
A('    首部: ' + data[0x3704f0:0x3704f0+40].hex())
A('  RT_GROUP_ICON (类型14)/ID 106/语言 2052: 偏移 0x374718, 大小 0x14 (20 字节)')
A('    内容: ' + data[0x374718:0x374718+20].hex())
A('  RT_MANIFEST (类型24)/ID 1/语言 1033: 偏移 0x374730, 大小 0x188 (392 字节)')
man = open(os.path.join(out_dir,'manifest.xml'),'rb').read()
A('  --- manifest.xml 全文 ---')
for ln in man.decode('utf-8','ignore').splitlines():
    A('  ' + ln)
A('  --- manifest.xml 结束 ---')
A('  无 RT_VERSION 版本信息资源')
A('已提取: icon.ico, icon_dib.bin, manifest.xml')

A('')
A('[四] 嵌入式 ImGui / 着色器 / 默认字库痕迹')
A('Dear ImGui 1.92.3 (19230) 已静态编译进 .text/.rdata:')
A('  - imgui_impl_dx11 / imgui_impl_win32 后端')
A('  - HLSL 顶点着色器 (文件偏移 0xA4D80, 733 字节): cbuffer vertexBuffer : register(b0) { float4x4 ProjectionMatrix; }; ... vs_4_0')
A('  - HLSL 像素着色器 (文件偏移 0xA5060): sampler sampler0; Texture2D texture0; ... ps_4_0')
A('  - 默认字体名称串 ProggyClean.ttf (文件偏移 0xAA6C5 附近); ProggyClean 压缩字形/数据区位于 0xA84C0..0xAB9D0 附近 (约 13.5 KB)')
A('  - ImGui ASCII 图案/调试数据块 (文件偏移 0xAAB70, 3294 字节)')
A('  - 字符串 "ProggyClean.ttf" (文件偏移 0xAA6C5), "[font] Created baked %.2fpx\\n" 等标准 ImGui 日志串')

A('')
A('[五] 应用程序核心字符串 (UTF-8, 文件偏移 / RVA / VA)')
A('注: .rdata 映射关系 RVA = 文件偏移 + 0x1400')
app_rvas = []
for line in open(os.path.join(out_dir,'app_strings_rva.txt'), encoding='utf-8'):
    m = re.match(r'FO=0x([0-9A-F]+) RVA=0x([0-9A-F]+) VA=0x([0-9A-F]+)\t(.*)', line.rstrip('\n'))
    if not m: continue
    fo, rva, va, s = int(m.group(1),16), int(m.group(2),16), int(m.group(3),16), m.group(4)
    if 0x140356DB0 <= va <= 0x14035770C:  # app-specific strings
        app_rvas.append((fo, rva, va, s))
A('  应用专属串共 %d 条 (完整带转义列表):' % len(app_rvas))
for fo, rva, va, s in app_rvas:
    A(f'  FO=0x{fo:06X} RVA=0x{rva:06X} VA=0x{va:X}: {s}')

# xrefs file
A('')
A('[六] 关键字符串/API 代码交叉引用 (xrefs)')
if os.path.exists(os.path.join(out_dir,'app_string_xrefs.txt')):
    for ln in open(os.path.join(out_dir,'app_string_xrefs.txt'), encoding='utf-8').read().splitlines():
        if any(k in ln for k in ['DLL加载失败','MachineUUIDtoGUI','EncryptAllModfiles','GenerateActivationCode','VerifyActivateLicense','CmodeTools','DmodeTools','InitializationFile','AutoCryptTPACFile','-cryptfiles','-cryptpath','-getcdk','zCryptFile','请先安装mod','初始化失败','MOD解锁程序','激活','密码','序列号','OnlyFans','fansky']):
            A('  ' + ln)
else:
    A('  (app_string_xrefs.txt 不存在)')

A('')
A('[七] 程序逻辑概要 (来自反汇编交叉引用)')
A('1) 入口/初始化 (VA 0x140066290 附近):')
A('   - 使用 std::regex 校验:')
A('       ^[A-Z0-9]{32}$      (32 位序列号)')
A('       ^[a-zA-Z0-9]{40}$  (40 位激活码)')
A('       ^[a-zA-Z0-9]{8}$   (8 位密码/特征码)')
A('   - 检查游戏根目录/mod 安装状态; 失败时输出 "请先安装mod后在游戏根目录运行!" / "初始化失败！请先安装mod后在游戏根目录运行"')
A('2) DLL 加载函数 (VA 0x140065470):')
A('   - 优先探测根目录 CmodeTools.dll; 不存在时使用 bin/Win64_Shipping_Client/DmodeTools.dll')
A('   - GetProcAddress 获取 InitializationFile (缺失时报错串误写为 Failed to get VerifyLicense function!)，随后 jmp rax 调用')
A('3) DLL API 封装调用:')
A('   - MachineUUIDtoGUI      (VA 0x140066497): 获取机器码; 缺失报 Failed to get MachineUUIDtoGUI function!')
A('   - EncryptAllModfiles   (VA 0x140065400): 加密封装全部 MOD 文件; 缺失报 Failed to get EncryptAllModfiles function!')
A('   - GenerateActivationCode (VA 0x140067E62): 根据序列号+密码生成激活码(CDK); 缺失报 Failed to get GetCDK function!')
A('   - VerifyActivateLicense(VA 0x140066FF3/0x14006700C): 校验激活码; 缺失报 Failed to get VerifyLicense function!')
A('   - AutoCryptTPACFile    (VA 0x1400689E7): 调用 TPAC 加密; 缺失报 Failed to get ModsFile function! (原程序提示串混用)')
A('4) 命令行参数 (VA 0x1400671D0..0x140067AA0):')
A('   -cryptfiles  无参数/带路径加密所有 MOD 文件，输出统计: 免密加密MOD:{}/XML文档:{}/PNG图片:{}/装备模组:{}')
A('   -cryptpath   创建/检查 zCryptFile 目录 (zCryptFile 已存在！/创建成功！/创建失败！)')
A('   -getcdk      生成/查看 CDK (使用 "CDK" 字符串)')
A('   无效参数输出 "无效的输入！"')
A('5) GUI (Dear ImGui 1.92.3 + DX11 直接渲染窗口):')
A('   标题 "MOD解锁程序"; 页签/按钮含 "公告栏", "激活", "帮助", "退出", "消息", "确认", "创建激活码" 等')
A('   提示: "请保持游戏过程中运行此程序！\\n中途关闭将导致游戏退出！"')
A('   机器码/激活码 UI: "##机器码", "请输入你的激活码", "##输入激活码", "激活码验证成功", "激活码验证失败", "双击复制你的激活码"')
A('   授权链接: "OnlyFans版及专属皮套获取链接：", "link：//fansky.net/mrkunkun", "https://fansky.net/mrkunkun" (点击调用 ShellExecute/open)')
A('6) 依赖/导入:')
A('   - 静态链接 Dear ImGui 1.92.3, stb_truetype, MSVC CRT 动态库 (MSVCP140/VCRUNTIME140/VCRUNTIME140_1)')
A('   - 导入 KERNEL32/USER32/GDI32/SHELL32/D3DCOMPILER_47/IMM32/d3d11/xinput1_4/ntdll/shcore')
A('   - 清单 requireAdministrator (需管理员权限运行)')
A('7) 外部 DLL (同目录环境):')
A('   - bin/Win64_Shipping_Client/DmodeTools.dll 存在 (14,355,968 字节)')
A('     导出表: AutoCryptTPACFile, DecryptTPACFile, DestroyTpacTool, HandleModsFile, InitializationFile, MachineUUIDtoGUI, VerifyActivateLicense, DotNetRuntimeDebugHeader')
A('   - CmodeTools.dll 在 bin/Win64_Shipping_Client 下未找到 (若放在游戏根目录会被优先加载)')

A('')
A('[八] 已提取成果文件清单 (位于 E 盘游戏目录)')
A('目录: ' + out_dir)
for fn in sorted(os.listdir(out_dir)):
    fp = os.path.join(out_dir, fn)
    if os.path.isfile(fp):
        A('  - %-24s %10d 字节  MD5=%s' % (fn, os.path.getsize(fp), md5(fp)))

A('')
A('[九] 复现/校验命令')
A('  1) 查看字体: 用 FontForge/Windows 字体查看器打开 embedded_font.ttf')
A('  2) 查看图标: 打开 icon.ico (由 RT_ICON 64x64 32bpp DIB 重构)')
A('  3) 校验目标: certutil -hashfile "e:\\SteamLibrary\\steamapps\\common\\Mount & Blade II Bannerlord\\云雨殇歌激活.exe" SHA256')
A('  4) 完整反汇编: dumpbin /DISASM /IMPORTS "云雨殇歌激活.exe" (objdump 需先复制为 ASCII 文件名避免非 ASCII 路径乱码)')

A('')
A('=== 日志结束 (已持久化到 D:\\wode.log) ===')

with open(log_path, 'w', encoding='utf-8-sig') as f:
    f.write('\n'.join(lines) + '\n')
print('written', log_path, os.path.getsize(log_path), 'bytes,', len(lines), 'lines')
