"""Prepare the Windows build tools inside the checkout. No system installation."""
from pathlib import Path
import argparse,hashlib,os,platform,subprocess as sp,sys
os.chdir(Path(__file__).resolve().parent)
REV='d63c5bd24088bf4ef0cdb8ff371e0399ad6023fb'
URL='https://github.com/Stephane-D/SGDK.git'
SGDK=Path('tools/sgdk')
def run(*args):
    sp.run(args,check=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--player',action='store_true',help='Also install pygame-ce for Play.cmd')
    args=parser.parse_args()
    if platform.system()!='Windows' or sys.maxsize<=2**32 or sys.version_info[:2]!=(3,12):
        raise SystemExit('Use Windows x64 with 64-bit Python 3.12 for the reference build.')
    if not SGDK.exists():
        run('git','clone','--filter=blob:none','--no-checkout',URL,SGDK)
        run('git','-C',SGDK,'sparse-checkout','set','bin','lib')
        run('git','-C',SGDK,'checkout','--detach',REV)
    if (SGDK/'.git').exists():
        head=sp.check_output(['git','-C',SGDK,'rev-parse','HEAD'],text=True).strip()
        valid=head==REV and (SGDK/'bin/gcc.exe').is_file()
    else:
        # A previously exported toolchain has no git metadata.
        names=['bin/gcc.exe','bin/as.exe','bin/cc1.exe','bin/ld.exe','bin/objcopy.exe','lib/libgcc.a','md.ld']
        files=[SGDK/n for n in names]
        valid=all(f.is_file() for f in files) and hashlib.sha256(b''.join(f.read_bytes() for f in files)).hexdigest()=='44b057ea05628cff03931cb2707a70c441da4465b3010f8a5d2da4ee6c54a17e'
    if not valid:
        raise SystemExit('Unexpected tools/sgdk directory. Start from a clean checkout.')
    extra=['pygame-ce==2.5.8'] if args.player else []
    run(sys.executable,'-m','pip','install','--disable-pip-version-check','--only-binary=:all:',
        '--target','tools/pydeps','--upgrade','-r','requirements.txt',*extra)
    print('Toolchain ready. Run python build.py next.')
