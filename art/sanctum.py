"""The Drowned Orrery, a horizontal 2-plane 4bpp backdrop for SKYBREAK."""
from random import Random
from math import cos,sin,pi
import numpy as np
from PIL import Image,ImageDraw

SEA=[(0,0,0),(0,0,2),(1,1,3),(0,1,4),
     (0,2,5),(0,3,5),(0,3,6),(0,4,6),
     (0,5,6),(0,5,7),(0,6,7),(1,7,7),
     (2,7,7),(4,7,7),(5,7,7),(7,7,7)]
RUIN=[(0,0,0),(0,0,1),(1,0,2),(1,1,3),
      (1,2,4),(1,3,5),(2,5,6),(4,7,7),
      (2,1,3),(4,2,3),(5,3,2),(7,5,2),
      (7,6,3),(7,7,6),(3,1,5),(6,3,6)]

def abyss():
    rng=Random(1721)
    y,x=np.mgrid[0:224,0:256]
    # Volumetric rays expand and attenuate. Soft edges sit behind knife-edge rays.
    t=np.minimum(y/205,1)
    light=2+4.8*(1-t)**2
    for u,width,power,drift in ((199,46,2.8,68),(187,13,4,99),
                             (209,4,3,81),(176,3,1.8,98),
                             (218,9,1.3,68),(74,23,1.4,65),
                             (56,5,3.1,84),(67,2.8,3,94),(8,5,1.6,66)):
        r=np.abs((x-u+t*drift+128)%256-128)/(width*(1+t))
        light+=power*(1-t**1.5)*(np.maximum(0,1-r**2)**.55)
    # Distorted rings of light at the distant surface.
    v=(y+9)**.80
    a=x*(np.pi/128)
    ripples=np.sin(8*a+1.3*v+np.sin(5*a-.8*v)*2)+.8*np.sin(v*2.3-4*a)
    net=np.sin(13*a+v*2.2+np.sin(7*a+1.7*v))+.6*np.sin(7*a-1.5*v)
    w=np.maximum(0,1-y/38)**1.35
    light+=(.9+1.4*ripples+2*(np.abs(net)<.30)+1*(np.abs(net)<.12))*w
    level=np.floor(light+.5+np.where((x+y)%2,.16,-.16))
    sea=Image.frombytes("P",(256,224),level.clip(1,15).astype('uint8').tobytes())
    d=ImageDraw.Draw(sea)
    # Fine splintered edges and debris glints
    for i in range(30):
        u=rng.randrange(249);v=rng.randrange(19)
        c=min(15,sea.getpixel((u,v))+rng.randrange(1,5))
        d.line((u,v,u+rng.randrange(1,6),v),c)
    for i in range(140):
        u=rng.randrange(255);v=rng.randrange(22,190)
        c=min(15,sea.getpixel((u,v))+rng.choice([1,2,4]))
        d.point((u,v),c)
        if i%11==0:d.point((u+1,v),c-1)
    # Silhouettes in the last band of daylight.
    for x,y,n in ((85,69,7),(189,122,4)):
        for i in range(n):
            u=x+i*7;v=y+rng.randint(-9,9)
            c=max(1,sea.getpixel((u,v))-4)
            d.polygon([(u,v),(u+3,v-2),(u+6,v),(u+3,v+1)],c)
            d.polygon([(u+5,v),(u+7,v-1),(u+7,v+1)],c)
            d.point((u+2,v-1),max(c+1,3))
    for x,h,w in [(15,133,12),(56,134,12),(110,155,9),(121,164,8),(169,124,8),(198,124,8),(227,124,8)]:
        d.rectangle((x,h,x+w,208),2)
        d.rectangle((x-2,h-2,x+w+2,h+3),2)
        d.line((x,h+3,x,166),3)
    d.polygon([(12,131),(36,119),(71,131)],2)
    d.rectangle((166,119,239,123),2)
    d.rectangle((169,119,192,120),3)
    for u in (177,206):
        d.polygon([(u,124),(u+21,124),(u+21,137),(u+17,130),(u+12,127),
                   (u+8,127),(u+4,130),(u,137)],2)
    for x in [15,56,169,198,227]:
        y=124 if x>60 else 133
        d.line((x+1,y+4,x+1,y+19),3)
        d.line((x-2,y+1,x+8,y+1),3)
        d.line((x-3,y+2,x+10,y+2),2)
    d.polygon([(166,118),(200,104),(226,118)],2)
    d.line([(166,118),(200,104),(225,117)],3)
    d.polygon([(177,116),(199,107),(218,116)],3)
    d.ellipse((194,109,200,115),2)
    d.point((197,112),6)
    for x in (183,201,205,209):
        d.line((x,109+abs(x-200)//2,x,116),2)
    for x in [30,33,41]:
        d.line((x,131,x+1,139+x%7),2)
    d.polygon([(0,176),(44,171),(87,186),(124,177),(139,178),(219,149),(255,176),(255,223),(0,223)],1)
    b=Image.new("P",(512,224))
    for x in (0,256):b.paste(sea,(x,0))
    # A receding causeway and an obelisk on the far side of the courtyard.
    d=ImageDraw.Draw(b)
    d.polygon([(280,178),(329,143),(371,162),(418,173),(410,217),(280,217)],2)
    d.polygon([(298,177),(327,147),(337,145),(343,151),(399,171),(405,217),(301,217)],1)
    d.polygon([(326,149),(329,103),(334,93),(339,103),(341,149)],1)
    d.line([(326,149),(329,103),(334,93)],4)
    d.line((329,104,339,104),2)
    for v in (105,108,137,142):
        d.line((328,v,339,v),3)
    for v in range(147,173,4):
        d.line((320-(v-147),v,344+(v-147),v),3)
        d.line((328-(v-147),v+1,344,v+1),2)
    for u,v in ((362,151),(375,155),(404,157),(416,149)):
        d.rectangle((u,v-13,u+5,v+14),2)
        d.line((u,v-13,u,v+12),3)
    return b


def gallery():
    a=Image.new('P',(512,224))
    d=ImageDraw.Draw(a)
    rng=Random(14)
    rect=d.rectangle
    ln=d.line
    p=d.polygon
    pt=d.point
    def sparkle(x,y):
        ln((x,y-4,x,y+4),11)
        ln((x-2,y,x+2,y),12)
        ln((x,y-1,x,y+1),13)

    def leaf(x,y,h,r,c):
        # Feathered sea-fans
        for j in range(h):
            u=x+round(j*r/h+sin(j*.36)*1.7)
            w=round(sin(j*pi/h)*1.7)
            ln((u-w,y-j,u+w,y-j),c)
            if j%4==0:
                ln((u,y-j,u+w+2,y-j-2),c)
                ln((u-1,y-j,u-w-2,y-j-2),c)
            if j>h*2//3:pt((u+w,y-j),min(c+1,15))

    def mirror_gem(x,y,r):
        for i,c in enumerate([2,10,12,9,4,6]):
            h=r-i; w=max(1,(r-i)//2)
            p([(x,y-h),(x-w,y),(x,y+h),(x+w,y)],c)
        ln((x,y-r+6,x,y),7)
        pt((x-1,y-2),13)

    def col(x,y,broken=False):
        # Repeating segments of fluted basalt, copper leaf and marble
        for j in range(y,201,32):
            for z,c in enumerate([6,4,3,2,2,4,5,3,2,1,2,4,4,3,2,1,
                                  2,4,3,2,1,1,3,3,2,1,1,1,2,3,3,1]):
                ln((x+z,j,x+z,j+31),c)
            ln((x,j,x+31,j),1)
            ln((x+1,j+1,x+8,j+1),5)
            ln((x+13,j+1,x+19,j+1),4)
            ln([(x+8,j),(x+10,j+5),(x+8,j+9)],2)
            ln((x+6,j+19,x+6,j+23),6)
        if broken:
            p([(x,y+4),(x+6,y-6),(x+11,y-7),(x+14,y-2),(x+20,y-9),
                (x+31,y-4),(x+31,y+3),(x+22,y+6),(x+12,y+1)],3)
            p([(x,y+4),(x+6,y-6),(x+11,y-7),(x+14,y-2),(x+20,y-9),
               (x+27,y-5),(x+21,y-4),(x+9,y+3)],5)
            ln([(x,y+4),(x+6,y-6),(x+11,y-7)],7)
            ln([(x+14,y-2),(x+20,y-9),(x+27,y-5)],6)
            ln([(x+10,y),(x+14,y+10),(x+10,y+14),(x+11,y+20)],1)
        else:
            for i,(w,c) in enumerate([(23,7),(24,5),(24,4),(24,2),(23,3),(21,5),(20,3),(19,1),
                                       (18,11),(18,9),(18,2),(17,5),(17,3),(16,2),(16,1)]):
                ln((x+16-w,y+i,x+15+w,y+i),c)
            for u in (x-2,x+33):
                d.ellipse((u-4,y+1,u+4,y+9),3,2)
                d.ellipse((u-3,y+2,u+3,y+8),2,10)
                ln((u-1,y+3,u+1,y+3),12)
                pt((u,y+5),10)
        v=y+25
        for i,c in enumerate([1,5,3,2,10,11,9,1]):
            ln((x-2,v+i,x+33,v+i),c)
        ln((x,v+5,x+11,v+5),12)
        mirror_gem(x+15,v+5,10)
        sparkle(x+3,v+5)
        for i,c in enumerate([3,1,10,9,1,4,3,2,1,5,4,3,1,1,1]):
            ln((x-2-i//4,184+i,x+33+i//4,184+i),c)
        # Draped light from the surface across the shaft.
        for j in range(y+47,169,54):
            ln([(x,j),(x+3,j+2),(x+6,j+2),(x+10,j+5),(x+12,j+4)],5)
            ln([(x+1,j),(x+3,j+1),(x+7,j+1)],6)
            ln([(x+12,j+4),(x+17,j),(x+20,j),(x+23,j+2)],4)

    for x,y,br in ((32,32,False),(240,104,True),(336,48,False),(424,72,True)):
        col(x,y,br)

    # Remnants of the coffered ceiling and an open, broken lintel.
    for x,y,end in [(0,32,102),(310,48,399)]:
        p([(x,y),(x,y-12),(x+10,y-17),(end-15,y-17),(end,y-13),
           (end-4,y-5),(end-9,y)],2)
        ln((x+11,y-17,end-15,y-17),6)
        ln((x+7,y-15,end-9,y-15),4)
        ln((x+2,y-12,end-6,y-12),9)
        ln((x+2,y-11,end-6,y-11),11)
        ln((x+2,y-3,end-8,y-3),4)
        for u in range(x+8,end-11,8):
            ln([(u-4,y-9),(u,y-5),(u+4,y-9)],5)
            pt((u,y-8),11)
        for u in [x+6,end-17]:
            ln((u,y,u,y+22),3)
            for j in range(3,22,5):
                pt((u,y+j),10)
            mirror_gem(u,y+25,7)
        for i in range(6):
            leaf(x+26+i*6,y-18,rng.randint(7,21),rng.randint(-7,7),3)

    # Openwork brass armillary with zodiacal markers and a core of sea glass.
    def orrery(x,y):
        for sign in (-1,1):
            for k in range(9):
                u=x+sign*(16+k)
                ln((u,y+38,u+sign*4,y+25-k//2),2+k%4)
            mirror_gem(x+sign*24,y+22,8)
        for i,c in enumerate([5,2,10,9,2,4,3,2,3,2,1]):
            ln((x-27-i//3,y+36+i,x+27+i//3,y+36+i),c)
        for w,h,c in [(31,31,1),(30,30,10),(29,29,3),(28,28,2),(27,27,11),
                      (23,23,3),(15,29,10),(25,9,10)]:
            d.ellipse((x-w,y-h,x+w,y+h),outline=c)
        for i in range(32):
            phi=pi*i/16
            u,v=round(29*cos(phi)),round(29*sin(phi))
            if i%8==0:
                mirror_gem(x+u,y+v,7)
            elif i%4==0:
                d.ellipse((x+u-2,y+v-2,x+u+2,y+v+2),11,2)
                pt((x+u,y+v),13)
            else:
                ln((x+u,y+v,x+round(26*cos(phi)),y+round(26*sin(phi))),12 if i%2==0 else 10)
        for phi in (.6,-.6):
            u,v=round(37*cos(phi)),round(37*sin(phi))
            ln((x-u,y-v,x+u,y+v),9)
            pt((x-u,y-v),12)
            pt((x+u,y+v),12)
        for r,c in [(14,2),(13,4),(11,7),(10,5),(9,4)]:
            d.ellipse((x-r,y-r,x+r,y+r),c)
        mirror_gem(x,y,18)
        sparkle(x-20,y-21)
        sparkle(x,y-3)
        sparkle(x+28,y+8)

    orrery(147,149)
    # Near field: irregular rocky seabed with two coral species.
    for x in range(0,512,64):
        rect((x,201,x+63,223),1)
        for i in range(2):
            u=x+i*32
            p([(u,201),(u+9,192),(u+25,190),(u+31,196),(u+31,201)],2)
            ln([(u,201),(u+9,192),(u+22,190)],4)
            ln((u+10,193,u+18,192),3)
        for i in range(12):
            u=x+rng.randint(9,55)
            h=rng.randint(6,19)
            leaf(u,rng.randint(201,218),h,rng.randint(-5,5),rng.choice([1,2,3,4,8]))
        for i in range(3):
            u=x+rng.randint(4,59);v=rng.randint(190,209)
            ln([(u-1,v),(u-2,v+7),(u,v+11),(u+2,v+16)],8)
            ln([(u+2,v+4),(u+4,v+7),(u+2,v+10)],14)
            d.ellipse((u-3,v-3,u+3,v+3),14)
            ln((u-2,v+2,u+2,v+2),8)
            ln((u-1,v-2,u+1,v-2),15)
            pt((u-1,v-2),13)
    for u,h in ((30,38),(90,21),(296,38),(324,26),(476,34)):
        for i in range(4):
            leaf(u+i*4,202,rng.randint(h//2,h),rng.randint(-11,11),rng.choice([2,3,4,8]))
    # Staghorn corals; the outermost tips catch golden motes.
    def antler(x,y,h,sign):
        q=x+sign*(h//2)
        z=y-h
        ln([(x,y),(x,y-3),(q,z+4),(q,z)],8,max(1,h//4))
        ln([(x-1,y),(x-1,y-3),(q-1,z+4),(q-1,z)],14)
        if h>7:
            antler(q,z+2,h-4,sign)
            antler((x+q)//2,y-h//2,h-4,-sign)
        else:
            pt((q-1,z),15)
            if rng.randrange(3)==0:pt((q-1,z-1),12)
    for u,v,h in ((61,215,13),(212,213,15),(383,203,14),(460,209,17)):
        antler(u,v,h,1)
        antler(u,v,h-2,-1)
    return a


def make():
    return gallery(),abyss(),[SEA,RUIN,SEA.copy()]


if __name__=="__main__":
    a,b,colors=make()
    seen=set()
    for im,palette in [(b,SEA),(a,RUIN)]:
        im.putpalette([round(255*v/7) for rgb in palette for v in rgb])
        count=len(seen)
        for y in range(0,224,8):
            for x in range(0,512,8):
                t=im.crop((x,y,x+8,y+8))
                seen.add(min(t.tobytes(),t.transpose(0).tobytes(),t.transpose(1).tobytes(),t.transpose(3).tobytes()))
        print('tiles',len(seen)-count,len(seen))
    bg=b.convert('RGB')
    bg.paste(a.convert('RGB'),mask=a.point([0]+[255]*255,'L'))
    bg.resize((1536,672),0).save('build/sanctum.png')
