import sys,re,os
from sjscan2 import scan
def good(t):
    j=[c for c in t if ord(c)>0x3000]
    kana=sum(1 for c in j if 0x3041<=ord(c)<=0x30ff)
    return len(j)>=2 and (kana>=1 or len(j)>=3) and len(set(j))>=2
def gscan(d): return [(o,t) for o,t in scan(d) if good(t)]
if __name__=='__main__':
    for root,ds,fs in os.walk(sys.argv[1]):
        for f in fs:
            p=os.path.join(root,f); r=gscan(open(p,'rb').read())
            if len(r)>=3: print(f'{p}\t{len(r)}\t{sum(len(t) for o,t in r)}\t{r[0][1][:30]}|{r[len(r)//2][1][:30]}')
