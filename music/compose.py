"""FINAL STAGE. An original score for five FM voices, PSG and Z80 DAC.
Hex sixteenth-note index, pitch, decimal duration. ^ bend, ! scoop, * shake,
x dead string, m palm mute, % thumb pop, ~ dive, : TL, > legato slide.
"""
from engine import *
from re import fullmatch

beats=[30]*8+[24]*10+[30]*11+[20]*14+[24]*17
starts=[0]
for i,q in enumerate(beats):
    starts.append(starts[-1]+q*(2 if i==36 else 4))
assert [starts[i] for i in [0,8,18,22,28,29,37,43,53,58,60]]==[0,960,1920,2400,3120,3240,3840,4320,5280,5760,N]
def at(b,p):
    # Funk sections lean on the back of the beat. The rock sections are straight.
    return starts[b]+round(p*beats[b]/4)+(int(p%2==1) if beats[b]==30 and b!=28 else 0)
def step(x):return int(x,16)
def play(b,c,prog,seq,lv=0,delay=0,transpose=0,tone=0):
    for tok in seq.split():
        m=fullmatch(r'([0-9a-f])([!*^%xm~/-]?)([A-G][#b]?\d)(?:>([A-G][#b]?\d))?(?:/([\d.]+))?(?::(-?\d+))?',tok)
        assert m,(b,tok)
        pos,s,n,t,d,l=m.groups()
        i=step(pos)
        start=at(b,i)+delay
        end=at(b,i+float(d or 1))+delay
        assert starts[b]<=start<starts[b+1]
        n=midi(n)+transpose
        t=midi(t)+transpose if t else n
        v=lv+int(l or 0)+{'m':2,'x':6,'%':-1}.get(s,0)
        timbre=tone+{'m':2,'x':-4,'%':-2}.get(s,0)
        notes[c].append((start,end,n,t,s,prog,v,timbre))
        if c==0 and v<3:mark(start,11)
def line(b,prog,rows,c=0,**kw):
    for j,seq in enumerate(rows):play(b+j,c,prog,seq,**kw)
def pair(b,progs,chart,lv=0,lag=1):
    # Pairs are independently voiced. Strings fret different inversions.
    x,y=progs.split()
    for entry in chart.split():
        pos,na,nb=entry.split(',')
        for c,n,v,d in ((2,na,x,0),(3,nb,y,lag)):
            if n!='.':play(b,c,v,pos[0]+n+pos[1:],lv,d)
def power(b,seq,lv=0):
    play(b,2,'gritL',seq,lv)
    play(b,3,'gritR',seq,lv+1,1)
def air(b,pos,ns,lv=10,gate=18):
    for j,n in enumerate(ns.split()):
        if n!='.':
            psg[j].append((at(b,step(pos))+j+1,midi(n),[min(14,lv+(i*4//gate)) for i in range(gate)]))
def echoes(b0,b1,lag,lv=0):
    for t,e,n,target,style,name,_,_ in notes[0]:
        if starts[b0]<=t<starts[b1] and e-t>6 and t+lag<starts[b1]-12:
            notes[4].append((t+lag,min(e+lag,starts[b1]-10),n,target,'','echo',lv,3))
def kit(b,kicks,other,hat='funk',crash=False):
    size=8 if b==36 else 16
    for p in range(0,size,4):mark(at(b,p),15 if p==0 else 8)
    for k in kicks:drum(at(b,step(k)),'K')
    for hit in other.split():
        for p in hit[1:]:
            t=at(b,step(p))
            if hit[0]=='G' and b!=28:t+=1
            drum(t,'J' if hit[0]=='S' and (8<=b<18 or 29<=b<=42 or 47<=b<=56) else hit[0])
    ticks={
      'funk':'012356789abdef','space':'0268ae','ride':'02468ace','rock':'0268ae',
      'open':'26ae','split':'023689abde','rush':'0123456789abcdef','break':'0256abd','cut':''}
    for k in ticks[hat]:
        p=step(k)
        if not p<size or (crash and p<3):continue
        if p%2:env=[7,9,11,13]
        elif p%4==0:env=[4,5,7,9,11,13] if hat!='ride' else [2,4,5,6,7,8,9,10,11,13]
        elif p==14 or hat in ('open','ride'):env=[2,3,4,5,6,7,8,9,10,12,13]
        else:env=[3,5,7,9,11,13]
        psg[3].append((at(b,p),4,env))
    if crash:psg[3].append((at(b,0),4,[1,2,3,4,4,5,5,6,7,7,8,8,9,9,10,11,11,12,12,13,13,14]))
def drums(b,rows):
    for j,args in enumerate(rows):kit(b+j,*args)

# 0:00 — a clipped D5 chord, then a pocket wide enough to hear the pickups.
# The hook lands on D, leaves a hole, and steps down C-A-F-E.
line(0,'reed',[
 '0D4/1.5 3!A4/2 5C5 6^D5/4 bC5 dA4/2',
 '1F4/2 3E4/5 aD4/2 eC4',
 '0!D4/2 3A4 5C5 6D5/3 aF5/2 dE5 e-D5/2',
 '1C#5/2 4A4/3 9G4 bE4',
])
line(4,'velvet',[
 '2/A4/3 5C5 6^D5/7 eD5>C5/3',
 '2A4/3 6F4>G4/4 bA4 d*F4/3',
 '0!G4/3 3Bb4 5A4 6C5>D5/5 cC5 eBb4',
 '0^A4/5 6G4 7F4 9E4/2 b~A3/3',
],tone=1)
line(0,'thumb',[
 '0D2/2 2xD2 3%D3 6A1/2 8D2 aC2 b%D3 eF2 fE2',
 '0D2/3 3%D3 5D2 6C3 7A2/2 aF2 bD2/2 eC2 fA1',
 '0Bb1/2 3%Bb2 5F2 6A2/2 9Bb1 bF2 cA2 eC2',
 '0A1/3 3E2 5xA1 6%A2/2 aG2 bE2 dA1 eC2 fC#2',
 '0D2/3 3D3 6A1 7C2 8D2 a%D3 dC2 fD2',
 '0F2/2 2xF2 3F3 5C3 7A1/2 aC2 b%F3 dF2/2',
 '0G1/3 3%G2 6D2/2 8Bb1 aA1 bG1/2 eF2',
 '0A1/2 2E2 3A2 6A1/2 8Bb1 9B1 aC2 bC#2'
],c=1)
chop='pick clav'
for b,s in enumerate([
 '2,F4,C5 7/2,E4,A4 a,F4,C5 f,E4,A4',
 '0/2,F4,C5 5,A4,E5 9,C4,F4 d/2,F4,A4',
 '1,D4,A4 4,F4,A4 8/2,C4,F4 b,D4,A4 e,D4,F4',
 '0/2,G3,C#4 3,Bb3,E4 7/2,G3,C#4 d,G3,C#4',
 '1,F4,A4 5,C4,E4 9,F4,C5 c/2,E4,A4',
 '0/2,A3,E4 3,A3,C4 6,C4,F4 a/2,C4,E4 e,A3,E4',
 '1,Bb3,F4 5,D4,A4 8/2,F4,Bb4 c,D4,A4',
 '0/2,G3,C#4 3,Bb3,E4 6,G3,C#4 b,G3,C#4'
]):pair(b,chop,s,1)
line(0,'gritPalm',[
 '0D2/2 8mD2 bD2/2',
 '0mD2 6C3/2 9A2 bF2/2 eC3/2',
 '0Bb2/3 6mF2 bBb2/2',
 '0A2/3 6mA2 9!E3 aD3 bC#3 dA2/2',
 '0D2/2 6D2/2 aC3 cA2/2',
 '0F2/2 7A2/2 bF2/3',
 '0G2/2 3mG2 6Bb2/2 bG2/2',
 '0A2/3 6A2/2 8Bb2 9B2 aC3 bC#3'
],c=4,lv=2)
for b,ns in enumerate(['F4 A4 C5','E4 F4 A4','F4 A4 D5','G4 Bb4 C#5','C4 E4 A4','F4 A4 C5','F4 A4 Bb4','E4 G4 C#5']):
    air(b,'6' if b in (0,3,4,6) else '0',ns,11,14)
drums(0,[
 ('0368b','S4c G7','funk',True),('057ab','S4c R3 Ge'),
 ('0369e','S4c G7','split'),('036ad','S4c G5 Tef','break'),
 ('0368d','S4c Cc G7','funk',True),('037ab','S4c G6 Re'),
 ('0368b','S4c C4 R2 Gd','split'),('0368ab','S4b G7 Tde Sf','cut')
])

# 0:16 — a two-bar answer on both rhythm guitars, then eight bars of melody.
line(8,'growl',['0D3/3 6D3/2 bF3 dE3/2','0D3/2 3F3 6G3/2 8Ab3 aA3/2'])
for b,s in enumerate(['0D2/3 3mD2 5mD2 6D2/3 aC3 bF2/2 dE2/2','0D2/2 3F2/2 6G2 7mG2 8Ab2/2 aA2/3']):power(b+8,s)
line(8,'steel',['0D2/3 3D2 5D2 6D2/3 aC2 bF2/2 dE2/2','0D2/2 3F2/2 6G1 7G1 8Ab1/2 aA1/3 dE2 eG2 fA2'],c=1)
play(8,4,'horn','3D4 5F4 6A4/2 aC5 bA4/2')
play(9,4,'horn','0D4/2 3F4/2 6G4/2 8Ab4/2 aA4/2')
# This time D sustains over Bb major. No trigger on the first beat of the answer.
line(10,'scream',[
 '0!A4/3 3C5/2 5^D5/8 eC5/2',
 '1A4/3 5F4 6*E4/6 dF4 eG4/2',
 '0A4>D5/6 7C5 9A4/3 cF4/2 eD4/2',
 '0!E4/4 5F4 6G4>A4/5 cG4 eE4',
 '0!A4/3 3C5/2 5^D5/6 bF5/2 dE5/3',
 '0D5/5 6Bb4/3 9A4 b*G4/4',
 '0F4/3 3G4 5A4/4 aBb4 bA4 cG4/2 eF4',
 '0*E4/6 7F4 8E4 9C#4 a~A3/4'
])
rock=[
 ('Bb1','F2','A2','D4 F4 A4','0Bb2/6 7mBb2 8Bb2/3 bF2/2 eBb2/2','0F4/6 7D4/4 cA3/4'),
 ('C2','G2','Bb2','G4 C5 E5','0C3/4 5mC3 6C3/5 bG2/2 eC3','0G4/4 5E4/5 bC4/4'),
 ('D2','A1','C3','F4 A4 D5','0D2/5 6mD2 8D2/4 dF2/2','0F4/5 6A4/3 aC5/3 eA4/2'),
 ('F2','C2','E2','F4 A4 C5','0F2/4 5mF2 6F2/2 8C3/6','0A3/5 6C4/2 8E4/6'),
 ('G1','D2','F2','Bb3 D4 F4','0G2/6 7mG2 8G2/3 bD3/2 eG2/2','0Bb3/6 7D4/4 cF4/4'),
 ('Bb1','F2','A2','F4 A4 D5','0Bb2/4 5mBb2 6Bb2/5 cF2/2 eBb2','0D4/4 5F4/5 bA4/4'),
 ('E2','Bb1','D2','G4 Bb4 D5','0E2/5 6mE2 8G2/4 dBb2/2','0G3/5 6Bb3/3 aD4/3 eE4/2'),
 ('A1','E2','G2','E4 G4 C#5','0A2/5 6mA2 8A2/3 bA2/2','0C#4/5 6E4/2 8G4/3 bC#4/2')]
for j,(r,f,h,chord,g,voice) in enumerate(rock):
    b=10+j
    power(b,g,3)
    play(b,4,'choir',voice,3)
    if j==3:s='0F2/4 4F2 6F2/2 8C2/4 cG2 eE2/2'
    elif j==7:s='0A1/4 4E2 6A1/2 8A1 aA1 bA2/2'
    else:s=f'0{r}/3 3{r} 4{f}/2 6{r}/2 8{r}/3 b{f} c{h}/2 e{f}/2'
    play(b,1,'steel',s)
    air(b,'0',chord,10,30)
    air(b,'8',chord,11,22)
drums(8,[
 ('036abd','S4c V0 G9','rock',True),('0368a','S4c Ga Tde Sf','rock'),
 ('068b','S4c Cc G7','ride',True),('0378be','S4c G6','rock'),
 ('068ad','S4c G3','ride'),('0368e','S4c Ra Ted','rock'),
 ('0468b','S4c G7','ride',True),('0378bc','S4c G6 Re','rock'),
 ('068ad','S4c Cc G3','ride'),('068ab','S4c G7 Sd Te Vf','break')])

# 0:32 — the band leaves a full beat to the thumb pop. Muted wah answers
# three dislocated horn punches. The last chord is C7(b9), opening onto Fm.
line(18,'thumb',[
 '0/D2/2 2xD2 3%D3/2 6C3 7A2 8D2/2 bF2 cG2 dAb2 e%A2/2',
 '0D2/2 3F2 4G2 5A2 6%C3/2 9D2 bA1 dC2 fC#2',
 '0D2/2 3%D3 5%C3 6A2/2 8G1 b%G2 dD2 eF2',
 '0C2/3 3%G2 6Bb1 7B1 8C2/2 aE2 bG2'
],c=1)
line(18,'horn',[
 '6D4 8!F4/2 eA3/2',
 '1!F4 3E4/3 aD4/3 eA3',
 '0D4 3D4 6F4/2 9!G4/3 dBb4/2',
 '0*G4/5 6E4 8!Db4/3'
])
line(18,'wha',[
 '5A4 6F4 9D4 bC4 dD4',
 '0D4 2D4 6A3 7C4 8D4 9F4 dD4 fC4',
 '1C4 2D4 5C4 8G3 cF4 eG4',
 '1C4 3E4 5G4 8Bb4 b-G4/2'
],c=4,lv=2)
for j,ch in enumerate([
 '6,F3,C4 8/2,A3,D4 e/2,C4,F4',
 '1,D4,A4 3/3,C4,G4 a/3,A3,F4 e,C4,F4',
 '0,F3,C4 3,F3,C4 6/2,A3,D4 9/3,Bb3,F4 d/2,D4,G4',
 '0/4,Bb3,E4 6,G3,Db4 8/3,Bb3,E4'
]):pair(j+18,'lowL lowR',ch)
drums(18,[
 ('0368e','S4c G9 V6','break'),('0369b','S4c G7 R2 Cf','funk'),
 ('03689d','S4c C4 G7 Re','split'),('0368b','S4b G7 Tcde','break')
])
# 0:40 — move the hook to F minor. An electric piano echoes on the right.
# A sustained left-hand voice holds Ab, then climbs A–Bb–C# under the response.
line(22,'tine',[
 '1C5/3 4Eb5/2 6F5/5 cEb5 eC5/2',
 '1Ab4/3 5G4/4 bF4/4',
 '0F4/3 3Ab4 5C5 6Db5/5 cC5/2 eBb4',
 '0G4/4 5F4 6Eb4/4 bF4 dG4/2'])
echoes(22,26,22,1)
line(22,'rubber',[
 '0F1/4 6C2/2 9F2/3 eEb2/2',
 '0Db2/4 5Ab1 7C2/2 9Db2/3 dF2 eC2',
 '0Bb1/3 3F2/2 6Ab2/2 9Bb1 bF2/2 eDb2',
 '0C2/3 3G2 5Bb2 6C3/2 8C2/2 bEb2/2 eC2',
 '0E2/3 3Bb1 6D2/2 8E2/2 bG2/2 dF2 fE2',
 '0A1/4 5E2 6G2/2 8A1/2 bBb1 dC2 eC#2',
 '0A1/2 2A2/2 4A1/2 6A2/2 8A1 aA1 cA2'
],c=1)
for j,(pad,airnotes) in enumerate([
 ('0/9,Ab3,Eb4 b/4,G3,C4','C4 G4 Eb5'),
 ('0/6,F3,C4 7/7,Ab3,Eb4','Ab3 Eb4 F4'),
 ('0/5,Db4,F4 6/5,Ab3,C4 c/3,F3,Db4','F4 Ab4 C5'),
 ('0/5,Bb3,Eb4 6/4,G3,D4 b/4,Eb4,G4','G4 Bb4 D5'),
 ('0/6,Bb3,D4 7/4,G3,Bb3 c/3,Bb3,E4','G4 Bb4 D5'),
 ('0/4,G3,D4 5/2,G3,C#4 8/3,Bb3,E4 c/2,G3,C#4','E4 G4 C#5')
]):
    pair(22+j,'washL washR',pad)
    air(22+j,'0',airnotes,11,36)
    air(22+j,'8',airnotes,12,30)
play(26,0,'glass','0G4/2 3Bb4/2 6D5/3 aG5/2 dE5/2')
play(27,0,'glass','0D5/4 5C#5/2 8A4/2 aBb4 bC#5 dE5')
play(26,4,'choir','0E4/7 8F4/4 cG4/3',2)
play(27,4,'choir','0A4/5 6Bb4/3 aA4/2 cG4/2',1)
drums(22,[
 ('069','S4c R2 G7','open'),('057a','S4c R6 Ge','space'),
 ('0369b','S4c G7 Rf','split'),('0368b','S4c G5 R9 Gd Te','funk'),
 ('0368bd','S4c G2 G7 Ga Re','funk'),('0468bc','S4c G3 G6 G9 Gb Tde Sf','rush')
])
# 0:52 — 6 triplet pulses, directly reinterpreted as 180 BPM quarters.
for i,(n,m) in enumerate(zip(['A3','C#4','E4','G4','Bb4','C#5','E5','G5','Bb5','A5'],
                              ['E3','G3','A3','C#4','E4','G4','A4','C#5','E5','C#5'])):
    t=3120+i*10
    for c,name,pitch_,lv in ((0,'amp',n,1),(4,'twin',m,2)):
        v=midi(pitch_)
        notes[c].append((t,t+9,v,v,'',name,lv,1))
    if i%2==0:
        drum(t,'K')
        mark(t)
    drum(t,'S' if i>=6 else 'G')
for c,prog,n in [(2,'lowL','G3'),(3,'lowR','C#4')]:
    play(28,c,prog,'0'+n+'/4 5'+n+'/3 8'+n+'/2 b'+n+'/2')
psg[3].append((3120,4,[12,11,11,10,10,9,9,8,8,7,7,6,5,5,4,4,4,3,3,3,3,4,5,6,7,8,10,12]))

# 0:54 — drop-D. The bass occasionally anticipates the next guitar chord.
# A two-beat turnaround places the high bend directly on the eruption.
drive=[
 ('0D2/4 4mD2 6mD2 8D2/3 bF2/2 eEb2/2','0D2/4 4D2 6D2 8D2/3 bF2/2 dD2 eEb2/2'),
 ('0D2/3 3mD2 5mD2 6Eb2/2 8D2/2 aC3/2 dG2/2','0D2/3 3D2 5D2 6Eb2/2 8D2/2 aC2/2 cBb1 dG1/2'),
 ('0D2/4 4mD2 6mD2 8D2/3 bAb2/2 dG2/2','0D2/4 4D2 6D2 8D2/2 aF2 bAb1/2 dG1/2'),
 ('0F2/3 3G2/3 6Ab2/2 8A2/4 dC3/2','0F2/3 3G1/3 6Ab1/2 8A1/3 bE2 cF2 dC2 eC#2'),
 ('0D2/3 3mD2 5mD2 6D3/3 9C3/2 bBb2/2 eA2/2','0D2/3 3D2 5D2 6D2/3 9C2/2 bBb1/2 eA1/2'),
 ('0G2/4 4mD2 6mD2 8Bb2/2 aA2/2 cG2/2 eF2/2','0G1/4 4D2 6D2 8Bb1/2 aA1/2 cG1/2 eF2/2'),
 ('0Eb2/6 6mEb2 8Eb2/3 bF2/3','0Eb2/3 3Eb2 4Bb1/2 6Eb2/2 8Eb2/3 bF2/2 dG2 eAb2'),
 ('0A2/3 3A2/2','0A1/3 3A1/2'),
 ('0D2/5 6mD2 8D2/2 aC3/2 dD2/3','0D2/3 3D2 4A1 6D2/2 8D2/2 aC2/2 cC#2 dD2/3'),
 ('0Bb2/5 6mF2 8Bb2/3 bA2/2 dF2/2','0Bb1/4 4F2/2 6Bb1/2 8Bb1/3 bA1/2 dF2/2'),
 ('0G2/3 3mG2 5mG2 6Bb2/2 8C3/4 dG2/2','0G1/3 3G1 5G1 6Bb1/2 8C2/4 cG2/2 eC2/2'),
 ('0F2/4 4mF2 6mF2 8A2/4 cA2/3','0F2/4 4F2 6F2 8A1/4 cE2 dG2 eA2/2'),
 ('0Bb2/4 5mBb2 6Bb2/2 8G2/4 cD3/3','0Bb1/3 3Bb1 4F2 6Bb1/2 8G1/3 bG1 cD2/2 eG1'),
 ('0A2/4 4mA2 6mA2 8A2/2 aBb2 bA2/2','0A1/4 4E2 6A1 8A1/2 aBb1 bA1/2')]
for j,(s,bass) in enumerate(drive):
    power(29+j,s,1 if j<8 else 6)
    play(29+j,1,'steel',bass)
line(29,'growl',[
 '0D3/3 8D3/2 bF3/2 eEb3/2',
 '0D3/2 6Eb3/2 8D3/2 aC3/2 dG2/2',
 '0D3/3 8D3/2 bAb3/2 dG3/2',
 '0F3/3 3G3/3 6Ab3/2 8-A3/5'])
line(29,'horn',[
 '0!D4/3 bF4/2 eEb4/2','0D4/2 6A3/2 aC4/2 dG3/2',
 '0D4/3 bAb4/2 dG4/2','0F4/3 3G4/3 6Ab4/2 8A4/4'
],c=4,lv=3)
line(33,'amp',[
 '0!A3/3 3C4/2 5^D4/5 bF4/2 eA4/2',
 '0*G4/5 6F4/2 8D4/2 aC4/2 cBb3/2 eA3/2',
 '0/G4/5 6Bb4/2 8*Eb5/5 dD5/2',
 '0C#5/3 3~A4/3'],lv=1)
line(33,'choir',[
 '0D4/5 6F4/3 9E4/2 bD4/2 eC4/2',
 '0Bb3/5 6A3/2 8G3/4 cBb3/3','0G3/6 8G4/6','0E4/4'
],c=4,lv=3)
# 1:04 - FIRE. One beat is twenty ticks. Pick each first note, then
# hammer, pull or sweep the remaining frets under one held gate. Six
# notes per beat are 18/s, eight are 24/s at the nominal frame rate.
# A string crossing is given a clean release one tick before reattack.
def run(beat,pitches,c=0):
    keys=list(map(midi,pitches.split()))
    assert len(keys) in (4,6,8)
    t=starts[37]+20*beat
    waypoints=[round(20*j/len(keys)) for j in range(len(keys)+1)]
    path=[]
    for j,p in enumerate(keys):
        path.extend([p]*(waypoints[j+1]-waypoints[j]))
    notes[c].append((t,t+20,keys[0],keys[-1],tuple(path),'flame' if c==0 else 'duel',0,0))
    if not c:mark(t,13)
# D minor. The original two-semitone bend is the tuning fork for the
# rising 6s. The next beat answers in contrary motion against the low C.
play(37,0,'flame','0^D5/4')
play(37,4,'duel','0^A4/4 4F4/4 8G4/4 cA4/4')
run(1,'A4 Bb4 C#5 D5 E5 F5')
run(2,'G5 F5 E5 D5 C5 A4')
run(3,'A3 D4 F4 A4 D5 F5')
# Bb major to a C# diminished seventh across the A in the bass.
play(38,0,'flame','0*Bb5/4')
play(38,4,'duel','0*D5/4 4Bb4/4 8D5/4 cE5/4')
run(5,'A5 F5 D5 Bb4 A4 F4')
run(6,'D4 F4 Bb4 D5 F5 D5 F5 Bb5')
run(7,'C#6 Bb5 G5 E5 C#5 Bb4 G4 E4')
# G minor / C7. Split the line into staggered thirds, then widen.
run(8,'D4 G4 Bb4 D5 G5 Bb5')
run(9,'A5 G5 F5 D5 Bb4 G4')
run(10,'E4 G4 Bb4 C5 E5 G5')
run(11,'A5 G5 E5 C5 Bb4 G4')
play(39,4,'duel','0G3/4 4Bb3/4')
run(10,'C4 E4 G4 Bb4 C5 E5',4)
run(11,'F5 E5 C5 A4 G4 E4',4)
# F major / A7b9. A lyrical peak, followed by two wide sweeps.
play(40,0,'flame','0^A5/4')
play(40,4,'duel','0^F5/4 4A4/4 8E4/4 cG4/4')
run(13,'G5 F5 E5 C5 A4 F4')
run(14,'E4 G4 Bb4 C#5 E5 G5 Bb5 C#6')
run(15,'E6 C#6 Bb5 G5 E5 C#5 Bb4 A4')
# Bb / Gm / Dm. The harmony tracks the first ascent in sixths before
# pulling back into a counter-riff under the high-register pedal tone.
run(16,'Bb3 D4 F4 Bb4 D5 F5')
run(16,'D3 F3 Bb3 D4 F4 Bb4',4)
run(17,'Bb5 F5 D5 Bb4 D5 F5')
run(18,'G5 D5 Bb4 G4 Bb4 D5')
run(19,'A5 F5 A5 E5 A5 D5 A5 C#5')
# Last sixteenth is picked from D minor into the dominant seventh.
play(41,4,'duel','4D5/4 8Bb4/4 cF5/4')
# A7: the last C#-E-G-Bb climb spills down through the augmented
# second. Land on a held fifth, leaving space for the piano's D.
run(20,'C#4 E4 G4 Bb4 C#5 E5 G5 Bb5')
run(21,'C#6 Bb5 A5 G5 F5 E5')
play(42,4,'duel','0E4/4 4A4/4 8^E5/6')
play(42,0,'flame','8^A5/6')
for j,ns in enumerate(['F4 A4 D5','F4 Bb4 D5','Bb3 D4 G4','A3 C4 F4','Bb3 F4 D5','G3 E4 C#5']):air(37+j,'0',ns,11,27)
drums(29,[
 ('0468be','J4c V0','rock',True),('03568ad','J4c G9','ride'),
 ('0468bd','J4c V8','rock'),('0368d','J4c Gb Tef','rock'),
 ('03569be','J4c Cc','ride',True),('0468ace','J4c G3','rock'),
 ('0368b','J4c G9 Gd Te Jf','ride'),('03','J03 T5','cut'),
 ('0368ad','J4c Cc','ride',True),('02468bd','J4c G7','rock'),
 ('03568cde','J4c Ga','ride'),('0468ace','J4c Tbf','rock'),
 ('035689ac','J4c G7','ride'),('0468ab','J4b Jd Tef','break')])


# 1:12 — cut the amps. The piano picks the hook apart in groups of three.
# The last beat anticipates the orbit cut by exactly a quarter note.
line(43,'glass',[
 '0D5/3 6A4/2 9C5/2 cD5/3',
 '2C5/2 5A4/2 8F4/2 bE4/2 eD4/2',
 '1G4/2 4A4/2 7C5/2 aE5/2 dD5/3',
 '0C#5/4 5A4/2 8G4/2'
])
echoes(43,47,12,0)
line(43,'thumb',[
 '0D2/3 6D2 7xD2 9%D3 bA1/2 eD2',
 '0Bb1/3 3F2 5A2/2 8Bb1 b%Bb2 dA2 eF2',
 '0C2/3 3%C3 5G2 7A2/2 aC2 cG2 d%C3 fG2',
 '0A1/3 3E2 5G2/2 8A1/2 aA2 cA1/3'
],c=1)
for j,p in enumerate([
 '0/3,F3,C4 9/2,A3,E4 c/2,F3,C4',
 '2/2,D4,A4 8/2,F3,C4 b/2,D4,A4',
 '1/2,E4,A4 7/2,G3,E4 a/2,C4,G4 d/2,E4,A4',
 '0/4,G3,D4 5/2,E3,C#4 8/2,Bb3,E4'
]):pair(43+j,'washL washR',p)
for j,ch in enumerate(['A3 E4 F4','F4 A4 C5','E4 G4 A4','G4 Bb4 C#5']):
    air(43+j,'0',ch,11,24)
    air(43+j,'8',ch,11,18)
psg[3].append((starts[47]-55,4,[min(14,14-i//4) for i in range(28)]))
drums(43,[
 ('069','R3 Cc','cut'),('038b','C4c R6 Gd','open'),
 ('037ad','S4c Re G6','split'),('0358c','S4 T89a Vc','break')])
# 1:18 — a consonant, open-voiced answer. The top line waits across the cut.
play(46,0,'choir','c!A4/3 fC5',-2)
line(47,'choir',[
 '0*D5/9 bC5/2 eA4/2',
 '1F4/3 4E4/6 bC4 dG4/2',
 '0!A4/3 3C5/2 5D5>F5/6 bE5 dD5/3',
 '0*C5/6 7A4/3 bG4 dF4/2',
 '0!Bb4/5 6A4 7G4 8D4/3 bF4 dG4/2',
 '0*E4/6 6F4/2 8G4/2 aA4/3'
],lv=-2)
line(47,'steel',[
 '0Bb1/3 3F2 4Bb1/2 6Bb2/2 8Bb1/3 bF2 dA2/2',
 '0C2/4 4G2/2 6C2/2 8C2/3 bG2 cE2/2 eC2/2',
 '0D2/3 3A1 4D2/2 6C3/2 8D2/3 bA2 cF2/2 eE2/2',
 '0A1/3 3A1 4C2 6F2/2 8A1/4 cC2/2 eA1/2',
 '0G1/3 3D2 4G1/2 6G2/2 8Bb1/3 bF2 cD2/2 eG1/2',
 '0A1/3 3E2 4A1/2 6G2/2 8A1/2 aA1 bBb1 cA1/2'
],c=1)
for j,(ch,seq,pad) in enumerate([
 ('0/5,F4,A4 6/4,D4,F4 b/4,A3,D4','0Bb2/5 6mF2 8Bb2/3 bF2/2 eBb2','D4 F4 A4'),
 ('0/5,G3,C4 6/4,C4,G4 b/4,E4,A4','0C3/6 8C3/3 bG2/2 eC3','E4 G4 C5'),
 ('0/5,F4,A4 6/5,D4,A4 b/4,A3,F4','0D2/5 6mD2 8D2/4 dF2/2','A3 E4 F4'),
 ('0/6,F4,A4 7/4,C4,F4 c/3,A3,C4','0F2/6 8F2/3 cC3/3','C4 F4 A4'),
 ('0/6,Bb3,D4 6/2,D4,F4 8/6,F4,A4','0G2/4 5mG2 6D3/2 8Bb2/5 dG2/2','D4 F4 Bb4'),
 ('0/5,G3,D4 6/3,C#4,G4 a/3,G3,C#4','0A2/5 6A2/3 aA2/3','G3 E4 Bb4')
]):
    pair(47+j,'lowL lowR',ch,3)
    play(47+j,4,'grit',seq,5)
    air(47+j,'0',pad,10,35)
    air(47+j,'8',pad,11,22)
drums(47,[
 ('0468be','S4c Cc G7','ride',True),('0468bce','S4c R2','ride'),
 ('0368bc','S4c C4 G7','ride'),('0468ac','S4c Ge','rock'),
 ('0468bc','S4c G3','ride'),('0368ac','S4c G7 G9 Sb Tde Jf','split')])
# 1:28 — a last answer in harmony. Cadence on D minor, one bar of pickup.
line(53,'scream',[
 '0!A4/3 3C5/2 5^D5/7 cF5/2 eE5/2',
 '0D5>C5/6 7A4/3 aG4/2 cE4/2 eG4/2',
 '0/A4/3 3C5 4D5/2 6F5>A5/6 cG5/2 eF5/2',
 '0*D5/8 9F5 aE5 bD5 cC5/2 eA4/2'
])
line(53,'twin',[
 '0F4/3 3A4/2 5^Bb4/7 cD5/2 eC5/2',
 '0Bb4>G4/6 7E4/3 aE4/2 cC4/2 eE4/2',
 '0!F4/3 3A4 4F4/2 6A4>F5/6 cE5/2 eD5/2',
 '0*A4/8 9D5 aC5 bBb4 cA4/2 eF4/2'
],c=4,delay=1,lv=-1)
line(53,'steel',[
 '0Bb1/3 3Bb1 4F2/2 6Bb1/2 8Bb2/3 bA2 cF2/2 eBb1/2',
 '0C2/3 3G2 4C2 6C3/2 8C2/3 bG2 cE2 dC2 eC#2/2',
 '0D2/3 3A1 4D2/2 6F2/2 8A1/3 bA1 cC2/2 eC#2/2',
 '0D2/6 6D2/2 8G1/3 bD2 cBb1/2 eC2/2',
 ],c=1)
play(57,1,'thumb','0A1/3 3A1 6A2/2 8A1/2 cA1 dB1 eC2 fC#2')
for j,(chord,seq) in enumerate([
 ('D4 F4 A4','0Bb2/6 7mBb2 8Bb2/4 cF2/3'),
 ('E4 G4 C5','0C3/5 6mC3 8C3/3 bG2/2 eC3/2'),
 ('F4 A4 D5','0D2/5 6F2/2 8A2/5 eA2/2'),
 ('F4 A4 D5','0D2/7 8G2/3 bD3 cBb2/2 eC3/2'),
 ('G4 Bb4 C#5','0A2/3 3mA2 6A2/2 8A2/2')
]):
    power(53+j,seq,3)
    air(53+j,'0',chord,10,36 if j<4 else 17)
play(57,0,'horn','0C#5/3 3A4 6G4/2 8-E4/2')
play(57,4,'growl','0A3/3 3E3 6C#3/2 8-A2/2',2)
drums(53,[
 ('0368be','S4c Cc G7','ride',True),('0368be','S4c G9','rock'),
 ('0368be','S4c Cc G7','ride'),('068bce','S4c G9 Re','ride',True),
 ('0368','S48 G5 Tb Sd Ge','cut')])
# 1:36 - two-bar listening cadence on the main cartridge.
play(58,1,'thumb','0D2/7 8D2/4')
play(58,2,'gritL','0D2/7 8D2/4',2)
play(58,3,'gritR','0D2/6',2,1)
play(58,0,'scream','0!A4/3 3C5/2 5^D5/11',0,tone=1)
play(58,4,'choir','0F4/7 8A4/4',2)
air(58,'0','F4 A4 C5',10,33)
kit(58,'08','J8','cut',True)
play(58,3,'echo','8A4/3 bC5/2 dD5/6',0)
play(59,2,'washL','1A4/3 4C5/2 6D5/5',16)
play(59,3,'echo','bD5/2',10)

if __name__=='__main__':build()
