"""Cataract of the Sun Guardians. A pair of vertically repeating 4bpp planes."""
from random import Random
from math import sin,cos,pi
from PIL import Image,ImageDraw

WATER=[(0,0,0),(0,1,3),(0,2,4),(0,3,5),
       (0,3,6),(0,4,7),(0,5,7),(0,6,7),
       (2,6,7),(3,7,7),(5,7,7),(7,7,7),
       (2,7,7),(4,7,7),(7,7,7),(3,6,7)]
STONE=[(0,0,0),(0,1,2),(1,1,3),(1,2,3),
       (2,3,4),(3,4,5),(5,6,6),(0,2,2),
       (0,3,2),(1,5,2),(4,6,1),(6,7,3),
       (4,2,2),(6,4,1),(7,6,2),(7,7,6)]

def river():
    r=Random(661)
    w=Image.new('P',(256,256))
    d=ImageDraw.Draw(w)
    # Lateral ribbons of broken laminar flow
    for x in range(256):
        c=6+int(1.4*cos(x*.09817477)+1.2*sin(x*.04908738)+.55*cos(x*.19634954))

        d.line((x,0,x,255),max(2,c))
    for n in range(110):
        x=r.randrange(256);y=r.randrange(256)
        h=r.randint(14,162);width=r.choice((1,2,4,5,7,8))
        c=min(10,max(2,w.getpixel((x,y))+r.choice((-2,-1,1,2))))
        for j in (y,y-256):
            d.polygon([(x,j),(x+width,j+h//5),(x+width,j+h*2//3),(x,j+h)],c)
            if width>2:
                d.line((x,j+h//4,x,j+h//2),min(10,c+1))
    # Uneven streaks at multiple scales with a narrow spray at the end
    for n in range(37):
        x=r.randrange(252);y=r.randrange(256)
        h=r.choice((3,7,12,16,25,57,73))
        c=r.choice((8,9,10,10,11,12,13,14,15))
        for v in (y,y-256):
            d.line((x,v,x,v+h),c)
            if h>24:
                d.line((x+1,v+4,x+1,v+h//2),8)
                d.line((x+2,v+h//2,x+2,v+h//2+4),c)
            d.point((x,v+h+3),c)
    for i in range(28):
        x=r.randint(2,252);y=r.randrange(256)
        c=r.choice((10,11,12,13,14,15))
        d.point((x,y),c)
        if i%8==0:
            for v in (y-256,y,y+256):
                d.line((x-2,v,x+2,v),c)
                d.line((x,v-4,x,v+3),c)
                d.point((x,v),11)
    # Frothy veils over the uninterrupted ribbons.
    for x,y in ((52,187),(78,60),(138,119),(175,231),(207,41),(230,158)):
        for _ in range(13):
            u=x+r.randint(-9,9)
            v=(y+r.randint(-16,16)+2*abs(x-u))&255
            c=r.choice((9,10,11,12,13,14,15))
            h=r.randint(0,5)
            for k in (v,v-256):d.line((u,k,u,k+h),c)
            if r.randrange(3)==0:d.point((u+1,(v+1)&255),11)
    b=Image.new('P',(512,256))
    for i in (0,256):b.paste(w,(i,0))
    return b

def flank():
    wall=Image.new('P',(112,256))
    d=ImageDraw.Draw(wall)
    r=Random(11)
    L=d.line;P=d.polygon;R=d.rectangle;T=d.point
    # Recessed basalt, heavy cornices and fractured masonry.
    for y in range(0,256,16):
        edge=r.randrange(49,62)
        R((0,y,edge,y+15),1)
        for x in range(-12*(y//16%2),edge-4,24):
            u=min(edge,x+21)
            P([(x,y+4),(x+3,y),(u-1,y+1),(u,y+12),(u-4,y+14),(x,y+13)],3)
            P([(x+1,y+10),(x+8,y+11),(u,y+6),(u-2,y+13),(x+1,y+13)],2)
            L([(x+2,y+3),(x+5,y+1),(u-1,y+2)],4)
            L((u-1,y+3,u-1,y+8),4)
            if r.randrange(2):
                L([(x+9,y+1),(x+7,y+4),(x+10,y+5),(x+5,y+8)],2)
    def shelf(y,edge):
        for j,(k,c) in enumerate([(2,6),(0,5),(0,4),(1,2),(3,1),(5,4),(5,3),(6,1)]):
            L((0,y+j,edge-k,y+j),c)
        for x in range(4,edge-5,14):
            L((x,y,x+1,y+2),3)
            L((x+2,y,x+9,y),5)
    def jewel(x,y,n):
        for j,c in enumerate([1,12,14,13,1,8,10]):
            h=n-j
            if h<1:break
            w=max(1,int(.72*h))
            P([(x-w,y),(x,y-h),(x+w,y),(x,y+h)],c)
        L((x,y-n+2,x+2,y-n+4),15)
        T((x,y-1),15)

    def mask(x,y):
        # Massive stepped headdress and a face seen frontally.
        def shape(points,c):
            P([(x+u,y+v) for u,v in points]+[(x-u,y+v) for u,v in reversed(points)],c)
        def half(points,c):
            for sign in (1,-1):P([(x+sign*u,y+v) for u,v in points],c)
        shape([(20,0),(20,5),(27,5),(27,13),(33,13),(33,25),(30,25),(30,54),
               (23,54),(23,62),(16,68),(11,73)],1)
        shape([(19,1),(19,6),(26,6),(26,15),(31,15),(31,23),(23,23),(22,50),(14,64),(10,70)],3)
        shape([(19,1),(19,6),(25,6),(25,11),(18,10),(13,5)],5)
        shape([(30,15),(30,19),(23,19),(21,22),(5,26),(0,27)],4)
        shape([(30,14),(30,16),(22,16),(18,19),(4,23),(0,22)],6)
        shape([(25,32),(21,50),(14,63),(11,69)],2)
        for sign in (-1,1):
            u=x+sign*26
            R((u-3,y+25,u+3,y+52),4)
            for j in range(26,52,5):
                L((u-3,y+j,u+3,y+j),1)
                L((u-2,y+j+1,u+3,y+j+1),5)
            jewel(u,y+50,7)
            for k in range(3):
                u=x+sign*(11+k*5)
                L((u,y+9,u+sign*2,y+13),12,3)
                L((u,y+9,u+sign*2,y+12),14)
        jewel(x,y+13,12)
        half([(3,28),(20,23),(21,31),(15,38),(6,35)],1)
        half([(4,30),(17,27),(15,31),(11,34),(6,33)],12)
        half([(5,31),(16,28),(13,32),(6,32)],14)
        half([(6,31),(13,30),(10,32),(7,32)],15)
        half([(7,38),(18,35),(20,33),(20,42),(10,47),(7,45)],5)
        half([(8,40),(18,37),(16,42),(10,45)],4)
        half([(17,46),(20,44),(18,51),(11,56),(11,52)],3)
        shape([(2,26),(4,41),(8,44),(8,48),(4,50)],1)
        shape([(2,26),(3,40),(6,44),(5,46)],4)
        L((x+1,y+29,x+1,y+40),6)
        L((x-3,y+44,x+3,y+44),5)
        shape([(8,50),(13,56),(11,60),(7,57),(2,56)],5)
        shape([(7,53),(11,57),(11,60),(5,57),(0,58)],1)
        shape([(7,59),(10,61),(7,65),(3,66)],4)
        half([(10,61),(15,57),(13,62),(7,68),(0,68)],3)
        L((x-6,y+59,x+6,y+59),6)
    def chain(x,y,h):
        for v in range(y,y+h,8):
            d.ellipse((x-2,v,x+2,v+6),1,12)
            L((x+1,v+1,x+1,v+3),14)
            L((x,v+4,x,v+9),13)
        jewel(x,y+h+4,9)
    shelf(13,92)
    chain(85,20,48)
    shelf(124,77)
    shelf(184,74)
    mask(40,39)
    mask(42,162)
    L([(27,176),(29,179),(28,181),(32,183),(34,188)],2)
    L([(49,164),(50,169),(48,172)],2)
    shelf(234,66)

    def creeper(x,y,n):
        for j in range(n):
            if j%5==2:x+=r.randint(-1,1)
            T((x,y+j),7)
            if j%3==1:
                s=r.choice((1,-1))
                L((x,y+j,x+s*2,y+j-2),9,2)
                T((x+s*2,y+j-2),10)
    def palm(x,y,w,sgn):
        for i in range(w):
            u=x+i*sgn
            z=i/w
            v=y+round(w*(z*z*.63-z*.52))
            width=round((sin(pi*z)**.62)*w*.18)
            j=i%5
            L((u,v-width,u,v+width),7)
            if j!=0 or z<.3:
                L((u,v-width+1,u,v+width-1),8)
                L((u,v-width+1,u,v),9)
                if width>2:L((u,v-width+1,u,v-width+2),10)
            T((u,v),10)
            if i%5==1:T((u,v-1),11)
    for x,y,n in [(61,17,33),(19,21,35),(52,117,37),(65,126,54),(68,127,30),(23,178,26),(57,191,25)]:
        creeper(x,y,n)
    for x,y in [(13,17),(43,11),(76,11),(25,119),(59,123),(12,174),(63,179),(26,232)]:
        for i in range(3):
            palm(x,y-4+i*5,r.randint(15,28),1 if i!=1 else -1)
        for i in range(10):
            u=x+r.randint(-8,8);v=y+r.randrange(7)
            L((u,v,u+3,v),9)
            T((u+1,v-1),11)
    return wall

def make():
    w=flank()
    a=Image.new('P',(512,256))
    a.paste(w,(0,0))
    r=w.transpose(0)
    for y in (-192,64):a.paste(r,(256,y))
    return a,river(),[WATER,STONE,WATER.copy()]

if __name__=='__main__':
    import pack
    pack.build(3,make)
    a,b,p=make()
    for im,pal in [(a,STONE),(b,WATER)]:
        im.putpalette([round(255*v/7) for rgb in pal for v in rgb])
    bg=b.convert('RGB')
    bg.paste(a.convert('RGB'),(-23,0),a.point([0]+[255]*255,'L'))
    bg.crop((0,0,320,224)).resize((960,672),0).save('build/cascade.png')
