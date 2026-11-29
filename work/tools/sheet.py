import sys,glob,os
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
files=sorted(glob.glob(sys.argv[1])); out=sys.argv[2]; T=int(sys.argv[3]) if len(sys.argv)>3 else 200
cols=6; rows=(len(files)+cols-1)//cols
sheet=Image.new('RGB',(cols*T,rows*(T+12)),(90,90,90)); dr=ImageDraw.Draw(sheet)
for k,f in enumerate(files):
    im=Image.open(f).convert('RGBA'); im.thumbnail((T,T))
    bg=Image.new('RGBA',im.size,(60,60,60,255)); bg.alpha_composite(im)
    x=(k%cols)*T; y=(k//cols)*(T+12); sheet.paste(bg.convert('RGB'),(x,y+12)); dr.text((x+2,y),os.path.basename(f)[-12:],fill=(255,255,0))
sheet.save(out)
