import struct

p = r'e:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules\HFor1.2\bin\Win64_Shipping_Client\Hom.dll'
b = open(p, 'rb').read()
o = b.find(b'BSJB')
pos = o + 4 + 8
vlen = struct.unpack_from('<I', b, pos)[0]
pos += 4 + vlen + 2
n = struct.unpack_from('<H', b, pos)[0]
pos += 2
streams = {}
for i in range(n):
    off, size = struct.unpack_from('<II', b, pos); pos += 8
    end = b.find(b'\0', pos); name = b[pos:end].decode('latin1'); pos = (end + 1 + 3) & ~3
    streams.setdefault(name, (off, size))
def stream(name):
    off, size = streams[name]; return b[o+off:o+off+size]
d = stream('#~'); strings = stream('#Strings'); blob = stream('#Blob')
def getstr(idx):
    if idx == 0: return ''
    end = strings.find(b'\0', idx)
    return strings[idx:end].decode('utf-8', 'replace')
def getblob(idx):
    if idx == 0: return b''
    # compressed uint length at idx
    b0 = blob[idx]
    if b0 & 0x80 == 0:
        ln = b0; start = idx + 1
    elif b0 & 0xC0 == 0x80:
        ln = ((b0 & 0x3F) << 8) | blob[idx+1]; start = idx + 2
    else:
        ln = ((b0 & 0x1F) << 24) | (blob[idx+1] << 16) | (blob[idx+2] << 8) | blob[idx+3]; start = idx + 4
    return blob[start:start+ln]

heapsizes = d[6]
valid = struct.unpack_from('<Q', d, 8)[0]
bits = [i for i in range(64) if valid >> i & 1]
rowpos = 24
counts = {}
for i in bits:
    counts[i] = struct.unpack_from('<I', d, rowpos)[0]; rowpos += 4
rowpos += 4  # extra

def idx(t): return 2 if counts.get(t, 0) < 0x10000 else 4
def coded(tables, tagbits):
    maxrows = max([counts.get(t, 0) for t in tables] + [0])
    return 2 if maxrows < (1 << (16 - tagbits)) else 4
def c_ResolutionScope(): return coded([0x00,0x1a,0x23,0x01], 2)
def c_TypeDefOrRef(): return coded([0x02,0x01,0x1b], 2)
def c_MemberRefParent(): return coded([0x02,0x01,0x1a,0x06,0x1b], 3)
def c_HasConstant(): return coded([0x04,0x08,0x17], 2)
def c_HasCustomAttribute(): return coded([0x06,0x04,0x01,0x02,0x08,0x09,0x0a,0x00,0x0e,0x17,0x14,0x11,0x1a,0x1b,0x20,0x23,0x26,0x27,0x28,0x2a,0x2c,0x2b], 5)
def c_CustomAttributeType(): return coded([0x06,0x0a], 3)
def c_HasDeclSecurity(): return coded([0x02,0x06,0x20], 2)
def c_HasFieldMarshal(): return coded([0x04,0x08], 1)
sizes = {}
sizes[0]=2+2+2+2+2
sizes[1]=c_ResolutionScope()+2+2
sizes[2]=4+2+2+c_TypeDefOrRef()+2+2
sizes[3]=2+2
sizes[4]=2+2+2
sizes[5]=2+2
sizes[6]=4+2+2+2+2+2
sizes[7]=2+2
sizes[8]=2+2+2
sizes[9]=2+c_TypeDefOrRef()
sizes[10]=c_MemberRefParent()+2+2
sizes[11]=2+c_HasConstant()+2
sizes[12]=c_HasCustomAttribute()+c_CustomAttributeType()+2
# offsets of tables 0..12
offs={}
cur=rowpos
for t in sorted(counts):
    if t>12: break
    if t not in sizes:
        raise Exception('unknown size '+str(t))
    offs[t]=cur; cur+=sizes[t]*counts[t]

# TypeRef names
typerefs={}
for i in range(counts[1]):
    r=offs[1]+i*sizes[1]
    scope, name_i, ns_i = struct.unpack_from('<HHH', d, r)
    typerefs[i+1]=(getstr(ns_i), getstr(name_i))
# MemberRef names
memberrefs={}
for i in range(counts[10]):
    r=offs[10]+i*sizes[10]
    cls, name_i, sig_i = struct.unpack_from('<HHH', d, r)
    # parent class: MemberRefParent coded 3 bits tags: TypeDef=0, TypeRef=1, ModuleRef=2, MethodDef=3, TypeSpec=4
    tag=cls&7; rid=cls>>3
    tname='?'
    if tag==1 and rid in typerefs:
        tname='.'.join(typerefs[rid])
    memberrefs[i+1]=(cls, tname, getstr(name_i))

# decode CustomAttribute blob for selected rows
def decode_ca(blob_bytes):
    # prolog 0x0001
    if len(blob_bytes)<2: return ''
    out=[]
    # parse simple strings/ints heuristic
    i=2
    while i < len(blob_bytes):
        # try length-prefixed utf8 string
        if i < len(blob_bytes) and blob_bytes[i] < 0x80 and i+1+blob_bytes[i] <= len(blob_bytes):
            ln=blob_bytes[i]
            s=blob_bytes[i+1:i+1+ln]
            try:
                ss=s.decode('utf-8')
                if all(c.isprintable() or c in '\r\n\t' for c in ss) and ln>0:
                    out.append(ss); i+=1+ln; continue
            except: pass
        i+=1
    return out

ca_rows = []
for i in range(counts[12]):
    r=offs[12]+i*sizes[12]
    parent, ctype, val = struct.unpack_from('<HHH', d, r)
    ptag = parent & 0x1F; prid = parent >> 5
    ctag = ctype & 7; crid = ctype >> 3
    if ctag==3: # MethodDef constructor
        attr_name = 'unknown'
    elif ctag==2: # MemberRef
        attr_name = memberrefs.get(crid, (0,'?','?'))[2]
    else:
        attr_name = f'ctag{ctag}'
    # print if parent is TypeDef 16 or MethodDef 66/67 or attr name contains Patch/Harmony
    if (ptag==0 and prid in (16,)) or (ptag==1 and prid in (66,67)) or any(k in attr_name for k in ['Harmony','Patch','Method','Target']):
        bv = getblob(val)
        print('CA', i+1, 'parenttag', ptag, 'parentid', prid, 'attr', attr_name, 'ctype', ctype, 'raw', bv.hex()[:120], 'strings', decode_ca(bv))
