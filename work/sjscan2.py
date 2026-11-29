import sys,re,os
from fontchars import CH
pat=re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|[\x20-\x7e\x0a])+')
def scan(d):
    out=[]
    for m in pat.finditer(d):
        s=m.group()
        try: t=s.decode('cp932')
        except: continue
        j=[c for c in t if ord(c)>0x3000]
        if len(j)>=2 and all(c in CH for c in j): out.append((m.start(),t))
    return out
if __name__=='__main__':
    for root,ds,fs in os.walk(sys.argv[1]):
        for f in fs:
            p=os.path.join(root,f); r=scan(open(p,'rb').read())
            if r: print(f'{p}\t{len(r)}\t{sum(len(t) for o,t in r)}\t{r[0][1][:30]}|{r[-1][1][:30]}')
