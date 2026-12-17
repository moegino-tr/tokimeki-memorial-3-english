"""Legend Hill narrations in Demos and the original Free Talk recordings."""
import hashlib
import struct

import captions
import extras
import lexicon
import menu


# The narration selector uses 1..8 (0 is the silent sequence). The video
# decoder counts from 0. The ninth recording on this disc is a separate
# short message from Kanda. This does not add it to the Free Talk menu.
SPEAKERS = (tuple(('legend', name) for name in lexicon.GIVEN[:8]) +
            tuple(('interview', name) for name in extras.CAST[:8]) +
            (('message', extras.CAST[0]),))
DURATIONS = (539, 508, 483, 524, 584, 525, 492, 542,
             307, 521, 547, 790, 640, 771, 330, 733, 186)
CODE_HASH = 'cf17a64a697dc8c533ba72edb6a973caa91eb74d30f0aefb05ddc14987b1d84e'
BASE = 0x100000
ENTRY, TALK, HEADS = 0x3edc0, 0x3ee08, 0x3ef90

# Start, first usable byte and exclusive end of a compressed menu image.
# The patches in menu and extras ran first. Some of the English artwork
# compresses much better, leaving zeroes after the ATP end-of-stream code.
# Keep the alignment gap *after* each original image completely intact.
SLOTS = (
    (0x271d0, 0x27b60, 0x280b5), (0x280c0, 0x28820, 0x28b00),
    (0x38880, 0x39050, 0x3964c), (0x3ec20, ENTRY, 0x3f7c1),
    (0x3f7d0, 0x3fbf0, 0x402de), (0x402e0, 0x405a0, 0x40b24),
    (0x46700, 0x46c30, 0x47340), (0x47340, 0x478d0, 0x47ff3),
    (0x4dac0, 0x4df90, 0x4e2ba), (0x4e2c0, 0x4e5d0, 0x4eba2),
    (0x4ebb0, 0x4eef0, 0x4f309), (0x58cd0, 0x59150, 0x59801),
    (0x59810, 0x59b90, 0x5a229), (0x5aa70, 0x5ae90, 0x5b168),
    (0x623f0, 0x625d0, 0x62a83), (0x62a90, 0x62f60, 0x631ee),
)

# First entry: the game starts the voice on tick 60. Preserve the two
# displaced instructions that decide when to advance the visual sequence.
# Second entry: run the video decoder first. Only draw during playback
# (state 3), on the decoded MPEG picture count at 29.97 fps. Preserve its
# return value on skip or completion. Both paths look up the current cue
# from scratch so a replay, a skip or a dropped frame cannot cause drift.
# The translucent panel sits behind the text, clear of the speaker's face.
# Restore shared font settings and clipping bounds after drawing.
PROGRAM = (
    0x27bdfff0,  # 13edc0  addiu sp,sp,-16
    0xffbf0008,  # 13edc4  sd ra,8(sp)
    0x3c0a0017,  # 13edc8  lui t2,0x17
    0x914aaa6c,  # 13edcc  lbu t2,-21908(t2)
    0x864900b8,  # 13edd0  lh t1,184(s2)
    0x254affff,  # 13edd4  addiu t2,t2,-1
    0x2d4b0008,  # 13edd8  sltiu t3,t2,8
    0x11600005,  # 13eddc  beqz t3,13edf4
    0x2529ffc4,  # 13ede0  addiu t1,t1,-60
    0x05200003,  # 13ede4  bltz t1,13edf4
    0x000a5080,  # 13ede8  sll t2,t2,0x2
    0x0c04fb9a,  # 13edec  jal 13ee68
    0x00000000,  # 13edf0  nop
    0x864200b8,  # 13edf4  lh v0,184(s2)
    0xdfbf0008,  # 13edf8  ld ra,8(sp)
    0x284200b5,  # 13edfc  slti v0,v0,181
    0x03e00008,  # 13ee00  jr ra
    0x27bd0010,  # 13ee04  addiu sp,sp,16
    0x27bdfff0,  # 13ee08  addiu sp,sp,-16
    0xffbf0008,  # 13ee0c  sd ra,8(sp)
    0x0c0484d6,  # 13ee10  jal 121358
    0x00000000,  # 13ee14  nop
    0xffa20000,  # 13ee18  sd v0,0(sp)
    0x1440000e,  # 13ee1c  bnez v0,13ee58
    0x3c0b0018,  # 13ee20  lui t3,0x18
    0x916ccf44,  # 13ee24  lbu t4,-12476(t3)
    0x240d0003,  # 13ee28  li t5,3
    0x158d000a,  # 13ee2c  bne t4,t5,13ee58
    0x8d6acf40,  # 13ee30  lw t2,-12480(t3)
    0x2d4c0009,  # 13ee34  sltiu t4,t2,9
    0x11800007,  # 13ee38  beqz t4,13ee58
    0x8d6bcf64,  # 13ee3c  lw t3,-12444(t3)
    0x11600005,  # 13ee40  beqz t3,13ee58
    0x254a0008,  # 13ee44  addiu t2,t2,8
    0x8d690004,  # 13ee48  lw t1,4(t3)
    0x000a5080,  # 13ee4c  sll t2,t2,0x2
    0x0c04fb9a,  # 13ee50  jal 13ee68
    0x00094840,  # 13ee54  sll t1,t1,0x1
    0xdfa20000,  # 13ee58  ld v0,0(sp)
    0xdfbf0008,  # 13ee5c  ld ra,8(sp)
    0x03e00008,  # 13ee60  jr ra
    0x27bd0010,  # 13ee64  addiu sp,sp,16
    0x3c080014,  # 13ee68  lui t0,0x14
    0x010a4021,  # 13ee6c  addu t0,t0,t2
    0x8d08ef90,  # 13ee70  lw t0,-4208(t0)
    0x11000007,  # 13ee74  beqz t0,13ee94
    0x00000000,  # 13ee78  nop
    0x950a0000,  # 13ee7c  lhu t2,0(t0)
    0x012a582b,  # 13ee80  sltu t3,t1,t2
    0x15600005,  # 13ee84  bnez t3,13ee9c
    0x8d0c000c,  # 13ee88  lw t4,12(t0)
    0x1580fffb,  # 13ee8c  bnez t4,13ee7c
    0x25080010,  # 13ee90  addiu t0,t0,16
    0x03e00008,  # 13ee94  jr ra
    0x00000000,  # 13ee98  nop
    0x8d0a0004,  # 13ee9c  lw t2,4(t0)
    0x1140fffc,  # 13eea0  beqz t2,13ee94
    0x00000000,  # 13eea4  nop
    0x27bdffc0,  # 13eea8  addiu sp,sp,-64
    0xffbf0018,  # 13eeac  sd ra,24(sp)
    0xffb00010,  # 13eeb0  sd s0,16(sp)
    0x01008025,  # 13eeb4  move s0,t0
    0x3c0e0090,  # 13eeb8  lui t6,0x90
    0x3c0f005f,  # 13eebc  lui t7,0x5f
    0xddc27050,  # 13eec0  ld v0,28752(t6)
    0xddc37058,  # 13eec4  ld v1,28760(t6)
    0xddd87060,  # 13eec8  ld t8,28768(t6)
    0xddf94dc0,  # 13eecc  ld t9,19904(t7)
    0xffa20020,  # 13eed0  sd v0,32(sp)
    0xffa30028,  # 13eed4  sd v1,40(sp)
    0xffb80030,  # 13eed8  sd t8,48(sp)
    0xffb90038,  # 13eedc  sd t9,56(sp)
    0x24040026,  # 13eee0  li a0,38
    0x240500b4,  # 13eee4  li a1,180
    0x24060234,  # 13eee8  li a2,564
    0x24070022,  # 13eeec  li a3,34
    0x3c08641c,  # 13eef0  lui t0,0x641c
    0x35081014,  # 13eef4  ori t0,t0,0x1014
    0x0c084a58,  # 13eef8  jal 212960
    0x2409002b,  # 13eefc  li t1,43
    0x3c083f80,  # 13ef00  lui t0,0x3f80
    0x44886000,  # 13ef04  mtc1 t0,$f12
    0x44886800,  # 13ef08  mtc1 t0,$f13
    0x0c0bfbb0,  # 13ef0c  jal 2feec0
    0x00000000,  # 13ef10  nop
    0x8e070008,  # 13ef14  lw a3,8(s0)
    0x10e00006,  # 13ef18  beqz a3,13ef34
    0x2404002c,  # 13ef1c  li a0,44
    0x92050003,  # 13ef20  lbu a1,3(s0)
    0x00052840,  # 13ef24  sll a1,a1,0x1
    0x240600b6,  # 13ef28  li a2,182
    0x0c0bfaf8,  # 13ef2c  jal 2febe0
    0x2408ffff,  # 13ef30  li t0,-1
    0x8e070004,  # 13ef34  lw a3,4(s0)
    0x2404002c,  # 13ef38  li a0,44
    0x92050002,  # 13ef3c  lbu a1,2(s0)
    0x00052840,  # 13ef40  sll a1,a1,0x1
    0x240600c6,  # 13ef44  li a2,198
    0x0c0bfaf8,  # 13ef48  jal 2febe0
    0x2408ffff,  # 13ef4c  li t0,-1
    0xdfa20020,  # 13ef50  ld v0,32(sp)
    0xdfa30028,  # 13ef54  ld v1,40(sp)
    0xdfb80030,  # 13ef58  ld t8,48(sp)
    0xdfb90038,  # 13ef5c  ld t9,56(sp)
    0x3c0e0090,  # 13ef60  lui t6,0x90
    0x3c0f005f,  # 13ef64  lui t7,0x5f
    0xfdc27050,  # 13ef68  sd v0,28752(t6)
    0xfdc37058,  # 13ef6c  sd v1,28760(t6)
    0xfdd87060,  # 13ef70  sd t8,28768(t6)
    0xfdf94dc0,  # 13ef74  sd t9,19904(t7)
    0xdfb00010,  # 13ef78  ld s0,16(sp)
    0xdfbf0018,  # 13ef7c  ld ra,24(sp)
    0x03e00008,  # 13ef80  jr ra
    0x27bd0040,  # 13ef84  addiu sp,sp,64
    0x00000000,  # 13ef88  nop
    0x00000000,  # 13ef8c  nop
)


def tracks():
    return captions.read_cues('voices.csv', SPEAKERS, DURATIONS,
                              columns=('recording', 'speaker'), pauses=True)


def localize(data, checksum):
    if (len(data) != 260*2048 or checksum(data[:-4]) != data[-4:]
            or hashlib.sha256(data[:0x25000]).hexdigest() != CODE_HASH):
        raise ValueError('Unexpected title code for subtitles')
    if (struct.unpack_from('<2I', data, 0x18c70) != (0x864200b8, 0x284200b5)
            or struct.unpack_from('<2I', data, 0x112a4) != (0x0c0484d6, 0)
            or len(PROGRAM)*4 != HEADS-ENTRY or len(SPEAKERS) != 17):
        raise ValueError('Unexpected title subtitle hook')
    free = []
    for start, pos, end in SLOTS:
        # Decode *without* the entire proposed storage area. The decoder
        # requires the terminator even when the output buffer is full.
        if (any(data[pos:end]) or menu.unpack(data[start:pos]) != menu.unpack(data[start:end])):
            raise ValueError(f'No room for captions after image at {start:#x}')
        free.append((HEADS+0x50 if pos == ENTRY else pos, end))
    struct.pack_into(f'<{len(PROGRAM)}I', data, ENTRY, *PROGRAM)
    struct.pack_into('<2I', data, 0x18c70, 0x0c000000 | (BASE+ENTRY) >> 2, 0)
    struct.pack_into('<I', data, 0x112a4, 0x0c000000 | (BASE+TALK) >> 2)

    # Keep each cue list and its text together. Place the largest lists
    # first, in the smallest space that fits. The pointer order stays fixed.
    sizes = [(len(captions.pack([rows], 0)[1]), i, rows) for i, rows in enumerate(tracks())]
    for size, i, rows in sorted(sizes, reverse=True):
        choices = [(limit-pos, pos, limit) for pos, limit in free if size <= limit-pos]
        if not choices:
            raise ValueError(f'No room for {SPEAKERS[i]} captions')
        _, pos, limit = min(choices)
        free.remove((pos, limit))
        free.append(((pos+size+15) & ~15, limit))
        heads, bank = captions.pack([rows], BASE+pos)
        struct.pack_into('<I', data, HEADS+i*4, heads[0])
        data[pos:pos+size] = bank

    for start, pos, end in SLOTS:
        if menu.unpack(data[start:pos]) != menu.unpack(data[start:end]):
            raise ValueError(f'Subtitles changed image at {start:#x}')
    data[-4:] = checksum(data[:-4])
