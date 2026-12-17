"""Selected club posters in DATA4. Each has its own 256-color palette."""
import struct

import atp
import menu

# Sector, sector count, image width, original stream size, captions. The
# first 1120 bytes contain the original sprite, palette and texture table.
# Captions use the poster's own ink and paper colors, indexed by the PS2.
# Each tuple is (text, x, y, width, height, ink, paper, accent, letter height).
POSTERS = (
    (0, 13, 240, 0x5bb3, (
        ('AIKIDO CLUB', 0, 5, 240, 36, 1, 33, 179, 21),
        ('NOW RECRUITING', 54, 124, 186, 37, 179, 33, 1, 14))),
    (13, 12, 176, 0x5664, (
        ('GLITZ & GLAM', 10, 28, 156, 28, 93, 224, 88, 14),
        ('DRAMA CLUB', 20, 175, 136, 44, 93, 224, 88, 21))),
    (25, 9, 240, 0x3dec, (
        ('RADIO CLUB', 46, 71, 148, 43, 66, 1, 174, 21),)),
    (34, 11, 240, 0x4bd9, (
        ('SCIENCE CLUB', 0, 0, 156, 36, 44, 191, 154, 21),)),
    (45, 13, 240, 0x61d7, (
        ('RUN WITH THE WIND!', 0, 0, 240, 53, 7, 239, 67, 21),
        ('TRACK TEAM', 41, 53, 158, 44, 239, 7, 239, 21))),
    (58, 11, 176, 0x4fa9, (
        ('JOIN THE', 22, 2, 116, 28, 30, 160, 30, 14),
        ('STUDENT COUNCIL', 18, 30, 148, 42, 160, 30, 150, 14))),
    # The soccer poster already reads SOCCER CLUB and GET GOAL!!
    (79, 12, 240, 0x558b, (
        ('A CHAT UNDER THE STARS', 0, 0, 204, 50, 105, 203, 234, 14),
        ('ASTRONOMY CLUB', 28, 69, 184, 45, 21, 203, 234, 21),
        ('GIRLS WELCOME!', 48, 141, 168, 32, 234, 203, 105, 14))),
    (91, 12, 176, 0x5aef, (
        ('TENNIS CLUB', 6, 183, 166, 46, 255, 52, 241, 21),)),
    (103, 13, 176, 0x6141, (
        ('BASEBALL CLUB', 0, 0, 176, 26, 81, 1, 215, 14),
        ('KOSHIEN OR BUST!', 0, 214, 176, 26, 1, 81, 1, 14))),
)


def baseball(raw):
    # The lettering wraps around both players. Fit the complete drawing
    # between two captions, retaining the original indices and proportions.
    frame = bytearray([1])*len(raw)
    for y in range(188):
        start = (26+y)*176+19
        row = ((2*y+1)*240//376)*176
        for x in range(138):
            frame[start+x] = raw[row+(2*x+1)*176//276]
    return frame


def caption(raw, width, spec):
    text, x, y, w, h, ink, paper, accent, height = spec
    if min(x, y) < 0 or x+w > width or (y+h)*width > len(raw):
        raise ValueError(f"Outside poster: {text}")
    # Keep a little of the paper visible at the ends of long slogans.
    glyphs = menu.label(text, w-12, h, ink, None, paper, height)
    art = [bytearray([paper])*6 + row + bytearray([paper])*6 for row in glyphs]
    for j, row in enumerate(art):
        if j in (1, h-2):
            row[3:-3] = bytes([accent])*(w-6)
        start = (y+j)*width + x
        raw[start:start+w] = row


def replacements(iso, checksum):
    patches = {}
    length = 240 * 176
    header = struct.pack('<4sI', b'ATP\0', length)
    for sector, count, width, size, captions in POSTERS:
        offset = menu.DATA4 + sector * menu.SECTOR
        iso.seek(offset)
        block = bytearray(iso.read(count * menu.SECTOR))
        if (len(block) != count*menu.SECTOR or checksum(block[:-4]) != block[-4:]
                or struct.unpack_from('<II4H', block, 0x450) !=
                (1, 0x460, 1, 1, width, length//width)):
            raise ValueError(f"Unexpected club poster at sector {sector}")
        raw = bytearray(atp.decode(header + block[0x460:0x460+size], length))
        if sector == 103:
            raw = baseball(raw)
        for spec in captions:
            caption(raw, width, spec)
        stream = atp.encode(raw)[8:]
        if len(stream) > size or atp.decode(header+stream, length) != raw:
            raise ValueError(f"Invalid poster at {sector}, packed {len(stream)}/{size}")
        block[0x460:0x460+size] = stream.ljust(size, b'\0')
        block[-4:] = checksum(block[:-4])
        patches[offset] = block
    return patches
