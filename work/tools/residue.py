"""잔재 점수: 각 op 상자에서 원본 글자 픽셀(원본에서 주변과 다른 색) 중 패치 후에도 원본과 같은 색으로 남아 있고,
새 한글 마스크 밖에 있는 픽셀 수."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, imgpatch, imgspecs, afs, tnkd, cv2
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = []
for (ap, e), sps in imgspecs.SPECS.items():
    raw = open(os.path.join(W, 'vfs' + ap), 'rb').read(); o, s = afs.parse(raw)[e]; d = raw[o:o + s]
    imgs = tnkd.images(d)
    for sp in sps:
        a = np.array(imgpatch.to_image(imgpatch.load(d, sp['img'], imgs))).astype(int)
        ops = [dict(x) for x in sp['ops']]
        b = np.array(imgpatch.apply_ops(imgpatch.to_image(imgpatch.load(d, sp['img'], imgs)), ops)).astype(int)
        for op in ops:
            x, y, w, h = op['box']
            if not op.get('text', '').strip(): continue
            A = a[y:y + h, x:x + w]; B = b[y:y + h, x:x + w]
            if A.size == 0: continue
            g = A[:, :, :3].sum(2).astype(np.uint8 if False else np.int32)
            med = cv2.medianBlur(np.clip(g // 3, 0, 255).astype(np.uint8), 5).astype(int) * 3
            txt = (np.abs(g - med) > 90) & (A[:, :, 3] > 60)
            fg = np.array(op.get('fg', [255, 255, 255]))
            same = (np.abs(A - B).sum(2) == 0)
            newtxt = ((B[:, :, :3] - fg) ** 2).sum(2) < 6000
            ol = op.get('ol')
            if ol: newtxt |= ((B[:, :, :3] - np.array(ol)) ** 2).sum(2) < 6000
            newtxt = cv2.dilate(newtxt.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
            r = (txt & same & ~newtxt).sum()
            res.append((int(r), ap, e, sp['img'], op['box'], op['text']))
res.sort(reverse=True)
for r in res[:60]: print(r)
