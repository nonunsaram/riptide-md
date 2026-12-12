"""Record one complete performance including the final cadence, absent boot screens."""
import subprocess as sp, os, sys, json, hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
master=Path('captures/master')
release=Path('release')
cart=release/'FinalStage.bin'
first=31
sp.run([sys.executable,'tools/emu/capture.py',str(cart),'--core','gx','--nuked',
        '--start',str(first),'--frames',str(first+5952-1),'--out',str(master),
        '--video','--wav','--shots','116,325,645,983,1003,1060,1120,1230,1350,1463,1680,1720,1944,2040,2980,3210,3350,3450,3750,3920,4170,4225,4270,4615,4770,5123,5450,5920,5970'],check=True,capture_output=True)
info=json.loads((master/'report.json').read_text())
print(info)
assert info['sha256']==hashlib.sha256(cart.read_bytes()).hexdigest()
assert info['clipped']==info['repeated_frames']==0
# capture.py already uses nearest-neighbour scaling and faststart muxing.
(master/'preview.mp4').replace(release/'FinalStage.mp4')
