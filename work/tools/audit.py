"""이미지 전수 검사: 모든 VFS 내 AFS 의 TNKD 이미지를 (패치 적용 후) 덤프.
tmpimg/audit/patched/  : 사양이 있는 이미지 (원본|패치 나란히)
tmpimg/audit/untouched/: 사양이 없는 이미지 (원본)
"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import afs, imgpatch, imgspecs, tnkd
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(W, 'tmpimg', 'audit')
SKIP = ('/system/system.afs#7', '/system/realfight', '/system/operator', '/system/mapchip', '/model/', '/unit', '/realfight/', '/system/commander')
for d in ('patched', 'untouched'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
files = sorted(glob.glob(os.path.join(W, 'vfs', '**', '*.afs'), recursive=True))
n = [0, 0]
for f in files:
    rel = '/' + os.path.relpath(f, os.path.join(W, 'vfs')).replace('\\', '/')
    raw = open(f, 'rb').read()
    if raw[:4] != b'AFS\0': continue
    for e, (o, s) in enumerate(afs.parse(raw)):
        key = '%s#%d' % (rel, e)
        if any(key.startswith(k) or rel.startswith(k) for k in SKIP): continue
        d = raw[o:o + s]
        try: imgs = tnkd.images(d)
        except Exception: continue
        specs = imgspecs.SPECS.get((rel, e), [])
        nd = imgpatch.apply(d, specs) if specs else d
        done = {sp['img'] for sp in specs}
        for k in range(len(imgs)):
            try:
                a = imgpatch.to_image(imgpatch.load(d, k))
            except Exception: continue
            if a.width * a.height > 1_500_000 or a.width < 8 or a.height < 8: continue
            name = '%s_%03d_%02d.png' % (rel.strip('/').replace('/', '_').replace('.afs', ''), e, k)
            if k in done:
                b = imgpatch.to_image(imgpatch.load(nd, k, imgs))
                c = Image.new('RGBA', (a.width * 2 + 6, a.height), (255, 0, 255, 255))
                c.paste(a, (0, 0)); c.paste(b, (a.width + 6, 0)); c.save(os.path.join(OUT, 'patched', name)); n[0] += 1
            else:
                a.save(os.path.join(OUT, 'untouched', name)); n[1] += 1
print('patched', n[0], 'untouched', n[1])
