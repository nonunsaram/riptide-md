"""Headless Windows x64 libretro runner. Use only with locally trusted ROMs and cores."""
import argparse
import array
import ctypes as c
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import tempfile
import wave
import zlib

HERE = Path(__file__).resolve().parent
CORES = {
    "gx": ("genesis_plus_gx", "78439d689f5226a6a8aa9425126477cfaf8197cb4f865cbac1915f376c8ab28d"),
    "blastem": ("blastem", "bbea71d1eeb070d8de455258f7baeb58f74766e704c42772d407760f549d670d"),
}
KEYS = "b y select start up down left right a x l r l2 r2 l3 r3".split()
UINT, BOOL, PTR, STR, SIZE = c.c_uint, c.c_bool, c.c_void_p, c.c_char_p, c.c_size_t


class Game(c.Structure):
    _fields_ = [('path', STR), ('data', PTR), ('size', SIZE), ('meta', STR)]


class System(c.Structure):
    _fields_ = [('name', STR), ('version', STR), ('extensions', STR), ('fullpath', BOOL), ('block_extract', BOOL)]


class AV(c.Structure):
    _fields_ = [('width', UINT), ('height', UINT), ('max_width', UINT), ('max_height', UINT),
                ('aspect', c.c_float), ('fps', c.c_double), ('rate', c.c_double)]


def save_png(path, frame, w, h, fmt):
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))
    rgb = bytearray()
    if fmt == 1:
        rgb = bytearray(3*w*h)
        rgb[0::3], rgb[1::3], rgb[2::3] = frame[2::4], frame[1::4], frame[0::4]
    else:
        shift, mask = (11, 63) if fmt == 2 else (10, 31)
        for x in memoryview(frame).cast('H'):
            rgb.extend((((x >> shift) & 31)*255//31, ((x >> 5) & mask)*255//mask, (x & 31)*255//31))
    scan = b''.join(b'\0'+rgb[i:i+w*3] for i in range(0, len(rgb), w*3))
    header = struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0)
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + chunk(b'IDAT', zlib.compress(scan)) + chunk(b'IEND', b''))


class Core:
    def __init__(self, name, rom, out, nuked=False):
        basename, digest = CORES[name]
        path = HERE / (basename + '_libretro.dll')
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Unverified build hash. See tools/emu/README.md before updating builds.')
        dll = self.dll = c.CDLL(str(path))
        self.callbacks, self.variables = [], {}
        self.nuked = nuked
        self.fmt, self.pixels, self.err = 0, None, None
        self.keys, self.audio, self.frame = set(), bytearray(), 0
        self.directory = str(out.resolve()).encode()
        self.size = None
        self.geometry = []
        for setting, result, arguments in (
            ('environment', BOOL, (UINT, PTR)),
            ('video_refresh', None, (PTR, UINT, UINT, SIZE)),
            ('audio_sample', None, (c.c_short, c.c_short)),
            ('audio_sample_batch', SIZE, (PTR, SIZE)),
            ('input_poll', None, ()),
            ('input_state', c.c_short, (UINT, UINT, UINT, UINT)),
        ):
            setter = getattr(dll, 'retro_set_' + setting)
            cb = c.CFUNCTYPE(result, *arguments)(getattr(self, setting))
            self.callbacks.append(cb)
            setter.argtypes, setter.restype = [type(cb)], None
            setter(cb)
        info = System()
        dll.retro_get_system_info(c.byref(info))
        self.name = (info.name+b' '+info.version).decode()
        dll.retro_init()
        self.rom = c.create_string_buffer(rom.read_bytes())
        game = Game(str(rom.resolve()).encode(), None if info.fullpath else c.addressof(self.rom),
                    0 if info.fullpath else len(self.rom)-1, None)
        dll.retro_load_game.restype = BOOL
        if not dll.retro_load_game(c.byref(game)):
            raise RuntimeError(f'{self.name} rejected {rom}')
        self.av = AV()
        dll.retro_get_system_av_info(c.byref(self.av))
        print(self.name, self.av.width, self.av.height, self.av.fps, self.av.rate, flush=True)

    def environment(self, cmd, data):
        if cmd == 10:  # SET_PIXEL_FORMAT
            self.fmt = UINT.from_address(data).value
            return self.fmt in (0, 1, 2)
        if cmd == 16:  # SET_VARIABLES, legacy defaults
            items = c.cast(data, c.POINTER(STR))
            i = 0
            while items[i]:
                self.variables[items[i]] = items[i+1].partition(b'; ')[2].split(b'|')[0]
                i += 2
            if self.nuked:
                self.variables[b'genesis_plus_gx_ym2612'] = b'nuked (ym2612)'
        elif cmd == 15:
            pair = c.cast(data, c.POINTER(STR))
            pair[1] = self.variables.get(pair[0])
            return bool(pair[1])
        elif cmd in (9, 30, 31):
            STR.from_address(data).value = self.directory
        elif cmd in (2, 17):
            BOOL.from_address(data).value = False
        elif cmd in (3, 8, 11, 18, 35, 37):
            pass
        elif cmd == 51:  # input bitmask
            return True
        else:
            return False
        return True

    def video_refresh(self, data, w, h, pitch):
        if not data:
            return
        stride = w * (4 if self.fmt == 1 else 2)
        if pitch < stride or w > 2048 or h > 1024:
            self.err = f'Unexpected pitch {pitch}, dimensions {w}x{h}'
            return
        image = c.string_at(data, pitch*(h-1)+stride)
        if stride != pitch:
            image = b''.join(image[i:i+stride] for i in range(0, len(image), pitch))
        if self.size != (w, h):
            self.geometry.append([self.frame, w, h])
        self.pixels, self.size = image, (w, h)

    def audio_sample_batch(self, data, n):
        if n:
            self.audio += c.string_at(data, n*4)
        return n

    def audio_sample(self, left, right):
        self.audio += struct.pack('<hh', left, right)

    def input_poll(self):
        pass

    def input_state(self, port, device, index, button):
        if port or device != 1:
            return 0
        return sum(1 << k for k in self.keys) if button == 256 else int(button in self.keys)

    def close(self):
        self.dll.retro_unload_game()
        self.dll.retro_deinit()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('rom', type=Path)
    ap.add_argument('--core', choices=CORES, default='gx')
    ap.add_argument('--nuked', action='store_true', help='Use Nuked YM2612 sound emulation in Genesis Plus GX')
    ap.add_argument('--frames', type=int, default=300)
    ap.add_argument('--shots', help="Comma-separated, one-based frame indices. Last by default.")
    ap.add_argument('--press', action='append', default=[], help='Joypad button:first_frame:duration, e.g. start:120:4')
    ap.add_argument('--out', type=Path)
    ap.add_argument('--video', action='store_true')
    ap.add_argument('--wav', action='store_true')
    ap.add_argument('--scale', type=int, default=4)
    ap.add_argument('--start', type=int, default=1, help='First emulated frame included in video/audio')
    args = ap.parse_args()
    out = args.out or (HERE.parent.parent/'captures'/args.core)
    out.mkdir(parents=True, exist_ok=True)
    shots = {int(i) for i in args.shots.split(',')} if args.shots else {args.frames}
    keys = [(KEYS.index(k), int(t), int(n)) for k,t,n in (entry.lower().split(':') for entry in args.press)]
    if min(shots) < 1 or max(shots) > args.frames or not 1 <= args.start <= args.frames:
        ap.error('Frame numbers must be between 1 and --frames')
    if args.nuked and args.core != 'gx':
        ap.error('--nuked is specific to the Genesis Plus GX core')
    core = Core(args.core, args.rom, out, args.nuked)
    seen, video_size, encoder = set(), None, None
    held, last, longest, repeats = 0, None, 0, 0
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        vid = str(Path(tmp)/'stream.mp4')
        try:
            for i in range(1, args.frames+1):
                core.frame = i
                core.keys = {k for k,t,n in keys if t <= i < t+n}
                if i == args.start:
                    core.audio.clear()
                core.dll.retro_run()
                if core.err:
                    raise RuntimeError(core.err)
                if core.pixels is None:
                    continue
                w,h = core.size
                crc = zlib.crc32(core.pixels)
                seen.add(crc)
                if i >= args.start:
                    held = (held + 1) if last == crc else 1
                    repeats += int(last == crc)
                    longest = max(longest, held)
                    last = crc
                if i in shots:
                    save_png(out/f'{i:04}.png', core.pixels, w, h, core.fmt)
                if args.video and i >= args.start:
                    if encoder is None:
                        video_size = max(w,320),max(h,224)
                        fmt = ('rgb555le','bgr0','rgb565le')[core.fmt]
                        encoder = subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt',fmt,
                            '-s',f'{video_size[0]}x{video_size[1]}','-r',str(core.av.fps),'-i','pipe:0','-vf',
                            f'scale=iw*{args.scale}:ih*{args.scale}:flags=neighbor,format=yuv420p',
                            '-c:v','libx264','-preset','veryfast','-crf','14',vid], stdin=subprocess.PIPE)
                    if w > video_size[0] or h > video_size[1]:
                        raise RuntimeError(f'Video changed size {core.geometry}. Use --start to skip boot.')
                    pixels = core.pixels
                    if core.size != video_size:  # center small startup frames only
                        bpp = 4 if core.fmt == 1 else 2
                        pad = bytes((video_size[0]-w)*bpp//2)
                        top = bytes((video_size[1]-h)*video_size[0]*bpp//2)
                        pixels = top+b''.join(pad+pixels[x:x+w*bpp]+pad for x in range(0,len(pixels),w*bpp))+top
                    encoder.stdin.write(pixels)
        finally:
            core.close()
            if encoder is not None:
                encoder.stdin.close()
                if encoder.wait():
                    raise RuntimeError('ffmpeg video encode failed')
        if not seen:
            raise RuntimeError('No video received!')
        rate = round(core.av.rate)
        pcm = array.array('h',core.audio)
        if args.wav or args.video:
            audio = out/'audio.wav' if args.wav else Path(tmp)/'audio.wav'
            with wave.open(str(audio), 'wb') as stream:
                stream.setparams((2,2,rate,0,'NONE','NONE'))
                stream.writeframes(core.audio)
            if args.video:
                subprocess.run(['ffmpeg','-loglevel','error','-y','-i',vid,'-i',str(audio),
                                '-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',
                                str(out/'preview.mp4')],check=True)
        summary = dict(core=core.name, rom=args.rom.name, sha256=hashlib.sha256(args.rom.read_bytes()).hexdigest(),
                       ym2612=core.variables.get(b'genesis_plus_gx_ym2612',b'default').decode(),
                       repeated_frames=repeats, longest_same_image=longest,
                       frames=args.frames, start=args.start, distinct_crc=len(seen), geometry=core.geometry,
                       fps=core.av.fps, audio_rate=rate, audio_frames=len(pcm)//2,
                       peak=max(map(abs,pcm),default=0), rms=round(math.sqrt(sum(x*x for x in pcm)/max(1,len(pcm))),2),
                       clipped=sum(abs(x)>=32767 for x in pcm))
        print(summary)
        (out/'report.json').write_text(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
