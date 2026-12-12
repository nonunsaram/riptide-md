"""Offline oscilloscope passes and video RAM trace from the pinned GX build."""
from pathlib import Path
import ctypes as c
import concurrent.futures as futures
import hashlib,json,os,subprocess as sp,sys,tempfile,wave
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path[:0]=[str(ROOT/x) for x in ('tools/pydeps','tools/emu','music','tools')]
import numpy as np
from capture import Core
from compose import generate,N,KEY
from drums import PAGES

CART=Path('release/FinalStage.bin')
CACHE=Path('build/scope')
# The state layout is specific to this build. Check VRAM and CRAM before use.
VRAM=74789
LENGTH=65536+128+4
FIRST=31
DIGEST='66be39aa10dbdac31e74f354494511912b2b4755ea6a7f7d4978d523f53dbc85'

def isolate(cart,lane):
    """Mute all but one voice. Keep register writes, Z80 hits and sample lengths."""
    events,_=generate()
    def payload(mute):
        v=bytearray()
        for frame in events:
            v.append(len(frame))
            for bus,reg,value in frame:
                if mute:
                    if bus==0 and reg==0x28 and (value&7) in KEY and KEY.index(value&7)!=lane:
                        value&=7
                    if bus==2 and (value&0x90)==0x90 and 6+((value>>5)&3)!=lane:
                        value|=15
                v.extend((bus,reg,value))
        return v
    score=payload(False)
    assert cart.count(score)==1
    result=cart.replace(score,payload(True))
    if lane!=5:
        kit=Path('build/drums.bin').read_bytes()
        assert result.count(kit)==1
        muted=bytearray(kit)
        for a,b in zip(PAGES[1:],PAGES[2:]):
            muted[256*a:256*b-1]=bytes(256*(b-a)-1)
        result=result.replace(kit,muted)
    checksum=int(np.frombuffer(result,dtype='>u2',offset=512).sum())&65535
    return result[:398]+checksum.to_bytes(2,'big')+result[400:]

def record(lane):
    original=lane<0
    ROM=CART.read_bytes()
    assert hashlib.sha256(ROM).hexdigest()==DIGEST
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        cart=CART
        if not original:
            cart=Path(tmp)/'solo.bin'
            cart.write_bytes(isolate(ROM,lane))
        core=Core('gx',cart,Path(tmp),True)
        offsets=[0]
        try:
            if original:
                state=c.create_string_buffer(core.dll.retro_serialize_size())
                vram=np.memmap(CACHE/'vram',np.uint8,'w+',shape=(N,LENGTH))
                images=np.memmap(CACHE/'video',np.uint16,'w+',shape=(N,224,320))
            for i in range(FIRST+N-1):
                core.frame=i+1
                t=i+1-FIRST
                if not t:core.audio.clear()
                core.dll.retro_run()
                if core.err:raise RuntimeError(core.err)
                if t<0:continue
                offsets.append(len(core.audio)//4)
                if original:
                    assert core.size==(320,224) and core.fmt==2
                    assert core.dll.retro_serialize(state,len(state))
                    buf=np.frombuffer(state,np.uint8,LENGTH,offset=VRAM)
                    if t==0:
                        assert buf[:49152].view('<u2').byteswap().tobytes()==Path('build/scenes.bin').read_bytes()[:49152]
                        assert np.array_equal(buf[65536:65664].view('<u2')[-16:-12],[0,64,201,347])
                    vram[t]=buf
                    images[t]=np.frombuffer(core.pixels,'<u2').reshape(224,320)
            if original:
                vram.flush();images.flush()
                with wave.open(str(CACHE/'master.wav'),'wb') as w:
                    w.setparams((2,2,round(core.av.rate),0,'NONE','NONE'))
                    w.writeframes(core.audio)
                (CACHE/'info.json').write_text(json.dumps(dict(sha256=DIGEST,core=core.name,refresh=core.av.fps,
                    rate=core.av.rate,frames=N,samples=offsets[-1],audio_sha256=hashlib.sha256(core.audio).hexdigest()),indent=2))
                np.save(CACHE/'offsets',offsets)
            else:
                assert np.array_equal(np.load(CACHE/'offsets.npy'),offsets)
                stereo=np.frombuffer(core.audio,'<i2').reshape(-1,2)
                mono=stereo.astype(np.float32).mean(axis=1)
                np.save(CACHE/f'lane{lane}',mono)
                print('lane',lane,'peak',abs(mono).max(),'rms',np.std(mono))
        finally:core.close()

def run(k):
    label='master' if k<0 else str(k)
    log=CACHE/f'trace-{label}.log'
    with log.open('wb') as file:
        res=sp.run([sys.executable,__file__,str(k)],stdout=file,stderr=sp.STDOUT)
    if res.returncode:raise SystemExit(log.read_text(errors='replace')[-1500:])
    print(label,log.read_text(errors='replace').strip().splitlines()[-1],flush=True)
if __name__=='__main__':
    CACHE.mkdir(parents=True,exist_ok=True)
    if len(sys.argv)==2:record(int(sys.argv[1]))
    else:
        run(-1)
        with futures.ThreadPoolExecutor(4) as pool:list(pool.map(run,range(10)))
