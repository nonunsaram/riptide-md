from pathlib import Path
import subprocess as sp, os, sys, struct
os.chdir(Path(__file__).resolve().parents[1])
def run(tool,*args):
    sp.run(['tools/sgdk/bin/'+tool+'.exe',*args],check=True)
def compile(name,src,solo=255,dest=None,extra=()):
    flags=['-Btools/sgdk/bin/','-m68000','-ffreestanding','-nostdlib','-O2','-fomit-frame-pointer','-Wall','-Wextra','-fno-builtin','-Wl,-T,tools/sgdk/md.ld,-Map,build/'+name+'.map']
    run('gcc',*flags,*extra,f'-DSOLO={solo}','src/boot.s',src,'tools/sgdk/lib/libgcc.a','-o','build/'+name+'.elf')
    run('objcopy','-O','binary','build/'+name+'.elf','build/'+name+'.raw')
    raw=Path('build/'+name+'.raw').read_bytes()
    n=1<<max(16,(len(raw)-1).bit_length())
    data=bytearray(raw.ljust(n,b'\xff'))
    header=b'SEGA MEGA DRIVE '+b'(C)ASTRA 2026.DEC'[:16]
    header+=b'ASTRA DRIVE IV  /  RIPTIDE  FINAL STAGE'.ljust(48)*2
    header+=b'GM 00000005-00'+struct.pack('>H',sum(x[0] for x in struct.iter_unpack('>H',data[512:]))&65535)
    header+=b'J'.ljust(16)+struct.pack('>IIII',0,n-1,0xff0000,0xffffff)+b' '*64+b'JU'.ljust(16)
    assert len(header)==256
    data[256:512]=header
    dest=dest or Path('release' if solo==255 else 'build/studies')
    dest.mkdir(exist_ok=True)
    (dest/(name+'.bin')).write_bytes(data)
    print(name,len(raw),'bytes padded to',n,'checksum',header[142:144].hex())
if __name__=='__main__':
    compile('FinalStage','src/main.c')
    if '--studies' in sys.argv:
        for i,label in enumerate('Islands Causeway HyperTunnel Cascade Sanctum Inferno Prism Orbit Grove Canyon Works Coda'.split()):
            compile(label,'src/main.c',i)
