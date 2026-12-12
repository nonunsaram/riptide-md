"""SKYBREAK | basalt pass. Animate CRAM entries 12..15 in both palettes."""
from PIL import Image, ImageDraw
from random import Random
from math import sin

LAVA=[(7,1,0),(7,4,0),(7,7,3),(7,3,0)]
B=[(0,0,0),(1,0,2),(2,0,2),(3,0,2),(4,0,2),(5,1,2),(6,1,1),(7,2,1),
   (7,3,1),(7,4,1),(7,5,1),(7,6,2)]+LAVA
A=[(0,0,0),(0,0,1),(1,0,1),(1,0,2),(2,1,3),(3,0,2),(4,0,2),(5,1,1),
   (6,0,1),(7,1,0),(7,3,0),(7,6,1)]+LAVA

def sky(im):
    r=Random(803)
    d=ImageDraw.Draw(im)
    for j,y in enumerate((0,15,30,42,53,64,73,79,85,91),start=1):
        d.rectangle((0,y,511,150),j)
        if y:
            for x in range(0,512,2):
                d.point((x,y-1),j)
                d.point((x+1,y),j-1)
    # Wind shears the ash into long, low, incandescent striations.
    for x,y,w,h in [(29,43,92,22),(119,54,70,8),(316,47,99,17),(427,63,88,19),
                    (34,66,60,8),(210,29,87,42),(382,26,59,10)]:
        bumps=[(r.randrange(-w,w),r.uniform(.25,1),r.randrange(13,42)) for i in range(12)]
        for k in range(-w,w+1):
            u=(x+k)%512
            g=max(t*max(0,1-((k-a)/s)**2)**.5 for a,t,s in bumps)
            H=round(h*g*(1-abs(k/w)**2))
            if H<1: continue
            z=y-(k//11)
            c=2 if y<50 else 4
            d.line((u,z-H,u,z),c)
            d.line((u,z-H//3,u,z),c+1)
            d.point((u,z),c+3)
    for i in range(34):
        x,y=r.randrange(512),r.randint(20,81)
        for k in range(r.randrange(12,60)):
            d.point(((x+k)%512,y-k//16), min(8,y//15+2))

def horizons(im):
    r=Random(36)
    p=im.load()
    for row,(period,base,c) in enumerate(((16,90,6),(32,100,4),(48,107,3))):
        for u in range(0,512,period):
            k=r.randint(5,period-5); h=r.randint(5,21)
            for i in range(period):
                x=(i+u)%512
                t=base-round(h*(i/k if i<k else (period-i)/(period-k)))+r.randint(-1,1)
                for y in range(t,148):
                    p[x,y]=c
                    if i>k and y<t+r.randint(1,5): p[x,y]=c+1
    d=ImageDraw.Draw(im)
    for y in range(118,152):
        d.line((0,y,511,y),2 if y<138 else 3)
        for j in range(9):
            x=r.randrange(512)
            d.line((x,y,x+r.randrange(3,32),y),r.choice([3,3,4,5]))

def cone(im,x,y,w,h,seed):
    r=Random(seed)
    p=im.load(); d=ImageDraw.Draw(im)
    # Outbursts projected outward in ballistic arcs.
    for j in range(67 if seed==431 else 26):
        dist=r.randint(-47,47)
        height=r.randint(8,46 if seed==431 else 24)
        for k in range(14):
            t=k/19
            u=x+round(dist*t)
            v=y-round(height*4*t*(1-t))
            if v<0 or k>5 and r.random()<.51: continue
            d.point((u,v),12+((14-k+j//4)%4) if j%2 else r.randint(7,11))
    for j in range(17):
        a=r.randrange(-11,10); b=r.randrange(-25,26)
        hmax=32 if seed==431 else 13
        d.polygon([(x+a-4,y+2),(x+b,y-r.randint(7,hmax)),(x+a+4,y+2)],r.randint(7,11))
    d.polygon([(x-10,y+1),(x-4,y-14),(x+1,y-8),(x+7,y-19),(x+10,y+2)],14)
    # Eroded spurs. A steep vent high on the ridge fans into a wide base.
    for i in range(-w,w+1):
        u=(x+i)%512
        t=min(1,max(0,(abs(i)-12)/(w-12)))
        v=round(y+h*(1-(1-t)**1.7)+sin(i*.3)*1.5+r.uniform(-1,1))
        for j in range(v,y+h+1):
            f=(j-y)/h
            a=i/(f+.32)+sin(j*.5+i*.15)+.46*sin(j*2.7)+1.9*sin(i*.21+j*.15)
            rough=sin(a*.29)+.7*sin(a*.67)+.44*sin(a*.074)+.17*sin(a*1.7)
            c=1 if rough<-.4 else 2 if rough<.64 else 3 if rough<1.2 else 4
            if j-v<2: c+=1
            if j-y>h*.60 and abs(i)>12:
                c=max(1,c-round(.9*sin(i*.44+j*.65)))
            if j-y>h*.79: c=min(c,3)
            if j-y<3: c=10
            p[u,j]=c
    for j in range(13):
        a=r.randint(-11,11)
        b=r.choice((-1,1))*r.randint(1,w-10)
        if a*b<0:a=-a
        u=x+a; v=y+2; depth=r.uniform(.44,1.)
        count=round(h*depth) if j%4 else h
        for k in range(count):
            f=k/h
            pos=x+int(a+b*(.65*f+.35*f*f)+sin(k*.27+a)*2.5+sin(k*.61)*.9)
            t=round(y+k+1)
            d.line((u,v,pos,t),5,4)
            d.line((u,v,pos,t),7,2)
            d.line((u,v,pos,t),12+(k//4+j)%4)
            u,v=pos,t
    d.line((x-14,y+2,x+13,y+2),11,2)
    d.line((x-11,y,x+9,y),14)
    # Broken strata beneath the summit.
    for i in range(87):
        u=x+r.randint(-w,w)
        v=y+h+r.randint(-1,9)
        d.line((u,v,u+r.randint(1,15),v),r.choice([1,1,2,3,4]))
    for i in (-24,24):
        u=x+i
        v=y+h
        for j in range(h):
            q=x+round(i*(1-j/h)+sin(j*.25)*2+sin(j*.53))
            d.line((u,v,q,v-1),6,3)
            d.line((u,v,q,v-1),12-j//3%4)
            u=q
            v-=1
        u=x+i; v=y+h
        for j in range(18):
            q=u+r.choice([-5,-2,1,3])
            d.line((u,v,q,v+1),7,2)
            d.line((u,v,q,v+1),12+j//2%4)
            u=q;v+=1
    for i in range(8):
        u=x+r.randint(-40,40)
        v=y-r.randint(5,28)
        d.line((u,v,u+1,v-1),7)

def river(im):
    # A single strip repeated on Plane B. Move the palette to send
    # heat waves and reflections from back to front.
    r=Random(85)
    tile=Image.new("P",(128,80),6); d=ImageDraw.Draw(tile)
    for y in range(64):
        phase=(round(1100/(y+25))*-1)%4
        d.line((0,y,127,y),12+phase if y%5==1 else (7 if y<33 else 6))
        for i in range(11):
            x=r.randrange(128)
            w=r.randint(2,11+y//5)
            color=r.choice([5,6,8,9,10,11,12+phase])
            for u in (x,x-128):
                d.line((u,y,u+w,y),color)
                if y>40 and i%3==0:d.line((u+4,y+1,u+w+3,y+1),color)
    for x in range(0,512,64): im.paste(tile.crop((0,0,64,80)),(x,144))
    d=ImageDraw.Draw(im)
    for u,w,h in ((100,16,6),(164,12,4),(365,28,9),(465,9,7)):
        d.polygon([(u-w,157),(u-6,157-h),(u+3,156-h),(u+w,157)],2)
        d.line([(u-w-4,158),(u+w+4,158)],11)
        d.line([(u-6,157-h),(u+3,156-h),(u+w,157)],5)

def column(im,x,y,w,h,s,seed):
    """Oblique hexagonal obsidian prisms jutting up from a basalt shelf."""
    r=Random(seed); d=ImageDraw.Draw(im)
    bot=y+h
    a=x+w//3
    poly=[(x,y),(a,y-w//4),(x+w,y-w//7),(x+w-2,y+4),(x+w+s,bot),(x+s,bot)]
    d.polygon(poly,1)
    d.polygon([(x,y),(a,y+3),(a+s,bot),(x+s,bot)],3)
    d.polygon([(a,y+3),(a+w//4,y+6),(a+w//4+s,bot),(a+s,bot)],2)
    d.polygon([(x+w-2,y+4),(x+w,y-w//7),(x+w+s,bot),(x+w-4+s,bot)],6)
    d.polygon([(x,y),(a,y-w//4),(x+w,y-w//7),(x+w-2,y+4),(a,y+4)],5)
    d.line([(x,y),(a,y-w//4),(x+w,y-w//7),(x+w-2,y+4)],9)
    d.line((x,y,a,y+4),4)
    d.line((a,y+4,x+w-2,y+4),6)
    d.line((a,y+4,a+s//3,y+h//3),4)
    d.line((a+3,y-w//4+1,x+w-4,y-w//7+1),7)
    d.line((a,y-w//4,a+3,y-w//4),11)
    d.point((x+w-2,y-w//7),10)
    d.line((x+w-2,y+4,x+w+s,bot),7)
    for k in range(w//3):
        i=r.randint(1,w-2); j=r.randrange(6,h-4)
        u=x+i+round(s*j/h)
        t=r.randint(2,13)
        d.line((u,y+j,u+round(s*t/h),y+j+t),r.choice([2,1,5,3]))
    # Fissures glowing through the broken facets.
    if seed%3==0:
        u=a;v=y+4
        for i in range(5):
            p=u+r.randrange(-4,5);q=v+r.randint(3,8)
            d.line((u,v,p,q),7,2)
            d.line((u,v,p,q),12+i%4)
            u,v=p,q

def basalt(im):
    r=Random(863); d=ImageDraw.Draw(im)
    # Keep the wrap seam within a continuous vertical fracture.
    d.rectangle((0,94,14,223),1)
    d.rectangle((503,103,511,223),1)
    for x in range(0,512,16):
        y=r.randrange(186,222)
        d.rectangle((x,y,x+15,224),1)
    for x in range(-8,512,18):
        y=r.randrange(177,210)
        column(im,x,y,19,237-y,r.randrange(-8,8),r.randint(1,777))
    for x,y,w,s in [(-6,83,30,12),(23,104,18,4),(32,149,32,7),(55,170,18,7),
                    (274,164,24,-11),(293,134,28,-7),(309,77,25,-4),(334,112,37,-5),
                    (477,144,32,-5),(490,98,26,-4)]:
        column(im,x,y,w,234-y,s,x)
    for x in range(0,512,8):
        d.rectangle((x,207+r.randint(-3,2),x+7,223),1)
    # Fractured shelf hanging over the route.
    for u,h in [(72,22),(310,38)]:
        d.polygon([(u-61,0),(u-34,7),(u-18,13),(u-11,h),(u+1,h+7),
                   (u+16,h-15),(u+32,12),(u+50,8),(u+74,0)],1)
        for j in range(4):
            k=u+j*8-14
            H=h-abs(j-1)*9
            d.polygon([(k,0),(k-4,H-3),(k+2,H),(k+9,0)],2 if j%2 else 3)
            d.line((k-4,H-3,k+2,H),7)
            d.line((k+2,H,k+4,H-6),6)

def make():
    bg=Image.new("P",(512,224),1); fg=Image.new("P",(512,224))
    sky(bg); horizons(bg)
    cone(bg,212,49,126,78,431)
    cone(bg,421,71,81,55,931)
    river(bg); basalt(fg)
    for im,pal in ((fg,A),(bg,B)): im.putpalette([36*v for rgb in pal for v in rgb])
    return fg,bg,[B.copy(),A.copy(),B.copy()]

if __name__=="__main__":
    a,b,_=make()
    composite=b.convert("RGB")
    composite.paste(a.convert("RGB"),(0,0),a.point([0]+[255]*255,"L"))
    composite.resize((1536,672),0).save("build/lava.png")
    seen=set()
    for im in [b,a]:
        print("Plane",im.getextrema())
        for y in range(0,224,8):
            for x in range(0,512,8):
                t=im.crop((x,y,x+8,y+8))
                seen.add(min(t.tobytes(),t.transpose(0).tobytes(),t.transpose(1).tobytes(),t.transpose(3).tobytes()))
        print("Tiles",len(seen))
    assert len(seen)<=1460
