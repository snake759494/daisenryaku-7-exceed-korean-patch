"""원본 ISO 에서 빌드에 필요한 파일을 work/ 아래로 추출한다.
  python tools/extract_originals.py <원본 ISO>
만드는 것: work/SLPS_254.64, work/ROMIMAGE.VFS, work/vfs/ (VFS 내부 파일 전체)."""
import os, sys, struct, hashlib
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, 'work'))
import vfs
SRC_SHA256 = '207ebb00b16d80eb4c87e97195fcba5f0c31acc2f36f6cede0e971cb59326709'
iso = sys.argv[1]
h = hashlib.sha256()
with open(iso, 'rb') as f:
    for b in iter(lambda: f.read(1 << 24), b''): h.update(b)
if h.hexdigest() != SRC_SHA256: sys.exit('원본 ISO SHA-256 불일치: ' + h.hexdigest())
f = open(iso, 'rb')
def ex(lba, size, out):
    f.seek(lba * 2048); open(os.path.join(R, 'work', out), 'wb').write(f.read(size))
ex(646831, 3831312, 'SLPS_254.64'); ex(525282, 110624768, 'ROMIMAGE.VFS')
d = open(os.path.join(R, 'work', 'ROMIMAGE.VFS'), 'rb').read()
for p, s, o, e in vfs.parse(d):
    fp = os.path.join(R, 'work', 'vfs' + p); os.makedirs(os.path.dirname(fp), exist_ok=True); open(fp, 'wb').write(d[o:o + s])
print('done')
