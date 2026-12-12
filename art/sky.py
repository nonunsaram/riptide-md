"""SKYBREAK | summer towers, beyond the sea. Plane B, parallax break at row 87."""
from PIL import Image
import numpy as np
from random import Random
from math import sin, cos, pi, sqrt

PAL = [(0,0,0),
       (0,1,5),(0,2,6),(0,3,7),(1,5,7),(2,6,7),(4,7,7),
       (7,7,7),(0,4,7),(5,6,7),(3,5,7),(2,4,6),
       (2,5,6),(0,4,5),(1,5,4),(0,3,4)]
W=512

def bank(x,y,height,seed):
    rng=Random(seed)
    # x and y denote the base of a terraced tower of cumulus.
    # z displaces a lobe toward the camera.
    main=[]
    for u,v,r in [(0,.72,.22),(.02,.49,.24),(-.24,.32,.13),(.18,.39,.18),
                  (-.33,.21,.16),(.34,.19,.125),(-.15,.14,.22),(.07,.17,.20),
                  (-.47,.12,.10),(.48,.10,.16)]:
        R=height*r*rng.uniform(.90,1.12)
        main.append((x+height*(1.65*u+rng.uniform(-.06,.06)),y-height*v, R,
                     (.8-v)*height*.48+rng.random()*5))
    out=[]
    for X,Y,R,Z in main:
        out.append((X,Y,R,Z))
        for j in range(9):
            a=pi*(.84+j*.17+rng.uniform(-.06,.06))
            r=R*rng.uniform(.18,.46)
            out.append((X+R*.9*cos(a),Y+R*.84*sin(a),r,Z+rng.uniform(0,.39)*R))
        for j in range(6):
            a=rng.uniform(-pi,pi)
            r=R*rng.uniform(.19,.49)
            out.append((X+R*.6*cos(a),Y+R*.6*sin(a),r,Z+.72*R))
    return out

def cumulus(I,x,y,h,seed):
    # Project a three-dimensional mass into the tiny VDP raster.
    # Depth, surface slope and rim height determine hand-picked colour bands.
    left=round(x-h*1.2); top=round(y-h*1.15)
    w=round(h*2.4); height=y-top
    v,u=np.mgrid[:height,:w]
    U=u+left; V=v+top
    depth=np.full((height,w),-1000.)
    for a,b,r,z in bank(x,y,h,seed):
        xx=(U-a)*.89; yy=V-b
        D=r*r-xx*xx-yy*yy
        depth=np.maximum(depth,np.where(D>0,z+np.sqrt(np.maximum(D,0)),-1000.))
    mask=depth>-999
    yy,xx=np.gradient(np.maximum(depth,-8))
    yy=np.maximum(-1.5,np.minimum(yy,1.5)); xx=np.maximum(-1.5,np.minimum(xx,1.5))
    light=(.43*xx+.75*yy+.36)/np.sqrt(1+xx*xx+yy*yy)
    tone=light*.71+((y-V)/h)*.58 + .04
    rim=(~np.roll(mask,2,axis=0)) | (~np.roll(mask,1,axis=1))
    tone+=rim*.68
    colors=np.select([tone>.73,tone>.45,tone>.19],[7,9,10],default=11)
    # A softly scalloped, almost level underside in the last few rows.
    colors=np.where((V>=y-4)&(colors==7),10,colors)
    for j in range(height):
        for i in range(w):
            if mask[j,i] and 0<=j+top<87 and V[j,i]<y-(i//7)%2:
                I[j+top,(i+left)%W]=colors[j,i]

def air():
    I=np.full((224,W),6,dtype='uint8')
    I[:87]=1
    for c,y in zip([2,3,8,4,5,6],[8,22,36,48,64,80]):
        prev=I[y-3,0]
        I[y:87]=c
        I[y-1,::2]=c
        I[y-2,1::4]=c
        I[y,1::4]=prev
    rng=Random(541)
    # High stratus trails. Lean streaks pull the eye up through the scene.
    for x,y,w in [(23,9,26),(91,38,41),(156,24,66),(203,29,46),(220,50,60),
                  (296,17,25),(331,40,28),(427,22,69),(493,40,54)]:
        c=8 if y<30 else 4 if y<45 else 5
        for i in range(w):
            u=(x+i)%W
            row=y+((w-i)//13)
            I[row,u]=c
            if w*.35<i<w*.70: I[row+1,u]=c
            if w*.5<i<w*.7: I[row-1,u]=4
    for x in range(0,W,8):
        h=rng.randrange(8,20)
        if x>128 and x<240: h+=rng.randrange(3,8)
        if x<12 or x>496: h=12
        for i in range(-11,12):
            Y=round(82-h*sqrt(max(0,1-(i/11)**2))*.63)
            u=(x+i)%W
            if I[Y,u] not in (7,9):
                I[Y:82,u]=9
                I[Y:Y+2,u]=7
    for x,y,h,seed in [(73,65,37,5),(162,73,19,81),(225,80,29,33),(110,72,31,22),(33,77,65,11),
                       (290,76,52,29),(398,80,74,92),(475,81,23,44)]:
        cumulus(I,x,y,h,seed)
    # Sharp illuminated edges on low trailing fronts.
    for i in range(28):
        x=rng.randrange(W); y=rng.randrange(55,82)
        w=rng.randrange(7,31)
        for k in range(w):
            I[y,(x+k)%W]=7 if i%3==0 else 9
    for x,y,h,seed in [(54,31,13,24),(319,49,17,53),(408,68,29,12),(22,72,27,35)]:
        cumulus(I,x,y,h,seed)
    # Ragged wind-sheared pennants and gaps above the towers.
    for x,y,w in [(44,17,16),(75,24,10),(87,29,5),(142,48,8),(153,55,16),
                  (243,48,7),(269,31,23),(298,24,7),(314,35,8),(398,9,21),
                  (431,22,13),(448,28,15),(19,41,9),(371,36,6)]:
        for k in range(w):
            row=y-(k//9)
            I[row,x+k]=7 if k<w*.63 else 9
            if w*.16<k<w*.6: I[row+1,x+k]=9
            if w*.25<k<w*.4 and w>=8: I[row-1,x+k]=7
        I[y-2,x+w-1]=9
    I[81,:]=9
    I[82:88]=6
    for x,y,w in [(4,84,21),(196,83,8),(367,84,34)]:
        I[y,x:x+w]=7
    return I

def coast(I):
    rng=Random(123)
    x=np.arange(W)
    def wave(count):
        points=[rng.uniform(-1,1) for i in range(count)]
        return np.interp(x,np.arange(count)*W/count,points,period=W)
    def profile(points):
        return np.interp(x,*zip(*points),period=W)
    def field(y):
        return np.clip(np.rint(y),0,30).astype(int)
    # Broken, receding ridges with dark ravines and alternating sunlit folds.
    for n,pal in enumerate(((12,10,9),(13,12,5),(15,13,14))):
        if n==0:
            H=17+7*wave(12)+6*wave(30)+3*wave(69)+1.6*wave(138)
        if n==1:
            H=profile([(0,7),(44,12),(76,27),(109,12),(134,7),(158,1),
                       (179,9),(202,17),(214,26),(243,8),(318,4),(348,21),
                       (365,23),(404,6),(451,12),(467,18),(489,8)])+4*wave(36)+2*wave(100)+wave(227)
        if n==2:
            H=profile([(0,3),(26,6),(39,15),(62,6),(70,9),(88,5),(104,-2),
                       (182,-3),(217,3),(239,12),(254,7),(265,9),(288,-1),
                       (346,-2),(383,9),(409,6),(425,13),(447,6),(491,-1)])+2.8*wave(60)+1.5*wave(176)
        H=field(H)
        # Cliff ridges travel diagonally down their slopes.
        grad=np.roll(H,-2)-np.roll(H,2)
        for row in range(1,31):
            d=H-row
            dark,mid,light=pal
            rough=wave(76)+wave(139)
            shift=np.maximum(0,d//2)
            g1=grad[(x+shift)%W]
            g2=grad[(x-shift)%W]
            shade=np.where(g1+rough>1,light,np.where(g2+rough<-1,dark,mid))
            shade=np.where(d>12+rough,mid,shade)
            if n==1:
                snow=(d<2+rough)&(row>=22)
                shade=np.where(snow,9,shade)
                shade=np.where(snow&(d<1)&(grad>0),7,shade)
            shade=np.where((row<5)&(n==1),dark,shade)
            if n==2:
                shade=np.where((d>3+rough)&(row<7),dark,shade)
                shade=np.where((d<1.5)&(grad>0),light,shade)
            I[118-row]=np.where(d>=0,shade,I[118-row])
    # Mist in the gaps, foam catching the light on the far shoreline.
    for x,y,w in [(23,100,28),(146,99,14),(158,101,22),(271,102,35),
                  (300,100,22),(387,97,21),(452,99,18),(467,103,14)]:
        I[y,x:x+w]=6
        I[y-1,x+w//3:x+w-4]=6
        I[y+2,x+6:x+w//2+5]=5
    I[118,:]=6
    for i in range(28):
        u=rng.randrange(0,W-24)
        I[118,u:u+rng.randrange(3,19)]=7
    I[119:128,:]=4
    I[128:,:]=5
    for i in range(12):
        a=rng.randrange(0,512,8)
        y=rng.randrange(119,127)
        I[y,a:a+rng.randrange(4,24)]=rng.choice([5,6,7])

def make():
    pix=air()
    coast(pix)
    im=Image.frombytes("P",(512,224),pix.tobytes())
    im.putpalette([36*v for rgb in PAL for v in rgb])
    return im,PAL

if __name__=="__main__":
    im,_=make()
    im.crop((0,0,W,128)).resize((3*W,384),0).save("build/sky.png")
    assert im.getextrema()==(1,15)
    seen=set()
    for y in range(0,224,8):
        for x in range(0,W,8):
            t=im.crop((x,y,x+8,y+8))
            seen.add(min(t.tobytes(),t.transpose(0).tobytes(),t.transpose(1).tobytes(),t.transpose(3).tobytes()))
    print('SKYBREAK background tiles:',len(seen))
    assert len(seen)<=620, len(seen)
