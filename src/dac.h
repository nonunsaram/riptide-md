// Z80 executes entirely out of local 8 KiB RAM, even during VDP DMA.
#define BUS IO(u16,0xa11100)
#define RESETZ IO(u16,0xa11200)
#define ZMEM(offset) IO(u8,0xa00000+(offset))
__asm__(".section .rodata\n.balign 4\ndrums:\n.incbin \"build/drums.bin\"\n.text\n");
extern const u8 drums[];
static void start_audio(const u8 *patch,u16 count){
    // On entry boot.s has stopped the Z80 and owns the bus.
    for(u16 i=0;i<8192;i++)ZMEM((u32)i)=drums[i];
    RESETZ=0;
    for(volatile u16 delay=0;delay<32;delay++){}
    RESETZ=256;
    while(BUS&256){}
    play(patch,count);
    while(YM&128){}
    YM=0x2a;
    BUS=0;
}
static void sound_frame(const u8 *seq,u16 n,const u8 *hit){
    static const u8 pages[]={0,1,6,11,14,17,18,23,25};
    if(!(n|hit[0]|hit[1]))return;
    BUS=256;
    while(BUS&256){}
    play(seq,n);
    if(hit[0])ZMEM(240)=pages[hit[0]];
    if(hit[1])ZMEM(241)=pages[hit[1]];
    while(YM&128){}
    YM=0x2a;  // restore the DAC data port before the mixer resumes
    BUS=0;
}
