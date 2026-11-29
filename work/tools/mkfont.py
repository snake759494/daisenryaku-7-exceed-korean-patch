"""ds7.pkf 재구성: 한자 칸을 버리고 KS X 1001 한글 2350자를 SJIS 1수준 코드(0x889F~)에 배치."""
import struct,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(HERE); ROOT=os.environ.get('DS7_FONTS', os.path.dirname(W))
SRC=os.path.join(W,'vfs','font','ds7.pkf')
FONT=os.path.join(ROOT,'NanumSquareNeo-bRg.ttf')
HANGUL=[bytes([a,b]).decode('cp949') for a in range(0xb0,0xc9) for b in range(0xa1,0xff)]
def sjis_codes():
    for hi in list(range(0x88,0xa0))+list(range(0xe0,0xeb)):
        for lo in list(range(0x40,0x7f))+list(range(0x80,0xfd)):
            c=(hi<<8)|lo
            if c>=0x889f: yield c
CODES=list(zip(HANGUL,sjis_codes()))
KMAP={k:c for k,c in CODES}
def parse(d):
    n=struct.unpack('<H',d[0x14:0x16])[0]
    tab=[struct.unpack('<HH',d[0x20+4*i:0x24+4*i]) for i in range(n)]
    p0,p1=struct.unpack('<II',d[0x0c:0x14])
    glyphs=[d[p1+4+i*160:p1+4+i*160+160] for i in range(n)]
    return tab,d[p0:p1+4],glyphs
def render(ch,font,size=14,dx=1,dy=1):
    S=4
    im=Image.new('L',(16*S,18*S),0); dr=ImageDraw.Draw(im)
    f=ImageFont.truetype(FONT,size*S)
    bb=dr.textbbox((0,0),ch,font=f)
    w=bb[2]-bb[0]; h=bb[3]-bb[1]
    x=(16*S-w)//2-bb[0]; y=(17*S-h)//2-bb[1]
    dr.text((x,y),ch,font=f,fill=255)
    body=im.resize((16,18),Image.LANCZOS)
    bd=body.point(lambda v:255 if v>60 else 0)
    ol=bd.filter(ImageFilter.MaxFilter(3))
    olb=ol.filter(ImageFilter.BoxBlur(0.5))
    px=[]
    for v,o in zip(body.getdata(),olb.getdata()):
        if v>40: idx=min(15,7+max(1,round(v/255*8)))
        else: idx=min(7,round(o/255*7))
        px.append(idx)
    out=bytearray()
    for i in range(0,len(px),2): out.append(px[i]|(px[i+1]<<4))
    return bytes(out)
def build(out, hangul=HANGUL):
    d=open(SRC,'rb').read()
    tab,pal,glyphs=parse(d)
    keep=[(c,w,g) for (c,w),g in zip(tab,glyphs) if c<0x889f]
    tag=glyphs[1][:16]
    new=keep+[(KMAP[h],16,tag+render(h,FONT)) for h in hangul]
    new.sort(key=lambda x:x[0])
    n=len(new)
    hdr=bytearray(d[:0x20]); struct.pack_into('<H',hdr,0x14,n)
    if n>struct.unpack_from('<H',hdr,0x16)[0]: struct.pack_into('<H',hdr,0x16,n)
    tabb=b''.join(struct.pack('<HH',c,w) for c,w,g in new)
    p0=0x20+len(tabb)+8  # original had 8 zero bytes after table
    body=bytearray(hdr)+tabb+b'\0'*8
    assert len(body)==p0
    p1=p0+len(pal)-4
    struct.pack_into('<II',body,0x0c,p0,p1)
    body+=pal
    for c,w,g in new: body+=g
    # first glyph block in original started at p1+4; pal includes 4 bytes of glyph region start
    open(out,'wb').write(body)
    print('glyphs',n,'size',len(body))
if __name__=='__main__': build(sys.argv[1])

def is_dropped(c):
    if 0xa1 <= c <= 0xdf: return 'halfkana'
    if 0x824f <= c <= 0x829a: return 'fwalnum'
    if 0x829f <= c <= 0x82f1: return 'hira'
    if 0x8340 <= c <= 0x8396: return 'kata'
    if c >= 0x889f: return 'kanji'
    return None
def build_subset(hangul, maxg=1808):
    """ASCII+기호 유지, 여유가 있으면 가타카나·히라가나(이름 입력용)도 유지. 한글은 0x889F~ 에 순서대로."""
    d=open(SRC,'rb').read()
    tab,pal,glyphs=parse(d)
    base=[(c,w,g) for (c,w),g in zip(tab,glyphs) if is_dropped(c) is None]
    for grp in ('fwalnum','kata','hira'):
        extra=[(c,w,g) for (c,w),g in zip(tab,glyphs) if is_dropped(c)==grp]
        if len(base)+len(extra)+len(hangul)<=maxg: base+=extra
    assert len(base)+len(hangul)<=maxg, (len(base),len(hangul))
    codes=sjis_codes(); kmap={}
    tag=glyphs[1][:16]
    new=list(base)
    for h in hangul:
        c=next(codes); kmap[h]=c; new.append((c,16,tag+render(h,FONT)))
    new.sort(key=lambda x:x[0])
    n=len(new)
    hdr=bytearray(d[:0x20]); struct.pack_into('<H',hdr,0x14,n)
    tabb=b''.join(struct.pack('<HH',c,w) for c,w,g in new)
    pad=8
    while (0x20+len(tabb)+pad+4)%16: pad+=4
    p0=0x20+len(tabb)+pad
    body=bytearray(hdr)+tabb+b'\0'*pad
    p1=p0+len(pal)-4
    struct.pack_into('<II',body,0x0c,p0,p1)
    body+=pal
    for c,w,g in new: body+=g
    return bytes(body),kmap,len(base)
