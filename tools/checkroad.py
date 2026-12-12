"""Replay the cartridge with the flyers hidden, compare each road pixel at native resolution."""
from pathlib import Path
import os,sys,tempfile
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path[:0]=[str(ROOT/'tools/emu'),str(ROOT/'tools/pydeps'),str(ROOT/'art')]
import numpy as np
from capture import Core,KEYS
from flight import pal
import road

def rgb565(palette):
    return np.array([((r*4+r//4)<<11)|((g*8+g//2)<<5)|(b*4+b//4)
                     for r,g,b in palette],dtype=np.uint16)

@lru_cache(None)
def marker(k,size):
    return np.array((road.pillar if k=='p' else road.flower)(size))

def check():
    base=np.array(road.ground())
    indices=np.arange(320)+96
    props=rgb565(pal)
    samples=0
    smallest=320
    with tempfile.TemporaryDirectory() as folder:
        core=Core('gx',ROOT/'release/FinalStage.bin',Path(folder),nuked=True)
        try:
            for frame in range(1,991+road.FRAMES):
                core.frame=frame
                core.keys={KEYS.index('a')} if 90<=frame<96 else set()
                core.dll.retro_run()
                if core.err:raise RuntimeError(core.err)
                core.audio.clear()
                if frame<991:continue
                t=frame-991
                assert core.fmt==2 and core.size==(320,224)
                image=np.frombuffer(core.pixels,'<u2').reshape(224,320)[road.HORIZON:]
                offset=np.array(road.line(t))
                coords=indices[None,:]-offset[:,None]
                reference=rgb565(road.palette(t))[base[np.arange(road.HEIGHT)[:,None],coords]]
                for k,size,x,foot in reversed(list(road.projected(t))):
                    y=foot-road.HORIZON
                    art=marker(k,size)
                    lo=x-art.shape[1]//2
                    hi=lo+art.shape[1]
                    if hi<=0 or lo>=320:continue
                    rows,cols=np.nonzero(art[-1:])
                    gap=min(abs(lo+cols-(160+offset[y])))-road.edge(y)
                    assert gap>0,(frame,k,x,y,gap)
                    smallest=min(gap,smallest)
                    left=max(0,lo);right=min(hi,320)
                    top=max(0,y+1-art.shape[0])
                    ix=art[art.shape[0]-(y+1-top):,left-lo:right-lo]
                    view=reference[top:y+1,left:right]
                    view[ix>0]=props[ix[ix>0]]
                    samples+=1
                if not np.array_equal(reference,image):
                    bad=np.argwhere(reference!=image)
                    v,u=bad[0]
                    raise AssertionError((frame,len(bad),u,v,image[v,u],reference[v,u]))
        finally:
            core.close()
    print('Matched',road.FRAMES,'frames,',320*road.HEIGHT*road.FRAMES,
          'pixels,',samples,'visible props, minimum road clearance',smallest,'px')

if __name__=='__main__':check()
