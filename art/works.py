"""The Helios Foundry. Foreground escapements, elevated rails and crucibles."""
from random import Random
from math import sin,cos,pi,atan2
from PIL import Image,ImageDraw

# 10–11 hot furnace lips, 12–15 liquid metal (rotate).
EMBER=[(0,0,0),(1,0,1),(2,1,2),(3,1,2),
       (4,1,2),(5,1,1),(6,2,1),(7,3,1),
       (7,4,1),(7,5,2),(7,6,3),(7,7,5),
       (7,3,0),(7,5,1),(7,7,4),(7,6,2)]
# 12–15 moving gear highlights
BRASS=[(0,0,0),(0,0,1),(1,1,2),(2,2,3),
       (2,4,5),(4,7,7),(3,1,1),(4,2,1),
       (6,3,1),(7,5,2),(7,7,5),(2,1,1),
       (3,1,1),(5,2,1),(7,6,2),(7,4,1)]

def smelter():
    g=Random(911)
    b=Image.new("P",(256,224))
    d=ImageDraw.Draw(b)
    ln=d.line;R=d.rectangle;P=d.polygon;pt=d.point
    for y in range(224):
        v=min(8,2+y//17)
        ln((0,y,255,y),v)
        if y%17<3 and v>2:
            for x in range(y%2,256,2):pt((x,y),v-1)
    for k in range(55):
        x=g.randrange(256);y=g.randint(23,65)
        ln((x,y,x+g.randint(2,20),y),g.choice((3,4,5)))
    # Hot vapor against the far city and a forest of smokestacks.
    def chimney(x,y,c):
        P([(x-3,158),(x,y),(x+6,y),(x+9,158)],c)
        for v in (0,4,19,23):
            ln((x-1,y+v,x+7,y+v),c)
            if c<3:ln((x+1,y+v+1,x+6,y+v+1),3)
        ln((x+6,y+2,x+7,y+39),4)
        pt((x+3,y-1),7)
    for x in range(-3,256,8):
        y=g.randint(43,97)
        if g.randrange(2):chimney(x,y,3)
        R((x,y+15,x+g.randint(8,20),151),3)
    for x in (6,24,37,92,159,184,205,238):
        chimney(x,g.randint(17,55),2)
    for x in range(0,256,18):
        y=g.randrange(76,117)
        R((x-3,y,x+18,174),2)
        for u in range(x,x+16,4):
            for v in range(y+5,150,5):
                if g.randrange(3):
                    ln((u,v,u+1,v),g.choice((4,5,6,8)))
    def rail(y):
        ln((0,y,255,y),1,3)
        ln((0,y-6,255,y-6),2)
        ln((0,y+9,255,y+9),1,2)
        for x in range(0,256,16):
            ln((x,y-6,x,y),1)
            ln([(x,y+1),(x+8,y+9),(x+16,y+1)],1,2)
            pt((x+8,y+9),6)
    rail(72)
    for x in [8,225]:
        for v in range(0,140,16):
            ln((x,v,x,v+16),1,3)
            ln((x+19,v,x+19,v+16),1,3)
            ln([(x,v),(x+18,v+16),(x,v+16),(x+18,v)],2)
            ln((x+1,v+1,x+1,v+13),3)
        for k in range(3):
            ln([(x+2+t,20+8*k+round(.43*t-t*t*.004)) for t in range(100)],2)
    # Blast furnaces. Circular cheeks, segmented armor, heat slits.
    def oven(x,y,r):
        for i,c in enumerate([1,3,2,1,4,5,3,1,5,6,8,10]):
            m=r-i
            d.ellipse((x-m,y-m,x+m,y+m),c)
            R((x-m,y,x+m,184),c)
        for i in range(13):
            t=i*pi/12
            u=x+round((r-6)*cos(t));v=y-round((r-6)*sin(t))
            if i%2:
                ln((x+round((r-9)*cos(t)),y-round((r-9)*sin(t)),
                    x+round((r-3)*cos(t)),y-round((r-3)*sin(t))),1)
            else:
                d.ellipse((u-2,v-2,u+2,v+2),1)
                pt((u-1,v-1),7)
        for u in range(x-r+14,x+r-11,6):
            ln((u,y-r+17,u,174),6,2)
            ln((u+2,y-r+17,u+2,174),11)
        for i,c in enumerate((1,4,2,1,5,8,10,4,2,1)):
            ln((x-r-3,161+i,x+r+3,161+i),c)
        for x0 in (x-r+2,x+r-8):
            for v in range(y,159,9):
                R((x0,v,x0+5,v+6),3)
                ln((x0,v+2,x0+4,v+2),2)
                pt((x0+3,v+4),8)
    R((0,131,255,197),1)
    oven(30,139,21)
    oven(220,139,21)
    oven(125,133,46)
    # Great casting nozzle, staggered ribs and a white-hot stream.
    for s in (-1,1):
        x=125+s*50
        ln((x,0,x,173),1,12)
        ln((x-2,0,x-2,169),3,5)
        ln((x-3,0,x-3,168),4)
        for y in range(5,168,25):
            for j,c in enumerate((4,3,1,2,1)):
                ln((x-7,y+j,x+7,y+j),c)
        u=x+s*12
        ln((u,94,u,184),2,4)
        ln((u+s*2,94,u+s*2,184),5)
        for j in range(6):
            ln((u,125+8*j,x,128+8*j),3)
    for z,c in ((33,1),(30,3),(26,2),(22,1),(18,3),(15,2)):
        P([(125-z,0),(125+z,0),(125+z,29),(125+z//2,49),(125-z//2,49),(125-z,29)],c)
    for v in (6,26,49):
        w=35 if v<29 else 21
        for j,c in enumerate((1,3,4,2,1,5)):
            ln((125-w,v+j,125+w,v+j),c)
        for x in range(125-w+4,125+w-2,8):
            pt((x,v+3),7)
    for x in range(103,151,7):
        ln((x,14,x,23),5,3)
        ln((x,16,x,22),9)
    for x,w,y in ((125,12,55),(29,5,165),(221,5,165)):
        for i in range(-w,w+1):
            phase=g.randrange(4)
            for v in range(y,206):
                c=12+((phase+(v-y)//6)%4)
                if abs(i)>=w-1:c=7 if abs(i)==w else 9
                elif abs(i)<w//2 and i%4!=2:c=11
                pt((x+i,v),c)
        for _ in range(80):
            u=x+g.randint(-w*2,w*2)
            v=g.randint(y+3,201)
            ln((u,v,u,v+g.randrange(4)),g.choice((7,10,11,14)))
    rail(179)
    for v in range(193,224):
        ln((0,v,255,v),g.choice((6,7,8,9)))
        for i in range(32):
            x=g.randrange(256)
            ln((x,v,x+g.randrange(2,17),v),g.choice((6,9,11,12,13,14,15)))
    for _ in range(148):
        x=g.randrange(256);y=g.randrange(20,195)
        pt((x,y),g.choice((5,6,7,9,10)))
    layer=Image.new('P',(512,224))
    layer.paste(b);layer.paste(b,(256,0))
    return layer


def gears():
    a=Image.new('P',(512,224))
    d=ImageDraw.Draw(a)
    ln=d.line;R=d.rectangle;P=d.polygon;pt=d.point
    def disk(x,y,r,c):
        d.ellipse((x-r,y-r,x+r,y+r),c)
    def bolt(x,y):
        disk(x,y,3,1)
        disk(x,y,2,3)
        ln((x-1,y-1,x+1,y-1),5)
        ln((x-1,y+1,x+1,y+1),2)
    def shaft(x,y0,y1):
        for n,c in enumerate((1,2,3,4,3,3,2,1,1,3,2,1)):
            ln((x+n,y0,x+n,y1),c)
        for y in range(y0+7,y1,41):
            for j,c in enumerate((1,5,4,3,2,1)):
                ln((x-2,y+j,x+13,y+j),c)
    def wheel(x,y,r,n,rev=1):
        def loc(i,r,offset=0):
            t=2*pi*i/n+offset
            return x+round(r*cos(t)), y+round(r*sin(t))
        # Thick tooth bevel with directional brass edge.
        for i in range(n):
            P([loc(i-.33,r-4),loc(i-.21,r+6),loc(i+.21,r+6),loc(i+.33,r-4)],1)
            P([loc(i-.26,r-4),loc(i-.17,r+4),loc(i+.17,r+4),loc(i+.26,r-4)],7)
            ln([loc(i-.24,r-2),loc(i-.17,r+4),loc(i+.17,r+4)],9)
            ln((loc(i+.17,r+4),loc(i+.26,r-4)),6)
        for j,c in enumerate((1,9,8,7,6,11,1,8,7,1,0)):
            disk(x,y,r-j,c)
        for i in range(n):
            u,v=loc(i,r-4)
            disk(u,v,2,1)
            disk(u,v,1,12+(rev*i)%4)
        # Sturdy tapering spokes and two machined concentric rings.
        for i in range(8):
            t=i*pi/4
            for h,c in ((4,1),(3,6),(2,7)):
                ln((x,y)+loc(0,r-8,t),c,2*h)
            u,v=loc(0,r-8,t)
            ln((x,y-2,u,v-2),8)
            u,v=loc(0,r-12,t)
            disk(u,v,2,6)
            disk(u,v,1,9)
        # The race and bearing ride on the light cycle. Correct direction
        # is reversed on the small idlers in contact with the flywheel.
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                dist=u*u+v*v
                if (r-6)**2<=dist<(r-2)**2:
                    t=atan2(v,u)/(pi*2)+1
                    j=int((t*n+.5)%1*4)
                    pt((x+u,y+v),12+(rev*j)%4)
        for i in range(n):
            u,v=loc(i,r-4)
            disk(u,v,1,6)
            pt((u,v-1),10)
            pt((u,v),9)
        for k,c in ((6,1),(5,9),(4,7),(3,6),(2,1),(1,4),(0,2)):
            disk(x,y,r//4+k,c)
        for i in range(8):
            u,v=loc(0,r//4-2,i*pi/4)
            if r>40:disk(u,v,2,3)
            pt((u,v),5)
        for q in range(-3,4):
            pt((x-r//2+q,y-round(.8*r)),10)
            pt((x-r//2,y-round(.8*r)+q),10)
        disk(x,y,r//6,1)
        disk(x,y,r//6-2,3)
        bolt(x,y)
    # A gantry and its sagging chains. Ground the foreground in cool steel.
    for x in (32,320):
        shaft(x,0,222)
        shaft(x+17,0,221)
        for u in (x+40,x+67):
            for y in range(0,90 if x<100 else 142,8):
                d.ellipse((u-2,y-1,u+2,y+5),1,3)
                ln((u,y+3,u,y+7),1,2)
                ln((u,y,u,y+2),4)
    for x in range(0,512,32):
        ln((x,0,x+29,17),1,6)
        ln((x,0,x+29,17),3,2)
        ln((x,223,x+29,202),1,7)
        ln((x,222,x+29,201),3,3)
        ln((x,202,x,223),1,5)
        ln((x,202,x,223),2,2)
    for u in range(0,512,128):
        for k in range(2):
            v=10+k*6
            ln([(u+x,v+round(sin(x*pi/128)*(14+k*12))) for x in range(129)],1,2)
    for y in [0,14,201,218]:
        for i,c in enumerate([1,4,3,2,1,1]):
            ln((0,y+i,511,y+i),c)
        for x in range(8,512,16):pt((x,y+2),8)
    for x in (38,326):
        ln((x,4,x+50,85),1,11)
        ln((x,4,x+50,85),3,4)
        ln((x+70,146,x+16,212),1,11)
        ln((x+70,146,x+16,212),3,4)
    for x,y,u,v in [(43,137,80,137),(145,12,145,72),(335,97,368,97),
                    (297,160,316,213),(432,168,462,215)]:
        for n,c in [(14,1),(10,3),(7,2),(3,1)]:
            ln((x,y,u,v),c,n)
    wheel(80,137,57,24)
    wheel(145,72,32,16,-1)
    wheel(368,97,57,24,1)
    wheel(432,168,32,16,-1)
    wheel(297,160,32,16,-1)
    return a

def make():
    return gears(),smelter(),[EMBER,BRASS,EMBER.copy()]

if __name__=='__main__':
    import pack
    a,b,p=make()
    for im,pal in zip([b,a],p):im.putpalette([round(255*v/7) for rgb in pal for v in rgb])
    bg=b.convert('RGB')
    bg.paste(a.convert('RGB'),(0,0),a.point([0]+[255]*255,'L'))
    bg.resize((1536,672),0).save('build/works.png')
    pack.build(9,make)
