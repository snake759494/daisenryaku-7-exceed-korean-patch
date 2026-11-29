"""모든 번역 대상 추출 -> trans/units.json (중복 제거된 번역 단위) + trans/sites.json (적용 위치)"""
import os,re,json,glob,struct,sys,collections
W_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,W_)
os.chdir(W_)
JP=re.compile('[ぁ-んァ-ヶ一-龠々ー]')
def dec(b):
    try: return b.decode('cp932')
    except: return None
def cstr(d,o,cap):
    e=d.index(b'\0',o); return d[o:e]
units=collections.OrderedDict()   # key -> unit
sites=[]
def unit(kind,ja,**kw):
    key=kind+'|'+ja
    if key not in units: units[key]=dict(id=len(units),kind=kind,ja=ja,**kw)
    else:
        u=units[key]
        if kw.get('max') is not None: u['max']=min(u.get('max') or 9999,kw['max'])
    return units[key]['id']
def para_norm(t):
    """원문 수동 줄바꿈(\r\n) 제거: 빈 줄/전각공백 시작 줄은 문단 시작."""
    lines=t.replace('\r\n','\n').split('\n'); out=''
    for i,l in enumerate(lines):
        if i==0: out=l; continue
        if l=='' or l.startswith('\u3000') or (lines[i-1]=='' ): out+='\n'+l
        else: out+=l
    return out
def linewidth(t):
    w=0
    for l in t.replace('\r\n','\n').split('\n'):
        w=max(w,sum(8 if ord(c)<0x80 or 0xff61<=ord(c)<=0xff9f else 16 for c in l))
    return w
# ---- MPX / demo 의 설명 문단, 세력명, 맵 이름
def text_field(path,d,o,cap,kind,**kw):
    if d[o]==0: return
    b=cstr(d,o,cap); t=dec(b)
    if t is None or not JP.search(t) and kind!='name': return
    if t is None: return
    if kind=='para':
        uid=unit('para',para_norm(t),width=linewidth(t))
    else:
        if not JP.search(t) and not re.search('[Ａ-Ｚａ-ｚ０-９]',t): return
        uid=unit('name',t,max=cap-1)
    sites.append(dict(file=path,off=o,cap=cap,unit=uid,kind=kind))
mpxs=sorted(glob.glob('vfs/map/*.mpx')+glob.glob('vfs/scenario/*.mpx'))
def mincap(files,o,limit):
    m=limit
    for f in files:
        d=open(f,'rb').read()
        if d[o]==0: continue
        e=d.index(b'\0',o); k=e
        while k<o+limit and d[k]==0: k+=1
        m=min(m,k-o)
    return m
FC=[min(32,mincap(mpxs,0x4+0x40*k,0x40)) for k in range(4)]
TC=32
print('mpx force caps',FC,'title cap',TC)
for f in mpxs:
    d=open(f,'rb').read(); p=f[3:].replace(chr(92),'/')
    for k in range(4): text_field(p,d,0x4+0x40*k,FC[k],'name')
    text_field(p,d,0x12c,TC,'name')
    text_field(p,d,0x16c,0x400,'para'); text_field(p,d,0x56c,0x400,'para')
d=open('vfs/tutorial/tutorial.mpx','rb').read()
for o in (0x1078,0x11fc): text_field('/tutorial/tutorial.mpx',d,o,32,'name')
for o in (0x123c,0x163c): text_field('/tutorial/tutorial.mpx',d,o,0x400,'para')
# ---- SCE: 브리핑(0x1c60, 0x800), 승리조건(0x2460)
sces=sorted(glob.glob('vfs/scenario/*.sce'))
VC=mincap(sces,0x2460,0x200)
print('victory cap',VC)
for f in sces:
    d=open(f,'rb').read(); p=f[3:].replace(chr(92),'/')
    text_field(p,d,0x1c60,0x800,'para')
    if d[0x2460]:
        b=cstr(d,0x2460,VC); t=dec(b)
        if t and JP.search(t):
            uid=unit('para',para_norm(t),width=linewidth(t),max=VC-1); sites.append(dict(file=p,off=0x2460,cap=VC,unit=uid,kind='para'))
    # 기타 문자열 검사
    for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\xfc])+',d[:0x1c60]):
        t=dec(m.group())
        if t and len(t)>=2 and JP.search(t): print('SCE extra',p,hex(m.start()),t)
# ---- demo
for f in sorted(glob.glob('vfs/demo/*.dat')):
    d=open(f,'rb').read(); p=f[3:].replace(chr(92),'/')
    for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\xfc]|[\x20-\x7e\r\n])+\x00',d):
        t=dec(m.group()[:-1])
        if not t or not (JP.search(t) or re.fullmatch('[Ａ-Ｚａ-ｚ０-９ー　]+',t)): continue
        if '試' in t or len(t)<2: continue
        o=m.start()
        if len(t)>60: text_field(p,d,o,0x400,'para')
        else:
            k=o+len(m.group())
            while d[k]==0 and k<o+0x40: k+=1
            uid=unit('name',t,max=min(k-o,0x20)-1); sites.append(dict(file=p,off=o,cap=min(k-o,0x20),unit=uid,kind='name'))
# ---- data/*.dat 고정 레코드
REC={'7unit':183,'7weapon':43,'7town':22,'7terrain':18,'7mark':44,'7move':57}
for fn,rs in REC.items():
    p=f'/data/{fn}.dat'; d=open('vfs'+p,'rb').read(); n=(len(d)-4)//rs
    fields=collections.defaultdict(list)
    for i in range(n):
        base=4+i*rs; r=d[base:base+rs]
        for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\xfc]|[\x20-\x7e])+\x00',r):
            t=dec(m.group()[:-1])
            if t and (JP.search(t) or re.search('[Ａ-Ｚａ-ｚ０-９]',t)) and (m.start()==0 or r[m.start()-1]==0): fields[m.start()].append((i,t))
    starts=sorted(fields)
    starts=[x for x in starts if len(fields[x])>=5]
    for fi,fo in enumerate(starts):
        lim=(starts[fi+1] if fi+1<len(starts) else rs)-fo
        cap=lim
        for i in range(n):
            r=d[4+i*rs:4+i*rs+rs]
            if r[fo]==0: continue
            e=r.index(b'\0',fo); k=e
            while k<fo+lim and r[k]==0: k+=1
            cap=min(cap,k-fo)
        print(fn,'field',fo,'cap',cap,'count',len(fields[fo]),fields[fo][0][1])
        for i,t in fields[fo]:
            uid=unit('name',t,max=cap-1); sites.append(dict(file=p,off=4+i*rs+fo,cap=cap,unit=uid,kind='name'))
# ---- ELF
R=json.load(open('elf_scan.json',encoding='utf-8'))
for r in R:
    if not r['refs'] and (len(r['ja'])<3 or not re.search('[ぁ-ん]|[ァ-ヶ]{2}',r['ja'])): continue
    uid=unit('elf',r['ja'],elf=r['off'],max=(None if r['refs'] else r['slot']-1))
    sites.append(dict(file='ELF',off=r['off'],unit=uid,kind='elf'))
os.makedirs('trans',exist_ok=True)
U=list(units.values())
json.dump(U,open('trans/units.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(sites,open('trans/sites.json','w',encoding='utf-8'),ensure_ascii=False)
c=collections.Counter(u['kind'] for u in U); ch=collections.Counter()
for u in U: ch[u['kind']]+=len(u['ja'])
print(c,ch,len(sites))
