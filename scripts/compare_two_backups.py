import os, hashlib

a = r'c:\Users\hanji\Downloads\Compressed\云雨殇歌fans抢先体验'
b = r'c:\Users\hanji\Downloads\Compressed\public-main\yunyuv0.1.27\云雨殇歌fans抢先体验'

def md5(path):
    h = hashlib.md5()
    with open(path,'rb') as f:
        for ch in iter(lambda: f.read(1<<20), b''): h.update(ch)
    return h.hexdigest()

def tree(root):
    res = {}
    for dp, dn, fns in os.walk(root):
        for fn in fns:
            fp = os.path.join(dp, fn)
            rel = os.path.relpath(fp, root).replace('\\','/')
            res[rel] = (os.path.getsize(fp), fp)
    return res

common = ['云雨殇歌Onlyfans版V0.1.23','云雨殇歌公众版V0.1.26（必装）','大型剧情模组适配包']
for sub in common:
    ta = tree(os.path.join(a, sub))
    tb = tree(os.path.join(b, sub))
    ka, kb = set(ta), set(tb)
    only_a = sorted(ka - kb)
    only_b = sorted(kb - ka)
    both = sorted(ka & kb)
    diff = []
    same = 0
    for rel in both:
        sa, pa = ta[rel]; sb, pb = tb[rel]
        if sa != sb:
            diff.append((rel, f'size {sa} vs {sb}'))
        else:
            if md5(pa) != md5(pb):
                diff.append((rel, 'md5 differ'))
            else:
                same += 1
    print(f'=== {sub} ===')
    print(f'  backup A files={len(ta)}  public B files={len(tb)}')
    print(f'  identical={same}  diff={len(diff)}  only_in_A={len(only_a)}  only_in_B={len(only_b)}')
    if diff:
        for x in diff[:30]: print('    DIFF:', x)
    if only_a:
        for x in only_a[:30]: print('    ONLY_A:', x)
    if only_b:
        for x in only_b[:30]: print('    ONLY_B:', x)

# top-level-only dirs in B
dirs_a = set(os.listdir(a))
dirs_b = set(os.listdir(b))
print('\ntop-level only in B:', sorted(dirs_b - dirs_a))
print('top-level only in A:', sorted(dirs_a - dirs_b))
