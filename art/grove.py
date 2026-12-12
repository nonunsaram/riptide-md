"""Emerald Meridian. Lit colonnade behind the dark branches of a strangler fig."""
from random import Random
from math import sin, cos, pi
from PIL import Image,ImageDraw
import numpy as np

# Palace and godrays. Last four inks reserved for suspended pollen.
SUN=[(0,0,0),(0,2,2),(0,3,3),(1,4,3),
     (2,5,3),(3,5,2),(4,6,3),(5,6,3),
     (6,6,4),(7,7,4),(7,7,5),(7,7,7),
     (7,7,6),(6,7,3),(5,6,2),(6,7,4)]
LEAF=[(0,0,0),(0,1,2),(0,2,2),(0,3,2),
      (1,4,2),(2,5,1),(4,6,2),(6,7,2),
      (2,2,2),(3,3,2),(4,4,2),(6,5,2),
      (4,0,2),(7,2,1),(7,5,2),(7,7,6)]

def palace():
    g=Random(301)
    b=Image.new('P',(256,224))
    d=ImageDraw.Draw(b)
    ln=d.line;R=d.rectangle;P=d.polygon;pt=d.point
    # Glowing mist; the last distant terraces barely visible.
    for y in range(224):
        ln((0,y,255,y),max(3,9-abs(78-y)//19))
    for x in [13,46,138,170,207,250]:
        h=g.randrange(42,90)
        R((x,h,x+10,161),6)
        R((x-3,h,x+13,h+4),6)
        for z in range(3):R((x+z*2,h-z*3,x+10-z*2,h),6)
    for x in range(-6,260,15):
        y=g.randrange(94,123)
        d.ellipse((x-12,y-13,x+15,y+21),5)
        R((x-12,y,x+15,184),5)
    # Ficus and a crown of misty leaves.
    def frond(x,y,r,c):
        for j in range(10):
            u=x+g.randint(-r,r)
            v=y+g.randint(-r//2,r//2)
            m=g.randint(2,r//2+1)
            d.ellipse((u-m,v-m//2,u+m,v+m//2),c)
            ln((u-m+1,v-m//2,u+1,v-m//2),min(9,c+1))
            pt((u-m,v+3),max(1,c-1))
    for x in [16,83,183,227]:
        P([(x-12,178),(x-3,117),(x,76),(x-17,57),(x-33,4),
           (x+4,42),(x+11,17),(x+36,-14),(x+16,47),
           (x+53,27),(x+19,58),(x+11,110),(x+23,167)],4)
        ln([(x+6,128),(x+10,63),(x+26,25)],5,2)
        for j in range(8):
            frond(x+g.randint(-30,33),g.randint(0,62),16,g.randint(3,5))
    # Planted benches beside the broken stairway.
    for x in range(-10,280,9):
        frond(x,g.randint(124,154),11,g.randrange(2,5))
    for x in (17,85,199,247):
        ln((x,74,x,139),4,4)
        for j in range(9):
            theta=j*2*pi/9
            u=int(cos(theta)*25);v=int(sin(theta)*7)
            P([(x,76),(x+u//2,66+v),(x+u,77+v),(x+u//2,72+v)],3)
    def ledge(x,y,w):
        for j,c in enumerate((8,6,4,2,3)):
            ln((x,y+j,x+w,y+j),c)
        for u in range(x+4,x+w,8):
            pt((u,y),4)
            pt((u+1,y+1),5)
    def pillar(x,y,h,w=14):
        R((x,y,x+w,y+h),2)
        for u,c in enumerate([6,7,5,4,3,5,6,4,3,2,4,4,3]):
            ln((x+u,y,x+u,y+h),c)
        for j in range(y+8,y+h-4,14):
            ln((x,j,x+w,j),2)
            ln((x,j+1,x+4,j+1),6)
            ln((x+8,j+1,x+10,j+3),3)
        for z in (y,y+h-8):
            ledge(x-3,z,w+6)
            ln((x-1,z+5,x+w+1,z+5),4)
        for i in range(2):
            frond(x+g.randrange(14),y+g.choice((1,h)),5,3)
    # Large stepped portal. The open arch shows the misty forest beyond.
    for x in (106,152):pillar(x,63,95)
    for s in (-1,1):
        x=136
        for i in range(6):
            u=17-i*3
            R((min(x+s*u,x+s*28),76-i*4,max(x+s*u,x+s*28),80-i*4),3)
            ln((x+s*u,76-i*4,x+s*u,79-i*4),7)
    for j in range(5):
        ledge(94+j*5,53-j*5,84-j*10)
    for j in range(4):
        ledge(123+j*3,28-j*4,26-j*6)
    R((97,58,175,65),3)
    for x in range(98,175,6):
        ln([(x,64),(x+3,59),(x+5,64)],6)
    for r,c in ((15,2),(14,5),(12,7),(11,4),(9,2),(7,5),(6,3),(3,8),(1,10)):
        d.ellipse((136-r,50-r,136+r,50+r),c)
    for j in range(16):
        t=j*pi/8
        pt((136+round(cos(t)*10),50+round(sin(t)*10)),8)
    for x,h in ((60,85),(14,44),(193,35),(224,76)):
        pillar(x,151-h,h)
    for x in (98,110,153,164):
        frond(x,g.randint(46,55),8,3)
        for k in range(3):
            u=x+g.randint(-4,5)
            ln((u,54,u+1,54+g.randint(4,26)),3)
    for j in range(10):
        ledge(117-j*5,151+j*5,39+j*10)
    for x in range(-6,266,6):
        if abs(137-x)>37:
            frond(x,g.randint(150,162),9,g.randrange(1,5))
    # Ground falloff into deep emerald.
    for y in range(181,224):
        m=max(1,5-(y-181)//7)
        for u in range(256):
            if abs(u-137)>y-125 or y>=201:pt((u,y),m)
        for n in range(20):
            x=g.randrange(256)
            if abs(x-137)>y-125 or y>=201:
                ln((x,y,x+g.randrange(1,7),y),min(6,m+g.randint(0,2)))
    # Light breaks up in the canopy, but crosses architecture and herbs in one pass.
    yy,xx=np.mgrid[:224,:256]
    data=np.array(b).astype(float)
    glow=np.zeros_like(data)
    for x,drift,width,power in ((67,104,22,1.8),(80,103,3,2),(163,130,25,1.3),
                                 (148,128,7,2.2),(193,106,17,2.3),(205,110,3,2),
                                 (224,122,6,1.5),(12,110,8,2)):
        t=yy/224
        distance=abs((xx+t*drift-x+128)%256-128)/(width*(1+t*.85))
        glow+=power*np.clip(1-distance**2,0,1)**.33 * np.clip(1.12-t,0,1)
    glow+=.18*np.where((xx+yy)%2,1,-1)
    data=np.minimum(11,np.round(data+glow))
    for k in range(113):
        x,y=g.randrange(256),g.randrange(34,192)
        data[y,x]=g.randrange(12,16)
    im=Image.frombytes('P',(256,224),data.astype('uint8').tobytes())
    layer=Image.new('P',(512,224))
    layer.paste(im);layer.paste(im,(256,0))
    return layer


def fig():
    g=Random(125)
    a=Image.new('P',(512,224))
    d=ImageDraw.Draw(a)
    ln=d.line;R=d.rectangle;P=d.polygon;pt=d.point
    # Serrated banana leaves and coral-red blossoms.
    def leaf(x,y,u,v,w,shade):
        n=max(abs(u),abs(v),1)
        previous=(x,y)
        for j in range(n+1):
            z=j/n
            xx=x+round(u*z)
            yy=y+round(v*z-(6 if abs(u)>abs(v) else 2)*sin(z*pi))
            ln((previous[0],previous[1],xx,yy),shade,2)
            previous=(xx,yy)
            k=round(w*sin(z*pi)**.68)
            h=(k//2 if j%6==0 else k)
            if abs(u)>abs(v):
                ln((xx,yy-k,xx,yy+h),shade)
                ln((xx,yy-h,xx,yy),shade+1)
                if z<.65:pt((xx,yy-h),shade+2)
                pt((xx,yy),shade+2)
            else:
                ln((xx-k,yy,xx+h,yy),shade)
                ln((xx-h,yy,xx,yy),shade+1)
                pt((xx,yy),shade+2)
    def orchid(x,y):
        for u,v in ((0,-4),(4,-2),(3,2),(-2,3),(-4,-2)):
            d.ellipse((x+u-2,y+v-2,x+u+2,y+v+2),12)
            ln((x+u,y+v-1,x,y),13,2)
        R((x-1,y-1,x+1,y+1),14)
        pt((x,y-1),15)
    def cluster(x,y,bright=False):
        for i in range(7):
            leaf(x,y,g.randint(-23,23),g.randint(-19,14),g.randint(2,6),g.randint(1,3)+bright)
    def rope(x,y,n,width):
        for j in range(n):
            u=x+round(4*sin(j*.094))
            ln((u,y+j,u+width,y+j),1)
            if j%12<8:pt((u+width,y+j),3)
            if j%8==0:
                s=g.choice([-1,1])
                P([(u,y+j),(u+5*s,y+j+3),(u+4*s,y+j+9),(u+s,y+j+5)],2)
                ln((u+s,y+j+1,u+4*s,y+j+5),4)
        if n>46:orchid(x+round(4*sin(n*.094)),y+n)
    for u in [52,324]:
        # Paired buttress roots, with outer edges in deep shade
        P([(u-48,223),(u-28,160),(u-19,121),(u-22,66),(u-43,39),
           (u-53,0),(u+42,0),(u+30,21),(u+7,56),(u+15,135),(u+34,187),
           (u+70,223)],1)
        for i in range(6):
            x=u-17+i*5
            ln([(x-10,24),(x-6+i,65),(x+3,89),(x+1+i,105),(x,128),(x+g.randint(-20,30),211)],8,3)
            ln([(x-4,53),(x+1,82),(x+4,94),(x+5,107)],9)
        for i in range(3):
            x=u+4*i
            for j in range(36,194):
                v=x+round(11*sin(j*.072+i*.3))
                ln((v-2,j,v+2,j),1)
                ln((v-1,j,v,j),2)
                if (j//12+i)%2:pt((v,j),3)
                if (j+8*i)%19==0:
                    leaf(v,j,(-1)**i*14,9,3,2)
        for i in range(22):
            v=u+10+round(5*sin(i*.8))
            ln((v,132+i,v+4,132+i),2)
        ln([(u+4,63),(u+12,44),(u+56,23),(u+81,3)],1,11)
        ln([(u+3,46),(u+19,40),(u+55,22),(u+81,2)],8,4)
        for k in range(4):rope(u+g.randint(-10,37),g.randint(4,36),g.randint(45,130),g.randint(1,3))
        for x,y in [(u-16,84),(u,145),(u+21,180),(u+44,23),(u,50)]:
            cluster(x,y,True)
            orchid(x+2,y)
    # Draped roof and a floor of leaves. Reuse a 256px strip.
    for v in (0,1):
        strip=Image.new('P',(256,48))
        d=ImageDraw.Draw(strip)
        ln=d.line;R=d.rectangle;P=d.polygon;pt=d.point
        for u in range(0,256,13):
            for x in [u,u-256,u+256]:
                cluster(x,(39 if v else 6)+g.randint(-5,4),bool(g.randrange(2)))
            if g.randrange(5)==0:orchid(u,39 if v else 6)
        for x in (0,256):a.paste(strip,(x,176 if v else 0),strip.point([0]+[255]*255,'L'))
    d=ImageDraw.Draw(a)
    ln=d.line;R=d.rectangle;P=d.polygon;pt=d.point
    for x,n in ((123,49),(140,31),(238,61),(251,89),(401,45),(451,74),(466,33)):
        rope(x,7,n,2)
    a.paste(a.crop((8,24,104,192)),(280,24))
    return a

def make():
    return fig(),palace(),[SUN,LEAF,SUN.copy()]

if __name__=='__main__':
    import pack
    a,b,p=make()
    for im,pal in zip([b,a],p):im.putpalette([round(255*v/7) for rgb in pal for v in rgb])
    bg=b.convert('RGB')
    bg.paste(a.convert('RGB'),(0,0),a.point([0]+[255]*255,'L'))
    bg.resize((1536,672),0).save('build/grove.png')
    pack.build(8,make)
