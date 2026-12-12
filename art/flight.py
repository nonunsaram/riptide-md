from worlds import *
from pack import pack,big,cram
from pathlib import Path
from poses import HAIR,SHADE,COAT,fringe
pal=[(0,0,0),(0,0,1),(1,1,3),(3,3,5),(5,6,7),(7,7,7),(7,6,5),(7,4,3),(7,2,2),(7,6,1),(7,3,0),(0,3,7),(0,7,7),(3,1,2),(1,5,4),(5,3,6)]
def flyer(i,j):
 im=blank(24,24);d=ImageDraw.Draw(im)
 l,p,r,e=d.line,d.polygon,d.rectangle,d.ellipse
 hair=HAIR[i];shade=SHADE[i];coat=COAT[i]
 # two fluttering boots and tucked coat
 for x,y in [(4,13+j),(6,20-j)]:
    l((10,16,x,y),1,4);l((10,16,x,y),2,2);l((x-1,y-1,x,y+1),1,3);l((x-1,y-1,x,y-1),coat)
 p((9,12,18,13,17,18,9,20,6,18),1);p((10,13,16,14,15,17,9,18),coat)
 l((9,16,13,15),[11,14,9,3][i])
 l((14,16,20,17,22,15),1,4);l((14,16,20,17),coat,2);r((21,15,22,16),6)
 # trailing hair
 if i:
    for y,k in [(8-j,0),(10+j,2)]:
        l((14,7+k,8,y,4,y-2,0,y-1),1,5)
        l((14,7+k,8,y,4,y-2,0,y-1),hair,3)
        l((9,y+1,4,y-1,0,y),8 if i==1 else shade)
        if i==1:l((0,y,2,y-1),11)
    if i==3:l((1,y-1,4,y-2),5)
 e((7,2,22,15),1);e((8,3,21,14),hair)
 p((8,9,12,12,12,14,8,12),shade)
 e((12,6,22,15),1);e((13,7,21,14),6)
 p((11,7,15,5,20,5,21,8,18,7,19,9,16,7,13,10,12,13,10,10),hair)
 l((11,5,15,4,17,4),5)
 for x in (15,20):
    r((x,9,x+1,12),1);r((x,10,x,10),5);r((x,12,x,12),[11,11,13,3][i])
 l((18,13,19,13),13);l((13,12,14,12),7)
 if i==0:
    l((9,6,12,4,12,7,9,6),1);l((9,12,11,13),11)
 if i==1:
    p((6,2,10,5,12,2,12,8,10,6,6,8),14);r((9,4,10,5),12);r((19,5,20,6),12)
 if i==2:
    p((7,5,7,1,11,3,14,1,13,8,11,6,8,10),13);r((9,4,11,5),9)
 if i==3:
    l((14,5,17,5),5);r((8,4,12,8),1);l((9,5,11,7),5);l((11,5,9,7),5)
 fringe(im,i)
 return im
def raw(im):return b''.join(pack(im.crop((x,y,x+8,y+8)).tobytes()) for x in range(0,im.width,8) for y in range(0,im.height,8))
def sprites():
 s=bytearray()
 for i in range(4):
    for j in range(3):s+=raw(flyer(i,j))
 # 4 speed trails with tapered leading edge
 for c in [12,9,15,8]:
    im=blank(32,8);d=ImageDraw.Draw(im)
    d.polygon((0,4,31,2,31,6),c);d.line((13,4,31,4),5);s+=raw(im)
 assert len(s)==124*32
 for c in [5,12,9,8]:
    im=blank(8,8);d=ImageDraw.Draw(im)
    d.polygon((3,0,4,2,7,3,4,4,3,7,2,4,0,3,2,2),c);d.point((3,3),5);s+=raw(im)
 Path('build/fly.bin').write_bytes(s)
 # Keep the original scene-bank offsets for moving scenery.
 s=bytearray(32*32)
 for i in range(4):
    im=blank(16,16);d=ImageDraw.Draw(im)
    if i==0:
        d.ellipse((2,2,13,13),outline=12);d.line((4,6,6,4,8,4),5);d.point((10,11),5)
    elif i==1:
        d.line((0,5,3,5,7,9,11,5,14,4),1,2);d.line((1,4,4,5,7,8,10,5,13,4),5)
    elif i==2:
        d.line((2,4,6,6,8,14,10,4),14,2);d.ellipse((3,0,11,7),5);d.ellipse((6,2,9,5),9)
    else:
        d.polygon((1,12,5,6,6,11,10,1,12,7,15,6,12,14),8);d.polygon((4,13,7,11,10,6,10,14),9)
    s+=raw(im)
 im=blank(32,32);d=ImageDraw.Draw(im);d.rectangle((12,5,18,31),2);d.rectangle((13,6,15,31),4)
 for y in [2,6,25,29]:
    d.rectangle((9,y,21,y+2),1);d.rectangle((10,y,20,y+1),9)
 d.polygon((1,2,30,2,21,7,10,7),4);d.line((1,2,30,2),5)
 s+=raw(im);assert len(s)==2048
 Path('build/other.bin').write_bytes(s)
 # Twelve fully opaque inks live at DA80..DBFF, beyond the sprite table.
 # Foreground tiles remain valid during all eleven D000 sprite page transfers.
 banks=b''.join(bytes([17*c])*32 for c in range(1,13))
 rows=[]
 for j in range(28):
    for i in range(64):
        delta=i-32
        if delta < -6:
            c=max(1,6+(delta+6)//4)
        elif delta <= 6:
            c=(6,7,8,9,10,11,12,12,7,4,3,8,3)[delta+6]
        else:c=2 if delta<13 else 1
        if j in (3,4,23,24) and -19<=delta<=-7:c+=2
        if j in (7,20) and -24<=delta<=-12:c+=2
        rows.append(0x8000 | (1748+c-1))
 Path('build/blitz.bin').write_bytes(banks+big(rows))
def prism():
 # flat shaded faceted gemstone, projected from its mesh, painter sorted
 frames=[]
 for i in range(128):
    a=2*pi*i/128
    pts=[(0,-43,0),(0,43,0)]
    for row in range(2):
        for j in range(6):
            ang=j*pi/3+a*2+row*pi/6
            pts.append((32*cos(ang),row*27-13.5,32*sin(ang)))
    faces=[]
    for j in range(6):
        k=(j+1)%6
        faces.extend([(0,2+j,2+k),(2+j,8+j,2+k),(8+j,8+k,2+k),(1,8+k,8+j)])
    def proj(u,v,w):
        t=.8*sin(a);f=.52*cos(a)
        v,w=v*cos(t)-w*sin(t),w*cos(t)+v*sin(t)
        z=140/(165-w)
        return (round(40+z*(u*cos(f)-v*sin(f))),round(40+z*(v*cos(f)+u*sin(f))),w)
    pts=[proj(*p) for p in pts];im=blank(80,80);d=ImageDraw.Draw(im)
    for tri in sorted(faces,key=lambda f:sum(pts[v][2] for v in f)):
        vs=[pts[k][:2] for k in tri];a0,b,c=[pts[k][2] for k in tri]
        col=min(15,max(1,int(7+(a0+c-b)*.2)))
        d.polygon(vs,col);d.line(vs+vs[:1],15 if col>6 else 10)
    frames.append(b''.join(raw(im.crop((x,y,min(80,x+32),min(80,y+32)))) for y in range(0,80,32) for x in range(0,80,32)))
 Path('build/prism.bin').write_bytes(b''.join(frames))
if __name__=='__main__':sprites();prism()
