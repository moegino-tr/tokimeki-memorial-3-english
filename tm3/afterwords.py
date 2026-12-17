"""Post-graduation updates in the end credits, derived from the original game."""
import csv
import hashlib
import itertools
import re
import struct
from pathlib import Path

import credits
import graduation
import lexicon
import menu
import reflection

ROOT = Path(__file__).resolve().parent/'story'
BANK, END = 0x60f010, 0x6127d0
FIRST, LAST = 0x3165e8, 0x316698
CREDIT_SECTOR, SIZE = 148, 335*2048
COLUMNS = 24
AFTER_HASH = '0f8716f2451c8f0bdcf19e6ab0cc18242cc50e6ea49e46c802815e80c38ae973'
NAME_HASH = 'c346379db59152214db929913ce199244d5d4021bafc9f22c816a6694a9d3f96'
ROLL_HASH = '66db0aea968fa8cf03a74ebbb3b1e9995d1cefdf6d8219192cd339b512c8232d'
ADDRESS_HASH = '0c374c0d36b33b6a7d05072c4f5ecd3b97a4c947bd14e257d3dfcd5ef01d8ce0'


# The ending calls these two functions in sequence. Each has a separate
# 16-byte result so the same line can name two people. Use the same
# dictionary as the story. The longest English nickname needs 15 letters.
NAMES = (
    # Girls 1 through 8 use the first name buffer.
    0x248affff,  # 3165e8  addiu t2,a0,-1
    0x2d480008,  # 3165ec  sltiu t0,t2,8
    0x11000003,  # 3165f0  beqz t0,316600 <absent>
    0x3c040091,  # 3165f4  lui a0,0x91
    0x10000003,  # 3165f8  b 316608 <names>
    0x2484c108,  # 3165fc  addiu a0,a0,-16120
    0x03e00008,  # 316600  jr ra
    0x00001025,  # 316604  move v0,zero
    # Pack the saved form of address on the stack using the story lookup.
    0x27bdffe0,  # 316608  addiu sp,sp,-32
    0xffbf0000,  # 31660c  sd ra,0(sp)
    0xffa40008,  # 316610  sd a0,8(sp)
    0x00003025,  # 316614  move a2,zero
    0x0c075d14,  # 316618  jal 1d7450
    0x27a50010,  # 31661c  addiu a1,sp,16
    # Expand the base name and any second token for its honorific.
    0x0c075cca,  # 316620  jal 1d7328
    0x27a50010,  # 316624  addiu a1,sp,16
    0x93a80012,  # 316628  lbu t0,18(sp)
    0x1100000d,  # 31662c  beqz t0,316664 <finish>
    0x00402025,  # 316630  move a0,v0
    0x10000009,  # 316634  b 31665c <tail>
    0x27a50012,  # 316638  addiu a1,sp,18
    0x00000000,  # 31663c  nop
    # The two boys use the next buffer. Both can appear on one line.
    0x248affff,  # 316640  addiu t2,a0,-1
    0x2488fff7,  # 316644  addiu t0,a0,-9
    0x2d080002,  # 316648  sltiu t0,t0,2
    0x1100ffec,  # 31664c  beqz t0,316600 <absent>
    0x3c040091,  # 316650  lui a0,0x91
    0x1000ffec,  # 316654  b 316608 <names>
    0x2484c118,  # 316658  addiu a0,a0,-16104
    0x0c075cca,  # 31665c  jal 1d7328
    0x00000000,  # 316660  nop
    0xa0400000,  # 316664  sb zero,0(v0)
    0xdfa20008,  # 316668  ld v0,8(sp)
    0xdfbf0000,  # 31666c  ld ra,0(sp)
    0x03e00008,  # 316670  jr ra
    0x27bd0020,  # 316674  addiu sp,sp,32
)


WRAP = (
    # S2 holds the 256-byte result, S5 its byte count, S1 the cursor.
    0x12a0002e,  # 103a20  beqz s5,103adc <done>
    0x00000000,  # 103a24  nop
    # Preserve the original fade and colour commands on every row.
    0x02513821,  # 103a28  addu a3,s2,s1
    0x02c03025,  # 103a2c  move a2,s6
    0x03a02025,  # 103a30  move a0,sp
    0x0c0abb30,  # 103a34  jal 2aecc0
    0x26e5bfd0,  # 103a38  addiu a1,s7,-16432
    0x02b14023,  # 103a3c  subu t0,s5,s1
    0x2d090019,  # 103a40  sltiu t1,t0,25
    0x1520000f,  # 103a44  bnez t1,103a84 <line>
    0x01009825,  # 103a48  move s3,t0
    0x24130018,  # 103a4c  li s3,24
    0x24090020,  # 103a50  li t1,32
    0x02515021,  # 103a54  addu t2,s2,s1
    # Look back for the last space in the available width.
    0x01535821,  # 103a58  addu t3,t2,s3
    0x916c0000,  # 103a5c  lbu t4,0(t3)
    0x11890007,  # 103a60  beq t4,t1,103a80 <atspace>
    0x00000000,  # 103a64  nop
    0x2673ffff,  # 103a68  addiu s3,s3,-1
    0x1660fffa,  # 103a6c  bnez s3,103a58 <check>
    0x00000000,  # 103a70  nop
    0x24130018,  # 103a74  li s3,24
    0x10000002,  # 103a78  b 103a84 <line>
    0x00000000,  # 103a7c  nop
    0x26310001,  # 103a80  addiu s1,s1,1
    # Use the narrow font at 55/64 scale, in the same 240 pixels.
    0x02338821,  # 103a84  addu s1,s1,s3
    0x3c013f5c,  # 103a88  lui at,0x3f5c
    0x44816000,  # 103a8c  mtc1 at,$f12
    0x3c013f80,  # 103a90  lui at,0x3f80
    0x0c0bfbb0,  # 103a94  jal 2feec0
    0x44816800,  # 103a98  mtc1 at,$f13
    # Retain the original y position and 13-pixel baseline spacing.
    0x00104040,  # 103a9c  sll t0,s0,0x1
    0x01104021,  # 103aa0  addu t0,t0,s0
    0x00084080,  # 103aa4  sll t0,t0,0x2
    0x01104021,  # 103aa8  addu t0,t0,s0
    0x2508008a,  # 103aac  addiu t0,t0,138
    0x44886800,  # 103ab0  mtc1 t0,$f13
    0x3c014220,  # 103ab4  lui at,0x4220
    0x46806b60,  # 103ab8  cvt.s.w $f13,$f13
    0x44816000,  # 103abc  mtc1 at,$f12
    0x2404002d,  # 103ac0  li a0,45
    0x03a02825,  # 103ac4  move a1,sp
    0x0c0bfb42,  # 103ac8  jal 2fed08
    0x02603025,  # 103acc  move a2,s3
    0x0235402a,  # 103ad0  slt t0,s1,s5
    0x1500ffd4,  # 103ad4  bnez t0,103a28 <start>
    0x26100001,  # 103ad8  addiu s0,s0,1
    0x08040ee6,  # 103adc  j 103b98 <done+0xbc>
    0x00000000,  # 103ae0  nop
)


def rows(text):
    """Emulate the credit renderer after both player-specific names resolve."""
    out = []
    while len(text) > COLUMNS:
        space = text.rfind(' ', 0, COLUMNS+1)
        if space <= 0:
            raise ValueError(f'Long word in the credits: {text!r}')
        out.append(text[:space])
        text = text[space+1:]
    out.append(text)
    return out


def layouts():
    """Only the lengths and spaces in a name affect word wrap."""
    names = set(lexicon.NICKNAMES)
    for name in lexicon.FAMILY+lexicon.GIVEN:
        names.update(name+suffix for suffix in lexicon.SUFFIX)
    if max(map(len, names)) > 15:
        raise ValueError('Name exceeds the 16-byte ending buffer')
    return {re.sub(r'[^ ]', 'x', name) for name in names}


def captions(path, original):
    """The Japanese routines share outcomes. Never move the intervening jump tables."""
    endings = {}
    forms = layouts()
    with path.open(encoding='utf8', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ['offset', 'source_sha256', 'english']:
            raise ValueError(f'Wrong epilogue columns in {path.name}')
        for row in reader:
            addr = int(row['offset'], 16)
            if not BANK <= addr < END or addr%8 or addr in endings or None in row:
                raise ValueError(f'Unexpected epilogue offset {addr:x}')
            pos = addr-BANK
            old = original[pos:original.index(0, pos)]
            size = (len(old)+8)//8*8
            text = row['english']
            if (hashlib.sha256(old).hexdigest() != row['source_sha256']
                    or any(original[pos+len(old):pos+size])):
                raise ValueError(f'Check the epilogue source at {addr:x}')
            if (not text or len(text) >= size or text != text.strip() or '  ' in text
                    or not re.fullmatch('[ -z]+', text) or '%' in text.replace('%s', '')
                    or text.count('%s') != old.count(b'%s') or text.count('%s') > 2):
                raise ValueError(f'Check epilogue text at {addr:x} ({size-1} bytes): {text!r}')
            for pair in itertools.product(forms, repeat=text.count('%s')):
                expanded = text % pair
                if len(expanded) > 252 or len(rows(expanded)) > 6:
                    raise ValueError(f'Too much text at {addr:x}')
            endings[addr] = (size, text)
    if len(endings) != 143:
        raise ValueError('Expected 143 distinct epilogue messages')
    # The fallback in several switches is five full-width question marks.
    if original[0x610020-BANK:0x610030-BANK] != b'\x81\x48'*5+bytes(6):
        raise ValueError('Unknown epilogue fallback')
    endings[0x610020] = (16, '?????')
    locations = b''.join(struct.pack('<I', k) for k in sorted(endings))
    if hashlib.sha256(locations).hexdigest() != ADDRESS_HASH:
        raise ValueError('Unexpected epilogue addresses')
    return endings


def replacements(iso, elf, data5, checksum):
    def read(start, length, sha):
        iso.seek(start)
        data = bytearray(iso.read(length))
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError(f'Unexpected graduation data at {start:x}')
        return data

    first = elf+BANK-menu.BIAS
    labels = elf+graduation.TITLE-menu.BIAS
    iso.seek(labels)
    names = bytearray(iso.read(graduation.TITLE_SIZE))
    graduation.titles(names)
    hooks = elf+FIRST-0x1d7ec0
    address = data5+CREDIT_SECTOR*2048
    data = read(first, END-BANK, AFTER_HASH)
    funcs = read(hooks, LAST-FIRST, NAME_HASH)
    roll = read(address, SIZE, ROLL_HASH)
    if roll[-4:] != checksum(roll[:-4]):
        raise ValueError('Unexpected graduation overlay checksum')
    for addr, (size, text) in captions(ROOT/'afterwords.csv', data).items():
        data[addr-BANK:addr-BANK+size] = text.encode('ascii').ljust(size, b'\0')
    if len(NAMES)*4 > len(funcs) or len(WRAP)*4 > 0x3b98-0x3a20:
        raise ValueError('Graduation code is too long')
    struct.pack_into(f'<{len(NAMES)}I', funcs, 0, *NAMES)
    # Keep the prologue, the original destination table and the epilogue.
    # English breaks at spaces after the game fills in both names.
    roll[0x3a20:0x3b98] = struct.pack(f'<{len(WRAP)}I', *WRAP).ljust(0x178, b'\0')
    reflection.localize(roll)
    graduation.localize(roll)
    credits.localize(roll)
    roll[-4:] = checksum(roll[:-4])
    return {first: data, hooks: funcs, address: roll, labels: names}
