"""TNKD 텍스처 한글화 도구.
  python tools/imgpatch.py boxes <afs내 파일경로(vfs기준, 예: /system/system.afs#3)> <이미지번호> [out.png]
      글자 영역 후보 상자를 자동 검출해 번호를 그린 확대 이미지를 만든다.
  라이브러리: apply(data, specs) -> 새 data (같은 크기, 팔레트 유지, 인덱스만 교체)
spec = {"img":k, "ops":[{"box":[x,y,w,h], "text":"한글", "size":px, "bold":1, "align":"c", "vert":0,
                           "fg":[r,g,b], "ol":[r,g,b] or null, "bg":"row|left|right|none"}]}"""
import os, sys, json, struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tnkd
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.environ.get('DS7_FONTS', os.path.dirname(W))
FONTS = {0: os.path.join(ROOT, 'NanumSquareNeo-cBd.ttf'), 1: os.path.join(ROOT, 'NanumSquareNeo-dEb.ttf'),
         2: os.path.join(ROOT, 'NanumSquareNeo-eHv.ttf'), 3: os.path.join(ROOT, 'NanumSquareNeo-bRg.ttf')}
GALMURI = os.path.join(W, 'fonts', 'Galmuri11.ttf')

def load(d, k, imgs=None):
    p, b, bpp = (imgs or tnkd.images(d))[k]
    n = b['qw'] * 16
    pal = tnkd.palette(d, p, 256 if bpp == 8 else 16)
    raw = d[b['off']:b['off'] + n]
    if bpp == 8: idx = list(raw)
    else:
        idx = []
        for x in raw: idx += [x & 15, x >> 4]
    w = b['w'] * (2 if bpp == 8 else 4); h = b['h']
    return dict(p=p, b=b, bpp=bpp, pal=pal, idx=idx, w=w, h=h)

def to_image(T):
    im = Image.new('RGBA', (T['w'], T['h'])); im.putdata([T['pal'][i] for i in T['idx'][:T['w'] * T['h']]]); return im

def store(d, T, im):
    """RGBA 이미지 -> 팔레트 인덱스(가장 가까운 색) -> d 에 기록"""
    pal = T['pal']; cache = {}
    def near(c):
        if c in cache: return cache[c]
        r, g, b, a = c
        best = min(range(len(pal)), key=lambda i: (pal[i][0]-r)**2 + (pal[i][1]-g)**2 + (pal[i][2]-b)**2 + 2*(pal[i][3]-a)**2)
        cache[c] = best; return best
    idx = [near(c) for c in im.getdata()]
    d = bytearray(d); b = T['b']
    if T['bpp'] == 8: raw = bytes(idx)
    else: raw = bytes(idx[i] | (idx[i+1] << 4) for i in range(0, len(idx), 2))
    d[b['off']:b['off'] + len(raw)] = raw
    return bytes(d)

def dist(a, b): return sum((x - y) ** 2 for x, y in zip(a[:3], b[:3])) + (a[3] - b[3]) ** 2

def detect(im, thr=2500):
    w, h = im.size; px = im.load()
    rows = []
    for y in range(h):
        cnt = {}
        for x in range(w): cnt[px[x, y]] = cnt.get(px[x, y], 0) + 1
        rows.append(max(cnt, key=cnt.get))
    mask = [[dist(px[x, y], rows[y]) > thr for x in range(w)] for y in range(h)]
    boxes = []
    y = 0
    while y < h:
        if not any(mask[y]): y += 1; continue
        y0 = y
        while y < h and any(mask[y]): y += 1
        y1 = y
        cols = [any(mask[yy][x] for yy in range(y0, y1)) for x in range(w)]
        x = 0
        while x < w:
            if not cols[x]: x += 1; continue
            x0 = x; gap = 0
            while x < w and gap < 7:
                gap = 0 if cols[x] else gap + 1; x += 1
            boxes.append([x0, y0, x - gap - x0, y1 - y0])
    return [b for b in boxes if b[2] >= 4 and b[3] >= 5]

def render_text(size_wh, text, px, bold, vert=False, font=None):
    w, h = size_wh
    fpath = font or FONTS[bold]
    f = ImageFont.truetype(fpath, px)
    if not vert:
        L = Image.new('L', (w * 3, h * 3), 0); dr = ImageDraw.Draw(L)
        bb = dr.textbbox((0, 0), text, font=f)
        return L, f, bb
    return None


def smart_erase(im, op):
    """원문 글자 픽셀 자체를 찾아 지운다. 반환: (새 이미지, 측정된 원문 bbox(상자 기준) or None)"""
    import numpy as np, cv2
    W_, H_ = im.size; x, y, w, h = op['box']; pad = op.get('pad', 3); rg = 7
    X0, Y0, X1, Y1 = max(0, x - pad), max(0, y - pad), min(W_, x + w + pad), min(H_, y + h + pad)
    A0, B0, A1, B1 = max(0, X0 - rg), max(0, Y0 - rg), min(W_, X1 + rg), min(H_, Y1 + rg)
    a = np.array(im).astype(np.int32)
    key = (a[:, :, 0] << 24) | (a[:, :, 1] << 16) | (a[:, :, 2] << 8) | a[:, :, 3]
    inbox = np.zeros(key.shape, bool); inbox[y:y + h, x:x + w] = True
    R = np.zeros(key.shape, bool); R[Y0:Y1, X0:X1] = True
    ring = np.zeros(key.shape, bool); ring[B0:B1, A0:A1] = True; ring &= ~R
    kb, cb = np.unique(key[inbox], return_counts=True); kr, cr = np.unique(key[ring], return_counts=True)
    rmap = dict(zip(kr.tolist(), cr.tolist()))
    ab = max(1, inbox.sum()); ar = max(1, ring.sum())
    T = set()
    fg = op.get('fg')
    for k, c in zip(kb.tolist(), cb.tolist()):
        fin = c / ab; fout = rmap.get(k, 0) / ar
        if c >= 2 and fin > 2.5 * fout + 0.002 and fin < op.get('bgfrac', 0.22): T.add(k)
    if fg is not None:
        d = ((a[:, :, :3] - np.array(fg)) ** 2).sum(2)
        near = (d < op.get('fgnear2', 5000)) & (a[:, :, 3] > 60)
    else: near = np.zeros(key.shape, bool)
    whole = np.zeros(key.shape, bool); whole[B0:B1, A0:A1] = True
    transp = (a[whole][:, 3] < 40).mean() > 0.35
    if op.get('inks') is not None:
        m = np.zeros(key.shape, bool)
        for ik in op['inks']:
            m |= ((a[:, :, :3] - np.array(ik[:3])) ** 2).sum(2) < op.get('inktol', 2500)
        m &= R
        transp = False
    elif transp: m = R & (a[:, :, 3] > 0)
    else: m = (np.isin(key, list(T)) | near) & R & (a[:, :, 3] > 20)
    # 상자와 닿는 덩어리만
    n, lab = cv2.connectedComponents(m.astype(np.uint8), connectivity=8)
    keep = set(np.unique(lab[inbox & m]).tolist()) - {0}
    if op.get('inks') is None: m = np.isin(lab, list(keep)) & R
    m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & R
    if not m.any(): return im, None
    ys, xs = np.where(m)
    meas = (xs.min() - x, ys.min() - y, xs.max() + 1 - x, ys.max() + 1 - y)
    out = a.copy()
    if transp:
        out[m] = 0
    else:
        nb = len(kr)
        if nb > op.get('texcolors', 40):
            rgb = np.ascontiguousarray(a[B0:B1, A0:A1, :3].astype(np.uint8))
            res = cv2.inpaint(rgb, (m[B0:B1, A0:A1] * 255).astype(np.uint8), 2, cv2.INPAINT_TELEA)
            sub = out[B0:B1, A0:A1]; mm = m[B0:B1, A0:A1]
            sub[mm, :3] = res[mm]; sub[mm, 3] = 255
        else:
            for yy in range(Y0, Y1):
                cols = np.where(m[yy, X0:X1])[0] + X0
                if len(cols) == 0: continue
                for xx in cols:
                    l = xx - 1
                    while l >= A0 and m[yy, l]: l -= 1
                    r = xx + 1
                    while r < A1 and m[yy, r]: r += 1
                    cand = []
                    if l >= A0: cand.append((xx - l, a[yy, l]))
                    if r < A1: cand.append((r - xx, a[yy, r]))
                    if len(cand) == 2 and tuple(cand[0][1]) != tuple(cand[1][1]):
                        # 좌우가 다르면 위아래도 보고 다수결
                        u = yy - 1
                        while u >= B0 and m[u, xx]: u -= 1
                        dn = yy + 1
                        while dn < B1 and m[dn, xx]: dn += 1
                        ks = [tuple(c[1]) for c in cand]
                        if u >= B0: ks.append(tuple(a[u, xx]))
                        if dn < B1: ks.append(tuple(a[dn, xx]))
                        best = max(set(ks), key=ks.count)
                        if ks.count(best) >= 2: out[yy, xx] = best; continue
                    if not cand:
                        u = yy - 1
                        while u >= B0 and m[u, xx]: u -= 1
                        dn = yy + 1
                        while dn < B1 and m[dn, xx]: dn += 1
                        if u >= B0: cand.append((yy - u, a[u, xx]))
                        if dn < B1: cand.append((dn - yy, a[dn, xx]))
                    if not cand: continue
                    out[yy, xx] = min(cand, key=lambda t: t[0])[1]
    return Image.fromarray(out.astype(np.uint8), 'RGBA').copy(), meas

def vfill_erase(im, op):
    """상자 안에서 글자색(fg)에 가까운 픽셀을 찾아, 같은 열의 위·아래 배경 픽셀로 선형 보간해 지운다."""
    import numpy as np
    a = np.array(im).astype(np.int32); x, y, w, h = op['box']; H_, W_ = a.shape[:2]
    sub = a[y:y + h, x:x + w]
    if op.get('ink') == 'hole': m = sub[:, :, 3] < 128
    else:
        fg = np.array(op.get('ink', op.get('fg')))
        m = ((sub[:, :, :3] - fg) ** 2).sum(2) < op.get('inktol', 9000)
    import cv2
    m = cv2.dilate(m.astype(np.uint8), np.ones((op.get('dk', 3), op.get('dk', 3)), np.uint8)).astype(bool)
    for cx in range(w):
        col = m[:, cx]
        if not col.any(): continue
        yy = 0
        while yy < h:
            if not col[yy]: yy += 1; continue
            y0 = yy
            while yy < h and col[yy]: yy += 1
            y1 = yy
            top = a[y + y0 - 1, x + cx] if y + y0 - 1 >= 0 else None
            bot = a[y + y1, x + cx] if y + y1 < H_ else None
            if top is None: top = bot
            if bot is None: bot = top
            n = y1 - y0 + 1
            for i, ry in enumerate(range(y0, y1)):
                t = (i + 1) / n
                a[y + ry, x + cx] = (top * (1 - t) + bot * t).astype(np.int32)
    return Image.fromarray(a.astype(np.uint8), 'RGBA').copy()

def apply_ops(im, ops):
    im = im.copy(); W_, H_ = im.size
    # 1단계: 모든 원문을 먼저 지운다(새로 그린 한글이 다음 지우기에 섞이지 않도록)
    for op in ops:
        bm = op.get('bg', 'inpaint')
        bw_, bh_ = op['box'][2], op['box'][3]
        auto = op.get('smart', None)
        if auto is None: auto = False
        if bm == 'vfill':
            im = vfill_erase(im, op); op['_erased'] = True; op['_smart'] = None; continue
        if auto and bm != 'none':
            im, op['_smart'] = smart_erase(im, op)
            op['_erased'] = True
    im = im.copy(); px = im.load()
    for op in ops:
        x, y, w, h = op['box']
        bgmode = op.get('bg', 'inpaint')
        orig = im.crop((x, y, x + w, y + h))
        smart_meas = None
        if op.get('_erased'):
            smart_meas = op.get('_smart'); bgmode = 'none'
            orig = im.crop((x, y, x + w, y + h))
        if bgmode == 'inpaint':
            cnt = {}
            for c in orig.getdata(): cnt[c] = cnt.get(c, 0) + 1
            if max(cnt, key=cnt.get)[3] < 40: bgmode = 'clear'
        orig_clear = bgmode == 'clear'
        if bgmode == 'clear':
            if 'fg' not in op:
                vis = [c for c in orig.getdata() if c[3] > 200]
                op['fg'] = list(max(vis, key=lambda c: sum(c[:3]))[:3]) if vis else [255, 255, 255]
            ex = op.get('extend', 0)
            for yy in range(max(0, y), min(y + h, H_)):
                for xx in range(max(0, x - ex), min(x + w + ex, W_)): px[xx, yy] = (0, 0, 0, 0)
            bgmode = 'none'
        if bgmode == 'inpaint':
            import numpy as np, cv2
            ex = op.get('extend', 0)
            x0, y0, x1, y1 = max(0, x - ex), max(0, y - 1), min(W_, x + w + ex), min(H_, y + h + 1)
            P = 4
            X0, Y0, X1, Y1 = max(0, x0 - P), max(0, y0 - P), min(W_, x1 + P), min(H_, y1 + P)
            reg = np.array(im.crop((X0, Y0, X1, Y1)))
            rgb = np.ascontiguousarray(reg[:, :, :3]); al = reg[:, :, 3]
            g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.int16)
            med = cv2.medianBlur(g.astype(np.uint8), op.get('mk', 9)).astype(np.int16)
            m = (np.abs(g - med) > op.get('thr', 18)).astype(np.uint8)
            inner = np.zeros_like(m); inner[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 1
            m = m * inner
            if 'fg' not in op:
                sel = rgb[(m > 0) & (g > med)] if op.get('dark', 0) == 0 else rgb[(m > 0) & (g < med)]
                if len(sel):
                    lum = sel.sum(1); top = sel[lum >= np.percentile(lum, 70 if op.get('dark', 0) == 0 else 0)]
                    if op.get('dark', 0): top = sel[lum <= np.percentile(lum, 30)]
                    op['fg'] = [int(v) for v in top.mean(0)]
                else: op['fg'] = [255, 255, 255]
            m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=op.get('dil', 2)) * inner
            out = cv2.inpaint(rgb, m * 255, 3, cv2.INPAINT_TELEA)
            reg2 = np.dstack([out, al])
            im.paste(Image.fromarray(reg2.astype(np.uint8), 'RGBA'), (X0, Y0))
            px = im.load()
            op.setdefault('ol', None)
        elif bgmode == 'text':
            # 글자색(fg)과 배경색(bg0) 추정 후, fg 에 더 가까운 픽셀만 그 행의 배경 최빈색으로 교체
            cnt = {}
            for c in orig.getdata(): cnt[c] = cnt.get(c, 0) + 1
            bg0 = max(cnt, key=cnt.get)
            cols = sorted(cnt, key=cnt.get, reverse=True)[:8]
            fgc = tuple(op['fg']) + (255,) if 'fg' in op else max(cols, key=lambda c: dist(c, bg0))
            if 'fg' not in op: op['fg'] = list(fgc[:3])
            def istext(c):
                if c[3] < 60: return False
                return dist(c, fgc) < dist(c, bg0) * op.get('tk', 1.0)
            ex = op.get('extend', 0)
            for yy in range(y, min(y + h, H_)):
                xs = range(max(0, x - ex), min(x + w + ex, W_))
                cnt = {}
                for xx in xs:
                    c = px[xx, yy]
                    if not istext(c): cnt[c] = cnt.get(c, 0) + 1
                rb = max(cnt, key=cnt.get) if cnt else bg0
                for xx in xs:
                    if istext(px[xx, yy]): px[xx, yy] = rb
            # 글자 가장자리 반투명 잔여(안티앨리어스) 한 번 더: 이웃이 바뀐 픽셀
            op.setdefault('ol', None)
        elif bgmode != 'none':
            for yy in range(y, min(y + h, H_)):
                if bgmode == 'copy':
                    sx, sw = op['src']
                    for xx in range(x, min(x + w, W_)): px[xx, yy] = px[sx + (xx - x) % sw, yy]
                    continue
                if bgmode == 'mode':
                    cnt = {}
                    ex = op.get('extend', 0)
                    fgt = tuple(op['fg']) + (255,) if 'fg' in op else None
                    for xx in range(max(0, x - ex), min(x + w + ex, W_)):
                        c0 = px[xx, yy]
                        if fgt and dist(c0, fgt) < op.get('fgd', 9000): continue
                        cnt[c0] = cnt.get(c0, 0) + 1
                    if not cnt: cnt = {px[min(W_ - 1, max(0, x - 1)), yy]: 1}
                    c = max(cnt, key=cnt.get)
                    for xx in range(max(0, x - ex), min(x + w + ex, W_)): px[xx, yy] = c
                    continue
                elif bgmode == 'right': c = px[min(x + w, W_ - 1), yy]
                elif bgmode == 'left': c = px[max(x - 1, 0), yy]
                elif isinstance(bgmode, list): c = tuple(bgmode)
                elif bgmode == 'at': c = px[op['at'][0], op['at'][1]]
                else:
                    l = px[max(x - 1, 0), yy]; r = px[min(x + w, W_ - 1), yy]
                    c = l if (sum(l[:3]) <= sum(r[:3]) or op.get('bgdark') == 0) else r
                    if op.get('bgpick') == 'r': c = r
                for xx in range(x, min(x + w, W_)): px[xx, yy] = c
        # 색 자동 추출
        if 'fg' not in op or op.get('ol', 'auto') == 'auto':
            bgc = px[max(x - 1, 0), y + h // 2]
            cnt = {}
            for c in orig.getdata():
                if dist(c, bgc) > 4000: cnt[c] = cnt.get(c, 0) + 1
            cols = sorted(cnt, key=cnt.get, reverse=True)[:6]
            if 'fg' not in op:
                op['fg'] = list(max(cols, key=lambda c: abs(sum(c[:3]) - sum(bgc[:3])))[:3]) if cols else [255, 255, 255]
            if op.get('ol', 'auto') == 'auto': op['ol'] = None
        text = op['text']; size = op.get('size') or max(8, int(h * 0.9))
        tb = None
        if smart_meas is not None and op.get('fit', True) and text.strip() and not op.get('rot') and not op.get('vert'):
            mx0, my0, mx1, my1 = smart_meas
            mx0 = max(0, mx0); my0 = max(0, my0); mx1 = min(w, mx1); my1 = min(h, my1)
            if op.get('ol'): mx0 += 1; my0 += 1; mx1 -= 1; my1 -= 1
            else: mx0 += 1; my0 += 1; mx1 -= 1; my1 -= 1
            if mx1 - mx0 > 3 and my1 - my0 > 3: tb = (mx0, my0, mx1, my1); op['_measured'] = tb
        elif op.get('fit', True) and text.strip() and not op.get('rot') and not op.get('vert'):
            now = im.crop((x, y, x + w, y + h)); a0 = orig.load(); a1 = now.load()
            xs = []; ys = []
            for yy in range(h):
                for xx in range(w):
                    c0 = a0[xx, yy]; c1 = a1[xx, yy]
                    if bgmode == 'clear' or orig_clear:
                        hit = c0[3] > 60
                    else:
                        fgc = tuple(op.get('fg', (255, 255, 255))) + (255,)
                        hit = dist(c0, c1) > op.get('fitthr', 1500) and dist(c0, fgc) * 1.3 < dist(c1, fgc) and dist(c0, fgc) < op.get('fgnear', 9000)
                    if hit: xs.append(xx); ys.append(yy)
            def span(vals, n, gapmax):
                cnt = [0] * n
                for v in vals: cnt[v] += 1
                groups = []; cur = None; gap = 0
                for i in range(n):
                    if cnt[i]:
                        if cur is None: cur = [i, i, 0]
                        cur[1] = i; cur[2] += cnt[i]; gap = 0
                    elif cur is not None:
                        gap += 1
                        if gap > gapmax: groups.append(cur); cur = None
                if cur: groups.append(cur)
                tot = sum(g[2] for g in groups)
                keep = [g for g in groups if g[2] >= tot * 0.08]
                return min(g[0] for g in keep), max(g[1] for g in keep) + 1
            if len(xs) >= 4:
                gx = op.get('fitgap', max(4, h // 3))
                x0_, x1_ = span(xs, w, gx); y0_, y1_ = span(ys, h, 2)
                tb = (x0_, y0_, x1_, y1_)
                if op.get('ol') and y1_ - y0_ > 6: tb = (x0_ + 1, y0_ + 1, x1_ - 1, y1_ - 1)
                op['_measured'] = tb
        font = GALMURI if op.get('pixel') else FONTS[op.get('bold', 1)]
        S = 4
        f = ImageFont.truetype(font, size * S)
        if op.get('rot'):
            # 가로 문장을 그려 시계 방향 90° 회전 (게임이 반시계로 돌려 표시)
            H2, W2 = w * S, h * S
            T = Image.new('L', (W2, H2), 0); dt = ImageDraw.Draw(T)
            bb = dt.textbbox((0, 0), text, font=f); tw = bb[2] - bb[0]; th = bb[3] - bb[1]
            if tw > W2 - 2 * S:
                T2 = Image.new('L', (tw + 8, H2), 0); ImageDraw.Draw(T2).text((4 - bb[0], (H2 - th) // 2 - bb[1]), text, font=f, fill=255)
                T2 = T2.resize((W2 - 2 * S, H2), Image.LANCZOS); T.paste(T2, (S, 0))
            else:
                al = op.get('align', 'c')
                ox = (W2 - tw) // 2 - bb[0] if al == 'c' else S - bb[0]
                dt.text((ox, (H2 - th) // 2 - bb[1]), text, font=f, fill=255)
            L = T.rotate(-90, expand=True)
            if op.get('rotfit'):
                F = ImageFont.truetype(font, 160)
                T = Image.new('L', (160 * (len(text) + 2), 240), 0); ImageDraw.Draw(T).text((20, 20), text, font=F, fill=255)
                T = T.crop(T.getbbox())
                cw = (w - 8) * S; ln = (h - 6) * S
                k = cw / T.height; tl = min(ln, T.width * k * 1.6)
                T = T.resize((int(tl), int(cw)), Image.LANCZOS).rotate(-90, expand=True)
                L = Image.new('L', (w * S, h * S), 0); L.paste(T, ((w * S - T.width) // 2, max(3 * S, (h * S - T.height) // 2)))
        elif op.get('vert'):
            # 세로쓰기: 글자를 위에서 아래로
            chars = list(text); ch = size * S * 1.08
            L = Image.new('L', (w * S, h * S), 0); dr = ImageDraw.Draw(L)
            adv = [ch * 0.4 if c == ' ' else ch for c in chars]
            tot = sum(adv); yy = (h * S - tot) / 2
            for c, a in zip(chars, adv):
                if c != ' ':
                    if c in '「」':
                        cc = c; Lc = Image.new('L', (int(ch) + 8, int(ch) + 8), 0); dc = ImageDraw.Draw(Lc)
                        bb = dc.textbbox((0, 0), cc, font=f); dc.text((4 - bb[0] + (ch - (bb[2]-bb[0])) / 2, 4 - bb[1] + (ch - (bb[3]-bb[1])) / 2), cc, font=f, fill=255)
                        Lc = Lc.rotate(-90); L.paste(Lc, (int((w * S - Lc.width) / 2), int(yy) - 4))
                    else:
                        bb = dr.textbbox((0, 0), c, font=f)
                        dr.text(((w * S - (bb[2] - bb[0])) // 2 - bb[0], yy - bb[1] + (ch - (bb[3] - bb[1])) / 2), c, font=f, fill=255)
                yy += a
        elif tb is not None:
            bx0, by0, bx1, by1 = tb; bw = bx1 - bx0; bh = by1 - by0
            F = ImageFont.truetype(font, 160)
            T = Image.new('L', (160 * (len(text) + 2), 240), 0); ImageDraw.Draw(T).text((20, 20), text, font=F, fill=255)
            ib = T.getbbox(); T = T.crop(ib)
            th_ = bh * S; k = th_ / T.height
            tw_ = T.width * k
            maxw = bw * S if op.get('fitw', 'box') == 'bbox' else max(bw, w - 2 if op.get('align', 'c') == 'c' else w - bx0 - 1) * S
            if tw_ > bw * S:
                tw_ = max(bw * S, min(tw_ * 0.85, maxw))
            if tw_ > maxw: tw_ = maxw
            T = T.resize((max(1, int(round(tw_))), max(1, int(round(th_)))), Image.LANCZOS)
            L = Image.new('L', (w * S, h * S), 0)
            al = op.get('align', 'c')
            if al == 'l': ox = bx0 * S
            elif al == 'r': ox = bx1 * S - T.width
            else: ox = int((bx0 + bx1) * S / 2 - T.width / 2)
            ox = max(0, min(ox, w * S - T.width))
            L.paste(T, (ox, by0 * S))
        else:
            L = Image.new('L', (w * S, h * S), 0); dr = ImageDraw.Draw(L)
            bb = dr.textbbox((0, 0), text, font=f)
            tw = bb[2] - bb[0]; th = bb[3] - bb[1]
            sx = min(1.0, (w * S - 2 * S) / max(tw, 1))
            if sx < 1.0:  # 장평 축소
                T = Image.new('L', (tw + 4, th + 4 + S * 2), 0); ImageDraw.Draw(T).text((-bb[0] + 2, -bb[1] + 2), text, font=f, fill=255)
                T = T.resize((max(1, int(T.width * sx)), T.height), Image.LANCZOS)
                al = op.get('align', 'c')
                ox = (w * S - T.width) // 2 if al == 'c' else (S if al == 'l' else w * S - T.width - S)
                L.paste(T, (ox, (h * S - T.height) // 2 + op.get('dy', 0) * S))
            else:
                al = op.get('align', 'c')
                ox = (w * S - tw) // 2 - bb[0] if al == 'c' else (S - bb[0] if al == 'l' else w * S - tw - S - bb[0])
                dr.text((ox, (h * S - th) // 2 - bb[1] + op.get('dy', 0) * S), text, font=f, fill=255)
        if op.get('italic'):
            sh = op['italic']
            L = L.transform(L.size, Image.AFFINE, (1, sh, -sh * L.height / 2, 0, 1, 0), Image.BICUBIC)
        mask = L.resize((w, h), Image.LANCZOS)
        if op.get('ol'):
            olm = mask.point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(3))
            layer = Image.new('RGBA', (w, h), tuple(op['ol']) + (255,))
            base = im.crop((x, y, x + w, y + h)); base.paste(layer, (0, 0), olm); im.paste(base, (x, y))
        if op.get('hole'):
            import numpy as np
            base = np.array(im.crop((x, y, x + w, y + h))); mk = np.array(mask) > 110
            base[mk] = 0; im.paste(Image.fromarray(base, 'RGBA'), (x, y))
        else:
            layer = Image.new('RGBA', (w, h), tuple(op['fg']) + (255,))
            base = im.crop((x, y, x + w, y + h)); base.paste(layer, (0, 0), mask); im.paste(base, (x, y))
        px = im.load()
    return im

def apply(d, specs):
    imgs = tnkd.images(d) if specs else None
    for sp in specs:
        T = load(d, sp['img'], imgs); im = to_image(T)
        im = apply_ops(im, [dict(o) for o in sp['ops']])
        d = store(d, T, im)
    return d

def boxes_png(d, k, out, scale=3):
    T = load(d, k); im = to_image(T)
    B = detect(im)
    bg = Image.new('RGBA', im.size, (40, 40, 40, 255)); bg.alpha_composite(im)
    big = bg.resize((im.width * scale, im.height * scale), Image.NEAREST); dr = ImageDraw.Draw(big)
    for i, (x, y, w, h) in enumerate(B):
        dr.rectangle([x * scale, y * scale, (x + w) * scale - 1, (y + h) * scale - 1], outline=(255, 0, 255))
        dr.text((x * scale + 1, y * scale), str(i), fill=(0, 255, 0))
    big.convert('RGB').save(out)
    return B

if __name__ == '__main__':
    if sys.argv[1] == 'boxes':
        d = open(sys.argv[2], 'rb').read(); k = int(sys.argv[3])
        B = boxes_png(d, k, sys.argv[4] if len(sys.argv) > 4 else 'boxes.png')
        for i, b in enumerate(B): print(i, b)
