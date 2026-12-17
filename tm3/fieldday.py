"""Sports Day PA announcements and the starter's calls."""
import struct

import captions
import minivoices


# Background announcements in the three Sports Day minigames. They are
# not dialogue commands. Follow the game's voice selection, so the same
# caption routine also works when the player restarts after a false start.
TRACKS = (('start', 'marks'), ('start', 'set'), ('dash', 'PA'),
          ('three-legged', 'PA'), ('tug-of-war', 'PA'))
DURATIONS = (15, 15, 126, 118, 119)
# The shared overlay loads at 0x100000. The three events at 0x110000
# all call its fade routine at layer 47 once per frame. The first two use
# the same dispatcher. The tug-of-war calls it after the game update.
HOOK, FRAME = 0x10cb80, 0x10ccd0
STATE, CUES = 0x10cd40, 0x10cd70
# Frame, voice/stop call sites and instructions in their delay slots.
EVENTS = {
    2108: (0x3554, ((0x3644, 0x24041516), (0x3768, 0x3484011c),
                    (0x3800, 0x2404ffff), (0x3c88, 0x2404ffff),
                    (0x3f18, 0x34840118), (0x41b0, 0x34840119), (0x4774, 0x27bd0030))),
    2336: (0x411c, ((0x420c, 0x24041516), (0x4340, 0x3484011d),
                    (0x43d8, 0x2404ffff), (0x4818, 0x2404ffff),
                    (0x49c8, 0x27bd0020), (0x4b90, 0x34840119))),
    2644: (0x131c, ((0x0108, 0x2404ffff), (0x0bfc, 0x24041516),
                    (0x0d10, 0x3484011e), (0x0dc8, 0x2404ffff), (0x1554, 0x34840119))),
}
# Keep the voice parameter, return address and all delay slots. Keep
# the announcement clock separate from the simulation. Restore the
# original font and clipping rectangle before calling the fade routine.
PROGRAM = (
    0x3c080011,  # 10cb80  lui t0,0x11
    0x2508cd40,  # 10cb84  addiu t0,t0,-12992
    0xad000000,  # 10cb88  sw zero,0(t0)
    0x3c0900a1,  # 10cb8c  lui t1,0xa1
    0x35290118,  # 10cb90  ori t1,t1,0x118
    0x00894823,  # 10cb94  subu t1,a0,t1
    0x2d2a0007,  # 10cb98  sltiu t2,t1,7
    0x11400005,  # 10cb9c  beqz t2,10cbb4
    0x00094880,  # 10cba0  sll t1,t1,0x2
    0x01284821,  # 10cba4  addu t1,t1,t0
    0x8d2a0008,  # 10cba8  lw t2,8(t1)
    0xad000004,  # 10cbac  sw zero,4(t0)
    0xad0a0000,  # 10cbb0  sw t2,0(t0)
    0x0807bf54,  # 10cbb4  j 1efd50
    0x00000000,  # 10cbb8  nop
    0x3c080011,  # 10cbbc  lui t0,0x11
    0x2508cd40,  # 10cbc0  addiu t0,t0,-12992
    0x8d0a0000,  # 10cbc4  lw t2,0(t0)
    0x1140003e,  # 10cbc8  beqz t2,10ccc4
    0x8d090004,  # 10cbcc  lw t1,4(t0)
    0x954b0000,  # 10cbd0  lhu t3,0(t2)
    0x012b582b,  # 10cbd4  sltu t3,t1,t3
    0x15600006,  # 10cbd8  bnez t3,10cbf4
    0x00000000,  # 10cbdc  nop
    0x8d4b000c,  # 10cbe0  lw t3,12(t2)
    0x11600037,  # 10cbe4  beqz t3,10ccc4
    0xad000000,  # 10cbe8  sw zero,0(t0)
    0x254a0010,  # 10cbec  addiu t2,t2,16
    0xad0a0000,  # 10cbf0  sw t2,0(t0)
    0x25290001,  # 10cbf4  addiu t1,t1,1
    0xad090004,  # 10cbf8  sw t1,4(t0)
    0x27bdffc0,  # 10cbfc  addiu sp,sp,-64
    0xffbf0018,  # 10cc00  sd ra,24(sp)
    0xffaa0010,  # 10cc04  sd t2,16(sp)
    0x3c0e0090,  # 10cc08  lui t6,0x90
    0x3c0f005f,  # 10cc0c  lui t7,0x5f
    0xddc27050,  # 10cc10  ld v0,28752(t6)
    0xddc37058,  # 10cc14  ld v1,28760(t6)
    0xddd87060,  # 10cc18  ld t8,28768(t6)
    0xddf94dc0,  # 10cc1c  ld t9,19904(t7)
    0xffa20020,  # 10cc20  sd v0,32(sp)
    0xffa30028,  # 10cc24  sd v1,40(sp)
    0xffb80030,  # 10cc28  sd t8,48(sp)
    0xffb90038,  # 10cc2c  sd t9,56(sp)
    0x91420002,  # 10cc30  lbu v0,2(t2)
    0x00021040,  # 10cc34  sll v0,v0,0x1
    0x2444fff6,  # 10cc38  addiu a0,v0,-10
    0x24050005,  # 10cc3c  li a1,5
    0x00023023,  # 10cc40  negu a2,v0
    0x00063040,  # 10cc44  sll a2,a2,0x1
    0x24c60294,  # 10cc48  addiu a2,a2,660
    0x24070011,  # 10cc4c  li a3,17
    0x3c08641c,  # 10cc50  lui t0,0x641c
    0x35081014,  # 10cc54  ori t0,t0,0x1014
    0x0c084a58,  # 10cc58  jal 212960
    0x2409002b,  # 10cc5c  li t1,43
    0x3c023f80,  # 10cc60  lui v0,0x3f80
    0x44826000,  # 10cc64  mtc1 v0,$f12
    0x44826800,  # 10cc68  mtc1 v0,$f13
    0x0c0bfbb0,  # 10cc6c  jal 2feec0
    0x00000000,  # 10cc70  nop
    0xdfaa0010,  # 10cc74  ld t2,16(sp)
    0x2404002c,  # 10cc78  li a0,44
    0x91450002,  # 10cc7c  lbu a1,2(t2)
    0x00052840,  # 10cc80  sll a1,a1,0x1
    0x24060007,  # 10cc84  li a2,7
    0x8d470004,  # 10cc88  lw a3,4(t2)
    0x0c0bfaf8,  # 10cc8c  jal 2febe0
    0x2408ffff,  # 10cc90  li t0,-1
    0xdfa20020,  # 10cc94  ld v0,32(sp)
    0xdfa30028,  # 10cc98  ld v1,40(sp)
    0xdfb80030,  # 10cc9c  ld t8,48(sp)
    0xdfb90038,  # 10cca0  ld t9,56(sp)
    0x3c0e0090,  # 10cca4  lui t6,0x90
    0x3c0f005f,  # 10cca8  lui t7,0x5f
    0xfdc27050,  # 10ccac  sd v0,28752(t6)
    0xfdc37058,  # 10ccb0  sd v1,28760(t6)
    0xfdd87060,  # 10ccb4  sd t8,28768(t6)
    0xfdf94dc0,  # 10ccb8  sd t9,19904(t7)
    0xdfbf0018,  # 10ccbc  ld ra,24(sp)
    0x27bd0040,  # 10ccc0  addiu sp,sp,64
    0x03e00008,  # 10ccc4  jr ra
    0x00000000,  # 10ccc8  nop
    0x00000000,  # 10cccc  nop
    # Sports Day returns to the fade routine with its original layer.
    0x27bdfff0,  # 10ccd0  addiu sp,sp,-16
    0xffbf0000,  # 10ccd4  sd ra,0(sp)
    0x0c0432ef,  # 10ccd8  jal 10cbbc
    0x00000000,  # 10ccdc  nop
    0xdfbf0000,  # 10cce0  ld ra,0(sp)
    0x27bd0010,  # 10cce4  addiu sp,sp,16
    0x0804096a,  # 10cce8  j 1025a8
    0x2404002f,  # 10ccec  li a0,47
    # Draw the prizes before the caption. Preserve return values.
    0x27bdfff0,  # 10ccf0  addiu sp,sp,-16
    0xffbf0000,  # 10ccf4  sd ra,0(sp)
    0x0c044a94,  # 10ccf8  jal 112a50
    0x00000000,  # 10ccfc  nop
    0xdfbf0000,  # 10cd00  ld ra,0(sp)
    0x27bd0010,  # 10cd04  addiu sp,sp,16
    0x27bdffe0,  # 10cd08  addiu sp,sp,-32
    0xffbf0018,  # 10cd0c  sd ra,24(sp)
    0xffa20010,  # 10cd10  sd v0,16(sp)
    0x0c0432ef,  # 10cd14  jal 10cbbc
    0xffa30008,  # 10cd18  sd v1,8(sp)
    0xdfbf0018,  # 10cd1c  ld ra,24(sp)
    0xdfa20010,  # 10cd20  ld v0,16(sp)
    0xdfa30008,  # 10cd24  ld v1,8(sp)
    0x03e00008,  # 10cd28  jr ra
    0x27bd0020,  # 10cd2c  addiu sp,sp,32
)


def tracks():
    groups = captions.read_cues('field.csv', TRACKS, DURATIONS, columns=('event', 'voice'))
    if any(len(lines) != 1 for group in groups for _, lines in group):
        raise ValueError('Keep each Sports Day caption to a single line')
    return groups


def install(data, sector):
    if sector == 2082:
        # The final initialized data and score state precede 0x10cb80.
        # Use only the tail of this overlay, before the checksum.
        pointers, bank = captions.pack(tracks(), CUES)
        if (len(data) != 26*2048 or any(data[HOOK-0x100000:-4]) or
                HOOK+4*len(PROGRAM) > STATE or CUES+len(bank) > minivoices.SELECT or
                minivoices.SELECT+len(minivoices.SELECTOR)*4 > 0x100000+len(data)-4):
            raise ValueError('Sports Day subtitles exceed the shared overlay')
        struct.pack_into(f'<{len(PROGRAM)}I', data, HOOK-0x100000, *PROGRAM)
        struct.pack_into('<7I', data, STATE+8-0x100000, *pointers[:2], 0, 0, *pointers[2:])
        struct.pack_into(f'<{len(minivoices.SELECTOR)}I', data, minivoices.SELECT-0x100000,
                         *minivoices.SELECTOR)
        pos = CUES-0x100000
        data[pos:pos+len(bank)] = bank
    elif sector in EVENTS:
        frame, voices = EVENTS[sector]
        if struct.unpack_from('<II', data, frame) != (0x0c04096a, 0x2404002f):
            raise ValueError('Unexpected Sports Day display code')
        struct.pack_into('<I', data, frame, 0x0c000000 | FRAME >> 2)
        for offset, delay in voices:
            opcode = 0x08000000 if offset in (0x4774, 0x49c8) else 0x0c000000
            if struct.unpack_from('<II', data, offset) != (opcode | (0x1efd50 >> 2), delay):
                raise ValueError('Unexpected Sports Day announcement')
            struct.pack_into('<I', data, offset, opcode | HOOK >> 2)
