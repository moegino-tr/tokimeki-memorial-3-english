"""The entrance ceremony banner, title subtitle and hilltop legend."""
import hashlib
import struct

import atp
import cardtype
import menu
import newyear


BASE = 1811738*menu.SECTOR
CEREMONY = BASE+70150*menu.SECTOR
SECTORS = 141
SOURCE = '4b6a07a10fc00b2a86ecbab89993d055f990e4d6fb7e84c88aedfc0443b1a859'
HEIGHT = 448
STRIDE = 256
SIZE = HEIGHT*STRIDE
HEADER = struct.pack('<4sI', b'ATP\0', SIZE)
# There are five vertical strips. Only the middle three touch the banner.
STREAMS = ((60976, 54827), (115808, 55138), (170960, 57762))


def palette(data):
    """The same bank order as the postcards, here with 32-bit colours."""
    start = struct.unpack_from('<I', data, 8)[0]+16
    for i in range(256):
        pos = start+4*(i ^ 24 if i & 24 in (8, 16) else i)
        yield tuple(data[pos:pos+3])


def letter(page):
    # Use the top and bottom of the paper as a guide to the lighting.
    # Horizontal positions here are relative to the second strip.
    w = page.width
    for y in range(29, 63):
        for x in range(153, 604):
            top = page.original[(21+y%7)*w+x]
            bottom = page.original[(63+y%7)*w+x]
            page.buf[y*w+x] = page.mix(top, bottom, (y-29)//2)
    # Put the date on the second line so that the calendar in the top
    # left corner of the moving shot doesn't cover the year.
    ink = (62, 48, 39)
    page.pen('MOEGINO HIGH', 224, 19, 310, 15, ink, weight=.129, contrast=.20,
             spacing=7, stretch=1.24)
    page.pen('2002 Entrance Ceremony', 220, 44, 318, 20, ink, weight=.119,
             contrast=.18, spacing=4.5, stretch=1.13)


def replacements(iso, checksum):
    iso.seek(CEREMONY)
    data = bytearray(iso.read(SECTORS*menu.SECTOR))
    if hashlib.sha256(data).hexdigest() != SOURCE or checksum(data[:-4]) != data[-4:]:
        raise ValueError("Unexpected entrance ceremony illustration")
    strips = []
    for i, (start, length) in enumerate(STREAMS, 1):
        if struct.unpack_from('<I4H', data, 0x494+12*i) != (start, 1, 1, STRIDE, HEIGHT):
            raise ValueError(f"Wrong gym texture {i}")
        strips.append(atp.decode(HEADER+data[start:start+length], SIZE))
    raw = b''.join(strip[p:p+STRIDE] for p in range(0, SIZE, STRIDE) for strip in strips)
    page = newyear.Card(raw, STRIDE*len(strips), HEIGHT, tuple(palette(data)))
    letter(page)
    for i, (start, length) in enumerate(STREAMS):
        raw = b''.join(page.buf[p:p+STRIDE] for p in range(i*STRIDE, len(page.buf), page.width))
        packed = atp.encode(raw)
        if len(packed) > length+8 or atp.decode(packed, SIZE) != raw:
            raise ValueError(f"Cannot repack gym texture {i+1}")
        data[start:start+length] = packed[8:].ljust(length, b'\0')
    data[-4:] = checksum(data[:-4])
    return {CEREMONY: data}


LEGEND = (1899754+4435)*menu.SECTOR
LEGEND_SOURCE = '1198f4e2cb0568069052d7f9e1919d124a1555a57049f0e1656c9c19e04b11e2'
LEGEND_BASE = 0x172a0
LEGEND_PAGES = {0: (0x200, 0x991), 1: (0x9a0, 0x1426),
                2: (0x1430, 0x1dae), 3: (0x1db0, 0x28f9)}
VERSE = ('On that fateful day,', 'as cherry blossoms dance,',
         'the two who pledge their love', 'will be bound forever...')


def darken_verse(data):
    """Keep the four fades. Give the pink ink a deeper plum centre."""
    p = LEGEND_BASE + 0x180
    if hashlib.sha256(data[p:p+64]).hexdigest() != (
            'b55fa992aca72f92a445a7e65cc6a2bc7a54a70fdc0844760fd21b3dc7600c22'):
        raise ValueError("Unexpected legend palette")
    # One palette is shared by the four text lines. Each level retains
    # its original alpha. The first entry is the transparent background.
    for i in range(1, 16):
        pos = p+4*i
        data[pos:pos+3] = bytes(c+(i-1)*(244-c)//17 for c in (132, 44, 114))


def verse_pieces(sheet, index):
    """Read the original strips in screen coordinates. Lines 3 and 4 share a page."""
    pos = sheet.base + sheet.word(sheet.base+20+index*4)
    count = (3, 3, 4, 5)[index]
    for i in range(count):
        x, y, w, h, dx, dy, palette, _, _, flags = struct.unpack_from(
            '<6h4B', sheet.data, pos+i*16)
        if (bool(flags & 128) != (i == count-1) or palette//32 not in LEGEND_PAGES
                or not 0 <= x < x+w <= 128 or not 0 <= y < y+h <= 128):
            raise ValueError(f"Unexpected legend strip {index}/{i}")
        yield palette//32, x, y, w, h, dx, dy


def letter_verse(sheet):
    for tile in sheet.tiles.values():
        for row in tile:
            row[:] = bytes(128)
    # Centre each line on its full-height strips. The short pieces at
    # the far right of lines 1 and 4 once held Japanese punctuation.
    for i, text in enumerate(VERSE):
        parts = list(verse_pieces(sheet, i))
        width = (248, 330, 416, 288)[i]
        centre = (-12, -2, -2, -20)[i]
        points = cardtype.write(text, 0, 5, width, 23 if i == 3 else 24,
                                tilt=.135, contrast=.21, weight=.124, spacing=4, stretch=.93)
        for (x, y), level in points.items():
            px, py = x-width//2+centre, y-20
            for page, u, v, w, h, dx, dy in parts:
                if dx <= px < dx+w and dy <= py < dy+h:
                    # Lavender fades from opaque (1) to transparent (0).
                    sheet.tiles[page][v+py-dy][u+px-dx] = min(15, 17-level)
                    break
            else:
                raise ValueError(f"Clipped legend line {i+1}")


def legend(iso, checksum):
    iso.seek(LEGEND)
    data = bytearray(iso.read(388*menu.SECTOR))
    if hashlib.sha256(data).hexdigest() != LEGEND_SOURCE or checksum(data[:-4]) != data[-4:]:
        raise ValueError("Unexpected legend overlay")
    sheet = menu.Sheet(data, LEGEND_BASE, LEGEND_PAGES)
    letter_verse(sheet)
    sheet.save()
    darken_verse(data)
    data[-4:] = checksum(data[:-4])
    return {LEGEND: data}


# The animated logo and the standalone subtitle both use the same three
# 128 by 40 strips in the last page. Their draw order differs.
TITLE = 0x29c20
SUBTITLE = 'Where We Promised to Meet'
SUBTITLE_START = TITLE+0x5dd0
SUBTITLE_SIZE = 0xf24


def subtitle_pixels():
    page = bytearray(128*128)

    def dot(x, y, density):
        if not (0 <= x < 384 and 0 <= y < 40 and 1 <= density <= 16):
            raise ValueError("Clipped subtitle")
        tile, u = divmod(x, 128)
        page[(tile*40+y)*128+u] = 243+(density+1)//2

    text = cardtype.write(SUBTITLE, 31, 8, 322, 22, weight=.123, tilt=.19,
                          spacing=4.5, contrast=.21, bounce=.25)
    for (x, y), density in text.items():
        dot(x, y, density)
    # The Japanese subtitle has a gently falling wave on either side.
    # Offsets in eighths of a pixel let the tips taper smoothly.
    for edge in (4, 358):
        wave = (0, -6, -11, -15, -17, -18, -18, -16, -12, -7, -2,
                3, 8, 13, 17, 19, 19, 17, 14, 10, 5, -1)
        for x, level in enumerate(wave):
            radius = min(13, 4+2*min(x, len(wave)-1-x))
            for y in range(-5, 6):
                density = min(16, 2*(radius+4-abs(y*8-level)))
                if density > 0:
                    dot(edge+x, 21+y, density)
    return bytes(page)


def subtitle(data, checksum):
    """Edit only the subtitle page inside the existing title menu overlay."""
    if hashlib.sha256(data[TITLE:0x30920]).hexdigest() != (
            'e144f80c49f0b1a1bb59e564f816cb72b26dfe20b1b55d97f5371c0396274a4a'):
        raise ValueError("Unexpected logo sheet")
    raw = subtitle_pixels()
    packed = atp.encode(raw)
    if len(packed) > 8+SUBTITLE_SIZE or atp.decode(packed, len(raw)) != raw:
        raise ValueError("Cannot repack title subtitle")
    data[SUBTITLE_START:SUBTITLE_START+SUBTITLE_SIZE] = packed[8:].ljust(SUBTITLE_SIZE, b'\0')
    data[-4:] = checksum(data[:-4])
