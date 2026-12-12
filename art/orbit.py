"""Light a spinning ocean world under a hard directional sun, native MD pixels."""
from worlds import *
from pathlib import Path
from flight import raw
def fbm(w,h,octaves,seed):
 g=np.random.default_rng(seed);t=np.zeros((h,w))
 for n in range(octaves):
    z=2<<n
    a=g.normal(0,1,(z,2*z)).astype('float32')
    a=np.tile(a,(1,3))
    t+=np.asarray(Image.fromarray(a).resize((w*3,h),Image.Resampling.BICUBIC))[:,w:w+w]*(.64**n)
 return (t-t.mean())/t.std()
space=shades([(0,0,1),(0,0,2),(1,1,3),(2,1,4),(4,2,5),(7,4,6),(7,7,7)])
moon=shades([(0,0,1),(1,1,3),(3,2,4),(5,4,5),(7,6,6),(7,7,7)])
planet=[(0,0,0),(0,0,1),(0,1,2),(0,1,4),(0,2,6),(0,4,7),(0,6,7),(4,7,7),(1,3,3),(2,5,2),(5,6,2),(7,6,3),(2,3,5),(4,5,7),(6,7,7),(7,7,7)]
def globe():
 y,x=np.mgrid[-64:64,-64:64];x=(x+.5)/63;y=(y+.5)/63
 r=np.hypot(x,y);z=np.sqrt(np.clip(1-r*r,0,1));k=.29
 lat=y*cos(k)+x*sin(k);u=x*cos(k)-y*sin(k)
 light=np.clip(.38*z-.75*x-.55*y,0,1)
 dither=np.tile(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]),(32,32))/16-.5
 light+=dither*.115
 v=np.minimum(287,((np.arcsin(lat.clip(-1,1))/pi+.5)*288).astype(int))
 u=(np.arctan2(u,z)*576/(pi*2)).astype(int)
 land=fbm(576,288,8,123);fog=fbm(576,288,8,9)
 p=[]
 for j in range(192):
    h=land[v,(u+j*3)%576];wind=(np.sin(v/11)*11+fog[v,(u+j*3)%576]*4).astype(int)
    cloud=fog[v,(u+j*3+wind)%576]>.68
    a=np.where(h>.41,8+np.floor((h*.64+light*1.1).clip(0,3)),3+np.floor(light.clip(0,.99)*3))
    a=np.where((h>.25)&(h<=.41),6,a)
    a=np.where((abs(lat)>.924)|cloud,12+np.floor(light.clip(0,.99)*4),a)
    a=np.where(light<.31,np.where(cloud,12,np.where(h>.4,8,3)),a)
    a=np.where(light<.18,np.where(cloud,3,2),a)
    a=np.where(light<.04,1,a)
    a=np.where((light<.10)&(h>.26)&(h<.37)&(dither>.18),11,a)
    a=np.where((r>.932)&(light>.15),6,a);a=np.where((r>.974)&(light>.1),7,a)
    a=np.where(r>.987,np.where(light>.4,15,5),a);a=np.where(r>1,0,a)
    im=Image.fromarray(a.astype('uint8'))
    p.append(b''.join(raw(im.crop((x,y,x+32,y+32))) for y in range(0,128,32) for x in range(0,128,32)))
 Path('build/planet.bin').write_bytes(b''.join(p))
def make():
 a,b=blank(),blank()
 y,x=np.mgrid[:224,:512]
 dust=fbm(512,224,7,37)
 z=np.maximum(1,(5.4-abs(y-112-50*np.cos(x*pi/256))*.102)+dust*2)
 im=Image.fromarray(np.uint8(z.clip(1,13)))
 b.putdata(im.tobytes())
 rng=Random(389)
 for i in range(340):
    x,y=rng.randrange(512),rng.randrange(224);c=rng.randrange(8,16)
    b.putpixel((x,y),c)
    if i%21==0:
        d=ImageDraw.Draw(b);d.line((x-2,y,x+2,y),10);d.line((x,y-3,x,y+3),11);b.putpixel((x,y),15)
 for u,v,h in [(92,55,25),(410,146,16)]:
    for dy in range(-h,h+1):
        for dx in range(-h,h+1):
            r=hypot(dx,dy)/h
            if r<=1:
                l=(-dx*.78-dy*.6)/h
                val=int(2+12*max(l,0)+rng.random()*1.75)
                a.putpixel((u+dx,v+dy),min(15,val))
 return a,b,[space,moon,planet]
