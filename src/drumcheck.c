#include "hw.h"
#include "dac.h"
void run(void){
    static const u8 patch[]={1,182,192,0,42,128,0,43,128};
    setup();start_audio(patch,3);reg(1,0x54);
    for(u16 t=0;;t++){
        u8 st[2]={0};
        if(t%30==0){st[0]=(t/30)%8+1;}
        blank();CMD=0xc0000000;DAT=t%30==0?0xaaa:0;
        sound_frame(0,0,st);
    }
}
