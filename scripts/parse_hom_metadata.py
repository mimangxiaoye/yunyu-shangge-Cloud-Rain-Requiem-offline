import struct, os

p = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules\HFor1.2\bin\Win64_Shipping_Client\Hom.dll'
b = open(p, 'rb').read()
o = b.find(b'BSJB')
pos = o + 4
pos += 8
vlen = struct.unpack_from('<I', b, pos)[0]
pos += 4 + vlen + 2
n = struct.unpack_from('<H', b, pos)[0]
pos += 2
streams = {}
for i in range(n):
    off, size = struct.unpack_from('<II', b, pos)
    pos += 8
    end = b.find(b'\0', pos)
    name = b[pos:end].decode('latin1')
    pos = (end + 1 + 3) & ~3
    streams.setdefault(name, (off, size))

def stream(name):
    off, size = streams[name]
    return b[o+off:o+off+size]

d = stream('#~')
strings = stream('#Strings')
blob = stream('#Blob')
guid = stream('#GUID')

def getstr(idx):
    if idx == 0:
        return ''
    end = strings.find(b'\0', idx)
    return strings[idx:end].decode('utf-8', 'replace')

# header
heapsizes = d[6]
valid = struct.unpack_from('<Q', d, 8)[0]
bits = [i for i in range(64) if valid >> i & 1]
rowpos = 24
counts = {}
for i in bits:
    counts[i] = struct.unpack_from('<I', d, rowpos)[0]
    rowpos += 4
# extra 4 bytes?
# rowpos = 144, next 4 bytes unknown
extra = struct.unpack_from('<I', d, rowpos)[0]
rowpos += 4
print('extra after counts', hex(extra), 'rowpos', rowpos, 'stream size', len(d))

# index sizes (all 2 bytes if heapsizes 0x40)
def idx(t):  # simple table index
    return 2 if counts.get(t, 0) < 0x10000 else 4

def coded(tables, tagbits):
    maxrows = max([counts.get(t, 0) for t in tables] + [0])
    return 2 if maxrows < (1 << (16 - tagbits)) else 4

# Table row sizes for tables we need, and skip others by computing all up to 6
# Implement ECMA-335 row sizes for tables 0..0x2c roughly.
# coded index definitions
def c_TypeDefOrRef(): return coded([0x02,0x01,0x1b], 2)
def c_HasConstant(): return coded([0x04,0x08,0x17], 2)
def c_HasCustomAttribute(): return coded([0x06,0x04,0x01,0x02,0x08,0x09,0x0a,0x00,0x0e,0x17,0x14,0x11,0x1a,0x1b,0x20,0x23,0x26,0x27,0x28,0x2a,0x2c,0x2b], 5)
def c_HasFieldMarshal(): return coded([0x04,0x08], 1)
def c_HasDeclSecurity(): return coded([0x02,0x06,0x20], 2)
def c_MemberRefParent(): return coded([0x02,0x01,0x1a,0x06,0x1b], 3)
def c_HasSemantics(): return coded([0x14,0x17], 1)
def c_MethodDefOrRef(): return coded([0x06,0x0a], 1)
def c_MemberForwarded(): return coded([0x04,0x06], 1)
def c_Implementation(): return coded([0x26,0x23,0x27], 2)
def c_CustomAttributeType(): return coded([0x06,0x0a], 3)
def c_ResolutionScope(): return coded([0x00,0x1a,0x23,0x01], 2)
def c_TypeOrMethodDef(): return coded([0x02,0x06], 1)

table_sizes = {
 0: 2 + 2 + 2 + 2 + 2,
 1: c_ResolutionScope() + 2 + 2,
 2: 4 + 2 + 2 + c_TypeDefOrRef() + 2 + 2,
 3: 2 + 2,
 4: 2 + 2 + 2,
 5: 2 + 2,
 6: 4 + 2 + 2 + 2 + 2 + 2,
 7: 2 + 2,
 8: 2 + 2 + 2,
 9: 2 + c_TypeDefOrRef(),
 10: c_MemberRefParent() + 2 + 2,
 11: 2 + c_HasConstant() + 2,
 12: c_HasCustomAttribute() + c_CustomAttributeType() + 2,
 13: c_HasFieldMarshal() + 2,
 14: 2 + c_HasDeclSecurity() + 2,
 15: 2 + 4 + 2,
 16: 4 + 2,
 17: 2,
 18: 2 + 2,
 19: 2 + 2,
 20: 2 + 2,
 21: 2 + 2,
 22: 2 + 2 + 2,
 23: 2 + 2 + 2,
 24: 2 + 2 + 2,
 25: 2 + 2 + 2,
 26: 2 + 2 + 2,
 27: 2 + 2 + 2,
 28: 2 + c_Implementation() + 2,
 29: 2 + 2,
 30: 2 + 2 + 2,
 31: 2 + 2 + 2,
 32: 4 + 2 + 2 + 2 + 2 + 2,
 33: 4,
 34: 4 + 4,
 35: 2 + 2 + 2 + 2 + 4,
 36: 4,
 37: 4 + 4,
 38: 4 + 2,
 39: 4 + 4,
 40: 4 + 2 + 2 + 2 + 2,
 41: 2 + 2 + 2 + 2 + 2,
 42: 2 + 2 + 2,
 43: 2 + 2 + 2,
 44: 2 + 2 + 2,
}

# fix table 0x20 Assembly: HashAlgId(4) Major(2) Minor(2) Build(2) Rev(2) Flags(4) PublicKey(blob) Name(str) Culture(str)
table_sizes[32] = 4 + 2 + 2 + 2 + 2 + 4 + 2 + 2 + 2

# parse rows up to table 6
rows = {}
p0 = rowpos
for t in sorted(counts):
    sz = table_sizes[t]
    rows[t] = p0
    p0 += sz * counts[t]

# parse TypeDef
type_rows = []
base = rows[2]
for i in range(counts[2]):
    r = base + i * table_sizes[2]
    flags, name_i, ns_i, extends, fieldlist, methodlist = struct.unpack_from('<IHHHHH', d, r)
    type_rows.append((i + 1, getstr(name_i), getstr(ns_i), methodlist, flags))
# method table
method_rows = []
base6 = rows[6]
for i in range(counts[6]):
    r = base6 + i * table_sizes[6]
    rva, implflags, flags, name_i, sig_i, paramlist = struct.unpack_from('<IHHHHH', d, r)
    method_rows.append((i + 1, rva, getstr(name_i), flags))

print('TypeDefs count', len(type_rows))
for n, name, ns, methodlist, flags in type_rows:
    if 'Load' in name or 'Patch' in name or 'Hom' in ns or 'Loading' in name:
        print(n, ns, name, 'methods start', methodlist)

# Map method methods range for LoadingScreenPatches
for idx, (n, name, ns, methodlist, flags) in enumerate(type_rows):
    if 'Loading' in name or 'Patch' in name:
        next_start = type_rows[idx+1][3] if idx+1 < len(type_rows) else counts[6] + 1
        print('TYPE', name, 'methods', methodlist, '..', next_start-1)
        for mi in range(methodlist, next_start):
            mr = method_rows[mi-1]
            print('   ', mr)
