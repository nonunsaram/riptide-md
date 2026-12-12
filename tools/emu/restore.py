"""Restore Windows x64 cores from local archives or the official Libretro buildbot."""
from hashlib import sha256
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile
from capture import HERE, CORES

def main():
    for core, digest in CORES.values():
        path = HERE / f'{core}_libretro.dll'
        archive = path.with_suffix('.dll.zip')
        if path.exists() and sha256(path.read_bytes()).hexdigest() == digest:
            print(f'{path.name} verified')
            continue
        if archive.exists():
            payload = archive.read_bytes()
        else:
            url = 'https://buildbot.libretro.com/nightly/windows/x86_64/latest/' + archive.name
            print('Downloading', url)
            with urlopen(url, timeout=60) as response:
                payload = response.read()
        with ZipFile(BytesIO(payload)) as zipped:
            data = zipped.read(path.name)
        if sha256(data).hexdigest() != digest:
            raise SystemExit('Different nightly build. Check README.md before updating the pinned hash.')
        if path.exists():
            raise SystemExit(f'Refusing to replace an existing different build at {path}')
        path.write_bytes(data)
        print(f'{path.name} restored')

if __name__ == '__main__':
    main()
