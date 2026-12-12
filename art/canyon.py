"""Red pass. Sun-baked arches and wind-streaked sandstone, 512px loop."""
from random import Random
from PIL import Image,ImageDraw
import numpy as np
from math import sqrt,sin

B=[(0,0,0),(0,2,4),(0,4,5),(2,5,6),(4,6,6),(7,7,5),(7,6,3),
   (7,5,2),(7,4,1),(7,3,1),(6,2,1),(5,1,1),(4,1,2),(3,1,2),(2,1,2),(7,7,7)]
A=[(0,0,0),(1,0,1),(1,0,2),(2,0,2),(3,0,2),(3,1,2),(4,1,2),(5,1,1),
   (6,2,1),(7,3,1),(7,4,1),(7,6,2),(7,7,5),(6,4,1),(5,2,0),(4,1,0)]

def wind(im):
    d=ImageDraw.Draw(im);r=Random(773)
    for i,y in enumerate([0,13,30,46,63,76,84,92],start=1):
        d.rectangle((0,y,511,223),i)
        if y:
            for x in range(0,512,2):
                d.point((x,y-1),i)
                d.point((x+1,y),i-1)
    for x,y,w in [(3,36,73),(85,51,88),(201,32,68),(305,56,73),(445,31,66)]:
        for j in range(12):
            a,b=r.randint(-w,w),r.randrange(-10,5)
            span=r.randrange(10,65)
            for i in range(span):
                u=(x+a+i)%512; v=y+b-i//16
                if span//4<i<3*span//4: d.point((u,v+1),4 if y<40 else 5)
                d.point((u,v),4 if y<40 else 5)
                if span//4<i<span*.47:d.point((u,v-1),15)
    for i in range(15):
        x,y,w=r.randrange(512),r.randrange(56,86),r.randint(19,85)
        d.line((x,y,x+w,y),5)
    # Distance haze.
    for j in range(24):
        x=(j*23)%512
        y=r.randint(74,102)
        w=r.randint(7,29)
        d.polygon([(x-23,119),(x-9,y+12),(x,y+10),(x+1,y),(x+w,y),(x+w+3,y+20),(x+w+12,119)],8)
        d.line((x,y,x+w,y),7)
    d.rectangle((0,113,511,223),9)

def mesa(im,x,y,w,h,seed,arch=False):
    r=Random(seed); p=im.load()
    # The asymmetric facets are cut by dark, recessed horizontal shale bands.
    ledges=[r.randrange(4,11),r.randrange(13,22),h//2,h//2+6,h-15]
    steps=[0]
    for i in range(h):
        steps.append(max(-4,min(4,steps[-1]+r.choice([0,0,0,1,-1]))))
    for i in range(-w//2-24,w//2+24):
        u=(x+i)%512
        top=y+int(2*sin(i*.05)+1.3*sin(i*.2)+.52*sin(i*.48))
        if arch: top+=round(11*(abs(i)/(w*.5))**2)
        v=top
        t=abs(i)/(w*.5)
        if t>1.04: v+=round((t-1.04)*w*3.3+11)
        if t>.90 and t<=1.04: v+=round(4+(t-.90)*w)
        for j in range(max(0,v-y),h):
            yy=y+j
            if yy<v: continue
            k=abs(i+steps[j])
            if k>w*.52+max(0,(j-15)*.08)+max(0,j-h*.65)*.51: continue
            # Lotus arch with buttress feet. Warm light climbs the right wall.
            inner=0
            if arch:
                dx=i+3+round(sin(j*.23)+steps[j]*.53)
                inner=w*.254*sqrt(max(0,1-((j-61)/44)**2)) if j<61 else w*.254-(j-61)*.16
                if abs(dx)<inner: continue
            face=i+steps[j]*.53+sin(j*.15)
            z=sin(face*.21)+.38*sin(face*.63)+.18*sin(face*1.7)
            c=10 if z<-.55 else 11 if z<0 else 12 if z<.5 else 13
            if i<-w*.30 or (arch and j<31): c-=2
            if i>w*.24: c+=1
            c=max(8,min(14,c))
            if j in ledges or j in (7,8,23): c=min(c+1,14)
            if j<ledges[0]: c=9 if i<.12*w else 11
            if yy==v: c=6
            if -w*.42<i<-w*.37 and j>7 and j<h*.81:c=max(8,c-2)
            if arch and i>0 and inner>0 and abs(dx)<inner+4: c=8 if abs(dx)<inner+2 else 10
            if arch and i<0 and inner>0 and abs(dx)<inner+5: c=14
            if j>h-6: c=min(13,c+1)
            p[u,yy]=c
    d=ImageDraw.Draw(im)
    for j in range(26):
        yy=y+r.randrange(2,h-2)
        u=x+r.randint(-w//2,w//2)
        if arch and abs(u-x)<w*.29 and yy>y+15: continue
        c=r.choice([9,10,11,12,13])
        for k in range(r.randint(2,8)):
            if im.getpixel((u+k,yy))>9: im.putpixel((u+k,yy),c)

def distance(im):
    wind(im)
    mesa(im,42,58,34,83,1)
    mesa(im,107,88,70,58,2)
    mesa(im,291,69,37,84,3)
    mesa(im,388,63,26,93,4)
    mesa(im,445,73,78,88,5,True)
    mesa(im,219,46,132,108,7,True)
    d=ImageDraw.Draw(im)
    # Sunlit winding chasm below the natural bridge.
    r=Random(24)
    for row in range(112,193):
        for x in range(512):
            g=sin(x*.026)+.55*sin(x*.057)+.32*sin(x*.122)
            edge=122+g*7
            if row<edge: continue
            if row<152 and im.getpixel((x,row))>=10: continue
            c=8 if row<142 else 7 if row<160 else 9
            if abs(row-edge)<2:c=7
            im.putpixel((x,row),c)
        for i in range(6):
            a=r.randrange(512);u=(a,row)
            if im.getpixel(u)<10:
                c=r.choice([7,8,9])
                for k in range(r.randint(4,42)):
                    u=((a+k)%512,row)
                    if im.getpixel(u)>9:break
                    im.putpixel(u,c)
    for j in range(2):
        for i in range(0,512,24):
            x=i+r.randrange(8); y=r.randint(141,162)+j*17
            c=11+2*j
            d.polygon([(x-18,193),(x-6,y+11),(x,y+6),(x+1,y),(x+21,y),(x+31,y+16),(x+38,193)],c)
            d.line((x+1,y,x+20,y),c-2)
            d.line((x+3,y+3,x+14,y+3),c-1)
    d.rectangle((0,192,511,223),14)

def crag(im,x,y,w,h,flipped=False):
    # Erosion scars trace the contours of a nearby cliff.
    r=Random(x+98)
    shape=np.full((h,w),0,dtype=np.uint8)
    xs=np.arange(w)
    shift=0
    for j in range(h):
        shift=max(-4,min(4,shift+r.choice([0,0,1,-1])))
        half=(.17 if not flipped else .39)+.44*(j/h)**2
        half+=.08 if j<6 else 0
        rock=np.abs(xs-w/2+shift)<w*half
        v=xs+shift*.63
        slope=np.sin(v*.18)+.6*np.sin(v*.50)+.25*np.sin(v*.91)
        color=np.select([slope<-.55,slope<0,slope<.45],[4,3,2],default=1)
        color+=np.where((v-w/2)<-w*half*.65,3,0)
        if j%27 in (8,9,10) or j%42 in (3,4): color=np.maximum(1,color-1)
        if j==0:color[:]=11
        if 0<j<4:color[:]=7
        shape[j]=color*rock
        if np.any(rock):shape[j,np.argmax(rock)]=10 if j<32 else 7
    if flipped:
        for i in range(w):
            v=max(1,round(5+sin(i*.19)*3+sin(i*.65)*2+r.uniform(-1,1)))
            shape[:v,i]=0
            if shape[v,i]:shape[v,i]=8
            if shape[v+1,i]:shape[v+1,i]=6
        shape=np.flipud(shape)
    for j in range(h):
        for i in np.nonzero(shape[j])[0]:
            im.putpixel(((x-w//2+int(i))%512,y+j),int(shape[j,i]))

def foreground(im):
    d=ImageDraw.Draw(im)
    crag(im,39,0,153,45,True)
    crag(im,345,0,101,29,True)
    crag(im,6,71,72,121)
    crag(im,332,106,82,86)
    crag(im,360,141,78,51)
    crag(im,134,154,62,38)
    tile=Image.new("P",(128,32),3); q=ImageDraw.Draw(tile);r=Random(88)
    for j in range(32):
        q.line((0,j,127,j),1 if j>18 else 2 if j>8 else 4)
        for i in range(3):
            x=r.randrange(128)
            w=r.randrange(5,24)
            c=r.choice([1,2,3,5]) if j>3 else r.choice([7,8,9,10])
            for u in [x,x-128]:q.line((u,j,u+w,j),c)
    for x in range(0,512,128):im.paste(tile,(x,192))
    for i in range(0,512,16):
        y=r.randint(172,190)
        d.polygon([(i-10,192),(i-2,y+4),(i+3,y),(i+9,y),(i+14,y+5),(i+26,192)],3)
        d.line((i+3,y,i+9,y),7)
        d.polygon([(i-6,191),(i+4,y+2),(i+9,y+3),(i+5,191)],4)
        d.line((i+3,y+2,i+8,y+2),5)
    # Prickly silhouettes in the foreground.
    for x,y,h in [(45,188,25),(235,187,18),(438,181,33)]:
        d.line((x,y,x,y-h),2,4)
        d.line((x-1,y,x-1,y-h),5,1)
        for j in (-1,1):
            v=y-h//2+j*2
            d.line([(x,v),(x+4*j,v),(x+7*j,v-2),(x+7*j,v-8)],2,3)
            d.line((x+7*j-1,v-2,x+7*j-1,v-8),5)

def make():
    a=Image.new("P",(512,224));b=Image.new("P",(512,224),1)
    distance(b);foreground(a)
    for im,pal in ((a,A),(b,B)): im.putpalette([36*v for c in pal for v in c])
    return a,b,[B,A,B]

if __name__=="__main__":
    a,b,_=make()
    composite=b.convert("RGB")
    composite.paste(a.convert("RGB"),(0,0),a.point([0]+[255]*255,"L"))
    composite.resize((1536,672),0).save("build/canyon.png")
    seen=set()
    for im in [b,a]:
        for y in range(0,224,8):
            for x in range(0,512,8):
                t=im.crop((x,y,x+8,y+8))
                seen.add(min(t.tobytes(),t.transpose(0).tobytes(),t.transpose(1).tobytes(),t.transpose(3).tobytes()))
        print("Tiles",len(seen))
    assert len(seen)<1480
