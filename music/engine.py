"""One NTSC frame per tick. Schedule patch changes between key-off and key-on."""
from math import sin,pi
from pathlib import Path
from voices import V,regs
ROOT=Path(__file__).resolve().parent
FM=53693175/7
PSG=53693175/15
N=5952
KEY=(0,1,2,4,5)
START='reed thumb pick clav gritPalm'.split()
PATCHES=[(0,0x22,0),(0,0x27,0)]+[(0,0x28,k) for k in KEY]+[(2,0,k) for k in (159,191,223,255)]
for c,name in enumerate(START):PATCHES.extend(regs(c,name))
PATCHES.extend([(0,0x2a,128),(1,0xb6,192),(0,0x2b,128)])
notes=[[] for _ in KEY]
psg=[[] for _ in range(4)]
cue=[[0]*4 for _ in range(N)]
hits=[[0]*2 for _ in range(N)]
for i,t in enumerate([0,480,960,1440,1920,2400,3120,3240,3840,4320,4680,5280]):
    for row in cue[t:]:row[0]=i

def mark(t,v=15,slot=3):
    for i in range(t,min(t+16,N)):
        cue[i][slot]=max(cue[i][slot],v-(i-t)*(1 if slot!=2 else 2))

def midi(s):
    if isinstance(s,(float,int)):return s
    return (int(s[-1])+1)*12+'C.D.EF.G.A.B'.index(s[0])+s.count('#')-s.count('b')
def hz(n):return 440*2**((midi(n)-69)/12)

def drum(t,h):
    num=' KSCTRVGJ'.index(h)
    lane=0 if h in 'KT' else 1
    if hits[t][lane]:lane^=1
    assert not hits[t][lane],(t,h,hits[t])
    hits[t][lane]=num
    if h=='K':mark(t,15,1)
    if h in 'SJCRG':mark(t,dict(S=15,J=15,C=13,R=9,G=6)[h],2)
    if h in 'CTV':mark(t,15,3)

def pitch(n,target,style,k,length,program):
    # Accelerate into bends, coast into a narrowing finger vibrato.
    # Legato runs keep the four operators gated across the string.
    # Changing only FNUM/BLOCK preserves oscillator phase and envelope.
    if isinstance(style,tuple):return style[k]
    p=n
    if program.startswith('grit') or program=='burn':p-=12
    if target!=n:
        x=min(1,max(0,(k-length*.24)/max(1,length*.34)))
        p+=(target-n)*x*x*(3-2*x)
    if style=='!' and k<4:p+=(-3.1,-1.1,-.4,-.1)[k]
    if style=='^':
        x=min(1,k/min(9,max(length*.4,2)))
        p-=2*(1-x)**2
        p+=.18*sin(x*pi)
    if style=='~':p-=min(19,19*(k/length)**2.5)
    if style=='%' and k<3:p+=(2.3,.4,.1)[k]
    if style=='x' and k<3:p+=(12,5,-1.5)[k]
    if style=='m' and k<2:p+=(.55,.10)[k]
    if style=='/' and k<5:p+=(-7,-4,-2,-.55,-.16)[k]
    if style=='-' and k>length*.55:p-=3*((k/length-.55)/.45)**2
    if program.startswith('grit') and k==0:p+=.20
    if k>7 and style not in ('~','m','x','-'):
        amp=.30 if style=='*' else .208 if program in ('amp','scream','fuzz','burn','warm','velvet','flame') else .105 if program in ('reed','horn','twin','choir') else 0
        p+=amp*min(1,(k-7)/9)*sin((k-7)*pi/5.2)
    return p

def generate(solo=None):
    stream=[[] for _ in range(N)]
    meters=[[0]*6 for _ in range(N)]
    def fm(t,c,r,v):stream[t].append((c//3,r+c%3,v))
    # A patch is loaded only on channels that go silent. At most 3 setup
    # writes per channel per frame, placed away from busy percussion hits.
    setup=[]
    for c,track in enumerate(notes):
        events=sorted(track)
        prev=None
        state={(b,r):v for b,r,v in regs(c,START[c])}
        last=-2
        for j,(t,end,n,target,style,name,level,tone) in enumerate(events+[(N,N,0,0,'',START[c],0,0)]):
            change=[]
            for b,r,v in regs(c,name,level,tone):
                if v!=state[b,r]:
                    change.append((b,r,v))
                    state[b,r]=v
            if change:setup.append((last+1,t,c,change))
            if t==N:break
            nt=events[j+1][0] if j+1<len(events) else N
            nx=events[j+1][5] if j+1<len(events) else START[c]
            end=min(end,nt-(9 if nx!=name else 2 if j+1<len(events) and events[j+1][6:]!=(level,tone) else 1))
            if style=='x':end=min(end,t+3)
            if style=='m':end=min(end,t+6)
            assert end>=t+2,(c,t,end,n,style,name,nt,nx)
            last=end
            gate=end-t
            for k in range(gate):
                a=pitch(n,target,style,k,gate,name)
                block=max(0,min(7,int(a//12)-1))
                fnum=round(hz(a)*144*2**(21-block)/FM)
                assert 0<fnum<2048,(n,a,fnum)
                word=block<<11 | fnum
                if word!=prev:
                    fm(t+k,c,0xa4,word>>8)
                    fm(t+k,c,0xa0,word&255)
                    prev=word
                if k==0 and (solo is None or c in solo):
                    stream[t].append((0,0x28,0xf0|KEY[c]))
            stream[end].append((0,0x28,KEY[c]))
            for a in range(nt-t):
                meters[t+a][c]=max(0,min(15,round(15-level*.5-min(7,a*.32)-max(0,a-gate+1)*2)))
    for c,events in enumerate(psg):
        vol=[15]*N
        for t,n,env in sorted(events):
            if not 0<=t<N:continue
            if c==3:stream[t].append((2,0,0xe0|n))
            else:
                period=round(PSG/(32*hz(n)))
                assert 0<period<1024,(c,t,n,period)
                stream[t].extend([(2,0,0x80|(c<<5)|(period&15)),(2,0,period>>4)])
            for i in range(t,min(N,t+48)):vol[i]=env[i-t] if i-t<len(env) else 15
        vol[-1]=15
        for t,v in enumerate(vol):
            if v!=vol[t-1]:
                stream[t].append((2,0,0x90|(c<<5)|(v if solo is None or 6+c in solo else 15)))
    for first,t,c,writes in sorted(setup,key=lambda z:z[1]):
        finish=min(t,N-1)
        start=max(0,first,finish-16)
        order=[k for k in range(start,finish+1) for _ in range(3)]
        assert len(order)>=len(writes),(first,t,c,len(writes))
        # Reserve the least crowded slots. Program data precedes note-on.
        slots=sorted(sorted(range(len(order)),key=lambda i:len(stream[order[i]])+i%3+(order[i]==t)*8)[:len(writes)])
        for i,w in reversed(list(zip(slots,writes))):
            stream[order[i]].insert(0,w)
    for t,lanes in enumerate(hits):
        level=max([0,15,15,14,13,11,13,7,15][v] for v in lanes)
        for u in range(t,min(N,t+15)):meters[u][5]=max(meters[u][5],level-(u-t))
    return stream,meters

def build(solo=None,dest=None):
    stream,meters=generate(solo)
    flat=lambda f: bytes(v for r in f for v in r)
    patch=flat(PATCHES)
    data=b''.join(bytes([len(f)])+flat(f) for f in stream)
    pos=0
    for f in stream:
        assert data[pos]==len(f)
        end=pos+1+data[pos]*3
        assert data[pos+1:end]==flat(f)
        assert all(p!=0 or r not in (0x2a,0x2b) for p,r,v in f)
        assert all(p!=1 or r%4!=2 for p,r,v in f)
        pos=end
    assert pos==len(data)
    assert max(map(len,stream))<=21
    assert all(0<=v<16 for m in meters+cue for v in m)
    assert all(0<=v<=8 for m in hits for v in m)
    def nums(b):return ','.join(map(str,b))
    def array(name,data):
        rows=''.join(nums(data[k:k+32])+',\n' for k in range(0,len(data),32))
        return f'static const unsigned char {name}[] = {{\n'+rows+'};\n'
    code='/* FINAL STAGE - generated by music/compose.py */\n#pragma once\n'
    code+=f'#define SCORE_FRAMES {N}\n#define BEAT_FRAMES {30}\n'
    code+=array('patches',patch)+array('score',data)
    for k,a in (('levels',meters),('cue',cue),('hits',hits if solo is None or 5 in solo else [[0,0]]*N)):
        code+=f'static const unsigned char {k}[SCORE_FRAMES][{len(a[0])}] = {{\n'
        code+=''.join('{'+nums(m)+'},\n' for m in a)+'};\n'
    (dest or ROOT/'score.h').write_text(code,encoding='ascii')
    print('bytes',len(patch),len(data),N*12,'writes/frame',sum(map(len,stream))/N,'peak',max(map(len,stream)))
