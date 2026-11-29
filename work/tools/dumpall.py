import sys,os,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import afs,imgpatch,tnkd
from PIL import Image
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out=os.path.join(W,'tmpimg','all'); os.makedirs(out,exist_ok=True)
for f in glob.glob(os.path.join(W,'vfs',sys.argv[1] if len(sys.argv)>1 else 'system','*.afs')):
    a=open(f,'rb').read()
    for e,(o,s) in enumerate(afs.parse(a)):
        d=a[o:o+s]
        try: n=len(tnkd.images(d))
        except: continue
        for k in range(n):
            try:
                im=imgpatch.to_image(imgpatch.load(d,k))
                if im.width*im.height<2_000_000: im.save(os.path.join(out,'%s_%03d_%02d.png'%(os.path.basename(f)[:-4],e,k)))
            except Exception: pass
