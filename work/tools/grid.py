"""python tools/grid.py <png...> -s scale -o out : 10px 격자와 좌표 눈금"""
import sys
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
args=sys.argv[1:]; sc=3; out='tmpimg/grid.png'
if '-s' in args: i=args.index('-s'); sc=int(args[i+1]); del args[i:i+2]
if '-o' in args: i=args.index('-o'); out=args[i+1]; del args[i:i+2]
crop=None
if '-c' in args: i=args.index('-c'); crop=tuple(map(int,args[i+1].split(','))); del args[i:i+2]
ims=[]
for f in args:
    im=Image.open(f).convert('RGBA')
    if crop: im=im.crop(crop)
    bg=Image.new('RGBA',im.size,(50,50,50,255)); bg.alpha_composite(im); im=bg.resize((im.width*sc,im.height*sc),Image.NEAREST)
    dr=ImageDraw.Draw(im); ox,oy=(crop[0],crop[1]) if crop else (0,0)
    for x in range(0,im.width,10*sc):
        dr.line([(x,0),(x,im.height)],fill=(255,0,255,90) if ((x//sc+ox)%50) else (255,255,0,160))
        if (x//sc+ox)%50==0: dr.text((x+1,1),str(x//sc+ox),fill=(255,255,0))
    for y in range(0,im.height,10*sc):
        dr.line([(0,y),(im.width,y)],fill=(255,0,255,90) if ((y//sc+oy)%50) else (255,255,0,160))
        if (y//sc+oy)%50==0: dr.text((1,y+1),str(y//sc+oy),fill=(255,255,0))
    ims.append(im)
W=sum(i.width+6 for i in ims); H=max(i.height for i in ims)
s=Image.new('RGB',(W,H),(30,30,30)); x=0
for i in ims: s.paste(i.convert('RGB'),(x,0)); x+=i.width+6
s.save(out)
