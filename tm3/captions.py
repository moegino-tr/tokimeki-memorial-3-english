"""English subtitles for the eight narrated visits to Moegino Planetarium."""
import csv
import hashlib
import re
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parent / 'story'
SEASONS = ('spring', 'summer', 'autumn', 'winter')
# The date shows play Z voices 0..3 and Demos plays 201..204.
SHOWS = tuple((edition, season) for edition in ('date', 'show') for season in SEASONS)
DURATIONS = (173, 172, 177, 164, 2142, 2199, 2273, 1783)  # tenths of a second
STARTS = (0x3d5c, 0x4c24, 0x5d6c, 0x6fdc, 0x4298, 0x528c, 0x634c, 0x757c)
SECTOR = 3937
SOURCE = 'dd02d341a0724c730467ea6371f0bceb333fb5a73f40f5262269cc2a57640998'
# The overlay loads at 0x100000. Its last matrix, star vertices and
# camera scratch space are one zero-initialized region. All references to
# 0x118fe0, 0x119020 and 0x128590..0x1285c0 go up by 64 KiB, retaining
# every internal offset. The new end is 0x138800 in the same overlay
# window, below 0x1d5000. No change to rendering limits or object sizes.
GEOMETRY = (0x4a0, 0x560, 0x5b0, 0x63c, 0x9e0, 0xb18, 0xb34, 0x1284,
            0x1550, 0x1618, 0x16f0, 0x17b8, 0x1b50, 0x1bfc, 0x1d30, 0x1f00,
            0x21f4, 0x2220, 0x29ec, 0x2a38, 0x2eec, 0x31a0, 0x3344, 0x36b0)

# At entry, clear the relocated work area and reset the current cue.
# At each voice start, select a cue list, then tail-call the original
# sound routine with the original arguments. After each sky update,
# advance on the game's clock and draw at most two centered white lines.
# 119000 = current cue, 119004 = frame counter, 119020 = show pointers.
# Bit 0 of the current show flags is set by the skip handler.
# Restore shared font settings and clipping bounds after drawing.
PROGRAM = (
    0x3c080012,  # 119100  lui t0,0x12
    0x35088fe0,  # 119104  ori t0,t0,0x8fe0
    0x3c090013,  # 119108  lui t1,0x13
    0x35298800,  # 11910c  ori t1,t1,0x8800
    0xfd000000,  # 119110  sd zero,0(t0)
    0x25080010,  # 119114  addiu t0,t0,16
    0x1509fffd,  # 119118  bne t0,t1,119110
    0xfd00fff8,  # 11911c  sd zero,-8(t0)
    0x3c080012,  # 119120  lui t0,0x12
    0x08079f1e,  # 119124  j 1e7c78
    0xfd009000,  # 119128  sd zero,-28672(t0)
    0x308800ff,  # 11912c  andi t0,a0,0xff
    0x2d090004,  # 119130  sltiu t1,t0,4
    0x15200002,  # 119134  bnez t1,119140
    0x3c0a0012,  # 119138  lui t2,0x12
    0x2508ff3b,  # 11913c  addiu t0,t0,-197
    0x00084080,  # 119140  sll t0,t0,0x2
    0x010a4021,  # 119144  addu t0,t0,t2
    0x8d099020,  # 119148  lw t1,-28640(t0)
    0xad409004,  # 11914c  sw zero,-28668(t2)
    0x0807bf54,  # 119150  j 1efd50
    0xad499000,  # 119154  sw t1,-28672(t2)
    0x27bdffc0,  # 119158  addiu sp,sp,-64
    0xffbf0018,  # 11915c  sd ra,24(sp)
    0xffb00010,  # 119160  sd s0,16(sp)
    0x0c04046e,  # 119164  jal 1011b8
    0x00000000,  # 119168  nop
    0x96290028,  # 11916c  lhu t1,40(s1)
    0x31290001,  # 119170  andi t1,t1,0x1
    0x1520003b,  # 119174  bnez t1,119264
    0x3c080012,  # 119178  lui t0,0x12
    0x8d109000,  # 11917c  lw s0,-28672(t0)
    0x12000039,  # 119180  beqz s0,119268
    0x8d099004,  # 119184  lw t1,-28668(t0)
    0x960a0000,  # 119188  lhu t2,0(s0)
    0x012a582b,  # 11918c  sltu t3,t1,t2
    0x15600006,  # 119190  bnez t3,1191ac
    0x00000000,  # 119194  nop
    0x8e0c000c,  # 119198  lw t4,12(s0)
    0x11800031,  # 11919c  beqz t4,119264
    0x00000000,  # 1191a0  nop
    0x26100010,  # 1191a4  addiu s0,s0,16
    0xad109000,  # 1191a8  sw s0,-28672(t0)
    0x25290001,  # 1191ac  addiu t1,t1,1
    0xad099004,  # 1191b0  sw t1,-28668(t0)
    0x8e0a0004,  # 1191b4  lw t2,4(s0)
    0x1140002b,  # 1191b8  beqz t2,119268
    0x3c083f80,  # 1191bc  lui t0,0x3f80
    0x3c0e0090,  # 1191c0  lui t6,0x90
    0x3c0f005f,  # 1191c4  lui t7,0x5f
    0xddc27050,  # 1191c8  ld v0,28752(t6)
    0xddc37058,  # 1191cc  ld v1,28760(t6)
    0xddd87060,  # 1191d0  ld t8,28768(t6)
    0xddf94dc0,  # 1191d4  ld t9,19904(t7)
    0xffa20020,  # 1191d8  sd v0,32(sp)
    0xffa30028,  # 1191dc  sd v1,40(sp)
    0xffb80030,  # 1191e0  sd t8,48(sp)
    0xffb90038,  # 1191e4  sd t9,56(sp)
    0x44886000,  # 1191e8  mtc1 t0,$f12
    0x44886800,  # 1191ec  mtc1 t0,$f13
    0x0c0bfbb0,  # 1191f0  jal 2feec0
    0x00000000,  # 1191f4  nop
    0x8e070008,  # 1191f8  lw a3,8(s0)
    0x10e00006,  # 1191fc  beqz a3,119218
    0x2404002c,  # 119200  li a0,44
    0x92050003,  # 119204  lbu a1,3(s0)
    0x00052840,  # 119208  sll a1,a1,0x1
    0x240600b1,  # 11920c  li a2,177
    0x0c0bfaf8,  # 119210  jal 2febe0
    0x2408ffff,  # 119214  li t0,-1
    0x8e070004,  # 119218  lw a3,4(s0)
    0x2404002c,  # 11921c  li a0,44
    0x92050002,  # 119220  lbu a1,2(s0)
    0x00052840,  # 119224  sll a1,a1,0x1
    0x240600c1,  # 119228  li a2,193
    0x0c0bfaf8,  # 11922c  jal 2febe0
    0x2408ffff,  # 119230  li t0,-1
    0xdfa20020,  # 119234  ld v0,32(sp)
    0xdfa30028,  # 119238  ld v1,40(sp)
    0xdfb80030,  # 11923c  ld t8,48(sp)
    0xdfb90038,  # 119240  ld t9,56(sp)
    0x3c0e0090,  # 119244  lui t6,0x90
    0x3c0f005f,  # 119248  lui t7,0x5f
    0xfdc27050,  # 11924c  sd v0,28752(t6)
    0xfdc37058,  # 119250  sd v1,28760(t6)
    0xfdd87060,  # 119254  sd t8,28768(t6)
    0xfdf94dc0,  # 119258  sd t9,19904(t7)
    0x10000002,  # 11925c  b 119268
    0x00000000,  # 119260  nop
    0xad009000,  # 119264  sw zero,-28672(t0)
    0xdfb00010,  # 119268  ld s0,16(sp)
    0xdfbf0018,  # 11926c  ld ra,24(sp)
    0x03e00008,  # 119270  jr ra
    0x27bd0040,  # 119274  addiu sp,sp,64
    0x00000000,  # 119278  nop
    0x00000000,  # 11927c  nop
)


def read_cues(filename, keys, durations, *, columns=('version', 'season'), pauses=False):
    """Read end times in tenths. The NTSC scripts use 60 ticks per second."""
    if len(keys) != len(durations) or len(set(keys)) != len(keys):
        raise ValueError('Unexpected subtitle index')
    groups = {key: [] for key in keys}
    with (ROOT / filename).open(encoding='utf-8', newline='') as f:
        rows = csv.reader(f)
        if next(rows, None) != [*columns, 'until', 'caption']:
            raise ValueError(f'Unexpected columns in {filename}')
        for edition, season, until, text in rows:
            key = edition, season
            if key not in groups or not re.fullmatch(r'[0-9]{1,3}\.[0-9]', until):
                raise ValueError(f'Invalid subtitle cue in {filename}')
            end = int(until.replace('.', ''))
            series = groups[key]
            duration = end - (series[-1][0] if series else 0)
            if text == '[pause]':
                if not pauses or duration < 5 or (series and not series[-1][1]):
                    raise ValueError(f'Invalid subtitle pause at {key} {until}')
                series.append((end, []))
                continue
            lines = text.split('\n')
            if (duration < 15 or end*6 > 65535 or len(lines) > 2 or
                    len(text)*10 > duration*19 or any(
                        not 1 <= len(line) <= 42 or not line.isascii() or
                        not line.isprintable() or line != line.strip() for line in lines)):
                raise ValueError(f'Check subtitle length and timing at {key} {until}')
            series.append((end, lines))
    for key, length in zip(keys, durations):
        if not groups[key] or not groups[key][-1][1] or not 0 <= length-groups[key][-1][0] <= 5:
            raise ValueError(f'Incomplete subtitle track {key}')
    return tuple(groups.values())


def pack(tracks, start):
    """Return one address per voice and the cue records with their text."""
    pool = bytearray()
    records = bytearray()
    heads = []
    text_base = start + sum(map(len, tracks))*16
    for track in tracks:
        heads.append(start + len(records))
        for i, (end, lines) in enumerate(track):
            # A zero pointer omits a line. A pause omits both lines.
            x = [0, 0]
            ptr = [0, 0]
            for j, line in enumerate(reversed(lines)):
                x[j] = 160-3*len(line)  # half of the left edge in pixels
                ptr[j] = text_base + len(pool)
                pool.extend(b'\x13\x07' + line.encode('ascii') + b'\0')
            records.extend(struct.pack('<HBBIII', end*6, *x, *ptr, int(i+1 < len(track))))
    return heads, records + pool


def planetarium(iso, base, checksum):
    address = base + SECTOR*2048
    iso.seek(address)
    data = bytearray(iso.read(81*2048))
    if hashlib.sha256(data).hexdigest() != SOURCE or checksum(data[:-4]) != data[-4:]:
        raise ValueError('Unexpected planetarium overlay')
    refs = tuple(i for i in range(0, 0x7ec0, 4)
                 if struct.unpack_from('<I', data, i)[0] & 0xffe0ffff in (0x3c000012, 0x3c000013))
    if refs != GEOMETRY or any(data[0x18fe0:-4]):
        raise ValueError('Unexpected star geometry')
    for i in refs:
        data[i] += 1
    for offset, before, entry in ((0xa4, 0x1e7c78, 0x119100),
                                  (0x468, 0x1011b8, 0x119158),
                                  *((i, 0x1efd50, 0x11912c) for i in STARTS)):
        if struct.unpack_from('<I', data, offset)[0] != (0x0c000000 | before >> 2):
            raise ValueError(f'Unexpected planetarium call {offset:#x}')
        struct.pack_into('<I', data, offset, 0x0c000000 | entry >> 2)
    tracks = read_cues('planetarium.csv', SHOWS, DURATIONS)
    heads, bank = pack(tracks, 0x119300)
    if 0x19300 + len(bank) > len(data)-4 or len(PROGRAM)*4 > 0x200:
        raise ValueError('Planetarium captions exceed the overlay')
    struct.pack_into('<8I', data, 0x19020, *heads)
    struct.pack_into(f'<{len(PROGRAM)}I', data, 0x19100, *PROGRAM)
    data[0x19300:0x19300+len(bank)] = bank
    data[-4:] = checksum(data[:-4])
    return {address: data}
