"""Daily calendar, names, centered notices and the two school speeches."""
import struct

import captions
import latin
import menu


# The auditorium voiceover plays behind the protagonist's thoughts.
# A single line above the normal dialogue box keeps the two separate.
# The script engine places voice 11 at 0x876aac. Advance on the date
# object's clock, clear when the slot changes, and stop at the final cue.
SPEECHES = (('school', 'entrance'), ('school', 'graduation'))
DURATIONS = (632, 364)
HUD = 0x39a100
NAME, TARGET, FRAME = 0x39c710, 0x39c750, 0x39c778
STATE = 0x39d1c0
CUES = STATE+0x20

# The game lays out the centered notification in two-byte Japanese
# characters. A nickname followed by a newly learned fact can run onto
# a second line in the middle of the word "birthday". Convert an
# all-English line only for drawing, after the game resolves the names.
# The old path is still valid for Japanese or mixed names, control
# codes, graphics, empty messages and text above the one-line limit.
MEASURE, POINTER, SCRATCH = 0x39c940, 0x39caa4, 0x39d820
LEARNED = (
    (': Saved!', 'You got ', "'s number!"),
    (': Birthday', 'You learned ', "'s birthday!"),
    (': Blood type', 'You learned ', "'s blood type!"),
    (': Club', 'You learned which club ', ' is in!'),
)
# SCRATCH holds the pointer, 48 bytes for decoded input, 48 more
# for output and four fixed records. Leave both versions independent
# of the live message queue at 0x90bfc8. Limit name expansion to 15.
MESSAGE = (
    0x3c040091,  # 39c940  lui a0,0x91
    0x2484bfc8,  # 39c944  addiu a0,a0,-16440
    0x3c08003a,  # 39c948  lui t0,0x3a
    0x2508d820,  # 39c94c  addiu t0,t0,-10208
    0xad040000,  # 39c950  sw a0,0(t0)
    0x25090008,  # 39c954  addiu t1,t0,8
    0x01205025,  # 39c958  move t2,t1
    0x00805825,  # 39c95c  move t3,a0
    0x00006025,  # 39c960  move t4,zero
    0x91620000,  # 39c964  lbu v0,0(t3)
    0x10400016,  # 39c968  beqz v0,39c9c4
    0x01491823,  # 39c96c  subu v1,t2,t1
    0x2c63002e,  # 39c970  sltiu v1,v1,46
    0x1060001b,  # 39c974  beqz v1,39c9e4
    0x2443ff7f,  # 39c978  addiu v1,v0,-129
    0x2c630002,  # 39c97c  sltiu v1,v1,2
    0x10600018,  # 39c980  beqz v1,39c9e4
    0x95650000,  # 39c984  lhu a1,0(t3)
    0x3c0d001d,  # 39c988  lui t5,0x1d
    0x240e0020,  # 39c98c  li t6,32
    0x95af7800,  # 39c990  lhu t7,30720(t5)
    0x2dc2007b,  # 39c994  sltiu v0,t6,123
    0x10400012,  # 39c998  beqz v0,39c9e4
    0x25ad0002,  # 39c99c  addiu t5,t5,2
    0x55e5fffb,  # 39c9a0  bnel t7,a1,39c990
    0x25ce0001,  # 39c9a4  addiu t6,t6,1
    0x25c2ffc6,  # 39c9a8  addiu v0,t6,-58
    0x50400001,  # 39c9ac  beqzl v0,39c9b4
    0x01406025,  # 39c9b0  move t4,t2
    0xa14e0000,  # 39c9b4  sb t6,0(t2)
    0x256b0002,  # 39c9b8  addiu t3,t3,2
    0x1000ffe9,  # 39c9bc  b 39c964
    0x254a0001,  # 39c9c0  addiu t2,t2,1
    0x112a0007,  # 39c9c4  beq t1,t2,39c9e4
    0x24050020,  # 39c9c8  li a1,32
    0x9142ffff,  # 39c9cc  lbu v0,-1(t2)
    0x14450006,  # 39c9d0  bne v0,a1,39c9ec
    0x00000000,  # 39c9d4  nop
    0x254affff,  # 39c9d8  addiu t2,t2,-1
    0x152afffb,  # 39c9dc  bne t1,t2,39c9cc
    0x00000000,  # 39c9e0  nop
    0x080c3ce2,  # 39c9e4  j 30f388
    0x00000000,  # 39c9e8  nop
    0x11800030,  # 39c9ec  beqz t4,39cab0
    0xa1400000,  # 39c9f0  sb zero,0(t2)
    0x01891023,  # 39c9f4  subu v0,t4,t1
    0x2442ffff,  # 39c9f8  addiu v0,v0,-1
    0x2c42000f,  # 39c9fc  sltiu v0,v0,15
    0x1040002b,  # 39ca00  beqz v0,39cab0
    0x250d0068,  # 39ca04  addiu t5,t0,104
    0x250e01a8,  # 39ca08  addiu t6,t0,424
    0x01a01825,  # 39ca0c  move v1,t5
    0x01802825,  # 39ca10  move a1,t4
    0x90620000,  # 39ca14  lbu v0,0(v1)
    0x90a60000,  # 39ca18  lbu a2,0(a1)
    0x14460019,  # 39ca1c  bne v0,a2,39ca84
    0x24630001,  # 39ca20  addiu v1,v1,1
    0x1440fffb,  # 39ca24  bnez v0,39ca14
    0x24a50001,  # 39ca28  addiu a1,a1,1
    0x250f0038,  # 39ca2c  addiu t7,t0,56
    0x25a30010,  # 39ca30  addiu v1,t5,16
    0x01e05025,  # 39ca34  move t2,t7
    0x90620000,  # 39ca38  lbu v0,0(v1)
    0x10400004,  # 39ca3c  beqz v0,39ca50
    0x24630001,  # 39ca40  addiu v1,v1,1
    0xa1420000,  # 39ca44  sb v0,0(t2)
    0x1000fffb,  # 39ca48  b 39ca38
    0x254a0001,  # 39ca4c  addiu t2,t2,1
    0x91220000,  # 39ca50  lbu v0,0(t1)
    0x25290001,  # 39ca54  addiu t1,t1,1
    0xa1420000,  # 39ca58  sb v0,0(t2)
    0x152cfffc,  # 39ca5c  bne t1,t4,39ca50
    0x254a0001,  # 39ca60  addiu t2,t2,1
    0x25a30030,  # 39ca64  addiu v1,t5,48
    0x90620000,  # 39ca68  lbu v0,0(v1)
    0x24630001,  # 39ca6c  addiu v1,v1,1
    0xa1420000,  # 39ca70  sb v0,0(t2)
    0x5440fffc,  # 39ca74  bnezl v0,39ca68
    0x254a0001,  # 39ca78  addiu t2,t2,1
    0x10000006,  # 39ca7c  b 39ca98
    0x01e04825,  # 39ca80  move t1,t7
    0x25ad0050,  # 39ca84  addiu t5,t5,80
    0x15aeffe0,  # 39ca88  bne t5,t6,39ca0c
    0x00000000,  # 39ca8c  nop
    0x10000007,  # 39ca90  b 39cab0
    0x00000000,  # 39ca94  nop
    0xad090000,  # 39ca98  sw t1,0(t0)
    0x03e00008,  # 39ca9c  jr ra
    0x01491023,  # 39caa0  subu v0,t2,t1
    0x3c02003a,  # 39caa4  lui v0,0x3a
    0x03e00008,  # 39caa8  jr ra
    0x8c42d820,  # 39caac  lw v0,-10208(v0)
    0x250df390,  # 39cab0  addiu t5,t0,-3184
    0x25ae0060,  # 39cab4  addiu t6,t5,96
    0x91a20000,  # 39cab8  lbu v0,0(t5)
    0x91a30001,  # 39cabc  lbu v1,1(t5)
    0x01225821,  # 39cac0  addu t3,t1,v0
    0x01436023,  # 39cac4  subu t4,t2,v1
    0x018b2823,  # 39cac8  subu a1,t4,t3
    0x24a5ffff,  # 39cacc  addiu a1,a1,-1
    0x2ca50023,  # 39cad0  sltiu a1,a1,35
    0x10a00020,  # 39cad4  beqz a1,39cb58
    0x01202825,  # 39cad8  move a1,t1
    0x25a30002,  # 39cadc  addiu v1,t5,2
    0x90620000,  # 39cae0  lbu v0,0(v1)
    0x90a60000,  # 39cae4  lbu a2,0(a1)
    0x1446001b,  # 39cae8  bne v0,a2,39cb58
    0x24a50001,  # 39caec  addiu a1,a1,1
    0x14abfffb,  # 39caf0  bne a1,t3,39cae0
    0x24630001,  # 39caf4  addiu v1,v1,1
    0x01802825,  # 39caf8  move a1,t4
    0x25a30008,  # 39cafc  addiu v1,t5,8
    0x90620000,  # 39cb00  lbu v0,0(v1)
    0x90a60000,  # 39cb04  lbu a2,0(a1)
    0x14460013,  # 39cb08  bne v0,a2,39cb58
    0x24a50001,  # 39cb0c  addiu a1,a1,1
    0x1440fffb,  # 39cb10  bnez v0,39cb00
    0x24630001,  # 39cb14  addiu v1,v1,1
    0x25090038,  # 39cb18  addiu t1,t0,56
    0x25a30014,  # 39cb1c  addiu v1,t5,20
    0x01205025,  # 39cb20  move t2,t1
    0x90620000,  # 39cb24  lbu v0,0(v1)
    0x10400004,  # 39cb28  beqz v0,39cb3c
    0x24630001,  # 39cb2c  addiu v1,v1,1
    0xa1420000,  # 39cb30  sb v0,0(t2)
    0x1000fffb,  # 39cb34  b 39cb24
    0x254a0001,  # 39cb38  addiu t2,t2,1
    0x91620000,  # 39cb3c  lbu v0,0(t3)
    0x256b0001,  # 39cb40  addiu t3,t3,1
    0xa1420000,  # 39cb44  sb v0,0(t2)
    0x156cfffc,  # 39cb48  bne t3,t4,39cb3c
    0x254a0001,  # 39cb4c  addiu t2,t2,1
    0x1000ffd1,  # 39cb50  b 39ca98
    0xa1400000,  # 39cb54  sb zero,0(t2)
    0x25ad0020,  # 39cb58  addiu t5,t5,32
    0x15aeffd6,  # 39cb5c  bne t5,t6,39cab8
    0x00000000,  # 39cb60  nop
    0x1000ffcc,  # 39cb64  b 39ca98
    0x00000000,  # 39cb68  nop
    0x00000000,  # 39cb6c  nop
)


def notices():
    table = bytearray(104)
    if len(LEARNED) != 4:
        raise ValueError('Expected four address book notices')
    for key, before, after in LEARNED:
        if len(before)+15+len(after) > 46:
            raise ValueError('Long address book notice')
        for field, size in ((key, 16), (before, 32), (after, 32)):
            if not field.isascii() or not field.isprintable() or not 0 < len(field) < size:
                raise ValueError('Invalid address book notice')
            table.extend(field.encode().ljust(size, b'\0'))
    return table


# These pairs flank live commands in both hobby scripts. Preserve the
# commands at their original offsets, substituting the English labels
# only if the resolved name and both surrounding fragments fit.
DISCOVERIES = 0x39cbb0


def discoveries():
    data = bytearray()
    for start, end, label in ((b'+  ', b' (topic)', b'New topic: '),
                              (b'[', b'] new site!', b'New site: '),
                              (b'Spot: ', b' found!', b'New spot: ')):
        data.extend(struct.pack('<BB6s12s12s', len(start), len(end), start, end, label))
    return data


# On three Electric Town dates the original plays Rika and a distant
# voice while printing only timed dots. At the door the voice plays
# over the protagonist's thoughts. Preserve those beats, with the same
# single-line caption as the speeches. Several recordings also have
# a normal spoken line elsewhere, so require the expected command or
# English dot immediately following the recording in the script.
HEARD, PLAY, QUIET, LIST = 0x39e410, 0x39e470, 0x39e478, 0x39e500
DAYS, WORDS = 0x42a0f0, 0x42aca0
# Sound bank, track number, display time in tenths. Use a 1.5 second
# minimum for a short interjection unless the next voice comes first.
DISTANT = (
    ('B', 5261, 42), ('Z', 4, 26), ('B', 1418, 26), ('Z', 6, 15),
    ('B', 1412, 62), ('Z', 7, 33), ('Z', 8, 38), ('B', 1435, 23),
    ('Z', 9, 18), ('B', 1436, 21),
    ('B', 6211, 15), ('C', 4142, 15), ('D', 4603, 15),
    ('D', 6182, 15), ('G', 1122, 15),
)
# The frame fallback checks the currently playing voice slot.
# Muted voices use the same clock without starting any sound. Both
# entries tail-call their own original routine with its
# incoming arguments. fp is the address of the voice command, even
# when the game parks the cursor there to wait for audio. Only the
# fixed sixteen-byte commands above have a matching voice and suffix.
SELECTOR = (
    0x8d4c0014,  # 39e410  lw t4,20(t2)
    0x1180000d,  # 39e414  beqz t4,39e44c
    0x8d4b0018,  # 39e418  lw t3,24(t2)
    0x8d890000,  # 39e41c  lw t1,0(t4)
    0x15600007,  # 39e420  bnez t3,39e440
    0x01204025,  # 39e424  move t0,t1
    0x918b0005,  # 39e428  lbu t3,5(t4)
    0x3c080087,  # 39e42c  lui t0,0x87
    0x010b4021,  # 39e430  addu t0,t0,t3
    0x8d086a80,  # 39e434  lw t0,27264(t0)
    0x15090003,  # 39e438  bne t0,t1,39e448
    0x00000000,  # 39e43c  nop
    0x080e71fe,  # 39e440  j 39c7f8
    0x258c0008,  # 39e444  addiu t4,t4,8
    0xad400014,  # 39e448  sw zero,20(t2)
    0x080e7247,  # 39e44c  j 39c91c
    0xad400000,  # 39e450  sw zero,0(t2)
    0x00000000,  # 39e454  nop
    0x00000000,  # 39e458  nop
    0x00000000,  # 39e45c  nop
    0x00000000,  # 39e460  nop
    0x00000000,  # 39e464  nop
    0x00000000,  # 39e468  nop
    0x00000000,  # 39e46c  nop
    0x10000002,  # 39e470  b 39e47c
    0x00006825,  # 39e474  move t5,zero
    0x240d0001,  # 39e478  li t5,1
    0x3c08003a,  # 39e47c  lui t0,0x3a
    0xad00d1d4,  # 39e480  sw zero,-11820(t0)
    0x250ae500,  # 39e484  addiu t2,t0,-6912
    0x00045880,  # 39e488  sll t3,a0,0x2
    0x8d4c0000,  # 39e48c  lw t4,0(t2)
    0x1180000c,  # 39e490  beqz t4,39e4c4
    0x00000000,  # 39e494  nop
    0x16acfffc,  # 39e498  bne s5,t4,39e48c
    0x254a000c,  # 39e49c  addiu t2,t2,12
    0x914cfff9,  # 39e4a0  lbu t4,-7(t2)
    0x156c0007,  # 39e4a4  bne t3,t4,39e4c4
    0x254afff4,  # 39e4a8  addiu t2,t2,-12
    0x914c0004,  # 39e4ac  lbu t4,4(t2)
    0x93c90010,  # 39e4b0  lbu t1,16(s8)
    0x152c0003,  # 39e4b4  bne t1,t4,39e4c4
    0x00000000,  # 39e4b8  nop
    0xad0ad1d4,  # 39e4bc  sw t2,-11820(t0)
    0xad0dd1d8,  # 39e4c0  sw t5,-11816(t0)
    0x15a00003,  # 39e4c4  bnez t5,39e4d4
    0x00000000,  # 39e4c8  nop
    0x08095ce0,  # 39e4cc  j 257380
    0x00000000,  # 39e4d0  nop
    0x080a5f84,  # 39e4d4  j 297e10
    0x00000000,  # 39e4d8  nop
    0x00000000,  # 39e4dc  nop
)


def overheard():
    keys = [('electric' if i < 10 else 'doorbell', f'{bank}{number}')
            for i, (bank, number, _) in enumerate(DISTANT)]
    groups = captions.read_cues('overheard.csv', keys, [d for _, _, d in DISTANT],
                                columns=('scene', 'voice'))
    if any(len(lines) != 1 for group in groups for _, lines in group):
        raise ValueError('Keep each overheard cue to a single line')
    return groups


def offscreen(elf, patches, data):
    pos = elf + DAYS - menu.BIAS
    sheet = bytearray(patches[pos])
    start, end = menu.DAYS[0]
    if (len(sheet) != end or any(sheet[WORDS-DAYS:]) or
            menu.unpack(sheet[start:]) != menu.unpack(sheet[start:WORDS-DAYS])):
        raise ValueError('No room after weekday texture')
    pointers, bank = captions.pack(overheard(), WORDS)
    index = bytearray()
    for i, ((letter, n, _), address) in enumerate(zip(DISTANT, pointers)):
        slot = 'ABCDEFGHIJZ'.index(letter) + 1
        voice = (16*(slot-1)+1)*65536+n
        after = 0xa7 if 1 <= i <= 9 else 0x0f
        index.extend(struct.pack('<IBB2xI', voice, after, 4*slot, address))
    index.extend(bytes(4))
    if (HEARD+len(SELECTOR)*4 > LIST or LIST+len(index) > HUD+len(data)
            or WORDS+len(bank) > DAYS+end):
        raise ValueError('Overheard captions exceed calendar textures')
    struct.pack_into(f'<{len(SELECTOR)}I', data, HEARD-HUD, *SELECTOR)
    data[LIST-HUD:LIST-HUD+len(index)] = index
    sheet[WORDS-DAYS:WORDS-DAYS+len(bank)] = bank
    if menu.unpack(sheet[start:]) != menu.unpack(sheet[start:WORDS-DAYS]):
        raise ValueError('Changed weekday texture')
    patches[pos] = sheet


# Each entry stores the site, original instruction and its delay slot or
# next instruction, and replacement. Keep the original delays on the
# first three calls. Reroute the static calendar branch by one word so
# it runs the same update as the sliding calendar.
SITES = (
    (0x255488, (0x0c095ce0, 0x02a0282d), (0x0c000000 | PLAY >> 2,)),
    (0x255498, (0x0c0a5f84, 0x2405003c), (0x0c000000 | QUIET >> 2,)),
    (0x30fedc, (0x0c0c3ce2, 0), (0x0c000000 | MEASURE >> 2,)),
    (0x30ffb4, (0x0c0c3cc6, 0xa3a20042), (0x0c000000 | POINTER >> 2,)),
    (0x256bbc, (0x0c0abd20, 0x0200202d), (0x0c000000 | NAME >> 2,)),
    (0x27cfb0, (0x0c090984, 0x84710002), (0x0c000000 | TARGET >> 2,)),
    (0x27d0d4, (0x0c090984, 0x84710002), (0x0c000000 | TARGET >> 2,)),
    (0x27ced0, (0x10400092, 0x92430061), (0x10400091,)),
    (0x27d118, (0x92430061, 0x24020003), (0x0c000000 | FRAME >> 2, 0)),
)

# 39c710: avoid the Japanese two-character spacing rule within a Latin
# name such as Mari. Return the normal unspaced format for those labels.
# 39c750: lower the date on the first day so the camera can pan across
# the entrance sign. Both the approach and the final position use it.
# 39c778: restore the date next morning even when the object is reused.
# Only draw the ceremony caption during the corresponding voice.
# Restore shared font settings and clipping bounds after drawing.
PROGRAM = (
    0x90820000,  # 39c710  lbu v0,0(a0)
    0x2443ff60,  # 39c714  addiu v1,v0,-160
    0x2c630040,  # 39c718  sltiu v1,v1,64
    0x14600008,  # 39c71c  bnez v1,39c740
    0x38420082,  # 39c720  xori v0,v0,0x82
    0x14400008,  # 39c724  bnez v0,39c748
    0x00000000,  # 39c728  nop
    0x90830001,  # 39c72c  lbu v1,1(a0)
    0x2463ffb1,  # 39c730  addiu v1,v1,-79
    0x2c63004c,  # 39c734  sltiu v1,v1,76
    0x10600003,  # 39c738  beqz v1,39c748
    0x00000000,  # 39c73c  nop
    0x03e00008,  # 39c740  jr ra
    0x24020006,  # 39c744  li v0,6
    0x080abd20,  # 39c748  j 2af480
    0x00000000,  # 39c74c  nop
    0x92480061,  # 39c750  lbu t0,97(s2)
    0x15000006,  # 39c754  bnez t0,39c770
    0x3c080094,  # 39c758  lui t0,0x94
    0x9508bd78,  # 39c75c  lhu t0,-17032(t0)
    0x2508fff9,  # 39c760  addiu t0,t0,-7
    0x15000002,  # 39c764  bnez t0,39c770
    0x00000000,  # 39c768  nop
    0x24110032,  # 39c76c  li s1,50
    0x08090984,  # 39c770  j 242610
    0x00000000,  # 39c774  nop
    0x92430061,  # 39c778  lbu v1,97(s2)
    0x14600067,  # 39c77c  bnez v1,39c91c
    0x3c080094,  # 39c780  lui t0,0x94
    0x92490062,  # 39c784  lbu t1,98(s2)
    0x1520000e,  # 39c788  bnez t1,39c7c4
    0x9508bd78,  # 39c78c  lhu t0,-17032(t0)
    0x8e890004,  # 39c790  lw t1,4(s4)
    0x3c0a4140,  # 39c794  lui t2,0x4140
    0x3c0b4248,  # 39c798  lui t3,0x4248
    0x39080007,  # 39c79c  xori t0,t0,0x7
    0x15000005,  # 39c7a0  bnez t0,39c7b8
    0x00000000,  # 39c7a4  nop
    0x152a0006,  # 39c7a8  bne t1,t2,39c7c4
    0x00000000,  # 39c7ac  nop
    0x10000004,  # 39c7b0  b 39c7c4
    0xae8b0004,  # 39c7b4  sw t3,4(s4)
    0x152b0002,  # 39c7b8  bne t1,t3,39c7c4
    0x00000000,  # 39c7bc  nop
    0xae8a0004,  # 39c7c0  sw t2,4(s4)
    0x3c080087,  # 39c7c4  lui t0,0x87
    0x8d086aac,  # 39c7c8  lw t0,27308(t0)
    0x3c0900a1,  # 39c7cc  lui t1,0xa1
    0x3c0a003a,  # 39c7d0  lui t2,0x3a
    0x35290012,  # 39c7d4  ori t1,t1,0x12
    0x254ad1c0,  # 39c7d8  addiu t2,t2,-11840
    0x11090006,  # 39c7dc  beq t0,t1,39c7f8
    0x254c000c,  # 39c7e0  addiu t4,t2,12
    0x25290018,  # 39c7e4  addiu t1,t1,24
    0x11090003,  # 39c7e8  beq t0,t1,39c7f8
    0x254c0010,  # 39c7ec  addiu t4,t2,16
    0x08000000 | HEARD >> 2,  # 39c7f0  j 39e410
    0x00000000,  # 39c7f4  nop
    0x8d4b0000,  # 39c7f8  lw t3,0(t2)
    0x8d490008,  # 39c7fc  lw t1,8(t2)
    0x110b0005,  # 39c800  beq t0,t3,39c818
    0x8d4d0004,  # 39c804  lw t5,4(t2)
    0xad480000,  # 39c808  sw t0,0(t2)
    0x8d8d0000,  # 39c80c  lw t5,0(t4)
    0xad4d0004,  # 39c810  sw t5,4(t2)
    0x00004825,  # 39c814  move t1,zero
    0x11a00040,  # 39c818  beqz t5,39c91c
    0x00000000,  # 39c81c  nop
    0x95ac0000,  # 39c820  lhu t4,0(t5)
    0x012c602b,  # 39c824  sltu t4,t1,t4
    0x15800005,  # 39c828  bnez t4,39c840
    0x00000000,  # 39c82c  nop
    0x8dab000c,  # 39c830  lw t3,12(t5)
    0x11600038,  # 39c834  beqz t3,39c918
    0x25ad0010,  # 39c838  addiu t5,t5,16
    0xad4d0004,  # 39c83c  sw t5,4(t2)
    0x25290001,  # 39c840  addiu t1,t1,1
    0xad490008,  # 39c844  sw t1,8(t2)
    0x27bdffc0,  # 39c848  addiu sp,sp,-64
    0xffbf0018,  # 39c84c  sd ra,24(sp)
    0xffad0010,  # 39c850  sd t5,16(sp)
    0x3c0e0090,  # 39c854  lui t6,0x90
    0x3c0f005f,  # 39c858  lui t7,0x5f
    0xddc27050,  # 39c85c  ld v0,28752(t6)
    0xddc37058,  # 39c860  ld v1,28760(t6)
    0xddd87060,  # 39c864  ld t8,28768(t6)
    0xddf94dc0,  # 39c868  ld t9,19904(t7)
    0xffa20020,  # 39c86c  sd v0,32(sp)
    0xffa30028,  # 39c870  sd v1,40(sp)
    0xffb80030,  # 39c874  sd t8,48(sp)
    0xffb90038,  # 39c878  sd t9,56(sp)
    0x91a20002,  # 39c87c  lbu v0,2(t5)
    0x00021040,  # 39c880  sll v0,v0,0x1
    0x2444fff6,  # 39c884  addiu a0,v0,-10
    0x2405007e,  # 39c888  li a1,126
    0x00023023,  # 39c88c  negu a2,v0
    0x00063040,  # 39c890  sll a2,a2,0x1
    0x24c60294,  # 39c894  addiu a2,a2,660
    0x24070012,  # 39c898  li a3,18
    0x3c08571c,  # 39c89c  lui t0,0x571c
    0x35081014,  # 39c8a0  ori t0,t0,0x1014
    0x0c084a58,  # 39c8a4  jal 212960
    0x2409002b,  # 39c8a8  li t1,43
    0x3c023f80,  # 39c8ac  lui v0,0x3f80
    0x44826000,  # 39c8b0  mtc1 v0,$f12
    0x44826800,  # 39c8b4  mtc1 v0,$f13
    0x0c0bfbb0,  # 39c8b8  jal 2feec0
    0x00000000,  # 39c8bc  nop
    0xdfad0010,  # 39c8c0  ld t5,16(sp)
    0x2404002c,  # 39c8c4  li a0,44
    0x91a50002,  # 39c8c8  lbu a1,2(t5)
    0x00052840,  # 39c8cc  sll a1,a1,0x1
    0x24060080,  # 39c8d0  li a2,128
    0x8da70004,  # 39c8d4  lw a3,4(t5)
    0x0c0bfaf8,  # 39c8d8  jal 2febe0
    0x2408ffff,  # 39c8dc  li t0,-1
    0xdfa20020,  # 39c8e0  ld v0,32(sp)
    0xdfa30028,  # 39c8e4  ld v1,40(sp)
    0xdfb80030,  # 39c8e8  ld t8,48(sp)
    0xdfb90038,  # 39c8ec  ld t9,56(sp)
    0x3c0e0090,  # 39c8f0  lui t6,0x90
    0x3c0f005f,  # 39c8f4  lui t7,0x5f
    0xfdc27050,  # 39c8f8  sd v0,28752(t6)
    0xfdc37058,  # 39c8fc  sd v1,28760(t6)
    0xfdd87060,  # 39c900  sd t8,28768(t6)
    0xfdf94dc0,  # 39c904  sd t9,19904(t7)
    0xdfbf0018,  # 39c908  ld ra,24(sp)
    0x27bd0040,  # 39c90c  addiu sp,sp,64
    0x10000002,  # 39c910  b 39c91c
    0x92430061,  # 39c914  lbu v1,97(s2)
    0xad400004,  # 39c918  sw zero,4(t2)
    0x03e00008,  # 39c91c  jr ra
    0x24020003,  # 39c920  li v0,3
    0x00000000,  # 39c924  nop
    0x00000000,  # 39c928  nop
    0x00000000,  # 39c92c  nop
)


def tracks():
    groups = captions.read_cues('ceremonies.csv', SPEECHES, DURATIONS,
                                columns=('setting', 'event'))
    if any(len(lines) != 1 for group in groups for _, lines in group):
        raise ValueError('Keep each ceremony cue to a single line')
    return groups


def localize(iso, elf, patches):
    """Use the clear space following the compressed calendar textures."""
    table = elf + HUD - menu.BIAS
    data = bytearray(patches[table])
    areas = ((0x1e40, NAME-HUD, 0x2b1b), (0x2b20, STATE-HUD, 0x38f0),
             (0x38f0, HEARD-HUD, 0x44d8))
    if len(data) != 0x44d8:
        raise ValueError('Unexpected calendar sheet')
    for start, pos, end in areas:
        if any(data[pos:end]) or menu.unpack(data[start:end]) != menu.unpack(data[start:pos]):
            raise ValueError('No room after calendar texture')
    offscreen(elf, patches, data)
    pointers, bank = captions.pack(tracks(), CUES)
    messages, labels = notices(), discoveries()
    if (NAME+len(PROGRAM)*4 > MEASURE or MEASURE+len(MESSAGE)*4 > latin.SPACING
            or latin.SPACING+len(latin.ADVANCE)*4 > DISCOVERIES
            or DISCOVERIES+len(labels) > HUD+0x2b1b
            or CUES+len(bank) > SCRATCH or SCRATCH+len(messages) > HUD+0x38f0):
        raise ValueError('School captions exceed calendar textures')
    struct.pack_into(f'<{len(PROGRAM)}I', data, NAME-HUD, *PROGRAM)
    struct.pack_into(f'<{len(MESSAGE)}I', data, MEASURE-HUD, *MESSAGE)
    struct.pack_into(f'<{len(latin.ADVANCE)}I', data, latin.SPACING-HUD, *latin.ADVANCE)
    data[DISCOVERIES-HUD:DISCOVERIES-HUD+len(labels)] = labels
    data[SCRATCH-HUD:SCRATCH-HUD+len(messages)] = messages
    struct.pack_into('<II', data, STATE+12-HUD, *pointers)
    data[CUES-HUD:CUES-HUD+len(bank)] = bank
    for start, pos, end in areas:
        if menu.unpack(data[start:pos]) != menu.unpack(data[start:end]):
            raise ValueError('Changed calendar image')
    patches[table] = data
    # The original ASCII advance computes f1. Keep that in the delay slot.
    step = (0x2feb18, (0x4616a042, 0x26100001), (0x08000000 | (latin.SPACING >> 2), 0x4616a042))
    for site, expect, words in (*SITES, step):
        addr = elf + site - 0x1d7ec0
        iso.seek(addr)
        if iso.read(8) != struct.pack('<II', *expect) or addr in patches:
            raise ValueError(f'Unexpected school display code at {site:#x}')
        patches[addr] = struct.pack(f'<{len(words)}I', *words)
