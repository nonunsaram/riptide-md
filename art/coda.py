"""Beyond the storm. Sunset above the cloud ocean, dual-scroll pixel panorama."""
from random import Random
from PIL import Image,ImageDraw
from math import sin,sqrt,pi
import numpy as np

B=[(0,0,0),(1,1,3),(2,1,4),(3,2,5),(4,2,5),(5,2,4),(6,2,3),(7,3,2),
   (7,4,2),(7,5,2),(7,6,3),(7,7,5),(7,7,7),(7,2,1),(7,4,4),(5,1,3)]
A=[(0,0,0),(1,1,3),(2,1,4),(3,1,5),(4,2,5),(5,2,5),(6,3,5),(7,4,5),
   (7,5,4),(7,6,4),(7,7,6),(7,4,2),(7,3,3),(6,2,4),(5,2,4),(3,1,4)]

def sunset(im):
    d=ImageDraw.Draw(im)
    # Air and the concentric corona share a ramp so the light bathes the horizon.
    Y,X=np.mgrid[:152,:512]
    x=X-208;y=Y-89
    r=np.hypot(x,y)
    halo=np.hypot(.66*x,y)
    sky=np.ones(r.shape)
    for edge in (10,21,32,45,57,68,78,87,95):
        z=Y+.9*(X%2)-.6*(Y%2)+np.maximum(0,90-halo)*.24
        sky+=z>edge
    sky=np.maximum(sky,np.floor(11-halo/10))
    sky=np.where((Y>84)&(r>42),np.minimum(sky,9),sky)
    sky=np.where((Y>106)&(r>54),np.minimum(sky,8),sky)
    sky=np.where((r<50)&(r>=43),9,sky)
    sky=np.where(r<43,10,sky)
    sky=np.where(r<39,11,sky)
    sky=np.where(r<37,12,sky)
    sky=np.where((r<37)&(y>7),11,sky)
    sky=np.where((r<37)&(y>17),10,sky)
    sky=np.where((r<37)&(y>26),9,sky)
    # Sunset seams across the lower limb.
    for k in [94,101,109,119]:
        sky=np.where((Y>=k)&(Y<k+1+(k-91)//11)&(r<48),8,sky)
    im.paste(Image.frombytes('P',(512,152),sky.astype('uint8').tobytes()))
    # Long paired contrails converge on the sun.
    for x,y,L in [(11,20,115),(66,10,93),(296,53,124),(385,21,72)]:
        for j in range(L):
            u=x+j;v=y+round((j if x<208 else -j)*.26)
            d.point((u,v),14 if j<.77*L else 11)
            if j>0 and j<.35*L:d.point((u,v+1),6)
        d.line((u-2,v,u+2,v),12)
        d.line((u,v-2,u,v+2),12)
    r=Random(44)
    for i in range(60):
        u,v=r.randint(0,511),r.randrange(43)
        d.point((u,v),r.choice((8,11,12)))
    # Lower haze islands.
    for j in range(28):
        u=r.randrange(512);v=r.randrange(88,128)
        for i in range(r.randrange(14,59)):
            d.point(((u+i)%512,v),10 if j%3 else 11)
    for x in range(512):
        h=round(124+6*sin(x*pi/128)+2*sin(x*pi/32)+sin(x*pi/8))
        d.line((x,h,x,151),7)
        d.line((x,h+4,x,h+10),8)
        d.line((x,h+2,x,h+3),9)
        d.line((x,h,x,h+1),11)
    d.rectangle((0,152,511,223),5)

def pillow(field,x,y,w,h,z,rng):
    yy,xx=field.shape
    for j in range(18):
        u=rng.uniform(-.99,.99)
        a=round(x+u*w)
        b=y-h*sqrt(max(0,1-u*u))*.6+rng.uniform(-.15,.15)*h
        R=h*rng.uniform(.16,.49)
        D=z+rng.uniform(-.25,.25)*h
        if j==0:a,b,R,D=x,y-h*.33,h*.74,z
        # Project each lobe onto the same depth sheet; wrap at the seam.
        width=int(1.38*R)+1
        top=max(0,int(b-R)); bottom=min(yy,int(b+R)+1)
        if top>=bottom:continue
        V,U=np.mgrid[top:bottom,-width:width+1]
        Q=R*R-((V-b)**2+(U*.74)**2)
        depth=np.where(Q>=0,D+np.sqrt(np.maximum(Q,0)),-500.)
        dx=(U+a)%xx
        field[V,dx]=np.maximum(field[V,dx],depth)

def sea(im):
    rng=Random(567)
    # Three interlocking belts of glowing anvils, separated by banks of mist.
    depth=np.full((224,512),-500.)
    for x,y,w,h in [(14,150,48,21),(74,155,60,35),(138,150,55,19),(201,159,53,18),
                    (270,154,58,25),(328,143,60,42),(404,150,51,28),(474,157,40,19)]:
        pillow(depth,x,y,w,h,15,rng)
    for layer in range(3):
        for i in range(0,512,51):
            x=i+rng.randrange(42)
            y=169+layer*39+rng.randrange(12)
            h=rng.randrange(19,33)+layer*8
            pillow(depth,x,y,55,h,50+layer*41,rng)
    # Give the rims serrated puffs at a smaller spatial scale. Their depth
    # is local to the larger billows so that they catch the same backlight.
    for k in range(356):
        x=rng.randint(0,511)
        y=rng.randint(118,223)
        z=depth[y,x]
        if z<0:continue
        R=rng.randint(3,9)
        V,U=np.mgrid[max(0,y-R):min(224,y+R+1),-R*2:R*2+1]
        Q=R*R-((V-y)**2+(U*.67)**2)
        Z=np.where(Q>0,z-R*.55+np.sqrt(np.maximum(Q,0)),-500.)
        depth[V,(U+x)%512]=np.maximum(depth[V,(U+x)%512],Z)
    D=np.maximum(depth,-50)
    vy,vx=np.gradient(D)
    Y,X=np.mgrid[0:224,0:512]
    # Backlight washes the skyline in gold. Nearer shadows tend to violet.
    light=(.52*vy-.26*vx+.26)/np.sqrt(1+vx*vx+vy*vy)
    tone=light*4.2+(205-Y)/21+2.
    edge=(D-np.roll(D,1,axis=0))>8
    upper=(D-np.roll(D,3,axis=0))>8
    tone+=upper*1.9+edge*1.6
    color=np.clip(np.floor(tone),1,10)
    color=np.where((D>0)&edge&(Y<183),10,color)
    color=np.where((D>0)&(color>8)&(Y>176),8,color)
    color=np.where((D<0)&(Y<148),0,color)
    color=np.where((D<0)&(Y>=148),4,color)
    im.paste(Image.frombytes("P",(512,224),color.astype("uint8").tobytes()))

def high(im):
    r=Random(369); d=ImageDraw.Draw(im)
    # Flattened candy-coloured high cirrus catch the light on the bottom.
    for x,y,w,h in [(4,61,85,14),(119,80,48,6),(306,69,60,11),(416,48,68,11)]:
        cells=[(r.randint(-w,w),r.randrange(12,34),r.uniform(.35,1)) for _ in range(12)]
        for dx in range(-w,w):
            k=max(z*max(0.,1-((dx-u)/R)**2)**.5 for u,R,z in cells)
            height=round((1-(dx/w)**2)*h*k)
            if not height:continue
            u=(x+dx)%512;v=y-dx//17
            d.line((u,v-height,u,v),14 if y>50 else 4)
            d.line((u,v-height//3,u,v),12 if y>50 else 6)
            d.point((u,v),9 if y>50 else 8)
    for i in range(21):
        x,y=r.randrange(512),r.randint(52,89)
        w=r.randrange(8,45)
        for k in range(w):
            d.point(((x+k)%512,y-k//24),8 if y<61 else 9)

def make():
    a=Image.new("P",(512,224)); b=Image.new("P",(512,224),1)
    sunset(b);sea(a);high(a)
    for im,pal in ((a,A),(b,B)): im.putpalette([36*v for c in pal for v in c])
    return a,b,[B,A,B]

if __name__=="__main__":
    a,b,_=make()
    composite=b.convert("RGB")
    composite.paste(a.convert("RGB"),(0,0),a.point([0]+[255]*255,"L"))
    composite.resize((1536,672),0).save("build/coda.png")
    seen=set()
    for im in [b,a]:
        for y in range(0,224,8):
            for x in range(0,512,8):
                t=im.crop((x,y,x+8,y+8))
                seen.add(min(t.tobytes(),t.transpose(0).tobytes(),t.transpose(1).tobytes(),t.transpose(3).tobytes()))
        print("Tiles",len(seen))
    assert len(seen)<1480
