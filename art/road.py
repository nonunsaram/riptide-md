"""One projection for raster offsets, moving ground colours, pillars and daisies.
Camera distance is measured in frames. A fixed roadside marker at Z arrives
at screen row 120 + (FOCAL / (Z - time) - 1). The texture uses the inverse.
"""
from pathlib import Path
from functools import lru_cache
from math import sin,pi,ceil
from PIL import Image,ImageDraw
import struct

HEIGHT=104
HORIZON=120
FOCAL=2160
FRAMES=466
PITCH=36
NEAR=FOCAL/HEIGHT

def course(s):
    p=s*2*pi/FRAMES
    return 2860*sin(p-.86)+545*sin(2*p+.32)

@lru_cache(None)
def line(t):
    cam=course(t)
    # Sightline dampens the compressed first few rows. Bottom stays on axis.
    near=4120/(HEIGHT+17)
    heading=(course(t+near)-cam)/near
    def shift(h):
        z=4120/(h+18)
        return round(1.34*((course(t+z)-cam)/z-heading))
    return tuple(shift(h) for h in range(HEIGHT))

def edge(h):
    return round(1.23*(h+1))

def ground():
    im=Image.new('P',(512,HEIGHT));d=ImageDraw.Draw(im)
    for h in range(HEIGHT):
        v=h+1
        z=FOCAL/v
        grass=1+int(z*6/PITCH)%6
        sand=7+int(z*6/PITCH)%6
        w=edge(h)
        # Suppress sub-pixel bands near the horizon and keep the verge legible.
        d.line((0,h,511,h),grass if h>=20 else 13)
        d.line((256-w,h,256+w,h),sand if h>=20 else 14)
        for side in (-1,1):
            def band(lo,hi,ink):d.line((256+side*lo,h,256+side*hi,h),ink)
            band(w,w+max(1,round(v*.085)),14)
            band(w,w+max(0,round(v*.033)),15)
            band(w+1+round(v*.085),w+2+round(v*.11),13)
            if h>=17:
                # Parallel grooves, verge and field all share the same depth.
                for off in (.78,.84):
                    band(round(w*off),round(w*off)+h//55,7+(sand-7+2)%6)
                for k in range(1,5):
                    x=round(w+v*(.22+.30*k))
                    band(x,x+v//54,1+(grass-1+k)%6)
            elif h>4:band(w+3,w+3+h//9,1+h%2)
    return im

# Indices 1..6 and 7..12 are a pair of 6-phase ramps. Recompute the whole
# palette at each camera tick so the two bands travel at the same speed.
def palette(t):
    stops=[[(2,5,1),(2,5,1),(3,6,1),(4,6,1),(3,6,1),(2,5,1)],
           [(6,4,2),(6,4,2),(7,5,2),(7,6,3),(7,5,2),(6,4,2)]]
    def sample(group,i):
        phase=(t+i*6+3)%PITCH;k,f=divmod(phase,6)
        # VDP only has 3-bit primaries. Stagger the rounding for each channel.
        return tuple((a*(6-f)+b*f+bias)//6 for a,b,bias in zip(group[k],group[(k+1)%6],(2,4,3)))
    return [(0,0,0)]+[sample(g,i) for g in stops for i in range(6)]+[(1,4,1),(7,6,3),(7,7,6)]

def write():
    rows=[line(t) for t in range(FRAMES)]
    assert all(abs(x)<=90 for r in rows for x in r)
    assert all(r[-1]==0 for r in rows)
    Path('build/bend.bin').write_bytes(bytes(x&255 for r in rows for x in r))
    words=[(r<<1)|(g<<5)|(b<<9) for t in range(PITCH) for r,g,b in palette(t)[1:13]]
    Path('build/track.h').write_text('#define TRACK_FRAMES %d\n#define TRACK_PITCH %d\n'%(FRAMES,PITCH)+
        'static const u16 track_color[] = {'+','.join(map(str,words))+'};\n')

def pillar(H):
    # The height is independent of tile padding. Keep the contact point fixed
    # at the centre of the very last painted row even when crossing size steps.
    W=min(32,2*round(H*.22))
    w=ceil(W/8)*8;h=ceil(H/8)*8
    im=Image.new('P',(w,h));d=ImageDraw.Draw(im)
    x=w//2;y=h-H
    def rect(top,btm,r,c):
        r=max(1,round(r*W/2))
        d.rectangle((x-r,y+round(top*(H-1)),x+r-1,y+round(btm*(H-1))),c)
    rect(.03,.99,.57,1);rect(.04,.98,.48,3)
    rect(.07,.97,.34,4)
    if H>=18:
        d.line((x-W//6,y+3,x-W//6,h-3),5,max(1,W//16))
        d.line((x+W//8,y+3,x+W//8,h-3),2,max(1,W//16))
    for low in (0,.88):
        rect(low,low+.12,.97,1)
        rect(low+.027,low+.088,.89,3)
        rect(low+.03,low+.052,.85,5)
        rect(low+.064,low+.081,.81,9)
    rect(.117,.16,.68,1);rect(.12,.138,.62,4)
    rect(.846,.88,.69,1);rect(.85,.855,.67,4)
    if H>=18:
        for factor,c in ((1,1),(.80,9),(.58,11),(.32,12)):
            dx=round(W*.22*factor);dy=round(H*.12*factor);cy=y+round(.18*H)
            d.polygon([(x,cy-dy),(x+dx,cy),(x,cy+dy),(x-dx,cy)],c)
        d.point((x,y+round(.13*H)),5)
    else:
        d.line((x,y+1,x,y+3),11);d.point((x,y+1),12)
    rect(1,1,.89,1)
    return im

def flower(H):
    size=8 if H<=8 else 16
    im=Image.new('P',(size,size));d=ImageDraw.Draw(im)
    x=size//2;r=max(1,round(H*.27));y=size-H+r
    d.line((x-1,size-1,x+1,size-1),2)
    d.line((x,size-2,x,y),14,1 if H<14 else 2)
    if H>=9:
        d.line((x-1,size-2,x-3,size-4),2);d.line((x+1,size-3,x+3,size-5),14)
    d.ellipse((x-r,y-r,x+r,y+r),5)
    q=r//2
    d.ellipse((x-q,y-q,x+q,y+q),9)
    if H<7:d.point((x,y),9)
    return im

BASE=1120
@lru_cache(None)
def atlas():
    from flight import raw
    buf=bytearray();defs={}
    for kind,sizes,draw in [('p',range(8,81,4),pillar),('f',range(4,17,2),flower)]:
        for height in sizes:
            im=draw(height)
            parts=[]
            for y in range(0,im.height,32):
                part=im.crop((0,y,im.width,min(y+32,im.height)))
                parts.append((-im.width//2,y-im.height,part.width//8,part.height//8,BASE+len(buf)//32))
                buf+=raw(part)
            defs[kind,height]=parts
    assert BASE+len(buf)//32<=1536,(BASE,len(buf)//32)
    return buf,defs

def markers(t):
    # Tuples of remaining distance, family, shoulder and world-space lane.
    for n in range(7):
        tau=NEAR+n*PITCH+((12-t)%PITCH)
        for offset,kind,lane,sides in [(0,'p',1.69,(-1,1)),(12,'f',1.52,(-1,1)),(24,'f',1.83,(-1,1))]:
            depth=tau+offset
            for side in sides:
                yield depth,kind,side,lane
    # The leading pair's daisies may still be in view after its pillars exit.
    for offset,lane in ((12,1.52),(24,1.83)):
        depth=NEAR-PITCH+((12-t)%PITCH)+offset
        if depth>=NEAR:
            for side in (-1,1):yield depth,'f',side,lane

def projected(t):
    curve=line(t)
    for z,kind,side,lane in sorted(markers(t)):
        h=round(FOCAL/z)-1
        if not 0<=h<HEIGHT:continue
        if kind=='p':
            if h<11:continue
            H=max(8,min(80,4*round((h+1)*.193)))
        else:
            if h<18:continue
            H=max(4,min(16,2*round((h+1)*.09)))
        x=160+curve[h]+side*(round((h+1)*lane)+4)
        yield kind,H,x,HORIZON+h
