from worlds import *
from pathlib import Path
import struct
def cram(c):
 r,g,b=c;return r*2+g*32+b*512
def big(a):return np.asarray(a,dtype='>u2').tobytes()
def pack(a):
 d=np.frombuffer(a,dtype=np.uint8)
 return (16*d[::2]+d[1::2]).tobytes()
def tile(i):
 k=i.tobytes()
 if k not in cache:
    n=len(bank)
    if n>=1536:n+=128
    if n>=1728:n+=256
    bank.append(pack(k))
    for j in (3,2,1,0):
        p=i
        if j&1:p=p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if j&2:p=p.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        cache[p.tobytes()]=n|(j<<11)
 return cache[k]
def mapping(im,pal):
 return [tile(im.crop((x,y,x+8,y+8)))|(pal(y)<<13) for y in range(0,im.height,8) for x in range(0,512,8)]
def build(i,f):
 global bank,cache
 a,b,p=f()
 bank=[bytes(32)];cache={bytes(64):0}
 B=mapping(b,lambda y:2 if i<2 and y>=120 else 0)
 l=len(bank);A=mapping(a,lambda y:2 if i==0 and y>=120 else 1)
 print(f'{i}: {l} bg + {len(bank)-l} fg = {len(bank)}')
 assert len(bank)<=(1024 if i==7 else 1536)
 if i==1:
    import road
    road.write()
    assert len(bank)<=road.BASE
    bank.extend([bytes(32)]*(road.BASE-len(bank)))
    bank.append(road.atlas()[0])
 return b''.join(bank).ljust(49152,b'\0')+big(A).ljust(4096,b'\0')+big(B).ljust(4096,b'\0')+big([cram(c) for row in p for c in row])

def rotor():
 global bank,cache
 cache={bytes(64):0};bank=[bytes(32)]
 lut=np.zeros(1296,dtype='>u2')
 for i in range(1296):
    im=blank(2,2);im.putdata([1+(i//6**k)%6 for k in range(4)])
    lut[i]=tile(im.resize((8,8),0))
 tex=blank(48,48);d=ImageDraw.Draw(tex)
 for y in (0,24):
    for x in (0,24):
        d.rectangle((x,y,x+23,y+23),1)
        d.rectangle((x+1,y+1,x+22,y+22),2)
        if x==y:
            d.polygon((x+1,y+20,x+12,y+2,x+23,y+20),5)
            d.polygon((x+6,y+18,x+12,y+8,x+18,y+18),1)
            d.line((x+3,y+18,x+12,y+3),6)
            d.polygon((x+12,y+11,x+15,y+16,x+9,y+16),4)
        else:
            d.polygon((x,y+12,x+12,y,x+23,y+12,x+12,y+23),3)
            d.polygon((x+3,y+12,x+12,y+3,x+21,y+12,x+12,y+21),1)
            d.polygon((x+8,y+12,x+12,y+8,x+16,y+12,x+12,y+16),4)
 tex=np.array(tex,dtype=np.int32)-1
 Y,X=np.mgrid[-28:28,-64:64]+.5
 data=[]
 for t in range(192):
    a=2*pi*t/192
    z=1.45+.60*cos(a*2)+.22*np.sin(Y*.1+a*4)
    u=X*cos(a)-Y*sin(a);v=X*sin(a)+Y*cos(a)
    p=tex[np.floor(v*z+24).astype(int)%48,np.floor(u*z+24).astype(int)%48]
    idx=p[::2,::2]+6*p[::2,1::2]+36*p[1::2,::2]+216*p[1::2,1::2]
    data.append(lut[idx].astype('>u2').tobytes())
 Path('build/rotor.bin').write_bytes(b''.join(data))
 print('roto BG tiles',len(bank));assert len(bank)<1400
 pal=[[(0,0,0),(0,0,1),(0,1,2),(1,2,4),(1,3,5),(1,4,6),(3,6,7)]+[(0,0,0)]*9,
 shades([(1,0,3),(4,0,5),(7,2,2),(7,6,0),(7,7,7)]),ocean]
 return b''.join(bank).ljust(49152,b'\0')+bytes(8192)+big([cram(c) for row in pal for c in row])
if __name__=='__main__':
 import sanctum,inferno,orbit,cascade,grove,canyon,works,coda
 orbit.globe()
 from flight import pal,sprites,prism
 sprites();prism()
 Path('build/scenes.bin').write_bytes(b''.join(build(i,f) for i,f in enumerate([lambda:surface(False),lambda:surface(True),vortex,cascade.make,sanctum.make,inferno.make]))+rotor()+build(7,orbit.make)+b"".join(build(j,f) for j,f in enumerate([grove.make,canyon.make,works.make,coda.make],8)))
 Path('build/tables.h').write_text('static const u16 fixed[]={'+','.join(str(cram(c)) for c in pal)+'};\nstatic const signed char sine[]={'+','.join(str(round(127*sin(i*pi/128))) for i in range(256))+'};\n')
