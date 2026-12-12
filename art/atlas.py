"""Final Stage native scene-local sprite banks, packed column-first for the VDP."""
from PIL import Image,ImageDraw
from pathlib import Path
from flight import raw,flyer
from pack import cram,big
from typeface import glyphs,label
from poses import pose
import boss,math
glyphs.update({'!':[4,4,4,4,4,0,4],'.':[0,0,0,0,0,0,4],'>':[0,8,4,2,4,8,0]})
def canvas(w,h):
    return Image.new('P',(w,h))
def txt(im,s,y,c,k=1,spacing=1,edge=True):
    d=ImageDraw.Draw(im);x=im.width//2
    if edge:
        for a,b in ((0,1),(1,0),(-1,0),(0,-1),(1,2)):label(d,s,x+a,y+b,1,k,spacing)
    label(d,s,x,y,c,k,spacing)

def panel(top,bottom,color):
    im=canvas(128,24);d=ImageDraw.Draw(im)
    d.polygon((0,6,6,0,127,0,127,17,121,23,0,23),1)
    d.polygon((2,7,7,2,125,2,125,16,120,21,2,21),2)
    d.line((1,8,8,1,49,1),color);d.line((79,22,120,22,126,16),color)
    for i in range(3):
        x=5+3*i;d.line((x,18,x+3,12),color);d.line((126-x,5,123-x,11),color)
    txt(im,top,4,5,1,2,False);txt(im,bottom,13,color,1,2,False)
    return im

def mark():
    im=canvas(16,16);d=ImageDraw.Draw(im)
    d.polygon((7,0,14,6,11,11,7,15,0,7),1)
    d.polygon((7,1,13,6,10,11,7,14,1,7),11)
    d.polygon((7,1,12,6,7,8,2,6),12)
    d.polygon((7,2,7,9,3,6),5)
    d.polygon((7,9,12,6,7,13),15)
    d.line((6,1,8,1),5)
    return im
def lock():
    im=canvas(24,24);d=ImageDraw.Draw(im)
    for x,s in ((0,1),(23,-1)):
        for y,r in ((0,1),(23,-1)):
            d.line((x,y+r*6,x,y,x+s*6,y),1,3)
            d.line((x,y+r*6,x,y,x+s*6,y),8)
            d.point((x+s,y+r),9)
    g=flyer(0,1)
    for y in range(2,22):
        for x in range(1,22):
            if g.getpixel((x,y)) and not (x+y)%2: d.point((x,y),8 if y%3 else 5)
    return im
def glow():
    im=canvas(24,24);d=ImageDraw.Draw(im)
    for i,c in [(11,10),(8,9),(5,5)]:
        poly=[]
        for j in range(20):
            a=j*math.pi/10;v=i if not j%2 else i*.47
            poly.append((round(11+math.cos(a)*v),round(11+math.sin(a)*v)))
        d.polygon(poly,c)
    return im
def bar(n):
    im=canvas(32,8);d=ImageDraw.Draw(im)
    d.rectangle((0,0,31,7),1);d.line((0,1,31,1),4);d.line((0,7,31,7),3)
    for j in range(4):
        x=j*8;d.rectangle((x+1,2,x+7,6),8 if j<n else 2)
        if j<n:
            d.line((x+1,2,x+7,2),9);d.line((x+1,3,x+6,3),10);d.point((x+1,2),5)
        else:d.line((x+1,2,x+7,2),3)
    return im
def logo():
    im=canvas(160,24);d=ImageDraw.Draw(im)
    mask=Image.new('L',(160,24))
    for j,c in enumerate('RIPTIDE'):
        for y,row in enumerate(glyphs[c]):
            for x in range(5):
                if row&(16>>x):
                    for b in range(2):
                        yy=3+y*2+b;xx=8+21*j+x*4+(18-yy)//3
                        ImageDraw.Draw(mask).rectangle((xx,yy,xx+3,yy),255)
    for v in range(2,-1,-1):
        for x in (-1,0,1):
            for y in (-1,0,1):im.paste(1,(x,v*2+y,x+160,v*2+y+24),mask)
    im.paste(11,(0,3,160,27),mask)
    for y in range(3,17):
        im.paste(5 if y<8 else 4 if y<10 else 12 if y<13 else 5,(0,y,160,y+1),mask.crop((0,y,160,y+1)))
    d.line((1,21,116,21,136,18,154,18),9)
    return im
def put(buf,i,im):
    dat=raw(im);k=i*32
    assert k+len(dat)<=len(buf)
    buf[k:k+len(dat)]=dat
def area(buf,i,im):
    # Returns the series of hardware-sprite chunks for wide banners.
    for y in range(0,im.height,32):
        for x in range(0,im.width,32):
            chunk=im.crop((x,y,min(x+32,im.width),min(y+32,im.height)))
            put(buf,i,chunk);i+=chunk.width*chunk.height//64
    return i
def fixed():
    zero=bytearray(64*32)
    put(zero,0,mark());put(zero,4,glow());put(zero,13,lock())
    # One mirrored corner of the canyon drone's tracking window.
    im=canvas(16,16);d=ImageDraw.Draw(im)
    d.polygon((0,14,0,6,6,0,14,0,14,3,8,3,3,8,3,14),1)
    d.line((1,13,1,6,6,1,13,1),8)
    d.line((2,10,2,7,7,2,10,2),9)
    d.line((2,6,6,2),5)
    put(zero,22,im)
    zero[32*32:48*32]=Path('build/other.bin').read_bytes()[32*32:48*32]
    im=canvas(32,24);d=ImageDraw.Draw(im)
    d.ellipse((5,0,26,19),1);d.arc((6,1,25,18),180,325,3,2)
    d.polygon((0,9,6,6,25,6,31,9,27,19,21,23,10,23,4,19),1)
    d.line((2,10,8,8,24,8,29,10),3)
    d.ellipse((12,12,19,19),8);d.ellipse((14,13,17,16),9)
    d.line((3,11,8,10,23,10,28,11),11)
    d.line((7,9,15,9),4);d.line((10,6,14,4,18,4),3)
    d.line((6,14,8,17,10,17),8);d.line((25,14,23,17,21,17),8)
    d.point((15,14),5)
    put(zero,48,im)
    im=canvas(8,32);d=ImageDraw.Draw(im)
    for y in range(0,32,4):d.line((3,y,3,y+2),8);d.line((4,y,4,y+2),10)
    put(zero,60,im)
    return zero
def build():
    scenes=bytearray(Path('build/scenes.bin').read_bytes())
    bank0=fixed()
    parts=boss.parts()
    # Three consecutive sets of tiles in the scene's 48KiB pattern bank.
    def inject(slot,offset,im):
        k=slot*57440
        data=scenes[k:k+49152]
        assert not any(data[offset*32:offset*32+im.width*im.height//2]),(slot,offset)
        end=area(data,offset,im)
        scenes[k:k+49152]=data
        return end
    name=canvas(88,16);d=ImageDraw.Draw(name)
    d.polygon((1,3,6,0,87,0,87,11,82,14,1,14),1)
    d.line((1,3,6,0,32,0),9);d.line((56,14,82,14,87,10),9)
    d.polygon((40,13,47,13,44,15),9)
    txt(name,'Y. LECUN',4,5,1,3,False)
    inject(10,1416,name)
    for slot in (5,10):
        assert inject(slot,1440,parts['pod'])==1496
        assert inject(slot,1496,parts['body'])==1528
        assert inject(slot,1528,parts['wing'])==1536
        k=slot*57440+57344+64
        scenes[k:k+32]=big([cram(c) for c in boss.PAL])
    assert inject(7,976,panel('WORLD MODEL','FOUND',12))==1024
    assert inject(11,1472,logo())==1532
    # One 64-tile page in spare VRAM per scene, plus dynamic readout pages.
    mech=bytearray(2048);put(mech,0,parts['arm'])
    scan=mech.copy();area(scan,16,panel('ANALYZING','LLM ...',12))
    fail=mech.copy();area(fail,16,panel('WORLD MODEL','NOT FOUND',9))
    hp=mech.copy()
    im=canvas(80,8);d=ImageDraw.Draw(im);d.rectangle((0,0,79,7),1)
    txt(im,'PREDICTOR',0,5,1,2,False);area(hp,16,im)
    for i in range(5):put(hp,26+4*i,bar(i))
    put(hp,46,lock());put(hp,55,glow())
    end=bytearray(2048)
    im=canvas(128,16);txt(im,'ALL CLEAR!',1,9,2,2);area(end,0,im)
    im=canvas(144,8);txt(im,'THANK YOU FOR PLAYING',0,5,1,1);area(end,32,im)
    im=canvas(112,8);txt(im,'START  >  REPLAY',0,12,1,1);area(end,50,im)
    preset=['fly','charge','dive','dive','fly','charge','fly','halo','fly','rise','fly','halo']
    pages=bytearray()
    for slot,style in enumerate(preset):
        for i in range(4):
            for j in range(3):
                kind=style
                if slot==4:kind=['fly','dive','rise'][j]
                if slot==5:kind=['charge','rise','dive'][j]
                if slot==6:kind=['fly','fly','halo'][j]
                if slot==10:kind=['fly','charge','rise'][j]
                if slot==11:kind=['halo','halo','wave'][j]
                pages+=raw(flyer(i,j) if kind=='fly' else pose(i,kind,j))
        pages+={5:hp,10:scan,11:end}.get(slot,bank0)
    assert len(pages)==12*172*32
    wave=b''.join(raw(pose(i,'wave',j)) for i in range(4) for j in range(3))
    Path('build/pages.bin').write_bytes(pages+fail+hp+wave)
    Path('build/scenes.bin').write_bytes(scenes)
if __name__=='__main__':build()
