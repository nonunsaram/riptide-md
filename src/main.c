/* RIPTIDE - 68000 visuals and FM, two Z80 PCM lanes. */
#include "hw.h"
#include "dac.h"
#include "../music/score.h"
#include "../build/tables.h"
#define BIN(x) __asm__(".section .rodata\n.balign 4\n" #x ":\n.incbin \"build/" #x ".bin\"\n.text\n");extern const u16 x[]
BIN(planet); BIN(scenes); BIN(blitz); BIN(fly); BIN(actors); BIN(pages); BIN(prism); BIN(rotor);
#define SIN(i) ((s16)sine[(u8)(i)])
#define SP 0xe000
#define MAP 24576
#define COL 28672
// scene size in words = 24,576 + 2,048 + 2,048 + 48
#define WORLD 28720UL
static u16 sat[320],ns,colors[64],lines[448],vert[2];
static volatile u16 lastWord;
static void dma(u32 cmd,const u16 *src,u16 words){
    u32 start=((u32)src>>1)&0x7fffff;
    if((u16)(start+words)<(u16)start && (u16)(start+words)!=0){
        u16 n=-(u16)start;
        dma(cmd,src,n);
        start+=n;words-=n;cmd+=((u32)n<<17);
    }
    reg(19,words&255);reg(20,words>>8);
    reg(21,start&255);reg(22,(start>>8)&255);reg(23,start>>16);
    lastWord=(u16)cmd|128;
    CT=cmd>>16;CT=lastWord;
}
static inline void sprite(s16 x,s16 y,u16 size,u16 id){
    u16 *s=sat+4*ns;
    *s++=y+128;*s++=size|(++ns);*s++=id;*s=x+128;
}
enum {SEA,ROAD,TUBE,FALL,TEMPLE,FIRE,SPIN,ORBIT,GROVE,CANYON,WORKS,CODA};
typedef struct {u16 start; u16 room;} Cut;
static const Cut film[]={
 {0,SEA},{480,GROVE},{960,ROAD},{1440,CANYON},{1920,FALL},{2400,TEMPLE},
 {3120,TUBE},{3240,WORKS},{3840,FIRE},{4320,SPIN},{4680,ORBIT},{5280,CODA},{SCORE_FRAMES,SEA}
};
static void cycle(u16 pos,u16 length,u16 phase,const u16 *pal){
    for(u16 j=0;j<length;j++){
        colors[pos+j]=pal[pos+phase];if(++phase==length)phase=0;
    }
}
// Blue hour and gold hour use the exact same tiles as daylight.
static const u16 evening[16]={0,0x622,0x844,0x866,0xa6a,0x88e,0xace,0xeee,0xa68,0xcce,0xa8c,0xa68,0x86a,0x826,0x848,0x624};
static const u16 sunset[16]={0,0x842,0xa64,0xc86,0xcaa,0xace,0x8ee,0xeee,0xa88,0xcee,0x8ce,0x88e,0x868,0x646,0x866,0x626};
static void lighting(const u16 *pal,u16 room,u16 t,u16 sec,u16 kick,u16 hit){
    for(u16 i=0;i<48;i++)colors[i]=pal[i];
    switch(room){
    case SEA:
    case ROAD:
        if(room==ROAD || sec>=6){for(u16 i=1;i<16;i++)colors[i]=room==ROAD||sec==7?sunset[i]:evening[i];}
        if(room==SEA)cycle(28,4,(4-(t>>2))&3,pal);
        if(room==SEA){
            cycle(44,4,(t>>2)&3,pal);
            if(sec==1||sec>=6){
                for(u16 i=1;i<9;i++)colors[32+i]=evening[i==8?7:i];
                colors[44+(t&3)]=0x8ee;
            }
        }
        break;
    case GROVE:cycle(12,4,(t/5)&3,pal);break;
    case WORKS:
        cycle(12,4,(t>>2)&3,pal);cycle(28,4,(t/3)&3,pal);
        if(kick>8){colors[10]=0x08e;colors[11]=0x8ee;}
        break;
    case TUBE:
        cycle(1,15,(t/(sec==6?3:2))%15,pal);
        cycle(17,15,t%15,pal);
        if(sec==8)
            for(u16 i=1;i<16;i++){u16 k=colors[i];colors[i]=(k&224)|((k>>8)&14)|((k&14)<<8);}
        break;
    case FIRE:
        cycle(12,4,(4-(t>>2))&3,pal);cycle(28,4,(4-(t>>2))&3,pal);break;
    case TEMPLE:
        colors[28]=hit>8?0x8ee:pal[28];break;
    case ORBIT:
        colors[13]=hit>9?0xeee:pal[13];colors[47]=kick>8?0xeee:0xeec;break;
    case SPIN:
        colors[4]=0x884+(kick>>2)*32;
        if(sec>=5)for(u16 i=1;i<7;i++){u16 k=colors[i];colors[i]=(k&224)|((k>>8)&14)|((k&14)<<8);}
        break;
    case FALL:cycle(12,4,(t>>2)&3,pal);break;
    }
}
#include "../build/track.h"
BIN(bend);
static void raster(u16 room,u16 t,u16 local,u16 kick,u16 accent){
    u16 *p=lines;
    s16 a=-(s16)(t*2),b=-(s16)(t>>1);
    vert[0]=0;vert[1]=0;
    if(room==ROAD){
        // These are exactly the offsets used at each foot point in road.projected.
        const signed char *row=(const signed char*)bend+local*104u;
        s16 pan=row[0];
        a=pan-16; b=(pan>>1)-64-(local>>4);
        for(u16 j=0;j<120;j++){*p++=a;*p++=b;}
        for(u16 j=0;j<104;j++){*p++=0;*p++=(s16)row[j]-96;}
    }else if(room==SEA){
        a=-(s16)t-32;
        for(u16 y=0;y<87;y++){*p++=a;*p++=b;}
        for(u16 y=87;y<120;y++){*p++=a;*p++=-t;}
        u16 ph=t*2;
        for(u16 j=0;j<104;j++){
            *p++=a+(SIN(ph+j*3)>>5)+(SIN(j*4-t)>>6);
            *p++=b+(SIN(ph+j*3)>>4);
        }
    }else if(room==GROVE || room==WORKS){
        s16 back=room==GROVE?b:-t;
        for(u16 y=0;y<224;y++){*p++=a;*p++=back;}
    }else if(room==CANYON){
        for(u16 y=0;y<192;y++){*p++=-4*t;*p++=-t;}
        for(u16 y=0;y<32;y++){*p++=-4*t-((y*(u16)local)>>3);*p++=-t;}
    }else if(room==CODA){
        s16 sun=-((local<480?local:480)>>3);
        for(u16 y=0;y<96;y++){*p++=b;*p++=sun;}
        for(u16 y=96;y<180;y++){*p++=-t;*p++=sun;}
        for(u16 y=0;y<44;y++){*p++=-t-((y*local)>>6);*p++=sun;}
    }else if(room==TUBE){
        s16 bias=-96+(SIN(t*2)>>2);
        u16 phase=(t*3)+(kick>>1),twist=(local>>7)&1;
        if(accent>8)bias+=accent-8;
        u16 sh=twist?2:4;
        for(u16 y=0;y<224;y++){
            s16 q=bias+(SIN(phase+y*2)>>sh);
            *p++=q+(SIN(y*4-t*5)>>3);
            *p++=q+(SIN(y*5-t*4)>>(twist&1?3:5));
        }
    }else if(room==FALL){
        vert[0]=t;vert[1]=-t*5;
        for(u16 y=0;y<224;y++){
            *p++=-23+(SIN(t>>1)>>4);*p++=SIN(3*y-5*t)>>6;
        }
    }else if(room==ORBIT){
        for(u16 y=0;y<224;y++){*p++=-t;*p++=-(t>>2);}
    }else if(room==TEMPLE){
        for(u16 y=0;y<224;y++){
            *p++=b+(SIN(y*2+t)>>5);
            *p++=-(t>>2)+(SIN(y*3+t*2)>>5);
        }
    }else if(room==FIRE){
        s16 shake=(s16)kick>>2;
        for(u16 y=0;y<224;y++){
            *p++=a*2;
            *p++=(y<144?b:b-(t<<1))+(SIN(y*4+t*5)>>5)+shake;
        }
    }else{
        for(u16 y=0;y<224;y++){*p++=0;*p++=-96+(SIN(3*y+4*t)>>4);}
    }

}
// Each frame holds a count and a packed 4-byte tuple for each moving sprite.
// The sprite lookup table supplies VDP sizes and pattern numbers. Positions
// are already eased and budgeted for H40, preserving the full PCM time slice.
#include "../build/sprite.h"
static void perform(u16 frame,u16 hide){
    const u16 *z=actors+((u32)actors[frame*2]<<16|actors[frame*2+1]);
    u16 count=*z++,*s=sat;
    ns=0;
    while(count--){
        u16 glyph=*z++,pos=*z++;
        if(hide && (glyph&2))continue;
        const u16 *form=forms[glyph>>2];
        *s++=96+(pos&255); *s++=form[0]|(++ns);
        *s++=form[1];*s++=(pos>>8)|((glyph&1)<<8);
    }
    if(!ns)sprite(0,240,0,SP+2044);
    sat[ns*4-3]&=0xff00;
}
static void tone(u16 room,u16 f,u16 kick){
    if(room==ROAD){
        const u16 *ramp=track_color+12*(f%TRACK_PITCH);
        for(u16 j=0;j<12;j++)colors[33+j]=ramp[j];
    }else if(room==WORKS||room==FIRE){
        // Keep the cockpit bright. Depth and color return as the chassis falls.
        if(room==WORKS || f<390){
            for(u16 j=1;j<32;j++){
                u16 c=colors[j];
                if(room==WORKS)colors[j]=(c&0xccc)>>1;
                else colors[j]=((c&0x888)>>1)+((c&0xccc)>>1);
            }
        }
        if(kick>6)colors[47]=0x8ee;
        if(room==FIRE){
            if(f>150 && f<274 && (f&8))colors[39]=0x24e;
            if(f>=388 && f<410)for(u16 j=1;j<32;j++) colors[j]|=f<395?0x8ac:0x248;
        }
    }else if(room==ORBIT){
        // Restore the ocean, land and cloud palettes on separate pulses.
        for(u16 j=34;j<=47;j++){
            u16 c=colors[j],when=j<40?105:j<44?176:247;
            if(f<when){
                u16 v=(j<40?j-33:j<44?j-38:j-41);
                colors[j]=v*0x222;
            }else if(f<when+12)colors[j]=c|0x666;
        }
    }else if(room==SPIN){
        static const u16 crystal[6]={0x200,0x422,0x844,0xc86,0xeca,0xeee};
        if(f>150)for(u16 j=1;j<=6;j++)colors[j]=crystal[j-1];
        if(f>=245&&f<263)
            for(u16 j=1;j<=31;j++)colors[j]|=f<251?0xaaa:0x444;
    }else if(room==FALL && ((f+106)%174)<90){
        for(u16 i=1;i<32;i+=3)colors[i]=(colors[i]&0xeee)|0x00c;
    }
}

// Use an opaque foreground for 14 frames while replacing the entire lower
// 48 KiB of VRAM. Audio advances every frame, including under the shutter.
static void curtain(u16 frame,const u16 *dest,u16 target){
    u16 *p=lines;
    static const u16 streak[3][13]={
       {0,0x200,0x400,0x620,0x820,0xa40,0xc60,0xe80,0xea0,0xec0,0xee6,0xeec,0xeee},
       {0,0x202,0x204,0x206,0x208,0x20a,0x22c,0x24e,0x26e,0x0ae,0x2ce,0x8ee,0xeee},
       {0,0x202,0x402,0x624,0x646,0x868,0xa6a,0xa8c,0x8ae,0x6ce,0x8ee,0xcee,0xeee}};
    u16 style=target==FIRE||target==SPIN?1:target==ORBIT||target==TEMPLE||target==ROAD?2:0;
    for(s16 y=0;y<224;y++){
        s16 dist=y<112?112-y:y-112;
        *p++=-318+frame*36-(dist*3>>2);
        *p++=0;
    }
    ns=0;sprite(0,240,0,SP+2044);sat[1]=0;
    blank();CMD=0x40000010;DAT=0;DAT=0;
    dma(VC(0xd800),sat,ns*4);
    dma(VC(0xdc00),lines,448);
    if(!frame){
        // Dedicated tiles between the end of SAT (80 x 8 bytes) and HScroll.
        dma(0xc0000000,streak[style],13);
        dma(VC(0xda80),blitz,192);
        dma(VC(0xc000),blitz+192,1792);
    }
    else if(frame<=12){
        u16 f=frame-1;
        const u16 *m=pages+target*2752;
        dma(VC(f*4096),dest+f*2048,2048);
        dma(VC(0xf000+f*288),m+f*144,144);
        if(f<11)dma(VC(0xd000+f*192),m+1728+f*96,f==10?64:96);
    }
    else dma(VC(0xe000),target==SPIN?rotor:dest+MAP+2048,2048-(target==SPIN?256:0));
}
static void show(u16 room,u16 t,u16 local,u16 sec,u16 power,const u16 *data,u16 reveal,u16 pos,u16 clock){
    u16 kick=cue[t][1],hit=cue[t][2],accent=cue[t][3];
    lighting(data+COL,room,t,sec,kick,hit);
    u16 f=pos-film[sec].start;
    tone(room,f,kick);
    raster(room,t+clock,room==ROAD?f:(room==CODA&&local>575?575:local),kick,accent);
    perform(pos,power);
    if(room==SPIN && (reveal||local==1)){
        ns=0;sprite(0,240,0,SP+2044);sat[1]=0;
    }
    blank();
    dma(0xc0000000,colors,64);
    CMD=0x40000010;DAT=vert[0];DAT=vert[1];
    dma(VC(0xd800),sat,ns*4);dma(VC(0xdc00),lines,448);
    if(reveal)dma(VC(0xc000),data+MAP,room==FALL?2048:1792);
    else if(room==ORBIT){
        u16 f=local-1;
        u32 offset=((u32)((f>>1)%192)<<12)+((f&1)<<11);
        dma(VC(32768+((f&3)<<12)),planet+offset,2048);
    }else if(room==CODA&&f==492){
        dma(VC(0xf000),pages+35072,1728);
    }else if(room==WORKS&&f==0){
        dma(VC(0xd000),pages+2752*WORKS+1728,1024);
    }else if(room==WORKS&&(f==84||f==243)){
        dma(VC(0xd000),pages+33024+(f==243?1024:0),1024);
    }else if(room==SPIN){
        if(local&1)dma(VC(1400*32),prism+(u32)((local>>1)&127)*1600,1600);
        else dma(VC(0xe000),rotor+(u32)((local>>1)%192)*1792,1792);
    }
}
#ifndef SOLO
#define SOLO 255
#endif
static u16 input(void){
    u16 k=(~PAD)&48;
    PAD=0;__asm__ volatile("nop\n\tnop\n\tnop\n\tnop");
    k|=((~PAD)&32)<<1;
    PAD=64;return k;
}
void run(void){
    setup();
    u16 room=SOLO==255?SEA:SOLO;
    const u16 *m=pages+room*2752;
    upload(0xd000,m+1728,1024);upload(0xf000,m,1728);upload(0xfd80,fly+1728,320);
    const u16 *data=scenes+WORLD*room;
    upload(0,data,MAP);upload(0xc000,data+MAP,2048);upload(0xe000,data+MAP+2048,2048);
    for(u16 i=0;i<16;i++)colors[48+i]=fixed[i];
    start_audio(patches,sizeof patches/3);
    reg(1,0x54);
    u16 hide=0,t=0,cut=0,manual=0,wipe=0,old=0,local=0,done=0,replay=0,clock=0;
    const u8 *seq=score;
    for(;;){
        u16 keys=input(),down=keys&~old;old=keys;
        if((down&64)&&!wipe&&done){
            manual=0;cut=0;hide=0;replay=1;
            room=SEA;data=scenes;wipe=1;
        }
        if(!done&&(down&16)&&!wipe)manual=(manual+1)%13;
        if(down&32)hide^=1;
        if(!done && cut<11 && film[cut+1].start<=t+14)cut++;
        u16 target=manual?film[manual-1].room:(SOLO==255?film[cut].room:SOLO);
        if(!wipe&&room!=target){
            room=target;data=scenes+WORLD*room;wipe=1;
        }
        if(wipe&&wipe<=14){
            curtain(wipe-1,data,room);wipe++;local=0;
            if(replay&&wipe==15){
                replay=0;t=0;done=0;clock=0;seq=score;
                sound_frame(patches,sizeof patches/3,(const u8[]){0,0});
                continue;
            }
        }else{
            u16 scene=manual?manual-1:cut;
            if(SOLO!=255)for(u16 j=0;j<12;j++)if(film[j].room==room)scene=j;
            u16 span=film[scene+1].start-film[scene].start;
            u16 f=local;
            if(f>=span-14&&scene!=11)f%=(span-14);
            if(scene==11&&f>=span)f=612+(f-612)%60;
            show(room,t,local,scene,hide,data,wipe,film[scene].start+f,clock);
            local++;if(room==CODA&&local>=672)local=612;wipe=0;
        }
        if(done){
            if(!replay)clock++;
            continue;
        }
        u16 n=*seq++;sound_frame(seq,n,hits[t]);seq+=3*n;
        if(++t==SCORE_FRAMES){
            t--;done=1;
        }
    }
}
