"""Riptide drum machine. Two Z80 voices, no bank switching or 68k ROM reads."""
import math,sys,os,wave
from pathlib import Path
import numpy as np
PAGES=[0,1,6,11,14,17,18,23,25,31]
FS=10500
def driver():
    # Tiny self-contained assembler. Instructions use no implicit stack or interrupts.
    buf=bytearray()
    def op(s):buf.extend(bytes.fromhex(s))
    op('f3 21 ff 00 11 ff 00')    # DI; LD HL,$00ff; LD DE,$00ff (silent)
    loop=len(buf)
    op('3a f0 00 b7 28 07')       # LD A,($f0); OR A; JR Z,unchanged0
    op('67 2e 00 af 32 f0 00')    # LD H,A; LD L,0; XOR A; LD ($f0),A
    op('3a f1 00 b7 28 07')
    op('57 1e 00 af 32 f1 00')    # second lane, DE
    op('7e fe 80 28 04 23 4f 18 05 0e 00 01 00 00') # C=(HL++), hold pointer at sentinel
    op('1a fe 80 28 04 13 00 18 04 af 32 f2 00') # A=(DE++), likewise
    op('81 4f 06 1f 0a 32 01 40') # ADD A,C; LD C,A; LD B,31; LD A,(BC); LD ($4001),A
    op('06 0b 10 fe')             # LD B,11; DJNZ $
    op('c3');buf+=loop.to_bytes(2,'little')
    assert len(buf)<240
    return buf.ljust(255,b'\0')+bytes([128])
def kit():
    rng=np.random.default_rng(808)
    t=np.arange(1600)/FS
    def osc(hz,sweep,decay):
        return np.sin(2*np.pi*(t*hz+sweep*decay*(1-np.exp(-t/decay))))
    n=rng.normal(0,1,len(t))
    h=n-np.roll(n,1)*.88
    def ex(d):return np.exp(-t/d)
    kick=np.tanh((1.64*osc(52,146,.014)+.30*osc(104,330,.007)*ex(.022))*ex(.045)+.48*h*ex(.002))
    snap=(.72*osc(184,165,.004)*ex(.030)+.32*osc(322,130,.002)*ex(.027))
    snare=np.tanh(1.35*snap+(.64*h+.32*n)*ex(.056)+.14*n*(t<.086))
    clap=np.zeros_like(t)
    for d in (0,.009,.016,.026):
        clap+=h*np.exp(-abs(t-d)/.003)
    clap=np.tanh(clap+.54*n*ex(.048))
    tom=np.tanh(1.2*osc(97,92,.021)*ex(.048)+.27*osc(157,110,.009)*ex(.029)+.24*h*ex(.004))
    rim=(osc(512,430,.002)+.65*osc(1671,-40,.003)+.31*n)*ex(.009)
    # short voiced "uh" accent, source-filter formant synthesis
    phi=2*np.pi*(134*t+.96*np.sin(23*t))
    uh=sum(np.sin(k*phi)*sum(a*np.exp(-((k*145-f)/w)**2) for f,w,a in [(640,105,1),(1170,125,.7),(2580,180,.4)]) for k in range(1,25))
    uh=np.tanh(uh*1.5)*np.minimum(1,t/.009)*ex(.08)
    # A deeper head, early reflections at 17/29 ms and a hard gated room.
    crush=1.22*osc(164,150,.006)*ex(.049)+.5*osc(291,80,.005)*ex(.042)
    wire=(n+.7*np.roll(n,1)-.31*np.roll(n,3))*.55*ex(.06)+.21*h*ex(.04)
    room=wire+.44*np.roll(wire,178)+.29*np.roll(wire,305)
    rock=np.tanh(1.34*(crush+room+.11*n)*(t<.126))
    res=[np.zeros(1,dtype='int8')]
    for i,(sound,volume) in enumerate(zip([kick,snare,clap,tom,rim,uh,snare,rock],[64,60,47,55,45,43,24,63]),1):
        l=(PAGES[i+1]-PAGES[i])*256-1
        v=sound[:l].copy()
        v-=v.mean();v[-136:]*=np.linspace(1,0,136)
        v=np.rint(volume*v/max(abs(v))).astype('int8')
        res.append(v)
    return res
def lut():
    # Signed sum (-128..127) to biased 8-bit DAC, gentle saturation.
    return np.rint(128+125*np.tanh(np.arange(256).astype('int8').astype(float)/40)).astype('uint8')
def build():
    bank=bytearray(driver())
    for i,s in enumerate(kit()[1:],1):
        assert len(bank)==PAGES[i]*256
        bank+=s.tobytes()+bytes([128])
    bank+=lut().tobytes()
    assert len(bank)==8192
    Path('build/drums.bin').write_bytes(bank)
if __name__=='__main__':build()
