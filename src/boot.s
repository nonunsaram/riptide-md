    .section .text.keepboot,"ax"
    .long 0x00fffffc, reset
    .rept 62
    .long fault
    .endr
    .org 0x200
reset:
    move.w #0x2700,%sr
    move.w #0x100,0xa11100
    move.w #0x100,0xa11200
    move.b 0xa10001,%d0
    and.b #15,%d0
    beq.s 1f
    move.l #0x53454741,0xa14000
1:  btst #0,0xa11100
    bne.s 1b
    lea 0xff0000,%a0
    move.w #16383,%d0
2:  clr.l (%a0)+
    dbra %d0,2b
    jsr run
fault:
    bra.s fault
