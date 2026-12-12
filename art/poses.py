"""Hand-keyed flying squad. One 3x3-tile MD sprite per character and pose.

The face landmarks and pins follow flight.flyer; the diving, climbing and
celebration drawings use separate head, bangs and eye silhouettes.
"""
from PIL import Image, ImageDraw

STYLES = ("dive", "rise", "charge", "halo", "wave")
HAIR = (4,9,10,9)
SHADE = (3,10,8,10)
COAT = (5,5,13,2)
TRIM = (11,14,9,3)
IRIS = (11,11,13,3)

def fringe(im,i):
    # A one-pixel shadow under the bangs keeps the face readable at 1x.
    if i<2:return
    q=im.load()
    for v in range(im.height-1):
        for u in range(im.width):
            if q[u,v]==HAIR[i] and q[u,v+1]==6:
                q[u,v]=SHADE[i]

def pin(d,i,x,y):
    if i == 0:
        d.line([(x,y+3),(x+4,y),(x+4,y+4),(x,y+3)],1)
        d.point((x+3,y+3),11)
    elif i == 1:
        d.polygon([(x-1,y-1),(x+2,y+1),(x+5,y-1),(x+5,y+4),
                   (x+2,y+3),(x-1,y+5)],14)
        d.rectangle((x+1,y+1,x+2,y+2),12)
    elif i == 2:
        d.polygon([(x-1,y-1),(x+2,y+1),(x+5,y-1),(x+4,y+5),
                   (x+2,y+3),(x-1,y+6)],13)
        d.rectangle((x+1,y+1,x+2,y+2),9)
    else:
        d.rectangle((x,y,x+4,y+4),1)
        d.line((x+1,y+1,x+3,y+3),5)
        d.line((x+1,y+3,x+3,y+1),5)

def head(im,i,style,x,y):
    cap=Image.new('P',(16,15))
    d=ImageDraw.Draw(cap)
    r,l,e,p=d.rectangle,d.line,d.ellipse,d.polygon
    h,s=HAIR[i],SHADE[i]
    def eye(u,v):
        r((u,v,u+1,v+3),1)
        d.point((u,v+1),5)
        d.point((u,v+3),IRIS[i])
    e((0,0,15,13),1)
    e((1,1,14,12),h)
    p([(1,7),(3,9),(8,12),(7,13),(2,10)],s)
    if style=='wave':
        e((1,4,14,14),1)
        e((2,5,13,13),6)
        p([(2,6),(5,3),(11,3),(13,5),(15,10),(12,8),(10,5),
           (10,7),(7,5),(5,8),(5,6),(2,10)],h)
        for u in (4,10):
            l([(u,9),(u+1,8),(u+2,9)],1)
            l((u,10,u+1,10),7)
        r((7,10,9,11),13)
        d.point((8,12),8)
        l((5,2,9,2),5)
        pin(d,i,1,3)
    elif style=='dive':
        e((2,3,15,14),1)
        e((3,4,14,13),6)
        p([(2,3),(9,2),(14,4),(14,9),(12,6),(11,8),(10,5),
           (7,7),(7,5),(4,8),(2,10)],h)
        eye(6,7)
        eye(11,9)
        l((4,10,5,10),7)
        l((8,12,9,12),13)
        l([(7,2),(10,2),(12,3)],5)
        pin(d,i,2,2)
    elif style=='rise':
        e((5,1,15,12),1)
        e((6,2,14,11),6)
        p([(2,4),(6,1),(10,1),(12,0),(14,2),(11,3),(12,4),
           (8,4),(6,8),(6,10),(2,8)],h)
        eye(8,6); eye(12,4)
        l((6,9,7,9),7)
        l((11,9,12,8),13)
        l([(5,3),(8,2),(10,2)],5)
        pin(d,i,1,5)
    else:
        e((4,4,15,13),1)
        e((5,5,14,12),6)
        p([(3,5),(8,3),(13,3),(14,6),(11,5),(12,7),
           (9,5),(6,8),(5,11),(3,8)],h)
        eye(8,7);eye(13,7)
        l((6,10,7,10),7)
        l((10,11,11,11),13)
        l([(4,3),(8,2),(10,2)],5)
        pin(d,i,1,3)
    if style=='charge':
        l((7,6,9,7),1)
        d.point((13,7),1)
        d.point((14,6),1)
    if i==0:
        if style=='wave':l((1,10,2,11),11)
        elif style=='dive':l((1,8,3,10),11)
        elif style=='rise':l((3,11,5,12),11)
        else:l((2,10,4,11),11)
    if i==1:
        u,v={'rise':(9,1),'dive':(13,5),'wave':(12,4)}.get(style,(12,3))
        r((u,v,u+1,v+1),12)
    fringe(cap,i)
    if i==3:
        u,v={'rise':(6,3),'dive':(8,3),'wave':(7,3)}.get(style,(7,3))
        l((u,v,u+2,v),5)
    im.paste(cap,(x,y),cap.point([0]+[255]*255,'L'))

def pose(i,style,j):
    """Return a 24x24 index sprite using flight.pal in CRAM, 0 transparent."""
    if i not in range(4) or j not in range(3) or style not in STYLES:
        raise ValueError((i,style,j))
    im=Image.new("P",(24,24))
    d=ImageDraw.Draw(im)
    r,l,e,p=d.rectangle,d.line,d.ellipse,d.polygon
    h,s,c,t=HAIR[i],SHADE[i],COAT[i],TRIM[i]

    def limb(points,inside=2,w=2):
        l(points,1,w+2)
        l(points,inside,w)
    def boot(x,y):
        r((x-1,y-1,x+1,y+1),1)
        l((x,y,x+1,y),c)
    def fist(x,y):
        r((x-2,y-1,x+1,y+2),1)
        r((x-1,y,x,y+1),6)
        d.point((x-1,y+1),7)
    def lock(points):
        l(points,1,5)
        l(points,h,3)
        u,v=points[-1];a,b=points[-2]
        l((a,b+1,u,v+1),8 if i==1 else s)
        if i==1:l((u,v,u+1,v),11)
        if i==3:l((a,b,u,v),5)
    def jacket(points):
        p(points,c,outline=1)

    if style=='dive':
        # One leg folds against the slipstream, the other trails straight up.
        limb([(10,13),(6,10),(2,6+j)]);boot(2,6+j)
        limb([(12,13),(9,6),(6+j,2)]);boot(6+j,2)
        jacket([(4,9),(10,6),(16,13),(12,17),(6,14)])
        l((6,10,10,15),t)
        if i:
            lock([(13,10),(11,5),(7,4-j),(3,1+j)])
            lock([(12,12),(8,8),(5,5+j),(1,4+j)])
        limb([(10,15),(13,19),(19,21)],c,2)
        fist(20,20)
        head(im,i,style,7,5)
    elif style=='rise':
        limb([(11,14),(9,18),(5,22-j)]);boot(5,22-j)
        limb([(11,14),(5,16),(1,15+j)]);boot(1,15+j)
        jacket([(5,17),(8,11),(16,9),(16,14),(10,19)])
        l((8,17,13,12),t)
        if i:
            lock([(12,9),(6,11),(4,14-j),(1,14-j)])
            lock([(11,10),(10,15),(6,15+j),(3,18+j)])
        limb([(14,14),(18,12),(21,6)],c)
        head(im,i,style,6,1)
        fist(22,4)
    elif style=='wave':
        limb([(12,17),(9,20),(6+j,22-j)]);boot(6+j,22-j)
        limb([(13,17),(14,20),(15,22)]);boot(15,22)
        if i:
            lock([(10,9),(6,13),(3,12+j),(1,11+j)])
            lock([(14,10),(15,14),(19,15-j),(21,14-j)])
        limb([(10,15),(6,17),(3,15+j)],c)
        fist(3,14+j)
        jacket([(8,12),(15,12),(17,19),(7,19)])
        l((11,14,12,18),t)
        # Wave from a fixed elbow with the palm tracing an arc.
        u=20+j; v=(5,4,5)[j]
        limb([(14,15),(19,12),(u,v+2)],c)
        head(im,i,style,3,1)
        fist(u,v)
        r((u-2,v-2,u+1,v-1),1)
        l((u-1,v-1,u-1,v),6)
        l((u,v-1,u,v+1),6)
        d.point((u+1,v),6)
        d.point((u-2,v+1),7)
    else:
        limb([(10,15),(6,12),(1,12+j)]);boot(1,12+j)
        limb([(10,16),(6,18),(2,19-j)]);boot(2,19-j)
        jacket([(4,14),(10,11),(17,13),(15,18),(5,18)])
        l((5,16,10,15),t)
        if i:
            lock([(12,9),(7,8),(5,6-j),(1,6-j)])
            lock([(11,11),(7,11),(4,9+j),(1,10+j)])
        limb([(11,16),(16,17),(21,15)],c)
        head(im,i,style,4,3)
        fist(22,14)
        if style=='halo':
            # Golden pinions and articulated sweep of white flight feathers.
            # Each timer step is keyed separately rather than rotating the sprite.
            top=[[(0,0),(3,4),(6,5),(5,9),(3,8),(1,6),(3,6),(0,3)],
                 [(0,2),(3,5),(6,6),(5,10),(2,8),(3,7),(0,6)],
                 [(0,6),(3,7),(5,7),(5,11),(2,10),(3,9),(0,8)]][j]
            low=[[(0,22),(7,19),(5,22),(1,23)],
                 [(0,19),(6,18),(4,21),(1,21)],
                 [(0,16),(6,16),(4,19),(1,18)]][j]
            p(top,9)
            p(low,9)
            l(top[:3],5)
            l(low[:2],5)
            l([(2,6+2*j),(4,7+2*j),(5,7+2*j)],5)
            l([(6,17),(10,17),(14,17)],9)
            l([(7,18),(11,18)],5)
            e((7,0,19,4),outline=9)
            l((10,0,16,0),5)
            l((10,4,16,4),5)
            # White edge of the glove's energy core.
            l([(20,13),(21,12),(22,12),(23,13)],9)
            l([(20,16),(21,17),(22,17),(23,16)],9)
            r((21,14,22,15),5)
            d.point((23,14),5)
            d.point((21,17),5)
    return im

if __name__=="__main__":
    from flight import pal
    sheet=Image.new("RGB",(4*3*28,5*28))
    draw=ImageDraw.Draw(sheet)
    for y,style in enumerate(STYLES):
        for i in range(4):
            for j in range(3):
                x=(i*3+j)*28
                draw.rectangle((x,y*28,x+26,y*28+26),["#4771a6","#73425b"][i%2])
                frame=pose(i,style,j)
                assert frame.getextrema()[1]<16
                frame.putpalette([36*k for rgb in pal for k in rgb])
                sheet.paste(frame.convert('RGB'),(x+2,y*28+2),frame.point([0]+[255]*255,'L'))
    sheet.resize((1680,700),0).save("build/poses-preview.png")
