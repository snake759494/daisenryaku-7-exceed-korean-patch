"""한글패치 빌드: 번역(trans/out_*.json) -> 폰트·VFS 파일·ELF -> [KR].iso
사용: python tools/build_patch.py [--noiso]"""
import os, sys, json, glob, struct, re, collections
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, W); sys.path.insert(0, os.path.join(W, 'tools'))
os.chdir(W)
import mkfont, isobuild, vfs

LOG = open(os.path.join(W, 'build_log.txt'), 'w', encoding='utf-8')
def log(*a):
    print(*a, file=LOG)

# ---------------------------------------------------------------- 번역 로드
U = json.load(open('trans/units.json', encoding='utf-8'))
SITES = json.load(open('trans/sites.json', encoding='utf-8'))
KO = {}
for f in sorted(glob.glob('trans/out_*.json')):
    for k, v in json.load(open(f, encoding='utf-8')).items():
        KO[int(k)] = v
FIX = 'trans/fixes.json'      # 수동 수정 {id: ko}
if os.path.exists(FIX):
    for k, v in json.load(open(FIX, encoding='utf-8')).items(): KO[int(k)] = v
def ko_of(uid):
    t = KO.get(uid)
    return t if t is not None else U[uid]['ja']

# ---------------------------------------------------------------- 문자 집합 / 인코딩
JA_RE = re.compile('[ぁ-んァ-ヶ一-龠々]')
used_hangul = set()
for u in U:
    t = ko_of(u['id'])
    for c in t:
        if '가' <= c <= '힣': used_hangul.add(c)
HANGUL_ALL = mkfont.HANGUL
missing = sorted(c for c in used_hangul if c not in set(HANGUL_ALL))
if missing: print('KS X 1001 밖 음절:', ''.join(missing)); sys.exit(1)
hangul = [c for c in HANGUL_ALL if c in used_hangul]
FONT_MAX = 1808
font_bytes, KMAP, kept = mkfont.build_subset(hangul, FONT_MAX)
print(f'font: hangul {len(hangul)}, kept {kept}, total {len(hangul)+kept}, {len(font_bytes)} bytes')

def enc(s):
    out = bytearray()
    for c in s:
        if c in KMAP: out += struct.pack('>H', KMAP[c])
        elif ord(c) < 0x80: out.append(ord(c))
        else:
            b = c.encode('cp932'); out += b
    return bytes(out)

# ---------------------------------------------------------------- 문단 줄바꿈
def cw(c): return 8 if ord(c) < 0x80 or 0xff61 <= ord(c) <= 0xff9f else 16
def wrap(text, width):
    lines = []
    for para in text.split('\n'):
        if para == '': lines.append(''); continue
        cur = ''; curw = 0
        for word in re.split('( )', para):
            if word == '': continue
            ww = sum(cw(c) for c in word)
            if curw + ww <= width:
                cur += word; curw += ww; continue
            if word == ' ':
                lines.append(cur); cur = ''; curw = 0; continue
            if ww <= width and cur.strip():
                lines.append(cur.rstrip(' ')); cur = word; curw = ww; continue
            for c in word:   # 긴 단어는 글자 단위
                if curw + cw(c) > width: lines.append(cur); cur = ''; curw = 0
                cur += c; curw += cw(c)
        lines.append(cur.rstrip(' '))
    return '\r\n'.join(lines)

# ---------------------------------------------------------------- VFS 파일 패치
orig_vfs = open('ROMIMAGE.VFS', 'rb').read()
ENT = {p: (s, o) for p, s, o, e in vfs.parse(orig_vfs)}
files = {}
def getf(p):
    if p not in files:
        s, o = ENT[p]; files[p] = bytearray(orig_vfs[o:o + s])
    return files[p]
over = 0
for st in SITES:
    if st['file'] == 'ELF': continue
    u = U[st['unit']]; t = ko_of(u['id'])
    if st['kind'] == 'para':
        t = wrap(t, u['width'])
    b = enc(t)
    cap = st['cap']
    if len(b) > cap - 1:
        over += 1; log('OVER', st['file'], hex(st['off']), len(b), cap, t[:30])
        b = b[:cap - 1]
        if len(b) and b[-1] >= 0x80:   # 2바이트 문자 중간 절단 방지
            k = 0
            while k < len(b):
                k += 1 if b[k] < 0x80 else 2
            if k > len(b): b = b[:-1]
    d = getf(st['file'])
    d[st['off']:st['off'] + cap] = b + b'\0' * (cap - len(b))
# 반각 가나라 추출에서 빠진 제목(01-01 및 같은 맵)
HW = 'ﾌｧｰｽﾄ･ﾊﾞﾄﾙﾌｨｰﾙﾄﾞ'.encode('cp932')
for p_ in [p for p in ENT if p.endswith('.mpx')]:
    d = getf(p_)
    if bytes(d[0x12c:0x12c + len(HW) + 1]) == HW + bytes(1):
        b = enc('퍼스트 배틀필드'); d[0x12c:0x12c + 32] = b + bytes(32 - len(b)); log('HWTITLE', p_)
print('vfs text sites', len([s for s in SITES if s['file'] != 'ELF']), 'overflow', over)
files['/font/ds7.pkf'] = bytearray(font_bytes)

# ---------------------------------------------------------------- 이미지(TNKD) 한글화
import imgpatch, imgspecs, afs as afsmod
nimg = 0
for (apath, ent), specs in sorted(imgspecs.SPECS.items()):
    a = getf(apath)
    o_, s_ = afsmod.parse(bytes(a))[ent]
    newd = imgpatch.apply(bytes(a[o_:o_ + s_]), specs)
    assert len(newd) == s_
    a[o_:o_ + s_] = newd; nimg += len(specs)
print('images patched', nimg)

# ---------------------------------------------------------------- ELF
import elf_patch
elf = elf_patch.patch(U, SITES, ko_of, enc, log)

open('build_font.pkf', 'wb').write(font_bytes)
if '--noiso' not in sys.argv:
    isobuild.build({k: bytes(v) for k, v in files.items()}, elf)
LOG.close()
