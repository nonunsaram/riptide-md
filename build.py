from pathlib import Path
import subprocess as sp,os,sys,hashlib
os.chdir(Path(__file__).resolve().parent)
for d in ('captures','release','build'):Path(d).mkdir(exist_ok=True)
os.environ['PYTHONPATH']=str(Path('tools/pydeps').resolve())
for p in ('music/compose.py','tools/drums.py','art/pack.py','art/atlas.py','art/story.py','tools/compile.py'):
    sp.run([sys.executable,p]+(sys.argv[1:] if 'compile' in p else []),check=True)
cart=Path('release/FinalStage.bin').read_bytes()
assert len(cart)==4194304 and cart[256:260]==b'SEGA'
assert int.from_bytes(cart[0x1a4:0x1a8],'big')+1==len(cart)
assert int.from_bytes(cart[398:400],'big')==(sum(cart[512::2])*256+sum(cart[513::2]))&65535
print(hashlib.sha256(cart).hexdigest())
