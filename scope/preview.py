"""Small README preview from the very same RGB565 frames as the film."""
from render import Image, Screen, Path
ui=Screen()
out=Path('docs')
ui.frame(3472).save(out/'scope.png')
frames=[]
# Each clip follows the actual frame order, every third frame for the GIF.
for start in (167,1080,3120,3895,4780):
    for t in range(start,start+105,3):
        src=Image.frombytes('RGB',(320,224),ui.video[t].tobytes(),'raw','BGR;16')
        tile=src.quantize(colors=64,dither=Image.Dither.NONE).resize((640,448),0)
        frames.append(tile)
frames[0].save(out/'riptide.gif',save_all=True,append_images=frames[1:],optimize=False,
               disposal=2,loop=0,duration=50)
