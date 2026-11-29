import struct,sys,os
def parse(d):
    hdrlen,=struct.unpack('<I',d[0x10:0x14]); dirend,=struct.unpack('<I',d[0x14:0x18])
    i=hdrlen; dirend=hdrlen+dirend; cur=""; out=[]
    while i<dirend:
        if d[i]==0: i+=1; continue
        if d[i]==ord('/'):
            j=d.index(b'\0',i); cur=d[i:j].decode(); i=j+1; continue
        j=d.index(b'\0',i); n=d[i:j].decode(); sz,off=struct.unpack('<II',d[j+1:j+9])
        out.append((cur.rstrip('/')+'/'+n,sz,off,j+1)); i=j+9
    return out
if __name__=='__main__':
    d=open('ROMIMAGE.VFS','rb').read(); L=parse(d)
    print(len(L))
    for p,s,o,e in L:
        if sys.argv[1:]==['x']:
            fp='vfs'+p; os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'wb').write(d[o:o+s])
    dirs={}
    for p,s,o,e in L: k=os.path.dirname(p); dirs.setdefault(k,[0,0]); dirs[k][0]+=1; dirs[k][1]+=s
    for k,v in dirs.items(): print(k,v)
    print(L[-1], max(o+s for p,s,o,e in L), len(d))
