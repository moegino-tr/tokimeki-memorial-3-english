"""Dialogue encoding for the Japanese SLPM-65080 executable, version 1.03."""
import re
import struct

import lexicon

# The game scans a high-bit byte and a second byte as one script character.
# A0..CD aren't CP932 double-byte leads. Use them for two printable letters,
# leaving CR, name instructions, voices and all Japanese pairs in place.
PAIR_MIN = 0xa0
PAIR_MAX = 0xcd
PAD = 0xce
COLON = b'\xad\x20'
# Speaker IDs 49..52, in disc order.
SPEAKERS = ('Yukiko', 'Rika', 'Mari', 'Chitose', 'Emi', 'Serika',
            'Kazumi', 'Hotaru', 'Masaki', 'Takuo')


def encode(text):
    if not text.strip() or not re.fullmatch(r"[ -z…\n]+", text):
        raise ValueError(f"Unsupported dialogue: {text!r}")
    lines = text.replace('…', '...').split('\n')
    if len(lines) > 3 or any(len(line) > 36 for line in lines):
        raise ValueError(f"Check line wrapping: {text!r}")
    result = bytearray()
    for index, line in enumerate(lines):
        if index:
            result.append(13)
        raw = line.encode('ascii')
        if len(raw) % 2:
            raw += b' '
        for left, right in zip(raw[::2], raw[1::2]):
            result.extend((0x90 + (left >> 1), ((left & 1) << 7) | right))
    return bytes(result)


def speaker(label):
    """Keep the name and colon together, even with an odd letter count."""
    data = encode(label)
    # An isolated final letter takes the same two bytes as a pair but
    # prints just one glyph. There is no padding between "Emi" and ":".
    if len(label) % 2:
        return data[:-2] + lexicon.line(label[-1])
    return data


def padding(count):
    if count < 0 or count == 1:
        raise ValueError("Need at least two spare bytes")
    # Keep the original span length even when changing the line count. The
    # text scanner counts CR as one byte. The printer skips it with the tag.
    if count % 2:
        return bytes((PAD, 3, 13)) + bytes((PAD, 2)) * ((count - 3) // 2)
    return bytes((PAD, 2)) * (count // 2)


def _jump(address):
    return 0x08000000 | (address >> 2)


def _words(*words):
    return struct.pack(f'<{len(words)}I', *words)


# PS2 little-endian instructions. Each jump has one delay slot. The new
# routines fit in linker alignment gaps after .rodata, .lit4 and .sdata.
SKIP = 0x612a24
LABEL = SKIP + 12 * 4
NAMES = 0x612d14


def executable(iso, elf):
    """Return file offsets and bytes. Call only on a hash-verified original."""
    result = {}

    def edit(address, data, expected=None):
        # These two LOAD segments have different virtual-to-file deltas.
        offset = elf + address - (0x1d7ec0 if address < 0x318b00 else 0x1d7f00)
        iso.seek(offset)
        old = iso.read(len(data))
        if old != (bytes(len(data)) if expected is None else expected):
            raise ValueError(f"Unexpected executable bytes at {address:#x}")
        result[offset] = bytes(data)

    # Keep the name visible in calls like "Ito-kun!" even when its
    # pronunciation is unavailable. Retain the original Japanese marks
    # in the new list. The game still returns the empty string at 426808.
    iso.seek(elf+0x4267e0-0x1d7f00)
    if iso.read(34) != lexicon.punctuation()[:34]:
        raise ValueError('Unexpected original name punctuation')
    address = lexicon.ADDRESS + lexicon.PUNCTUATION
    edit(0x257548, _words(0x3c020000 | ((address+0x8000) >> 16),
                          0x24450000 | (address & 0xffff)), _words(0x3c020042, 0x244567e0))

    # At this point v1 is the lead byte. Ignore only CE 02 and CE 03 CR
    # fill inside a dialogue record. No delay or cursor advance for fill.
    edit(0x30e790, _words(_jump(SKIP), 0x2465ff32),  # addiu a1,v1,-206
         _words(0x0200202d, 0x2652ffff))
    edit(SKIP, _words(
        0x14a00009, 0x0200202d,  # bnez a1,normal / move a0,s0
        0x92050001, 0x24a6fffe,  # lbu a1,1(s0) / addiu a2,a1,-2
        0x2cc60002, 0x10c00004,  # sltiu a2,a2,2 / beqz a2,normal
        0, 0x02058021,           # nop / addu s0,s0,a1
        _jump(0x30e89c), 0x92040000,  # resume at next lead / lbu a0,0(s0)
        _jump(0x30e798), 0x2652ffff,  # normal: original call / addiu s2,s2,-1
    ))

    # Keep the original speaker lookup and its later unknown-name checks.
    # Use the English table only if the next script operation is marked by
    # our packed colon following the two-byte indentation instruction. A
    # player name (a0 == 0) must never read the script state here.
    edit(0x256b64, _words(_jump(LABEL)), _words(0x8e1063f8))
    edit(LABEL, _words(
        0x10800008, 0x8e1063f8,  # beqz a0,return / original lw s0,63f8(s0)
        0x8e480000, 0x91080002,  # lw t0,0(s2) / lbu t0,2(t0)
        0x390800ad, 0x15000003,  # xori t0,t0,ad / bnez t0,return
        0x3c080061, 0x01114021,  # lui t0,61 / addu t0,t0,s1
        0x8d102d04,              # lw s0,2d04(t0), s1 starts at 16
        _jump(0x256b6c), 0,
    ))
    names = bytearray(4 * len(SPEAKERS))
    for i, label in enumerate(SPEAKERS):
        pointer = NAMES + len(names)
        names.extend(speaker(label) + b'\0')
        struct.pack_into('<I', names, i * 4, pointer)
    if NAMES + len(names) > 0x612d80:
        raise ValueError("Speaker table too large")
    edit(NAMES, names)

    result.update(lexicon.install(iso, elf))
    return result
