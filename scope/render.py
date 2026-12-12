"""RIPTIDE / 1080p annotated NTSC capture. Run after trace.py and vdp.py."""
import json,subprocess as sp,sys,time
from functools import lru_cache
from trace import CACHE, N, ROOT, np, Path, DIGEST
from vdp import trace,GX
from script import STAGES,CAPTIONS
from sound import Audio
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(ROOT/'art'))
from atlas import logo
from flight import pal as inks

INK='#0a101c';DEEP='#060a13';LINE='#27364b';GRID='#152334'
WHITE='#f1f5fc';SUB='#a2b5cd';DIM='#798da9'
FM='#6de7d2';PCM='#ff9971';PSG='#c6a4ff';BLUE='#78bcff';GOLD='#ffce6c'
COLORS={'FM':FM,'PCM':PCM,'PSG':PSG,'VDP':BLUE,'ROM':GOLD}
CHANNEL=[FM]*5+[PCM]+[PSG]*4
FACES={'b':'segoeuib.ttf','s':'segoeui.ttf','n':'consolab.ttf','m':'consola.ttf','k':'malgunbd.ttf'}
@lru_cache(None)
def font(face,size):
    return ImageFont.truetype(FACES[face],size,layout_engine=ImageFont.Layout.BASIC)
def text(d,x,y,msg,size=18,color=WHITE,face='b',anchor='lm'):
    d.text((x,y),msg,font=font(face,size),fill=color,anchor=anchor)
def box(d,x,y,w,h,col):d.rectangle((x,y,x+w-1,y+h-1),col)
def bar(d,x,y,w,h,f,col):
    box(d,x,y,w,h,LINE)
    if f>0:box(d,x,y,max(1,round(w*min(1,f))),h,col)
def grid(d,x,y,w,h):
    box(d,x,y,w,h,DEEP)
    for px in range(x+16,x+w,16):d.line((px,y,px,y+h-1),GRID)
    for py in range(y+h//2-12,y+h,12):d.line((x,py,x+w-1,py),GRID)
    d.line((x,y+h//2,x+w-1,y+h//2),LINE)
def lamp(d,x,y,col):d.polygon((x,y+7,x+4,y,x+11,y,x+7,y+7),col)
def heading(d,x,y,title,sub,col):
    lamp(d,x,y-3,col)
    text(d,x+19,y,title,19,col)
    text(d,x+266,y,sub,16,SUB,'n','rm')

def base():
    a=Image.new('RGB',(1920,1080),INK);d=ImageDraw.Draw(a)
    box(d,0,0,1920,2,LINE)
    box(d,0,83,1920,1,LINE);box(d,0,996,1920,1,LINE)
    box(d,312,0,1,1080,LINE);box(d,1607,0,1,1080,LINE)
    box(d,313,84,1294,912,DEEP)
    for x,k in ((316,1),(1603,-1)):
        for y,s in ((88,1),(991,-1)):
            d.line((x,y+12*s,x,y,x+12*k,y),SUB,2)
    r=logo()
    r.putpalette([round(k*255/7) for rgb in inks for k in rgb])
    a.paste(r.convert('RGB').resize((266,40),0),(20,10),r.point([0]+[255]*255,'L').resize((266,40),0))
    text(d,156,63,'M E G A  D R I V E   /   16-BIT',15,SUB,'n','mm')
    # Top transport
    text(d,340,25,'STAGE',15,BLUE,'n')
    text(d,740,25,'SEQUENCE',15,DIM,'n')
    text(d,1580,25,'ELAPSED',15,DIM,'n','rm')
    text(d,1631,25,'FRAME',15,DIM,'n')
    text(d,1896,25,'NTSC   59.92 Hz',16,BLUE,'n','rm')
    text(d,1896,55,'/ 5952',22,SUB,'n','rm')
    for k in range(12):
        box(d,740+k*53,50,49,7,LINE)
    # Left instrument rack
    heading(d,23,111,'YM2612','5 FM VOICES',FM)
    for i in range(5):
        y=144+i*82
        text(d,23,y,'FM '+str(i+1),18,FM,'n')
        grid(d,23,y+16,266,42)
    box(d,23,542,266,1,LINE)
    heading(d,23,564,'PCM','Z80  /  FM 6 DAC',PCM)
    grid(d,23,585,266,54)
    box(d,23,688,266,1,LINE)
    heading(d,23,711,'PSG','3 TONE + NOISE',PSG)
    for i in range(4):
        y=742+64*i
        text(d,23,y,'PSG '+str(i+1) if i<3 else 'NOISE',17,PSG,'n')
        grid(d,23,y+14,266,32)
    # Right graphics memory
    heading(d,1631,111,'VDP','64 KiB VRAM',BLUE)
    for j,(lab,addr) in enumerate([('PLANE B','$E000'),('PLANE A','$C000'),('SPRITES','$D800')]):
        y=142+208*j
        text(d,1638,y,lab,18,WHITE,'n')
        text(d,1890,y,addr,16,DIM,'m','rm')
        d.rectangle((1638,y+13,1889,y+189),outline=LINE)
    for i,l in enumerate(('SPRITES','MAX / LINE','LINE WIDTH')):
        y=769+31*i
        text(d,1631,y,l,16,SUB,'n')
    box(d,1631,856,266,1,LINE)
    text(d,1631,878,'CRAM',18,BLUE,'n')
    text(d,1897,878,'4 × 16',16,SUB,'n','rm')
    # Bottom stereo output, linked commentary and cartridge identifier
    text(d,23,1019,'STEREO OUT',15,SUB,'n')
    text(d,289,1019,'44.1 kHz',15,DIM,'n','rm')
    for k,letter in enumerate('LR'):
        text(d,23,1040+k*18,letter,15,SUB,'n')
    text(d,1631,1023,'320 × 224   /   4×',20,WHITE,'n')
    text(d,1631,1053,'4 MiB   •   CARTRIDGE',17,SUB,'n')
    return a

@lru_cache(None)
def caption(tag,words):
    im=Image.new('RGB',(1278,82),INK);d=ImageDraw.Draw(im)
    col=COLORS[tag]
    box(d,20,23,84,36,col)
    text(d,62,41,tag,21,INK,'n','mm')
    size=27
    while font('k',size).getlength(words)>1133:size-=1
    assert size>=21,(size,words)
    text(d,124,39,words,size,WHITE,'k')
    return im

def gpu_colors():
    return np.array([[(int(v)>>11)*255//31,((int(v)>>5)&63)*255//63,(int(v)&31)*255//31] for v in GX],np.uint8)
RGB=gpu_colors()
CW,CH=250,175
def checker():
    yy,xx=np.mgrid[:CH,:CW]
    return Image.fromarray(np.array([[14,21,33],[23,32,48]],np.uint8)[((yy//10)^(xx//10))&1])
CHECK=checker()
def layers(im,idx,pal):
    # Palette-indexed resize, transparency on index zero only.
    for i,b in enumerate(idx):
        p=Image.frombytes('P',(320,224),b.tobytes()).resize((CW,CH),0)
        p.putpalette(pal.tobytes())
        pos=(1639,156+i*208)
        im.paste(CHECK,pos)
        im.paste(p.convert('RGB'),pos,p.point([0]+[255]*255,'L'))
def meter(d,x,y,amount,col):
    for k in range(9):box(d,x+7*k,y,5,9,col if k<round(amount*9) else LINE)

class Screen:
    def __init__(self):
        self.states,self.video=trace()
        self.data=json.loads((CACHE/'info.json').read_text())
        assert self.data['sha256']==DIGEST
        assert json.loads((CACHE/'vdp.json').read_text())['mismatched']==0
        self.stats=np.load(CACHE/'stats.npy')
        self.bg=base()
        self.planes=np.memmap(CACHE/'planes','u1','r',shape=(N,3,224,320))
        self.audio=Audio()
        self.fps=self.data['refresh']
        import wave
        with wave.open(str(CACHE/'master.wav')) as w:
            stereo=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)
        level=np.maximum.reduceat(abs(stereo.astype(float)),self.audio.offsets[:-1],axis=0)/32768
        for t in range(1,N):level[t]=np.maximum(level[t],level[t-1]*.90)
        self.level=level**.6

    def osc(self,d,t):
        patches,notes,hits=self.audio.labels[t]
        for j,col in enumerate(CHANNEL):
            m=float(self.audio.meters[t,j])
            if j<5:
                y=144+j*82
                text(d,84,y,patches[j],17,WHITE if m>.05 else DIM,'n')
                mid,amp=y+37,19
            elif j==5:
                mi,mx=self.audio.scope(t,j,266)
                for x,(a,b) in enumerate(zip((mi*24).round().astype(int).tolist(),(mx*24).round().astype(int).tolist())):
                    d.line((23+x,612-b,23+x,612-a),col if m>.02 or b-a>1 else DIM,1)
                for i,(s,age) in enumerate(hits):
                    x=23+138*i
                    box(d,x,653,20,20,PCM if age<6 else LINE)
                    text(d,x+10,663,'AB'[i],15,INK if age<6 else DIM,'n','mm')
                    text(d,x+29,663,s if age<21 else '—',16,WHITE if age<10 else DIM,'n')
                continue
            else:
                y=742+(j-6)*64
                text(d,91,y,'SQUARE' if j<9 else 'RHYTHM',15,WHITE if m>.04 else DIM,'n')
                mid,amp=y+30,14
            text(d,213,y,notes[j] or '—',18,col if notes[j] else DIM,'n','rm')
            meter(d,228,y-4,m,col)
            values=self.audio.scope(t,j,266)
            yy=(mid-np.clip(values*1.15,-1,1)*amp).round().astype(int)
            d.line(list(zip(range(23,289),yy.tolist())),col if m>.013 else '#53647c',2)
        for i,value in enumerate(self.level[t]):
            for k in range(41):
                col=FM if k<31 else GOLD if k<38 else PCM
                box(d,45+k*6,1036+i*18,4,9,col if k<round(value*41) else LINE)

    def frame(self,t):
        im=self.bg.copy();d=ImageDraw.Draw(im)
        i=max(i for i,(start,_) in enumerate(STAGES) if start<=t)
        a,label=STAGES[i];b=STAGES[i+1][0] if i<11 else N
        text(d,340,55,f'{i+1:02}',33,BLUE,'n')
        text(d,402,54,label,25,WHITE)
        for k in range(i+1):
            w=49 if k<i else max(2,round(49*(t-a+1)/(b-a)))
            box(d,740+k*53,50,w,7,BLUE if k<i else GOLD)
        hundredths=int(t/self.fps*100)
        text(d,1580,54,f'{hundredths//6000:02}:{hundredths//100%60:02}.{hundredths%100:02}',29,WHITE,'n','rm')
        text(d,1631,54,f'{t+1:04}',32,WHITE,'n')
        # Centre image comes directly from the video callback, never a reconstruction.
        game=Image.frombytes('RGB',(320,224),self.video[t].tobytes(),'raw','BGR;16')
        im.paste(game.resize((1280,896),0),(320,92))
        pal=RGB[self.states[t,65536:65664].view('<u2')]
        layers(im,self.planes[t],pal)
        for j,rgb in enumerate(pal.tolist()):
            box(d,1632+j%16*16+(j%16//4)*3,901+j//16*21,15,18,tuple(rgb))
        for j,(value,total) in enumerate(zip(self.stats[t,:3],(80,20,320))):
            y=769+31*j
            col=GOLD if value>=total*.85 else BLUE
            bar(d,1734,y-3,74,7,value/total,col)
            text(d,1897,y,f'{value}/{total}',17,col,'n','rm')
        self.osc(d,t)
        _,tag,words=next(r for r in reversed(CAPTIONS) if r[0]<=t)
        im.paste(caption(tag,words),(321,997))
        return im
if __name__=='__main__':
    ui=Screen()
    if len(sys.argv)>1:
        for n in map(int,sys.argv[1:]):ui.frame(n).save(CACHE/f'frame{n}.png')
    else:
        start=time.time()
        dest=Path('release/Riptide-Under-the-Hood.mp4')
        cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080',
             '-r',str(ui.fps),'-i','pipe:0','-i',str(CACHE/'master.wav'),'-map','0:v','-map','1:a',
             '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709',
             '-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','15','-threads','8',
             '-c:a','aac','-b:a','320k','-movflags','+faststart','-metadata','title=RIPTIDE | Under the Hood',str(dest)]
        encoder=sp.Popen(cmd,stdin=sp.PIPE)
        try:
            for t in range(N):
                encoder.stdin.write(ui.frame(t).tobytes())
                if t%600==0:print(t,round(time.time()-start,1),flush=True)
        finally:
            encoder.stdin.close()
            if encoder.wait():raise SystemExit('Encoding failed')
