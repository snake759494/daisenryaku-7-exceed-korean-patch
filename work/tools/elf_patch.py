"""ELF 문자열 교체.
1) 번역문이 원래 안전 슬롯(문자열 끝을 8바이트 정렬한 곳과 다음 비영(非0) 바이트 중 가까운 곳)에 들어가면 제자리.
2) 안 들어가면
   - 참조가 포인터 워드(W)뿐: 새 PT_LOAD 세그먼트(BSS 뒤)로 이동, 워드 갱신.
   - 코드 lo 참조(L: lui 공유 가능 → lo 만 수정)/gp 참조(G): 같은 64KB 창 안의 빈 공간으로 이동.
     빈 공간 = 이동한 문자열의 옛 슬롯 + 제자리 문자열의 남는 꼬리. 부족하면 같은 창의 W 전용 문자열을 세그먼트로 내보내 공간 확보.
   - 참조 없음: 슬롯에 맞게 잘라 제자리(번역 단계에서 max 로 제한됨).
3) 힙 시작(0x528F0C)을 새 세그먼트 뒤로: 0x1001D0/D8, 0x1002D0/D8 의 lui/addiu, 데이터 워드 0x376730.
   0x100120 의 같은 값은 crt0 의 BSS 초기화 끝이므로 그대로 둔다."""
import json, struct, os
W_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GP = 0x4a6ef0
OLD_HEAP = 0x528f0c
SEG_VA = 0x52a000
def off2va(o): return o + 0xff000 if o >= 0x161f80 else o - 0x1000 + 0x100000
def va2off(v): return v - 0xff000 if v >= 0x260f80 else v - 0x100000 + 0x1000
def a8(x): return (x + 7) & ~7

def patch(U, SITES, ko_of, enc, log):
    E = bytearray(open(os.path.join(W_, 'SLPS_254.64'), 'rb').read())
    orig = bytes(E)
    R = {r['off']: r for r in json.load(open(os.path.join(W_, 'elf_scan.json'), encoding='utf-8'))}
    tr = {}
    for st in SITES:
        if st['file'] == 'ELF':
            u = U[st['unit']]; t = ko_of(u['id'])
            if t != u['ja']: tr[st['off']] = enc(t) + b'\0'
    # 안전 슬롯
    def safe_slot(r):
        o = r['off']; end = o + r['len'] + 1
        k = end
        while k < len(orig) and orig[k] == 0 and k < a8(off2va(end)) - off2va(end) + end: k += 1
        return k - o
    free = []          # (va_start, va_end)
    moved_seg = []     # (off, bytes)
    need_win = []      # (off, bytes, lo_va, hi_va)
    stats = dict(inplace=0, seg=0, win=0, trunc=0)
    for o, b in sorted(tr.items()):
        r = R[o]; slot = safe_slot(r); va = off2va(o)
        kinds = set(x[0] for x in r['refs'])
        if len(b) <= slot:
            E[o:o + slot] = b + b'\0' * (slot - len(b)); stats['inplace'] += 1
            if slot - len(b) >= 4 and kinds: free.append((a8(va + len(b)), va + slot))
            continue
        if not kinds:
            bb = b[:slot - 1]
            while True:   # 2바이트 경계 보정
                k = 0
                while k < len(bb): k += 1 if bb[k] < 0x80 else 2
                if k == len(bb): break
                bb = bb[:-1]
            E[o:o + slot] = bb + b'\0' * (slot - len(bb)); stats['trunc'] += 1
            log('TRUNC', hex(o), r['ja'][:20]); continue
        E[o:o + slot] = b'\0' * slot
        free.append((va, va + slot))
        if kinds == {'W'}:
            moved_seg.append((o, b))
        else:
            lo, hi = -1 << 40, 1 << 40
            for x in r['refs']:
                if x[0] == 'L':
                    h = x[2] << 16
                    op = struct.unpack_from('<I', orig, x[1])[0] >> 26
                    if op == 0xd: lo, hi = max(lo, h), min(hi, h + 0xffff)
                    else: lo, hi = max(lo, h - 0x8000), min(hi, h + 0x7fff)
                elif x[0] == 'G':
                    lo, hi = max(lo, GP - 0x8000), min(hi, GP + 0x7fff)
            need_win.append((o, b, lo, hi))
    # 창 배치: 큰 것부터 first-fit
    newva = {}
    def alloc(size, lo, hi):
        free.sort()
        for i, (s, e) in enumerate(free):
            s2 = max(a8(s), lo) if True else s
            s2 = a8(s2)
            if s2 + size <= e and s2 + size - 1 <= hi:
                free[i] = (s, s2)
                free.insert(i + 1, (s2 + size, e))
                return s2
        return None
    pending = sorted(need_win, key=lambda x: -len(x[1]))
    for o, b, lo, hi in pending:
        v = alloc(len(b), lo, hi)
        if v is None:
            # 같은 창에서 제자리로 남은 W 전용 문자열을 세그먼트로 내보내 공간 확보
            for o2, r2 in sorted(R.items(), key=lambda x: -x[1]['len']):
                va2 = off2va(o2)
                if not (lo <= va2 <= hi) or set(x[0] for x in r2['refs']) != {'W'}: continue
                if any(m[0] == o2 for m in moved_seg) or o2 not in tr and False: continue
                cur = bytes(E[o2:o2 + safe_slot(r2)]).rstrip(b'\0') + b'\0'
                if o2 not in tr and r2['ja'] == '': continue
                sl = safe_slot(r2)
                moved_seg.append((o2, cur)); E[o2:o2 + sl] = b'\0' * sl; free.append((va2, va2 + sl))
                v = alloc(len(b), lo, hi)
                if v is not None: break
        if v is None: raise SystemExit(f'창 공간 부족: {hex(o)} {R[o]["ja"][:20]}')
        newva[o] = v; E[va2off(v):va2off(v) + len(b)] = b; stats['win'] += 1
    # 세그먼트
    seg = bytearray()
    for o, b in moved_seg:
        newva[o] = SEG_VA + len(seg); seg += b; seg += b'\0' * ((-len(seg)) % 4)
        stats['seg'] += 1
    # 참조 수정
    for o, v in newva.items():
        for x in R[o]['refs']:
            if x[0] == 'W': struct.pack_into('<I', E, x[1], v)
            elif x[0] == 'L':
                ins = struct.unpack_from('<I', E, x[1])[0]; h = x[2] << 16
                imm = (v - h) & 0xffff
                struct.pack_into('<I', E, x[1], (ins & 0xffff0000) | imm)
            elif x[0] == 'G':
                ins = struct.unpack_from('<I', E, x[1])[0]
                struct.pack_into('<I', E, x[1], (ins & 0xffff0000) | ((v - GP) & 0xffff))
    # 새 세그먼트 추가 + 힙 이동
    while len(E) % 16: E.append(0)
    seg_off = len(E)
    seg_va = SEG_VA
    E += seg
    heap = (seg_va + len(seg) + 0x7f) & ~0x7f
    phoff, = struct.unpack_from('<I', E, 0x1c); phn, = struct.unpack_from('<H', E, 0x2c)
    assert phn == 3 and E[phoff + 96:phoff + 128] == b'\0' * 32
    struct.pack_into('<8I', E, phoff + 96, 1, seg_off, seg_va, seg_va, len(seg), len(seg), 6, 0x10)
    struct.pack_into('<H', E, 0x2c, 4)
    def set_pair(lui_off, add_off, val):
        hi = (val + 0x8000) >> 16; lo = (val - (hi << 16)) & 0xffff
        a = struct.unpack_from('<I', E, lui_off)[0]; b = struct.unpack_from('<I', E, add_off)[0]
        assert a >> 26 == 0xf and b >> 26 == 9
        struct.pack_into('<I', E, lui_off, (a & 0xffff0000) | hi)
        struct.pack_into('<I', E, add_off, (b & 0xffff0000) | lo)
    for lui_va, add_va in ((0x1001d0, 0x1001d8), (0x1002d0, 0x1002d8)):
        set_pair(va2off(lui_va), va2off(add_va), heap)
    assert struct.unpack_from('<I', E, 0x376730)[0] == OLD_HEAP
    struct.pack_into('<I', E, 0x376730, heap)
    print('elf:', stats, 'segment', len(seg), 'bytes, heap', hex(heap))
    log('elf stats', stats)
    return bytes(E)
