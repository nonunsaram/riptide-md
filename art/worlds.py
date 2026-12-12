"""Native 4 bpp scene generators for UNDERTOW."""
from PIL import Image,ImageDraw
import numpy as np
from math import sin,cos,pi,hypot,atan2
from random import Random
def blank(w=512,h=224):return Image.new('P',(w,h))
ocean=[(0,0,0),(0,2,5),(0,3,6),(0,4,7),(0,5,7),(0,6,7),(2,7,7),(5,7,7),(7,7,7),(0,2,4),(0,3,5),(0,4,5),(1,6,6),(3,7,7),(5,7,7),(7,7,7)]
def water():
 # Broad nested shoals carry the motion. Horizon sparkle is sparse.
 w=blank(512,104);d=ImageDraw.Draw(w)
 for x in range(512):
    a=x*pi/256
    bands=[0,6+2*sin(a*4),17+4*sin(a*3+.4),32+4*sin(a*4)+4*sin(a),56+8*sin(a*2)+2*cos(6*a),79+9*sin(2*a+1.9)]
    for j,y in enumerate(bands):d.line((x,round(y),x,103),6-j)
 r=Random(94)
 for i in range(40):
    x=r.randrange(512);y=r.randrange(3,100);k=w.getpixel((x,y))
    l=r.randrange(3,11+y//4)
    for x0 in (x,x-512):
        d.polygon((x0,y,x0+l//2,y-1,x0+l,y,x0+l//3,y+2),k+1)
 for i in range(17):
    x=r.randrange(496);y=r.randrange(3,45)
    d.line((x,y,x+r.randrange(2,9),y),r.randrange(12,16))
 return w
def viaduct():
 # Big and small arcades frame the road, with a broken span over the valley.
 a=blank();d=ImageDraw.Draw(a);r=Random(509)
 for x in range(-8,512,64):
    if 110<x<240:continue
    d.rectangle((x,64,x+63,119),2)
    d.rectangle((x,65,x+63,116),3)
    d.rectangle((x,64,x+63,67),6)
    d.rectangle((x,68,x+63,69),4)
    for j in range(8):
        d.rectangle((x+j*8,57,x+j*8+4,63),4);d.line((x+j*8,57,x+j*8+4,57),6)
    for pad,c in [(3,5),(6,4),(8,2),(10,0)]:
        d.ellipse((x+pad,69+pad,x+63-pad,132-pad),c)
        d.rectangle((x+pad,100,x+63-pad,126),c)
    d.rectangle((x-4,70,x+4,118),4);d.line((x-3,70,x-3,113),5,2)
    for y in [70,96,111]:
        d.rectangle((x-7,y,x+6,y+3),2);d.rectangle((x-7,y,x+6,y+1),5)
    if x%128==120:
        d.line((x+27,29,x+27,65),2,2)
        d.polygon([(x+26,30),(x-4,34),(x+5,39),(x-3,44),(x+26,40)],12)
        d.line((x+25,31,x+1,35),14)
    for j in range(9):
        u=x+r.randrange(18);v=r.randrange(9)
        d.line((u,63,u,63+v),r.choice([8,9,10]),2)
 for j in range(100):
    x=r.randrange(512);h=r.randrange(2,12)
    d.ellipse((x-9,120-h,x+10,130),9 if j<70 else 8)
 d.rectangle((0,120,511,140),0)
 return a
def surface(field):
 import sky,isles
 bg,sp=sky.make();fg,ip=isles.make()
 a=blank();a.paste(fg,(0,0))
 if field:
    import road
    bg.paste(road.ground(),(0,road.HORIZON))
    return viaduct(),bg,[sp,ip[:12]+[(5,1,1),(7,3,1),(7,6,1),(7,7,6)],road.palette(0)]
 bg.paste(water(),(0,120))
 # Chunky, vertically compressed underwater silhouettes in sea hues.
 for y in range(45):
    src=fg.crop((0,119-2*y,512,120-2*y))
    tint=src.point([0,10,10,10,11,11,11,11,10,10,10,11,11,11,12,12]+[0]*240)
    a.paste(tint,(0,120+y))
 return a,bg,[sp,ip,ocean]

def shades(stops):
 def mix(i):
    f=i*(len(stops)-1)/14;j=min(len(stops)-2,int(f));f-=j
    return tuple(round(a*(1-f)+b*f) for a,b in zip(stops[j],stops[j+1]))
 return [(0,0,0)]+[mix(i) for i in range(15)]
def vortex():
 # build quarter-turn spatial symmetry. A second independent layer carries star streaks.
 bg=blank();a=blank();b=bg.load()
 for y in range(112):
    for x in range(256):
        dx,dy=255.5-x,111.5-y
        r=hypot(dx,dy);theta=atan2(dy,dx)
        f=theta*12/pi
        rib=f%1
        phase=190/(12+r)+.31*sin(6*theta)+.04*sin(16*theta)
        v=int(phase*15+(rib<.5)*1+(int(f)%2)*2)
        if rib<.045:v+=5
        if rib>.81:v-=2
        if r<16:v=0
        c=(v%15)+1 if r>=12 else 0
        for u in (x,511-x):
            for j in (y,223-y):b[u,j]=c
 # outer holographic pinstripes
 d=ImageDraw.Draw(a)
 for k in range(28):
    phi=k*pi/14+.025
    for rr in (28,74,143):
        r=rr+(k%4)*6;h=3+rr//12
        d.line((256+int(r*cos(phi)),112+int(r*sin(phi)),256+int((r+h)*cos(phi)),112+int((r+h)*sin(phi))),1+(k+rr)%15)
 return a,bg,[shades([(0,0,1),(1,1,4),(0,4,7),(2,7,7),(7,7,7),(5,1,6),(1,0,2),(0,0,1)]),shades([(0,3,6),(4,7,7),(7,7,7),(1,2,5)]),ocean]
