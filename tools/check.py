"""Play to the ending, assert silence, press START and check separate B/C runs."""
from pathlib import Path
import os,sys,wave,array,hashlib,json,subprocess as sp
os.chdir(Path(__file__).resolve().parents[1])
cart=Path('release/FinalStage.bin')
digest=hashlib.sha256(cart.read_bytes()).hexdigest()
def check(core,tag,frames,shots,*args):
    dest=Path('captures')/tag
    if '--reports' not in sys.argv:
        cmd=[sys.executable,'tools/emu/capture.py',str(cart),'--core',core,'--frames',str(frames),
             '--start','31','--out',str(dest),'--shots',shots,*args]
        if core=='gx':cmd.append('--nuked')
        sp.run(cmd,check=True,capture_output=True)
    d=json.loads((dest/'report.json').read_text())
    assert d['sha256']==digest and d['frames']==frames
    assert d['clipped']==d['repeated_frames']==0 and d['rms']>500
    assert d['geometry'][-1][1:]==[320,224]
    print(tag,'OK',frames,'peak',d['peak'])
    return dest
for core in ('gx','blastem'):
    b,c=('b','a') if core=='gx' else ('a','r')
    p=check(core,'check-'+core,6250,'75,116,150,325,645,3450,3920,4170,4270,5200,5970,6040,6157','--press','start:6110:8','--wav')
    q=check(core,'keys-'+core,720,'75,116,150,260,325,645','--press',c+':85:6','--press',b+':220:6')
    def shot(folder,t):return (folder/f'{t:04d}.png').read_bytes()
    assert shot(p,75)==shot(q,75) and shot(p,150)!=shot(q,150)
    assert shot(p,645)!=shot(q,645) and shot(p,6040)!=shot(p,6157)
    with wave.open(str(p/'audio.wav'),'rb') as f:
        def level(s):
            f.setpos(round(s*f.getframerate()))
            return max(map(abs,array.array('h',f.readframes(round(f.getframerate()*.05)))))
        assert level(99.6)==level(100.9)==0 and level(101.9)>800
        print('Silent ending and START replay OK')
data=json.loads(Path('build/budget.json').read_text())
assert not data['critical']
assert all(count<=80 and n<=20 and width<=320 for count,n,width,size in data['maxima'].values())
print('Scene budgets OK',digest)
