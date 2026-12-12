"""Windows libretro desktop player with a native PCM queue and integer scaling."""
import argparse
import ctypes as c
import os
from pathlib import Path
import sys
import time
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/emu'))
from capture import Core, HERE, KEYS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent/'pydeps'))


class Spec(c.Structure):
    _fields_ = [('freq', c.c_int), ('format', c.c_uint16), ('channels', c.c_uint8),
                ('silence', c.c_uint8), ('samples', c.c_uint16), ('padding', c.c_uint16),
                ('size', c.c_uint32), ('callback', c.c_void_p), ('userdata', c.c_void_p)]


class Audio:
    def __init__(self, pygame, rate):
        self.sdl = s = c.CDLL(str(Path(pygame.__file__).with_name('SDL2.dll')))
        s.SDL_GetError.restype = c.c_char_p
        if s.SDL_InitSubSystem(0x10):
            raise RuntimeError(s.SDL_GetError())
        self.rate = rate
        desired = Spec(rate, 0x8010, 2, 0, 256)  # signed 16-bit LE stereo
        self.id = s.SDL_OpenAudioDevice(None, 0, c.byref(desired), None, 0)
        if not self.id:
            raise RuntimeError(s.SDL_GetError())
        self.running = False

    def push(self, data):
        if self.sdl.SDL_QueueAudio(self.id, bytes(data), len(data)):
            raise RuntimeError(self.sdl.SDL_GetError())
        data.clear()
        if not self.running and self.queued() >= 0.04:
            self.sdl.SDL_PauseAudioDevice(self.id, 0)
            self.running = True

    def queued(self):
        return self.sdl.SDL_GetQueuedAudioSize(self.id) / (4 * self.rate)

    def close(self):
        self.sdl.SDL_CloseAudioDevice(self.id)
        self.sdl.SDL_QuitSubSystem(0x10)


def run(pg, core, sound, args):
    desktop = pg.display.get_desktop_sizes()[0]
    scale = args.scale or max(1, min(5, (desktop[0]-32)//320, (desktop[1]-96)//224))
    screen = pg.display.set_mode((320*scale,224*scale))
    pg.display.set_caption('RIPTIDE FINAL STAGE / Enter - Replay / B - Scene    C - Pilots    Esc - Exit')
    pg.mouse.set_visible(False)
    mapping = {pg.K_RETURN: KEYS.index("start"), pg.K_KP_ENTER: KEYS.index("start"), pg.K_b: KEYS.index('b'), pg.K_c: KEYS.index('a')}
    source = None
    interval = 1/core.av.fps
    deadline = time.perf_counter()
    underruns = 0
    while not args.frames or core.frame < args.frames:
        remaining = deadline - time.perf_counter()
        if remaining > 0:
            time.sleep(remaining)
        for event in pg.event.get():
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                return
            if event.type == pg.WINDOWFOCUSLOST:
                core.keys.clear()
            if event.type in (pg.KEYDOWN, pg.KEYUP) and event.key in mapping:
                (core.keys.add if event.type == pg.KEYDOWN else core.keys.discard)(mapping[event.key])
        core.frame += 1
        core.dll.retro_run()
        if core.err:
            raise RuntimeError(core.err)
        depth = sound.queued()
        if sound.running and not depth:
            underruns += 1
        sound.push(core.audio)
        # Follow the nominal refresh rate, gently tracking the output device clock.
        correction = max(-.002, min(.002, .10*(depth-.032))) if sound.running else 0
        deadline = max(time.perf_counter(), deadline + interval + correction)
        if core.pixels is not None:
            if core.fmt != 2:
                raise RuntimeError('Expected Genesis Plus GX in RGB565 mode.')
            w,h = core.size
            if not source or source.get_size() != core.size:
                source = pg.Surface((w,h), 0, 16, (0xf800,0x07e0,0x001f,0))
                screen.fill((0,0,0))
                dest = ((320-w)*scale//2, (224-h)*scale//2)
                scaled = pg.Surface((w*scale,h*scale), 0, source)
            source.get_buffer().write(core.pixels)
            pg.transform.scale(source,scaled.get_size(),scaled)
            screen.blit(scaled,dest)
            pg.display.flip()
    print('Played',core.frame,'frames',core.size,'queue underruns:',underruns,flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--frames', type=int, default=0, help='Optional frame limit')
    parser.add_argument('--dummy', action='store_true', help='Headless test with dummy SDL drivers')
    parser.add_argument('--scale', type=int, choices=range(1,9))
    args = parser.parse_args()
    if args.dummy:
        os.environ.update(SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='dummy')
        args.frames = args.frames or 120
    os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
    import pygame as pg
    pg.display.init()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            core = Core('gx',ROOT/'release/FinalStage.bin',Path(tmp),nuked=True)
            try:
                audio = Audio(pg, round(core.av.rate))
                try:
                    run(pg,core,audio,args)
                finally:
                    audio.close()
            finally:
                core.close()
    finally:
        pg.quit()

if __name__ == '__main__':
    main()
