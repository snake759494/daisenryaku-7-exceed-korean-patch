import struct,os,sys
def parse(d):
    n,=struct.unpack('<I',d[4:8]); return [struct.unpack('<II',d[8+8*i:16+8*i]) for i in range(n)]
if __name__=='__main__':
    for root,ds,fs in os.walk('vfs'):
        for f in fs:
            if not f.endswith('.afs'): continue
            p=os.path.join(root,f); d=open(p,'rb').read()
            if d[:4]!=b'AFS\0': print('notafs',p); continue
            od='afsx'+p[3:]; os.makedirs(od,exist_ok=True)
            for i,(o,s) in enumerate(parse(d)): open(f'{od}/{i:03d}','wb').write(d[o:o+s])
