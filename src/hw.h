typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned long u32;
#define IO(t,p) (*(volatile t*)(p))
#define CT IO(u16,0xc00004)
#define CMD IO(u32,0xc00004)
#define DAT IO(u16,0xc00000)
#define PSG IO(u8,0xc00011)
#define PAD IO(u8,0xa10003)
#define YM IO(u8,0xa04000)
#define VC(a) (0x40000000UL|((u32)((a)&0x3fff)<<16)|(((a)>>14)&3))
static inline void reg(u16 r,u16 v){CT=0x8000|(r<<8)|v;}
static inline void addr(u16 a){CMD=VC(a);}
static inline void upload(u16 a,const u16 *s,u16 count){
    addr(a);
    while(count--) DAT=*s++;
}
static inline void blank(void){
    while(CT&8){}
    while(!(CT&8)){}
}
static void setup(void){
    static const u8 regs[]={4,0x14,0x30,0x3c,7,0x6c,0,1,0,0,255,3,0x81,0x37,0,2,1,0,0};
    (void)CT;
    for(u16 i=0;i<sizeof regs;i++)reg(i,regs[i]);
    addr(0);
    for(u16 i=0;i<32768;i++) DAT=0;
    CMD=0x40000010;
    for(u16 i=0;i<40;i++) DAT=0;
    IO(u8,0xa10009)=64; PAD=64;
    PSG=0x9f;PSG=0xbf;PSG=0xdf;PSG=0xff;
}
static void play(const u8 *p,u16 n){
    while(n--){
        u8 b=*p++,r=*p++,v=*p++;
        if(b==2) PSG=v;
        else {
            volatile u8 *port=(volatile u8*)0xa04000+2*b;
            while(YM&128){}
            *port=r;
            while(YM&128){}
            port[1]=v;
        }
    }
}
