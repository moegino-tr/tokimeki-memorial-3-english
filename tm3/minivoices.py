"""Short spoken reactions in the races, tug-of-war and date minigames."""
import csv
import re
import struct

import captions
import menu


# The game plays these clips directly, without running a dialogue script.
# The ID combines a voice bank with the clip number in that bank. A clip
# used by several games needs only one copy of its English text.
# See fieldday for the common per-frame printer and hook addresses.
SELECT, END_FRAME, PRIZES = 0x10cf70, 0x10cd08, 0x10ccf0
# Three-legged race and Pillow Fight use in-memory samples that contain
# words. IDs for a grunt in one game can denote a spoken count in
# another. Give each game its own entry point and only remap the
# private search key in t3. Leave the actual sound in a0 untouched.
PILLOW, STRIDE = 0x10cf7c, 0x10cfbc
# Each entry has its lookup key, one regular 16-byte cue, then its text.
# Its unused second line pointer is the link to the next entry.
SELECTOR = (
    0x00044402,  # 10cf70  srl t0,a0,0x10
    0x1100000f,  # 10cf74  beqz t0,10cfb4
    0x00000000,  # 10cf78  nop
    0x00805825,  # 10cf7c  move t3,a0
    0x3c08004c,  # 10cf80  lui t0,0x4c
    0x2508bab0,  # 10cf84  addiu t0,t0,-17744
    0x8d090000,  # 10cf88  lw t1,0(t0)
    0x112b0006,  # 10cf8c  beq t1,t3,10cfa8
    0x250a0004,  # 10cf90  addiu t2,t0,4
    0x8d08000c,  # 10cf94  lw t0,12(t0)
    0x1500fffb,  # 10cf98  bnez t0,10cf88
    0x00000000,  # 10cf9c  nop
    0x10000004,  # 10cfa0  b 10cfb4
    0x00000000,  # 10cfa4  nop
    0x3c080011,  # 10cfa8  lui t0,0x11
    0xad0acd40,  # 10cfac  sw t2,-12992(t0)
    0xad00cd44,  # 10cfb0  sw zero,-12988(t0)
    0x0807bf54,  # 10cfb4  j 1efd50
    0x00000000,  # 10cfb8  nop
    0x248bb23f,  # 10cfbc  addiu t3,a0,-19905
    0x2d680028,  # 10cfc0  sltiu t0,t3,40
    0x1100ffea,  # 10cfc4  beqz t0,10cf70
    0x316b0003,  # 10cfc8  andi t3,t3,0x3
    0x1000ffec,  # 10cfcc  b 10cf80
    0x256b6200,  # 10cfd0  addiu t3,t3,25088
    0x00000000,  # 10cfd4  nop
    0x00000000,  # 10cfd8  nop
    0x00000000,  # 10cfdc  nop
)

# Voice calls and the instructions immediately following them.
CALLS = {
    2108: ((0x6954, 0x27bd0010),),
    2336: ((0x657c, 0x27bd0010), (0x327c, 0x3484142e), (0x339c, 0x3484142f),
           (0x3854, 0x348415d8), (0x395c, 0x348415d9)),
    2525: ((0x1a90, 0), (0x1ae4, 0)),
    2644: ((0x5680, 0), (0x56a8, 0), (0x56d0, 0)),
    2859: ((0x1c44, 0x348418aa),),
    3093: ((0xbf00, 0x348418aa),),
    3364: ((0x1758, 0x27bd0010),),
    3457: ((0xa5cc, 0x27bd0010),),
    3797: ((0x21dcc, 0x27bd0010),),
}
# Sports Day already calls the same caption routine once per frame.
# Other games can do it at the return from their top-level dispatcher.
# In 2859, call the original prize drawing function before the caption.
FRAMES = {
    2525: (0x00a4, 0x03e00008, 0x27bd0010),
    2859: (0x1e04, 0x08044a94, 0x27bd0030),
    3093: (0x0098, 0x03e00008, 0x27bd0010),
    3364: (0x0104, 0x03e00008, 0x27bd0010),
    3457: (0x0280, 0x03e00008, 0x27bd0050),
    3797: (0x0760, 0x0c04096a, 0x2404002f),
}

# Base of the resident sheet, original page number, first free byte
# we use after its compressed image, exclusive end before the next page.
BANKS = (
    (0x4b96a0, 0, 0x4bbab0, 0x4bbde0),
    (0x4b96a0, 1, 0x4bc9d0, 0x4bcc10),
    (0x4b96a0, 2, 0x4bd4d0, 0x4bd9b0),
    (0x4b96a0, 3, 0x4be480, 0x4be7d0),
    (0x4c0f10, 1, 0x4c2f10, 0x4c3380),
    (0x4dc970, 1, 0x4df940, 0x4dfff0),
    (0x4dc970, 2, 0x4e0a10, 0x4e0e70),
    (0x4f8070, 0, 0x4f9780, 0x4f9a40),
    (0x4f8070, 1, 0x4fa180, 0x4fa4a0),
    (0x4f8070, 2, 0x4fa6a0, 0x4fabf0),
)


def lines():
    clips = {}
    with (captions.ROOT / 'cheers.csv').open(encoding='utf-8', newline='') as f:
        rows = csv.reader(f)
        if next(rows, None) != ['event', 'voice', 'until', 'caption']:
            raise ValueError('Unexpected cheers.csv headings')
        for event, voice, until, text in rows:
            if (not event or not re.fullmatch(r'[A-J][1-9][0-9]{2,3}', voice)
                    or not re.fullmatch(r'[1-4]\.[0-9]', until)):
                raise ValueError(f'Invalid minigame clip {voice!r}')
            ticks = int(until.replace('.', ''))
            key = ((ord(voice[0])-65) << 20) + 65536 + int(voice[1:])
            if (key in clips or ticks < 15 or not 1 <= len(text) <= 38
                    or ('air hockey' in event and len(text) > 24)
                    or not text.isascii() or not text.isprintable() or text.strip() != text
                    or len(text)*10 > ticks*19):
                raise ValueError(f'Invalid minigame subtitle {voice} {text!r}')
            clips[key] = (ticks*6, text)
    if len(clips) != 175:
        raise ValueError('Incomplete minigame captions')
    # All ten runners count the same four beats. Stop the count on
    # a fall. These deliberately short captions are superseded by the
    # next step. Do not translate other samples like blows and grunts.
    clips.update({
        0x6200: (42, "Ready..."), 0x6201: (28, "One!"),
        0x6202: (28, "Two!"), 0x6203: (28, "Ah!"),
        0x4da8: (60, "Take that!"), 0x4dac: (60, "Have at you!"),
        0x4db0: (60, "Take that!"),
        0x9036: (72, "I'm done..."), 0x9038: (126, "I give up!"),
        0x903a: (114, "I've had it..."), 0x903c: (102, "I'm done for!"),
        0x903e: (96, "I can't go on..."), 0x9040: (66, "I'm out."),
        0x9042: (72, "I'm done..."), 0x9044: (84, "I can't..."),
        0x9046: (78, "Damn it!"), 0x9047: (144, "I'm done for..."),
    })
    return clips


def pack(clips):
    bank = 0
    start = BANKS[0][2]
    records = {}
    previous = None
    for key, (frames, text) in sorted(clips.items()):
        size = (20+3+len(text)+3) & ~3
        if start+size > BANKS[bank][3]:
            bank += 1
            if bank == len(BANKS):
                raise ValueError('Too many minigame subtitles')
            start = BANKS[bank][2]
        row = bytearray(size)
        struct.pack_into('<IHBBI', row, 0, key, frames, 160-3*len(text), 0, start+20)
        row[20:22+len(text)] = b'\x13\x07'+text.encode('ascii')
        if previous is not None:
            struct.pack_into('<I', previous, 12, start)
        previous = records[start] = row
        start += size
    return records


def localize(patches, elf):
    records = pack(lines())
    for base, page, lo, hi in BANKS:
        pos = elf+base-menu.BIAS
        data = bytearray(patches[pos])
        table, = struct.unpack_from('<I', data, 12)
        first, = struct.unpack_from('<I', data, table+4+page*12)
        end, = struct.unpack_from('<I', data, table+4+(page+1)*12)
        if not first < lo-base < hi-base <= min(len(data), end) or any(data[lo-base:hi-base]):
            raise ValueError(f'Occupied minigame subtitle storage at {lo:x}')
        # Require the original ATP end marker even without the padding.
        menu.unpack(data[first:lo-base])
        for address in sorted(records):
            if lo <= address < hi:
                row = records.pop(address)
                data[address-base:address-base+len(row)] = row
        patches[pos] = data
    if records:
        raise ValueError('Unplaced minigame subtitles')


def install(data, sector):
    def redirect(pc, old, delay, new):
        if struct.unpack_from('<II', data, pc) != (old, delay):
            raise ValueError(f'Unexpected minigame code at {sector}/{pc:x}')
        struct.pack_into('<I', data, pc, new)

    for pc, delay in CALLS.get(sector, ()):
        op = 0x08000000 if delay == 0x27bd0010 else 0x0c000000
        target = {2336: STRIDE, 3797: PILLOW}.get(sector, SELECT)
        redirect(pc, op | (0x1efd50 >> 2), delay, op | (target >> 2))
    if sector in FRAMES:
        pc, old, delay = FRAMES[sector]
        if sector == 3797:
            # Use the same layer-47 fade call as the Sports Day games.
            redirect(pc, old, delay, 0x0c000000 | (0x10ccd0 >> 2))
        else:
            target = PRIZES if sector == 2859 else END_FRAME
            redirect(pc, old, delay, 0x08000000 | (target >> 2))
