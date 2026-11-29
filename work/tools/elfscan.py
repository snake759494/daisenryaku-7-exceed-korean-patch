"""ELF 일본어 문자열 수집 + 참조 분석 (v2).
참조 종류
 W : 데이터 영역의 4바이트 포인터 워드 -> 어디로든 옮길 수 있음
 L : 코드의 (addiu|ori) rX, rs, lo  — rs 의 상위값은 역방향 추적한 lui rs,hi. lo 만 고치므로 같은 hi 창(±32KB) 안에서만 이동 가능
 G : addiu rX, $gp, imm (gp=0x4A6EF0) — gp 창 안에서만 이동 가능
참조를 못 찾은 문자열은 제자리(슬롯 크기 제한)."""
import struct,re,json,collections,sys,os
W_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,W_)
from fontchars import CH
E=open(os.path.join(W_,'SLPS_254.64'),'rb').read()
TEXT0,TEXTN=0x1000,0x15e8e8//4
DS,DE=0x161f80,0x3a4080+0x158e
GP=0x4a6ef0
def off2va(o): return o+0xff000 if o>=0x161f80 else o-0x1000+0x100000
def va2off(v): return v-0xff000 if v>=0x260f80 else v-0x100000+0x1000
JP=re.compile('[ぁ-んァ-ヶ一-龠々ー]')
W=struct.unpack_from('<%dI'%TEXTN,E,TEXT0)
def collect():
    pat=re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|[\x09\x0a\x0d\x20-\x7e\xa1-\xdf])+\x00')
    out={}
    for m in pat.finditer(E,DS,DE):
        s=m.group()[:-1]
        try: t=s.decode('cp932')
        except: continue
        if not JP.search(t): continue
        st=m.start()
        while len(t)>2 and ((0x21<=ord(t[0])<0x7f and t[0] not in '"<%(') or (0xff61<=ord(t[0])<=0xff9f and 0x4e00<=ord(t[1])<=0x9fff)) and ord(t[1])>=0x3000:
            t=t[1:]; st+=1
        if len(t)>1 and 0xff61<=ord(t[0])<=0xff9f and not JP.search(t[:4]): pass
        if any(ord(c)>=0x3000 and c not in CH for c in t): continue
        out[st]=t
    return out
def writes(x):
    op=x>>26
    if op==0:
        f=x&0x3f
        if f in (8,0x18,0x19,0x1a,0x1b,0x11,0x13,0xc,0xd,0xf): return None
        return (x>>11)&31
    if op in (0x1,0x2,0x4,0x5,0x6,0x7,0x14,0x15,0x16,0x17,0x28,0x29,0x2b,0x3f,0x39,0x3d,0x2a,0x2e,0x2c,0x2d,0x1f,0x31,0x35,0x11,0x12): return None
    if op==3: return 31
    return (x>>16)&31
def hi_of(k,r):
    j=k-1
    while j>=0 and k-j<4000:
        x=W[j]
        if x==0x03e00008: return None   # jr ra: 함수 경계
        if (x>>26)==0xf and ((x>>16)&31)==r: return (x&0xffff,j)
        if writes(x)==r: return None
        j-=1
    return None
def analyze():
    strs=collect()
    # 문자열 중간을 가리키는 참조를 위해: 모든 va -> (string start)
    vas={off2va(o):o for o in strs}
    refs=collections.defaultdict(list)
    for o in range(DS,DE-3,4):
        v,=struct.unpack_from('<I',E,o)
        if v in vas: refs[vas[v]].append(('W',o))
    for k,x in enumerate(W):
        op=x>>26
        if op not in (9,0xd): continue
        rs=(x>>21)&31
        if rs==0 or rs==29: continue
        imm=x&0xffff; simm=imm-0x10000 if (op==9 and imm>=0x8000) else imm
        if rs==28:
            v=GP+simm
            if v in vas: refs[vas[v]].append(('G',TEXT0+k*4))
            continue
        h=hi_of(k,rs)
        if not h: continue
        v=(h[0]<<16)+simm
        if v in vas: refs[vas[v]].append(('L',TEXT0+k*4,h[0]))
    res=[]
    for o,t in sorted(strs.items()):
        b=t.encode('cp932'); k=o+len(b)
        while k<DE and E[k]==0: k+=1
        res.append(dict(off=o,va=off2va(o),ja=t,len=len(b),slot=k-o,refs=refs.get(o,[])))
    return res
if __name__=='__main__':
    R=analyze()
    json.dump(R,open(os.path.join(W_,'elf_scan.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    ref=[r for r in R if r['refs']]
    print('total',len(R),'referenced',len(ref),'chars',sum(len(r['ja']) for r in R))
    for r in R:
        if not r['refs'] and len(r['ja'])>=3 and r['off']>0x378a00: print('UNREF',hex(r['off']),r['slot'],repr(r['ja'][:40]))
