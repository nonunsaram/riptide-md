"""Skybreak, The Hanging Gardens. Hand-pixelled 4 bpp scrolling panorama.
CRAM 12..15 are reserved for the cascading water. Increment the phase
by rotating the four entries one position to the RIGHT every few frames.
"""

from PIL import Image, ImageDraw
from random import Random

PAL = [ (0,0,0), (1,1,3), (2,2,4), (4,4,6),
        (6,4,3), (7,6,4), (7,7,7), (5,6,7),
        (0,2,3), (0,4,3), (3,6,2), (6,7,3),
        (1,5,7), (2,6,7), (6,7,7), (3,7,7) ]


def make():
    im=Image.new('P',(512,120))
    im.putpalette([int(255*c/7+0.5) for rgb in PAL for c in rgb])
    draw=ImageDraw.Draw(im)
    poly=draw.polygon
    pt=draw.point
    line=draw.line
    box=draw.rectangle
    rng=Random(1905)
    rand=rng.randint

    def leaf(x,y,r,shade=0):
        # Billows with a stepped contour and clusters of yellow leaves.
        poly([(x-r,y+1),(x-r+1,y-r//3),(x-r//2,y-r//2-1),(x+r//2,y-r//2),
              (x+r,y),(x+r-1,y+r//3),(x,y+r//2+1),(x-r+2,y+r//2)],8)
        for j in range(max(3,r)):
            u=x+rand(-r+1,r-1)
            v=y+rand(-r//3,r//3)-1
            m=rand(1,max(1,r//2))
            box((u-m,v,u+m,v+rand(1,3)),8 if v>y else 9)
            box((u-m,v-1,u+1,v),9 if v>y else 10-shade)
            if v<=y and rand(0,4)>shade:
                line((u-m+1,v-2,u,v-2),11-shade)
            if rand(0,1): pt((u-1,v+1),9+rand(0,1))
        pt((x-1,y-r//2-1),11-shade)

    def banyan(x,y,size):
        # Open space under the canopy, with forked roots.
        r=size
        poly([(x-r//2,y),(x-2,y-3),(x-2,y-r),(x-6,y-r-4),(x+1,y-r),
              (x+5,y-r-5),(x+2,y-4),(x+5,y)],1)
        line([(x-4,y),(x-1,y-6),(x-1,y-r),(x-5,y-r-4)],4)
        line([(x,y-6),(x+1,y-r),(x+4,y-r-3)],2)
        for a,b in [(11,3),(-9,2),(6,0),(-2,1),(3,-4),(-6,-3)]:
            u=x+a*r//10
            v=y-3*r//2+b*r//10
            line([(x,y-r//2),(u,v+2),(u,v)],1)
            leaf(u,v,max(3,3*r//4),int(b>1))
        leaf(x-r//3,y-2*r,r)

    def spire(x,y,h):
        line((x,y,x,y-h),8)
        for j in range(2,h-2):
            w=(j*4//h)+rand(0,1)
            line((x-w,y-h+j,x+w,y-h+j),8)
            line((x-w,y-h+j,x+rand(-1,0),y-h+j),9)
            if rand(0,3): pt((x-w,y-h+j),10 if j>4 else 11)

    def vine(x,y,h):
        for j in range(h):
            if j%4==2: x+=rand(-1,1)
            pt((x,y+j),8)
            if rand(0,2):
                a=rand(-1,1)
                pt((x+a,y+j),9+int(j<5))
                if rand(0,3)==0: pt((x+a,y+j+1),10)

    def column(x,y,h,w=6):
        t=y-h
        # White limestone and shadowed flutes.
        box((x+1,t,x+w,t+h),2)
        box((x,t,x+w-2,y),7)
        line((x,t,x,y),6)
        line((x+w-2,t,x+w-2,y),3)
        if w>=6: line((x+2,t,x+2,y),6)
        for off in [5,12,19,26]:
            if off<h-2:
                line((x+1,t+off,x+w-1,t+off),3)
                line((x,t+off+1,x+1,t+off+1),6)
        for j,c in enumerate([2,7,6,3]):
            line((x-1,t+j,x+w+1,t+j),c)
        line((x-1,y-2,x+w,y-2),7)
        line((x-2,y-1,x+w+1,y-1),6)
        line((x-2,y,x+w+1,y),3)

    def aqueduct(x,y,n,h,w=14):
        # Arch openings are transparent so the background moves through them.
        t=y-h
        for i in range(n):
            l=x+i*w
            a=l+5
            b=l+w
            c=(a+b)//2
            poly([(l,t+1),(l+w,t+1),(b,t+13),(b-1,t+10),
                  (b-3,t+7),(c-1,t+7),(a+1,t+10),(a,t+13)],2)
            poly([(l,t),(l+w,t),(b,t+10),(b-3,t+6),
                  (c-2,t+6),(a,t+9),(l+2,t+12)],7)
            line([(a,t+11),(a+1,t+8),(c-2,t+6),(c+1,t+6),(b-1,t+9)],6)
            line([(c-2,t+3),(c+1,t+3),(c,t+6)],3)
            line((c-1,t+3,c-1,t+6),6)
        for i in range(n+1):
            l=x+i*w
            column(l,y,h-9,5)
            box((l,t,l+4,t+8),7)
            line((l,t,l,t+9),6)
            line((l+4,t+2,l+4,t+9),3)
        for j,c in enumerate([2,6,7,3,6]):
            line((x-2,t-2+j,x+n*w+6,t-2+j),c)
        for l in range(x+1,x+n*w+5,6):
            line((l,t-2,l,t),3)
        for i in range(n):
            l=x+i*w
            if i%2==0:
                vine(l+4,t+1,rand(5,12))
                leaf(l+2,t-1,4)

    def stone(x,y,w,h):
        # Each fragment is cut with an asymmetric, warm sunward face.
        u=x+w//2
        poly([(x,y+1),(x+w-2,y),(x+w,y+2),(u+1,y+h),(u-2,y+h-1)],1)
        poly([(x,y+1),(x+w-1,y+1),(u,y+h-2),(u-1,y+h-2)],2)
        line([(x,y+1),(x+1,y+3),(u-1,y+h-2)],3)
        line((x,y+1,x+w//2,y),4)
        pt((x+1,y),5)

    def reef(x,y,width,h,wedges):
        # Broad masses first, then split each of the hanging basalt pillars.
        contour=[(x,y),(x+width,y)]+[(x+u,y+v) for u,v in reversed(wedges)]
        poly(contour,1)
        for (u,v),(a,b) in zip(wedges,wedges[1:]):
            xx=x+u
            z=x+a
            if z-xx<4: continue
            mid=rand(xx+2,z-2)
            base=y+max(5,(v+b)//2)
            peak=y+min(v,b)//2
            poly([(xx,y),(z,y),(mid+1,peak),(mid-1,base-2),(xx+1,y+v-2)],2)
            poly([(xx,y),(mid,y),(mid-3,peak),(xx+1,base-3)],3)
            poly([(xx,y+2),(mid,y+1),(mid-3,peak-2),(xx,peak+1)],4)
            line([(xx,y+v-1),(xx+1,y+v-2),(mid-1,peak)],1)
            if v>10:
                line([(xx+2,peak),(xx+1,base-3)],2)
                pt((xx+1,peak+1),5)
            if rand(0,1):
                line((mid+1,y+5,mid,peak+1),1)
        # Warm fractured sandstone shelf below the grass.
        u=x
        while u<x+width-2:
            w=min(rand(4,11),x+width-u)
            v=y+rand(1,4)
            poly([(u,v),(u+w,v-1),(u+w-1,v+3),(u+w//2,v+5),(u+1,v+4)],2)
            poly([(u,v),(u+w-1,v),(u+w-2,v+3),(u+1,v+3)],4)
            line((u+1,v+1,u+w//2,v+1),5)
            u+=w
        # Mossy rim with roots tumbling over the overhangs.
        u=x-1
        while u<x+width:
            w=rand(4,9)
            yy=y-rand(0,2)
            box((u,yy,u+w,yy+4),8)
            box((u-1,yy+1,u+w,yy+2),9)
            box((u+1,yy,u+w-1,yy+1),10)
            line((u,yy,u+w//2,yy),11)
            pt((u+1,yy-1),10)
            if rand(0,1): vine(u+2,yy+2,rand(6,h//2+4))
            u+=w

    def cascade(x,y,w):
        # White lip and glittering columns. Phase advances down, never upwards.
        for u in range(w):
            inc=rand(0,6)
            band=rand(2,5)
            for v in range(y,120):
                d=v-y
                q=x+u+(d<2)*2+(d<5)
                c=12+(((d+inc)//band)%4)
                if u in (0,w-1): c=3 if d<24 and (d+inc)%11<8 else 7
                elif u in (1,w-3) and (d+inc)%19<13: c=6
                elif d<3: c=6
                pt((q,v),c)
        line((x+3,y-1,x+w+3,y-1),6)
        line((x+4,y-2,x+w+5,y-2),13)
        for q in range(2*(120-y)//3):
            d=rand(2,120-y)
            u=x+rand(-3,-1) if rand(0,1) else x+w+rand(0,3)
            if rand(0,2):
                pt((u,y+d),rand(12,15))
            else: pt((u,y+d),6)
        for k in range(w*2):
            u=x+rand(-4,w+4)
            v=rand(116,120)
            line((u,v,u+rand(1,4),v),6 if k%2 else rand(12,15))

    # Main garden. Two terraces, a lone bell arch and a shattered gallery.
    for x,h in [(143,11),(163,19),(173,23),(199,33),(232,25),(242,21),(249,14)]:
        spire(x,58,h)
    for x in range(138,258,10):
        leaf(x,55,rand(6,9),1)
    aqueduct(207,56,2,24,15)
    column(250,55,16,5)
    column(159,53,21,6)
    column(169,53,13,5)
    aqueduct(181,45,1,28,16)
    # The sunken tower keeps a square chiseled pediment and a copper finial.
    poly([(177,15),(192,8),(207,15)],3)
    poly([(178,14),(192,8),(203,14)],6)
    poly([(183,14),(192,10),(201,14)],4)
    line((179,15,205,15),6)
    pt((192,12),5)
    box((190,11,193,13),5)
    line((191,10,191,12),6)
    line((191,6,191,9),5)
    # Bronze bell in the high arch, swinging ropes and a sun-facing glint.
    line((191,24,191,28),2)
    line((190,25,190,28),4)
    poly([(189,28),(192,28),(194,35),(195,36),(186,36),(187,34)],2)
    poly([(189,28),(192,28),(193,34),(194,35),(186,35),(188,33)],4)
    line([(190,28),(189,32),(188,34)],5)
    line((188,31,189,30),6)
    line((186,35,191,35),5)
    line((190,37,191,37),4)
    line((187,34,192,34),2)
    for i,c in enumerate([6,3,7,6,2,3]):
        line((178-i//2,43+i,204+i//2,43+i),c)
    for x in (180,188,197):
        column(x,57,10)
    leaf(199,43,6)
    vine(201,44,15)
    vine(199,43,8)
    leaf(161,32,4)
    vine(159,31,9)
    banyan(146,59,10)
    banyan(230,58,10)
    for x in [128,140,157,173,182,202,243,256]:
        leaf(x,57,rand(4,8))
    reef(126,59,135,38,[(0,4),(7,11),(13,9),(22,20),(30,16),(38,27),(43,23),
          (51,36),(59,28),(65,43),(72,38),(78,23),(87,30),(92,15),(100,22),
          (107,14),(115,17),(125,9),(132,8),(135,3)])
    for x,y,w,h in [(128,77,6,8),(142,81,10,10),(149,94,4,6),(167,94,5,7),
                    (176,103,7,8),(194,107,4,6),(223,91,8,7),(235,82,5,7),
                    (251,80,9,7),(263,67,5,6)]:
        stone(x,y,w,h)
    cascade(210,59,12)
    # Small cliff details should stay readable in front of the clouds.
    for u,v,h in [(128,61,11),(151,62,8),(156,62,17),(167,63,14),
                  (189,62,20),(201,62,14),(225,62,10),(256,62,9)]:
        vine(u,v,h)
    for u,v in [(175,52),(176,50),(174,51),(243,53),(248,53),(136,53)]:
        pt((u,v),5)
        pt((u-1,v),6)
    # Two outlying gardens; low open air in between.
    spire(386,51,16)
    aqueduct(392,51,1,19,13)
    banyan(424,52,8)
    leaf(387,49,6)
    leaf(408,49,4)
    reef(380,52,53,22,[(0,3),(9,9),(13,13),(18,9),(25,23),(32,17),(38,9),(44,12),(53,5)])
    stone(393,72,5,7)
    stone(425,69,5,6)
    cascade(413,52,5)
    banyan(49,79,8)
    column(61,79,12,4)
    leaf(37,77,4)
    reef(34,79,35,14,[(0,4),(7,7),(12,13),(19,9),(24,16),(29,8),(35,4)])
    stone(37,92,5,5)
    stone(53,99,4,4)
    return im, PAL


if __name__=='__main__':
    im,pal=make()
    seen=set()
    for y in range(0,120,8):
        for x in range(0,512,8):
            t=im.crop((x,y,x+8,y+8))
            seen.add(min([t.tobytes()]+[t.transpose(k).tobytes() for k in
                        (Image.Transpose.FLIP_LEFT_RIGHT,Image.Transpose.FLIP_TOP_BOTTOM,Image.Transpose.ROTATE_180)]))
    print('tile count incl. clear:',len(seen))
    bg=Image.new('RGB',im.size,(43,151,247))
    bg.paste(im.convert('RGB'),mask=im.point([0]+[255]*255,'L'))
    bg.resize((1536,360),Image.Resampling.NEAREST).save('build/isles.png')
