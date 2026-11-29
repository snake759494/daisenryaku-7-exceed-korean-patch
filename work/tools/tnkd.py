"""TNKD 텍스처 덤프/교체.
이미지 블록: [16B 헤더: u16 x? ... +8:u16 w, +10:u16 h] [GIF IMAGE 태그(nloop=qwc)] [데이터]
팔레트(256색 RGBA, 알파 0x80=불투명)는 같은 형식으로 앞에 온다(크기 qwc=64), 16색은 qwc=4."""
import struct, sys, os, glob
from PIL import Image

def blocks(d):
    out = []
    for i in range(16, len(d) - 16, 16):
        lo, = struct.unpack_from('<Q', d, i)
        if (lo >> 58) & 3 != 2 or (lo & 0x7fff) == 0 or ((lo >> 16) & 0xffff) or ((lo >> 32) & 0x3ffffff): continue
        q = lo & 0x7fff
        if i + 16 + q * 16 > len(d): continue
        w, h = struct.unpack_from('<HH', d, i - 8)
        out.append(dict(hdr=i - 16, off=i + 16, qw=q, w=w, h=h))
    return out

def images(d):
    """(팔레트 블록, 인덱스 블록, bpp) 쌍"""
    B = blocks(d); res = []
    pal = None
    for b in B:
        n = b['qw'] * 16
        if n in (64, 1024) and b['w'] * b['h'] * 4 == n:
            pal = b; continue
        if pal is None: continue
        npal = pal['qw'] * 16 // 4
        bpp = 8 if npal == 256 else 4
        res.append((pal, b, bpp))
    return res

def sw(i): return (i & 0xe7) | ((i & 0x10) >> 1) | ((i & 0x08) << 1)
def palette(d, p, n):
    raw = d[p['off']:p['off'] + n * 4]
    pal = [(raw[i*4], raw[i*4+1], raw[i*4+2], min(255, raw[i*4+3] * 2)) for i in range(n)]
    if n == 256: pal = [pal[sw(i)] for i in range(256)]
    return pal

def decode(d, p, b, bpp):
    n = b['qw'] * 16
    pal = palette(d, p, 256 if bpp == 8 else 16)
    raw = d[b['off']:b['off'] + n]
    if bpp == 8: idx = raw
    else:
        idx = bytearray()
        for x in raw: idx += bytes((x & 15, x >> 4))
    w = b['w'] * (2 if bpp == 8 else 4); h = b['h']
    im = Image.new('RGBA', (w, h)); im.putdata([pal[i] for i in idx[:w * h]])
    return im

if __name__ == '__main__':
    src, od = sys.argv[1], sys.argv[2]
    os.makedirs(od, exist_ok=True)
    for f in glob.glob(src, recursive=True):
        if os.path.isdir(f): continue
        d = open(f, 'rb').read()
        if b'TNKD' not in d[:0x40] and b'TNKD' not in d[:0x200]: continue
        for k, (p, b, bpp) in enumerate(images(d)):
            try: im = decode(d, p, b, bpp)
            except Exception as e: print('ERR', f, e); continue
            name = f.replace('\\', '/').replace('/', '_').replace('.', '_') + f'_{k:02d}.png'
            im.save(os.path.join(od, name))
