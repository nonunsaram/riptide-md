"""Decode the H40 planes, palettes and sprite chain used by this cartridge."""
from trace import CACHE,N,LENGTH
import numpy as np
import json
import time

# RGB565 quantization in the pinned GX core.
rgb=np.arange(512,dtype=np.uint16)
r,g,b=rgb&7,(rgb>>3)&7,rgb>>6
GX=((4*r+r//4)<<11)|((8*g+g//2)<<5)|(4*b+b//4)
rows=np.arange(224,dtype=np.int32)
cols=np.arange(320,dtype=np.int32)
def plane(tiles,v,addr,hscroll,vscroll):
    y=(rows+vscroll)&255
    x=(cols[None,:]-hscroll[:,None])&511
    attr=v[addr//2:addr//2+2048].reshape(32,64)[y[:,None]>>3,x>>3]
    dx=(x&7)^((attr>>11&1)*7)
    dy=(y[:,None]&7)^((attr>>12&1)*7)
    idx=tiles[attr&2047,dy,dx]
    return np.where(idx,idx|((attr>>9)&48).astype('u1'),0)

def decode(row):
    v=row[:65536].view('<u2')
    cram=row[65536:65664].view('<u2')
    scroll=row[65664:].view('<u2')
    hs=v.view('<i2')[0xdc00//2:0xdc00//2+448].reshape(224,2)
    tiles=((v[:,None]>>np.array([12,8,4,0],dtype='u2'))&15).astype('u1').reshape(2048,8,8)
    a,b=[plane(tiles,v,base,hs[:,n],int(scroll[n])) for n,base in enumerate([0xc000,0xe000])]
    sp=np.zeros_like(a)
    sat=v[0xd800//2:0xd800//2+320].reshape(80,4)
    line=np.zeros(224,'i2');pixels=np.zeros_like(line)
    count=0;link=0
    for _ in range(80):
        yy,size,flags,xx=map(int,sat[link])
        x=(xx&511)-128;y=(yy&1023)-128
        w=(size>>10&3)+1;h=(size>>8&3)+1
        x0=max(x,0);y0=max(y,0);x1=min(x+8*w,320);y1=min(y+8*h,224)
        if x0<x1 and y0<y1:
            count+=1
            line[y0:y1]+=1;pixels[y0:y1]+=8*w
            n=flags&2047
            tex=tiles[n:n+w*h].reshape(w,h,8,8).transpose(1,2,0,3).reshape(h*8,w*8)
            if flags&0x800:tex=tex[:,::-1]
            if flags&0x1000:tex=tex[::-1]
            tex=tex[y0-y:y1-y,x0-x:x1-x]
            target=sp[y0:y1,x0:x1]
            np.copyto(target,tex|((flags>>9)&48),where=(tex!=0)&(target==0))
        link=size&127
        if not link:break
    else:raise AssertionError('SAT cycle')
    return (b,a,sp),cram,hs,(count,int(line.max()),int(pixels.max())),line

def trace():
    return (np.memmap(CACHE/'vram',np.uint8,'r',shape=(N,LENGTH)),
            np.memmap(CACHE/'video',np.uint16,'r',shape=(N,224,320)))

def verify(frames,cache=False):
    states,video=trace()
    then=time.time()
    errors=[];miss=0;records=[]
    if cache:planes=np.memmap(CACHE/'planes','u1','w+',shape=(N,3,224,320))
    for t in frames:
        layers,pal,hs,stats,line=decode(states[t])
        b,a,s=layers
        composed=GX[pal[np.where(s,s,np.where(a,a,np.where(b,b,1)))]]
        n=np.count_nonzero(composed!=video[t])
        if n:
            errors.append([t,n]);miss+=n
            if len(errors)<6:
                y,x=np.argwhere(composed!=video[t])[0]
                print('Diff',t,n,x,y,composed[y,x],video[t,y,x],b[y,x],a[y,x],s[y,x],flush=True)
        if cache:
            planes[t]=layers
            records.append(np.r_[stats,line])
            if t%1000==0:print('decoded',t,round(time.time()-then,2),flush=True)
    print('Frames',len(frames),'mismatched frames',len(errors),'mismatched pixels',miss,'time',round(time.time()-then,2))
    if cache:
        planes.flush()
        np.save(CACHE/'stats',np.array(records))
        (CACHE/'vdp.json').write_text(json.dumps(dict(pixels=N*320*224,mismatched=miss,errors=errors)))
    return miss
if __name__=='__main__':
    import sys
    subset=list(map(int,sys.argv[1:]))
    assert verify(subset or range(N),not subset)==0
