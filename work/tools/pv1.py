import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import imgpatch,imgspecs
from PIL import Image
afs,ent,img=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sc=int(sys.argv[4]) if len(sys.argv)>4 else 2
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import afs as A
raw=open(os.path.join(W,'vfs'+afs),'rb').read(); o_,s_=A.parse(raw)[ent]; d=raw[o_:o_+s_]
sp=[s for s in imgspecs.SPECS[(afs,ent)] if s['img']==img]
nd=imgpatch.apply(d,sp)
a=imgpatch.to_image(imgpatch.load(d,img)); b=imgpatch.to_image(imgpatch.load(nd,img))
s=Image.new('RGBA',(a.width*sc*2+8,a.height*sc),(60,60,60,255))
s.alpha_composite(a.resize((a.width*sc,a.height*sc),Image.NEAREST),(0,0)); s.alpha_composite(b.resize((a.width*sc,a.height*sc),Image.NEAREST),(a.width*sc+8,0))
os.makedirs(os.path.join(W,'tmpimg'),exist_ok=True); s.save(os.path.join(W,'tmpimg','pv1.png'))
