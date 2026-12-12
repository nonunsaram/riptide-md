"""Choreograph the finite attract sequence and compile native packed sprite lists.
All coordinates are in MD pixels. Backdrop, scrolling, light and palette are live.
"""
from math import sin,cos,pi
from pathlib import Path
from struct import pack
from collections import Counter
import json,sys
sys.path.insert(0,'music')
from compose import cue,N
import road as course
assert N==5952
CUTS=[0,480,960,1440,1920,2400,3120,3240,3840,4320,4680,5280,N]
ROOM=[0,8,1,9,3,4,2,10,5,6,7,11]
SP=0xe000
BOSS=0xc000
AUX=1664
FX=AUX+4
PILOT=1920
def clamp(p):return min(1,max(0,p))
def curve(p):
    u=clamp(p);return u*u*(3-2*u)
def mix(a,b,u):return a+(b-a)*curve(u)
def sn(t):return round(127*sin(t*pi/128))
def add(x,y,w,h,id,hero=False,rank=1):
    x,y=round(x),round(y)
    if x+w*8<=0 or x>=320 or y+h*8<=0 or y>=224:return
    assert 0<=id<=65535 and 1<=w<=4 and 1<=h<=4
    batch.append((rank,x,y,w,h,id,int(hero)))
def wide(x,y,w,h,tile,pal=SP,rank=0):
    for a in range(0,w,4):
        size=min(4,w-a)
        add(x+a*8,y,size,h,pal+tile+a*h,rank=rank)
def star(x,y,k=0,priority=4):
    add(x-4,y-4,1,1,SP+2044+k%4,rank=priority)
def burst(x,y,age,r=32,count=8,life=22):
    u=age/life
    if u<0 or u>=1:return
    for j in range(count):
        a=j*2*pi/count+u*.55
        z=r*(1-(1-u)**2)*(.8 if j%2 else 1)
        star(x+cos(a)*z,y+sin(a)*z,(j+int(u*6))%3,3)
def diamond(x,y):
    add(x-8,y-8,2,2,SP+AUX,rank=1)
def pilot(i,x,y,frame=None,flip=False,tail=True,dust=False,rank=1):
    x=round(x);y=round(y)
    if frame==None:frame=(0,1,2,1)[(t//6+i)%4]
    f=2048 if flip else 0
    add(x-12,y-12,3,3,SP+PILOT+i*27+frame*9+f,True,rank)
    if tail:
        add(x+(9 if flip else -37),y-1,4,1,SP+2028+i*4+f,True,2)
    if dust:
        age=(t+7*i)%19
        add(x+(31+age*2)*(1 if flip else -1)-4,y+sn(t*3+i*43)//18-2,1,1,SP+2044+i,True,4)
def sea():
    for i in range(4):
        age=l-[6,194,221,247][i]
        if age<0:continue
        x=mix(-36,[175,126,77,34][i],age/59)+12*sin(l/42+i)+370*curve((l-382-i*9)/65)
        y=103+27*sin(l/58+i*1.6)+10*sin(l/16+i)+[0,-21,8,21][i]
        if not i:
            y=mix(152,y,(l-83)/90)
            if l<118:
                for k in range(3):
                    u=(l+6*k)%20
                    star(x-15-3*u,164+u*(u-20)*.10,0)
        pilot(i,x,y,dust=i==0)
    for i in range(6):
        k=t+i*43
        add(340-((t*2+i*21)&511),42+i*6+(sn(k*2)>>4),2,2,SP+1700,rank=4)
def grove():
    for i in range(4):
        n=l-12*i
        if n<0:continue
        x=mix(-32,159-i*27,n/49)+28*sin(n/35)+320*curve((n-362)/60)
        y=104+42*sin(.028*n+i*.8)+14*sin(n*.061+i)
        for h in (100,193,287):
            a=n-h
            if -71<a<0:diamond(x-3*a,y+(-a*.24)*sin(t/20))
            if 0<=a<20:burst(x,y,a,26,5,20)
        pilot(i,x,y,dust=i==1)
    for i in range(5):star((t*2+i*67)%363,(i*47+(sn((t+i*43)*2)>>3)+(t>>2))&255,2)
def road():
    _,tiles=course.atlas()
    for i in range(4):
        p=t/21+i*1.57
        y=78+sin(p)*26+i*12
        pilot(i,mix(-64,170,l/46)+sin(p*.81)*47-i*12+250*curve((l-401-i*6)/55),y,tail=True,dust=i==0)
    for kind,H,x,y in course.projected(l):
        for dx,dy,w,h,n in tiles[kind,H]:
            add(x+dx,y+1+dy,w,h,SP+n,rank=1)
def canyon():
    if 42<l<453:
        x=mix(342,235,(l-42)/133)+125*curve((l-340)/100)
        eye_x=x+16;eye_y=57+sin(l*.04)*9
        add(x,eye_y-15,4,3,SP+AUX+48)
    for i in range(4):
        a=l-15*i
        x=mix(-36,170-i*41,a/46)+21*sin(a*.024+i*.23)+315*curve((a-354)/67)
        y=mix(186,96+i*14,a/73)+26*cos(.033*a+i)-140*curve((a-357)/70)
        pilot(i,x,y,tail=False,dust=True)
    if 142<=l<=365:
        # The lens acquires the lead flyer, follows her turn, then retracts.
        phase=curve((l-142)/65)*(1-curve((l-305)/60))
        focus=curve((l-199)/41)*(1-curve((l-287)/22))
        x=mix(eye_x,170+21*sin(l*.024),phase)
        y=mix(eye_y,96+26*cos(.033*l),phase)
        opening=curve(min(l-142,365-l)/15)
        radius=round(7+10*opening+12*phase-11*focus)
        for a in (0,1):
            for b in (0,1):
                add(x-radius+a*(2*radius-16),y-radius+b*(2*radius-16),2,2,
                    SP+AUX+22+2048*a+4096*b,rank=2)
        if 237<=l<248:add(eye_x-12,eye_y-12,3,3,SP+FX,rank=0)

def falls():
    for i in range(4):
        a=l-23*i
        x=mix(35+i*27,244-i*34,a/144)+33*cos(a/28)
        y=mix(-54,131,a/103)+35*sin(a/31+i)+172*curve((a-297)/70)
        pilot(i,x,y,tail=False)
        star(x-12,y-20-(t%11)*2,i)
    for i in range(7):star(i*51+11,(t*5+i*77)%247)
    a=(l-68)%174
    if a<90:
        x=324-4*a
        for i in range(7):add(x,32*i,1,4,SP+AUX+60,rank=3)
        for i in range(4):add(x-9,29+i*49+sn(i*37+l)//9,3,3,SP+AUX+13,rank=3)
def temple():
    for i in range(4):
        p=i*pi/2+l*.011
        r=mix(125,69,(l-347)/166)*(1-curve((l-595-i*13)/62))
        x=160+cos(p)*r;y=110+sin(p)*.58*r
        if l<155:x=mix(-32,x,(l-i*15)/105);y+=13*sin(.04*l+i)
        if l<651+i*12:pilot(i,x,y,[0,1,2][1 if l>600 else 0],flip=x>160,tail=False)
    if 321<=l:
        diamond(160,110+5*sin(l/19))
        for j in range(8):
            a=j*pi/4+.057*l
            r=(l-321)%75
            if r>8:star(160+r*cos(a),111+r*sin(a),j)
    for i in range(10):
        x=i*39+sn(t+i*41)//9;y=226-(t+i*66)%252
        if i%4:star(x,y,1)
        else:add(x,y,2,2,SP+1696,rank=4)
def tube():
    for i in range(4):
        p=l*.053+i*pi/2;r=178*(1-clamp((l-i*7)/74))
        if r>18:pilot(i,154+cos(p)*r,111+sin(p)*r*.61,flip=cos(p)>0,tail=False)
    for i in range(13):
        z=(t*4+i*71)&255;u=i*37+(t>>1)
        if z>37:star(156+(sn(t*2)>>2)+((sn(u)*z)>>7),108+((sn(u+64)*z)>>8),i%2)


def machine(x,y,phase):
    fire=phase>0;age=l if fire else -1
    # The pod separates over 48 frames, with a trail, before the chassis opens.
    rise=curve((age-274)/94)
    px=x+36*rise;py=y-174*rise
    if age<368:
        wide(px,py,8,4,1440,BOSS)
        wide(px,py+32,8,3,1472,BOSS)
        if age>276:
            for i in range(7):
                u=(age+i*4)%28;star(px+32+7*sin(i*17+age*.36),py+54+u*1.4,i%2,2)
    broken=curve((age-387)/60)
    if age<434:
        for i in range(2):
            a=1 if i else -1
            add(x+32*i+86*broken*a,y+56+broken*(52 if i else -105),4,4,BOSS+1496+i*16,rank=0)
    for i in range(2):
        flip=i*2048;sgn=i*2-1
        w=curve((age-208-54*i)/67)
        add(x+24+sgn*(35+104*w),y+39+(193 if i else -174)*w,2,4,BOSS+1528+flip,rank=1)
        if age<0:
            q=clamp((l-193)/105)*math_wave(l)
            dx=52+7*sin(l*.06)+q*16
            dy=51+sin(l*.071+i*2)*11+q*(i*2-1)*35
        else:
            a=l*.045+i*pi
            dx=55+12*sin(l*.052);dy=51+sin(a)*42
        w=curve((age-190-i*52)/74)
        add(x+16+sgn*(dx+143*w),y+dy-16+196*w,4,4,BOSS+AUX+flip,rank=1)
    if age<276:
        for i in range(2):
            star(x+13+37*i,y+87+(t+i*11)%13,i,3)
def math_wave(k):return .5+.5*cos(k*.066)
def gauge(hp):
    wide(24,202,10,1,AUX+16)
    for j in range(6):
        c=min(4,max(0,hp-4*j))
        add(104+j*32,202,4,1,SP+AUX+26+4*c,rank=0)
def hit(x,y,age):
    if 0<=age<9:
        add(x-12,y-12,3,3,SP+AUX+55,rank=1)
    burst(x,y,age,47,9)
def works():
    x=mix(341,198,l/90)+6*sin(l/13)
    y=55+15*sin(l/32)+6*cos(l/12)
    if l<243:
        wide(15,28,16,3,AUX+16)
        if l>=60:wide(x-12,y-18,11,2,1416)
    elif l>=246:
        gauge(round(24*curve((l-246)/51))-sum(2 for u in [354,409,465,520,576] if l>=u))
    for i in range(4):
        a=l-15*i
        sx=[110,67,108,56][i];sy=[85,106,142,163][i]
        u=max(0,l-272)
        phase=(u-36)%111
        wave=curve((phase-35)/38)
        if (u-36)//111%2:wave=1-wave
        if u<36:wave=0
        yy=mix(sy,237-sy,wave) if i%2==0 else mix(sy,271-sy,wave)
        xx=mix(-34,sx,a/60)+7*cos(a*.034)
        kicktime=l-[354,409,465,520][i]
        if i==0 and l>=548:kicktime=l-576
        arc=1-curve(abs(kicktime)/26)
        pilot(i,mix(xx,x-5,arc),mix(yy+sin(.065*a)*6,y+70,arc),1 if arc>.1 else 0,tail=arc>.04 or a<60,dust=False)
        if l>311 and 2<phase<70:
            cy=sy if ((u-36)//111)%2==0 else [237-sy,271-sy][i%2]
            add(sx-12,cy-12,3,3,SP+AUX+46,rank=2)
            if phase>23:
                star(sx+19,cy,3)
                for s in range(1,4):
                    v=clamp((phase-23-s*4)/23)
                    star(mix(x+32,sx,v),mix(y+70,cy,v),3,3)
        hit(x+6,y+70,kicktime)
    machine(x,y,0)
def fire():
    x=188+14*sin(l*.052)-58*curve((l-85)/247)
    y=54+18*cos(l*.047)
    if l<416:gauge(14-sum(2 for u in (106,136,178,208,251,284,386) if l>=u))
    for i in range(4):
        a=l+i*38;p=i*pi*.5+l*.035
        start=64+28*cos(a*.03);h=106+58*sin(.031*a)
        # The first four bars rise in a helix. The last two contract toward the lens.
        bx=x+32;by=y+70
        r=97+8*sin(l*.073);k=curve((l-50)/91)
        sx=bx+cos(p)*r;sy=96+sin(p)*72
        x0=mix(start,sx,k);y0=mix(h,sy,k)
        when=[106,136,178,208][i]
        if i==0 and l>227:when=251
        if i==1 and l>260:when=284
        u=l-when
        zoom=1-curve(abs(u)/24)
        if l>322:zoom=curve((l-323)/62)*(1-curve((l-388)/41))
        xx=mix(x0,bx,zoom);yy=mix(y0,by,zoom)
        if l>=391:
            p=i*pi/2-.6+.03*(l-390)
            xx=bx+cos(p)*(30+1.98*(l-391))
            yy=by+sin(p)*(30+1.27*(l-391))
        if l<381 or l>=394:
            pilot(i,xx,yy,0 if zoom>.03 else 1 if cos(p)<0 else 2,flip=xx>bx,tail=zoom>.12)
            if 61<l<380:
                for j in (1,2):
                    star(xx+sin(p)*j*11,yy-cos(p)*j*8,[1,2,0,3][i])
        hit(bx,by,u)
    machine(x,y,1)
    for i in range(7):
        s=l-(386+i*8)
        hit(x+32+sin(i*4)*32,y+70+cos(i*4)*25,s)
    if 330<l<380:
        for i in range(4):
            a=i*pi/2+.23*l
            rr=88-(l-330)*1.18
            for j in range(3):
                star(x+32+cos(a-j*.16)*rr,y+70+sin(a-j*.16)*rr*.86,[1,2,0,3][i],3)
    if l>=390:burst(x+32,y+70,l-390,158,16,55)
    for i in range(5):star(54*i+(sn(t+i*17)>>4),222-(t*2+i*74)%250,2+i%2)
def spin():
    x=120+(sn(t*2)>>2);y=72+(sn(t*3)>>3)
    if l<2:return
    for i in range(4):
        p=.024*l+pi*i/2
        z=mix(190,102,l/83)-59*curve((l-155)/96)+128*curve((l-256)/95)
        pilot(i,x+40+z*cos(p),y+40+z*.73*sin(p),2 if l>248 else i+l//7&1,flip=cos(p)>0,tail=False)
    a=1400
    for j in range(3):
        for i in range(3):
            w=2 if i==2 else 4;h=2 if j==2 else 4
            add(x+32*i,y+32*j,w,h,0xa000+a,rank=0);a+=w*h
    for i in range(8):
        a=l*.04+i*.785
        r=(l*2+51*i)%146+26
        star(x+40+r*cos(a),y+40+.83*r*sin(a),i%3)
    burst(x+40,y+40,l-246,179,14,51)
def orbit():
    if l<3:return
    x=96+(sn(t)>>2);y=48+(sn(t*2)>>4)
    id=0xc400+(((l-3)&2)<<7)
    r=mix(185,94,l/100)+14*cos(l*.03)+135*curve((l-445)/122)
    for i in range(4):
        a=.016*l+i*pi*.5
        ax=x+64+cos(a)*r;ay=y+64+sin(a)*r*.82
        pilot(i,ax,ay,flip=sin(a)>0,tail=False)
        for k in (1,2):star(ax+12*k*sin(a),ay-10*k*cos(a),[1,2,0,3][i],3)
    for j in range(4):
        for i in range(4):
            add(x+32*i,y+32*j,4,4,id,rank=1);id+=16
    if 379<=l<=565:wide(96,189+42*(1-curve((l-379)/20)),16,3,976)
    for k in range(4):burst(x+64,y+64,l-(105+k*71),144,12,45)
    for i in range(6):star(351-((t*3+i*71)&511),((i*73)&255),i&1)
def coda():
    if l<491:
        for i in range(4):
            a=l-i*21
            x=mix(-41,94+39*i,a/83)+17*sin(a*.045)+247*curve((l-307-i*17)/113)
            y=96+27*cos(a*.036)+10*sin(i*1.7)-124*curve((l-295-i*17)/87)
            pilot(i,x,y,l//5+i&1,tail=True,dust=True)
    if l>=457:
        wide(80,mix(-29,35,(l-457)/30),20,3,1472)
    if l>=488:
        wide(96,68-6*sin(clamp((l-488)/20)*pi),16,2,AUX)
        for i in range(4):
            age=l-496-i*11
            if age>=0:
                pilot(i,91+46*i,mix(245,117,age/28)+3*sin(l*pi/30+i),[0,1,2,1][((l//5)+i)%4],tail=False)
                burst(91+46*i,116,age-27,23,6)
    if l>=555:wide(88,151,18,1,AUX+32)
    if l>=612:wide(104,200,14,1,AUX+50)
    for i in range(5):star(13+i*71+12*sin(l*pi/30+i),45+((i*53)%123)+6*cos(l*pi/30+i),i%3)


def compile_frame():
    # Hardware scanline fetch is charged by full sprite width, including transparent pixels.
    counts=[0]*224;width=[0]*224;keep=[];lost=[]
    for rank,x,y,w,h,attr,hero in sorted(batch,key=lambda b:b[0]):
        ys=range(max(0,y),min(224,y+8*h))
        if len(keep)>=78 or any(width[k]+w>39 or counts[k]>=19 for k in ys):
            lost.append((rank,x,y,w,h));continue
        for k in ys:counts[k]+=1;width[k]+=w
        spec=(((w-1)<<10)|((h-1)<<8),attr)
        key=atlas.setdefault(spec,len(atlas))*4
        xx=x+128
        keep.append(pack('>HBB',key|hero*2|(xx>>8),xx&255,y+32))
    return pack('>H',len(keep))+b''.join(keep),[len(keep),max(counts),max(width)*8],lost
def main():
    global t,l,atlas,batch
    atlas={};stream=bytearray();idx=[];stats={};errs=[];total=Counter()
    for n,fn in enumerate((sea,grove,road,canyon,falls,temple,tube,works,fire,spin,orbit,coda)):
        high=[0,0,0];start=len(stream)
        for t in range(CUTS[n],CUTS[n+1]):
            l=t-CUTS[n];batch=[]
            if n==11 or t<CUTS[n+1]-14:fn()
            b,v,skip=compile_frame()
            if skip:
                for s in skip:
                    total[s[0]]+=1
                    if s[0]<2:errs.append((t,s))
            high=list(map(max,zip(high,v)))
            idx.append((N*4+len(stream))//2)
            stream+=b
        stats[fn.__name__]=high+[len(stream)-start]
    print('Sprites / line count / line pixels / bytes',stats)
    print('Rejected',total,'critical',len(errs),errs[:4])
    data=b''.join(pack('>I',x) for x in idx)+stream
    print('Actor bytes',len(data),'definitions',len(atlas))
    Path('build/actors.bin').write_bytes(data)
    Path('build/sprite.h').write_text('static const u16 forms[][2]={'+','.join('{%d,%d}'%k for k in atlas)+'};\n')
    Path('build/budget.json').write_text(json.dumps(dict(maxima=stats,rejected=dict(total),critical=len(errs),bytes=len(data)),indent=2))
    assert not errs,errs[:5]
if __name__=='__main__':main()
