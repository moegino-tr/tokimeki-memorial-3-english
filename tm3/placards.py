"""The speech contest sign and five talk titles on the folded stage boards."""
import hashlib
import struct

import atp
import cardtype


BASE = 1511783*2048
SIZE = 15*2048
RAW = 88560
SOURCES = {
    299874: '8e90bf7867fc694e36c1a960d277525b4d6ba1908c552a8cc45e5cc03f6f7a8d',
    299904: 'c0deddca9519a96e64fdb918571181f7be1146b6ab12d231b913626d7279de1d',
}
FACES = (0x7fe0, 0xa440, 0xc8a0, 0xed00, 0x11160, 0x135c0)
# Each board is 64 by 128 pixels. The top and bottom can disappear when
# the camera turns. Leave the faces of the folded card in their original order.
TITLES = (
    (('Speech', 35, 16), ('Contest', 66, 15)),
    (('Granny', 21, 17), ('and', 56, 14), ('Me', 85, 20)),
    (('My', 31, 20), ('Research', 70, 14)),
    (('My', 31, 20), ('Dream', 70, 18)),
    (('My', 18, 17), ('Club', 51, 18), ('and I', 85, 16)),
    (('Looking', 32, 16), ('Back', 69, 19)),
)


def colours(raw, pos):
    """Map each ink index to RGBA. The palette swaps the inner two banks."""
    start = pos+8192+32
    return [tuple(raw[p:p+4]) for i in range(256)
            for p in [start+4*(i ^ 24 if i & 24 in (8, 16) else i)]]


def paint(raw):
    # A second copy of the title is part of the frame model. Its
    # palette comes after both frame textures, separate from the faces.
    if (raw[0x3720:0x5720] != raw[0x7fe0:0x9fe0] or
            raw[0x7760:0x7b60] != raw[0xa000:0xa400]):
        raise ValueError("Mismatched podium labels")
    for pos, title in zip(FACES, TITLES):
        if struct.unpack_from('<4HI', raw, pos-24) != (64, 128, 8, 0, 8192):
            raise ValueError("Unexpected podium texture")
        palette = colours(raw, pos)
        if palette[0] != (244, 244, 233, 128):
            raise ValueError("Unexpected paper colour")
        opaque = [i for i, c in enumerate(palette) if c[3] == 128]
        # The contest board has only 16 active colours. Match the density
        # to the palette of each board, leaving transparent entries unused.
        inks = [min(opaque, key=lambda i: abs(palette[i][0]-round(244*(16-n)/16)))
                for n in range(17)]
        if palette[inks[-1]][0] > 20:
            raise ValueError("Missing black ink")
        raw[pos:pos+8192] = bytes(8192)
        for text, top, height in title:
            ink = cardtype.write(text, 3, top, 58, height, weight=.148,
                                 contrast=.07, spacing=4.75, stretch=1.04)
            for (x, y), n in ink.items():
                if not 1 <= x < 63 or not 2 <= y < 126:
                    raise ValueError(f"Clipped speech title {text}")
                raw[pos+64*y+x] = inks[n]
    raw[0x3720:0x5720] = raw[0x7fe0:0x9fe0]


def replacements(iso, checksum):
    changes = {}
    for sector, digest in SOURCES.items():
        address = BASE+2048*sector
        iso.seek(address)
        data = iso.read(SIZE)
        if hashlib.sha256(data).hexdigest() != digest or checksum(data[:-4]) != data[-4:]:
            raise ValueError(f"Unexpected speech sign at {sector}")
        raw = bytearray(atp.decode(data[:-4], RAW))
        if len(raw) != RAW:
            raise ValueError(f"Wrong podium model size at {sector}")
        paint(raw)
        packed = atp.encode(raw)
        if len(packed) > SIZE-4 or atp.decode(packed, RAW) != raw:
            raise ValueError(f"Cannot store speech sign at {sector}")
        block = packed.ljust(SIZE-4, b'\0')
        changes[address] = block+checksum(block)
    return changes
