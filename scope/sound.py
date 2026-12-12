"""Actual per-voice renders, plus pitch and patch labels from the score."""
from trace import np, N, CACHE
from compose import notes,psg,generate,KEY,FM,hits,START
from math import log2

def name(n):
    v=round(n)
    return ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'][v%12]+str(v//12-1)

def labels():
    stream,_=generate()
    high=[0]*5;freq=['']*5;gate=[False]*5
    active=list(START)
    programs=[{event[0]:event[5] for event in channel} for channel in notes]
    sq=['']*4
    triggers=[{t:k for t,k,_ in channel} for channel in psg]
    kit=['','KICK','SNARE','CLAP','TOM','RIM','VOICE','GHOST','ROCK']
    lanes=['',''];last=[-100]*2
    for t,events in enumerate(stream):
        for j in range(5):
            if t in programs[j]:active[j]=programs[j][t]
        for j in range(4):
            if t in triggers[j]:sq[j]=name(triggers[j][t]) if j!=3 else 'HAT'
        for bus,reg,v in events:
            c=bus*3+reg%4
            if bus==0 and reg==0x28:gate[KEY.index(v&7)]=v>7
            if bus<2 and 0xa4<=reg<=0xa6:high[c]=v
            if bus<2 and 0xa0<=reg<=0xa2:
                f=((high[c]&7)<<8|v)*FM/144/2**(21-(high[c]>>3))
                freq[c]=name(69+12*log2(f/440))
            if bus==2 and v&0x9f==0x9f:sq[(v>>5)&3]=''
        for j,h in enumerate(hits[t]):
            if h:lanes[j]=kit[h];last[j]=t
        yield ([a.upper() for a in active],[n if g else '' for n,g in zip(freq,gate)]+['']+sq,
               [(s,t-k) for s,k in zip(lanes,last)])

class Audio:
    def __init__(self):
        self.labels=list(labels())
        self.offsets=offsets=np.load(CACHE/'offsets.npy')
        self.signal=[]
        self.meters=np.empty((N,10),np.float32)
        for j in range(10):
            a=np.load(CACHE/f'lane{j}.npy')
            assert len(a)==offsets[-1]
            # Separate vertical scales make quiet PSG voices legible.
            a/=max(1,np.max(abs(a)))
            energy=np.sqrt(np.add.reduceat(a*a,offsets[:-1])/np.diff(offsets))
            energy/=max(0.0001,np.percentile(energy,99.5))
            for i in range(1,N):energy[i]=max(energy[i],energy[i-1]*.85)
            self.meters[:,j]=np.clip(energy,0,1)
            self.signal.append(np.pad(a,(6144,1024)))
    def scope(self,t,j,width):
        signal=self.signal[j]
        lo,hi=self.offsets[t:t+2]+6144
        # A short positive-slope trigger around the current audio callback.
        if j==5:
            # Peak envelope over trailing 115 ms makes drum transients visible.
            w=20*width
            view=signal[hi-w:hi].reshape(width,20)
            return view.min(axis=1),view.max(axis=1)
        center=(lo+hi)//2
        x=signal[lo:hi]
        crossing=np.flatnonzero((x[1:]>=0)&(x[:-1]<0))
        if len(crossing):center=lo+crossing[np.argmin(abs(crossing-(hi-lo)//2))]
        length=620 if j==1 else 384 if j<5 else 218
        start=center-length//2
        return np.interp(np.linspace(0,length-1,width),np.arange(length),signal[start:start+length])
