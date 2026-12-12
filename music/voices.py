"""FINAL STAGE · FM programs in signal-flow order. 1 TL step is 0.75 dB."""
def o(m,t,d=0,de=12,s=2,r=2,rel=14,a=31):
    return m|(d<<4),t,a,de,r,s<<4|rel,0

def pair(f,p,x,y,z,w): return 4,f,p,(x,y,z,w)
def chain(a,f,p,x,y,z,w): return a,f,p,(x,y,z,w)
# Drive a 2x carrier from banks of interlocked harmonics.
# Trigger a string one octave down to place the carrier on the root.
V={
 # Palm-muted rhythm guitar. Keep the 2x root and the old down-octave
 # fingering, but split the previous serial chain into two softer pairs.
 # The brighter second pair drops faster than the string fundamental.
 'gritPalm':pair(4,3,o(2,23,0,18,3),o(2,8,0,13,2),o(6,23,0,22,5),o(4,16,1,16,4)),
 # Rounded neck-pickup voice: a short 3rd harmonic above a fuller body.
 'velvet':pair(4,3,o(1,22,0,16,2),o(1,9,1,11,1),o(3,24,0,19,4),o(1,15,5,14,2)),
 # Overdriven lead and a less saturated right-hand harmony. Low sustain
 # attenuation holds longer hammer-on figures without a second attack.
 'flame':pair(5,3,o(1,21,0,12,1,1),o(1,9,1,9,1,0,13),o(2,24,0,15,1,1),o(1,12,5,10,1,0,13)),
 'duel':pair(4,1,o(1,23,0,13,1),o(1,15,1,9,1,1,13),o(2,25,0,14,2),o(1,17,5,11,1,1,13)),
 'gritL':chain(2,6,2,o(2,13,0,14,1),o(6,18,1,15,1),o(3,13,1,10,1),o(2,3,1,10,1)),
 'gritR':chain(2,7,1,o(2,17,0,11,1),o(3,17,5,11,1),o(2,14,5,10,1),o(2,3,5,10,1)),
 'grit':chain(2,6,3,o(2,14,0,14,1),o(6,18,0,15,1),o(3,13,1,10,1),o(2,4,0,10,1)),
 # Serial modulators on the sustained string, parallel overdrive on its harmony.
 'burn':chain(2,6,3,o(2,15,0,14,1),o(6,18,1,15,1),o(3,14,1,10,1),o(2,3,1,10,1)),
 'warm':chain(2,6,3,o(1,16,0,14,1),o(1,20,5,15,2),o(2,18,1,12,1),o(1,3,1,10,1)),
 'amp':chain(2,6,3,o(1,17,0,18,1),o(2,21,5,17,2),o(1,20,0,12,1),o(1,3,0,10,1,1,12)),
 'scream':chain(0,6,3,o(1,15,1,17,2),o(1,19,5,16,1),o(1,19,0,10,1),o(1,3,0,10,1,1,12)),
 'twin':pair(5,1,o(1,20,0,14,1),o(1,15,1,9,1),o(2,22,1,17,2),o(1,17,5,11,1)),
 'fuzz':pair(6,3,o(1,16,1,14,1),o(1,10,6,10,1),o(3,21,0,16,2),o(1,13,1,10,1)),
 'wha':pair(5,1,o(2,13,0,19,6),o(1,11,5,15,3),o(5,17,1,21,5),o(2,16,0,14,4)),
 'reed':pair(4,3,o(1,18,0,16,2),o(1,9,1,12,2),o(3,24,1,17,3),o(2,15,5,13,2)),
 'horn':pair(5,3,o(1,16,1,16,1),o(1,10,1,10,2),o(2,20,0,16,2),o(1,13,6,11,2)),
 'growl':chain(2,6,3,o(1,16,0,17,2),o(1,20,0,16,3),o(2,18,0,13,2),o(1,5,0,10,1)),
 'steel':pair(5,3,o(1,24,0,16,2),o(1,6,0,9,1),o(2,14,0,17,3),o(2,13,0,13,3)),
 'thumb':pair(5,3,o(1,21,0,17,3),o(1,6,0,10,1),o(7,13,0,21,6),o(2,11,0,17,5)),
 'rubber':pair(4,3,o(1,19,0,15,3),o(1,6,0,10,1),o(3,17,0,19,4),o(2,13,0,14,3)),
 'pick':pair(5,2,o(2,16,1,16,4),o(1,13,6,13,3),o(5,18,0,21,4),o(2,16,1,13,4)),
 'clav':pair(4,1,o(3,18,0,17,3),o(1,13,6,14,3),o(4,21,1,18,4),o(2,16,1,15,4)),
 'tine':pair(3,3,o(1,26,0,17,3),o(1,10,1,11,2,3,9),o(7,19,1,20,6),o(2,17,6,15,4,4,9)),
 'glass':chain(1,4,3,o(3,24,0,15,4),o(7,24,0,17,5),o(1,22,0,14,4),o(1,5,0,10,2,3,8)),
 'washL':pair(3,2,o(1,23,0,13,2),o(1,13,2,10,2,1,9,22),o(3,26,0,18,4),o(2,19,1,13,2,2,10,23)),
 'washR':pair(3,1,o(2,24,0,13,2),o(1,13,6,10,2,1,9,22),o(3,22,0,17,4),o(2,19,5,14,2,2,10,23)),
 'choir':pair(4,3,o(2,24,0,12,2),o(1,10,1,9,1,1,10,25),o(3,26,0,15,2),o(1,13,6,11,1,1,10,24)),
 'lowL':pair(5,2,o(1,17,0,15,2),o(1,12,1,10,2),o(2,20,0,17,2),o(2,16,1,11,2)),
 'lowR':pair(5,1,o(1,17,0,16,2),o(1,12,6,10,2),o(3,21,0,16,3),o(2,17,5,11,3)),
 'echo':pair(3,1,o(1,22,0,14,3),o(1,23,1,12,2,2,9),o(2,24,0,16,4),o(1,26,5,13,3,2,9)),
}
def regs(c,name,level=0,tone=0):
    alg,fb,pan,ops=V[name]
    bank,off=divmod(c,3)
    yield bank,0xb0+off,alg|fb<<3
    yield bank,0xb4+off,pan<<6
    for i,(k,op) in enumerate(zip((0,8,4,12),ops)):
        is_carrier=(i==3 or (alg==4 and i==1))
        for j,v in enumerate(op,3):
            if j==4:v=max(0,min(127,v+(level if is_carrier else tone)))
            yield bank,j*16+k+off,v
