"""원본 ISO -> [KR].iso.
ROMIMAGE.VFS 는 위치·크기를 바꾸면 게임이 화면을 띄우지 못하므로(실험 확인) VFS 내부에서만 재배치한다.
 1) 바이트 동일 파일(시나리오 MPX 24개 = 맵 MPX, 실전 .arc 일부)을 한 사본으로 가리켜 빈 슬롯을 만든다.
 2) 원래 슬롯에 안 들어가는 파일은 빈 슬롯(최적 적합)에 넣고, 폰트처럼 큰 파일은 뒤따르는 파일들을 빈 슬롯으로 내보내 자리를 넓힌다.
SLPS_254.64 는 원래 자리(뒤에 빈 섹터 약 1만 개)에 기록하고 디렉터리 크기만 갱신."""
import struct,os,shutil,sys,hashlib,collections
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import vfs
ROOT=os.environ.get('DS7_ROOT', os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
ORIG=os.path.join(ROOT,'Daisenryaku VII - Exceed (Japan).iso')
OUT=os.path.join(ROOT,'Daisenryaku VII - Exceed (Japan) [KR].iso')
VFS_LBA,VFS_SIZE=525282,110624768
ELF_LBA,VOL=646831,658944
A=lambda n:(n+0x7ff)&~0x7ff
def find_rec(f,name):
    f.seek(16*2048); pvd=f.read(2048)
    rl,=struct.unpack('<I',pvd[158:162]); rs,=struct.unpack('<I',pvd[166:170])
    f.seek(rl*2048); d=f.read(rs); i=0
    while i<len(d):
        l=d[i]
        if l==0: i=(i//2048+1)*2048; continue
        nl=d[i+32]
        if d[i+33:i+33+nl]==name: return rl*2048+i
        i+=l
def build_vfs(files, log=print):
    with open(ORIG,'rb') as o: o.seek(VFS_LBA*2048); v=bytearray(o.read(VFS_SIZE))
    L=vfs.parse(v); E={p:[s,o,ent] for p,s,o,ent in L}
    byoff=sorted(L,key=lambda x:x[2])
    order=[x[0] for x in byoff]
    cap={a[0]:b[2]-a[2] for a,b in zip(byoff,byoff[1:])}; cap[byoff[-1][0]]=VFS_SIZE-byoff[-1][2]
    # 1) 중복 제거
    groups=collections.defaultdict(list)
    for p,s,o,ent in L: groups[hashlib.md5(v[o:o+s]).hexdigest()].append(p)
    free=[]  # (offset, size)
    alias={}
    for g in groups.values():
        if len(g)<2: continue
        keep=g[0]
        for p in g[1:]:
            free.append((E[p][1],cap[p])); alias[p]=keep
    for p,k in alias.items():
        if p in files:
            assert k not in files or files[k]==files[p]; files[k]=files.pop(p)
    def take(size):
        best=min((f for f in free if f[1]>=size),key=lambda f:f[1],default=None)
        assert best,'빈 슬롯 부족 %d'%size
        free.remove(best); return best[0]
    placed={}
    # 2) 큰 파일: 뒤 파일들을 밀어냄
    for p,data in sorted(files.items(),key=lambda x:-len(x[1])):
        s,o,ent=E[p]
        if len(data)<=cap[p]: placed[p]=o; continue
        i=order.index(p); need=len(data); room=cap[p]; j=i+1; evict=[]
        while room<need:
            q=order[j]; evict.append(q); room+=cap[q]; j+=1
        free_offs={f[0] for f in free}
        for q in evict:
            qo=E[q][1]
            if qo in free_offs:  # 이미 비어 있는 중복 슬롯이면 그냥 흡수
                free[:]=[f for f in free if f[0]!=qo]; continue
            dq=files.get(q,bytes(v[qo:qo+E[q][0]]))
            no=take(len(dq)); v[no:no+len(dq)]=dq; E[q][1]=no; E[q][0]=len(dq); files.pop(q,None)
            log(f'  evict {q} -> {no:#x}')
        placed[p]=o; cap[p]=room
    for p,data in files.items():
        s,o,ent=E[p]
        if p in placed: no=placed[p]
        else: no=take(len(data)); log(f'  move {p} -> {no:#x}')
        v[no:no+len(data)]=data
        if no==o: v[no+len(data):no+A(len(data))]=b'\0'*(A(len(data))-len(data))
        E[p][0]=len(data); E[p][1]=no
    for p,k in alias.items(): E[p][0],E[p][1]=E[k][0],E[k][1]
    for p,(s,o,ent) in E.items(): struct.pack_into('<II',v,ent,s,o)
    assert len(v)==VFS_SIZE
    return v
def build(files, elf=None):
    files=dict(files)
    v=build_vfs(files)
    if os.path.exists(OUT): os.remove(OUT)
    shutil.copyfile(ORIG,OUT)
    with open(OUT,'r+b') as f:
        f.seek(VFS_LBA*2048); f.write(v)
        if elf is not None:
            assert ELF_LBA+(len(elf)+2047)//2048<=VOL
            f.seek(ELF_LBA*2048); f.write(elf+b'\0'*((-len(elf))%2048))
            r=find_rec(f,b'SLPS_254.64;1'); f.seek(r+10); f.write(struct.pack('<I',len(elf))+struct.pack('>I',len(elf)))
    print('built',OUT)
