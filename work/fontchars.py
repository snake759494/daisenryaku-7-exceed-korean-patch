import struct
d=open('vfs/font/ds7.pkf','rb').read()
CH=set()
for i in range(1625):
    c,w=struct.unpack('<HH',d[0x20+4*i:0x24+4*i])
    try: CH.add((bytes([c>>8,c&255]) if c>255 else bytes([c])).decode('cp932'))
    except: pass
