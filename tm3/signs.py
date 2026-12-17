"""Patch lettering on DATA2 backgrounds while preserving the original strip directory."""
import hashlib
import struct

import atp
import cardtype
import newyear
import notices
import sceneart
import scenery

SOURCES = {
    1930: (79, '4c7fbcf2ef3f8ee864f1db8514603eb2290e3e965fe10df93f4ddb877e39d9eb'),
    2009: (79, '9a68c79428d196421e46db198a9a65df9cbdf932418825c22835233ea417b8ec'),
    2088: (88, 'c6fb5e2bf5f482a952233ae5ba5451322968b0f2b4e2db4d2b2d4259e2d95de2'),
    2176: (79, '80fad227dfcc7112ae5ee09547ec8d26b3e36e649b25d2c2afb7b9b1d465faa4'),
    2255: (79, '10ae0b66f75f5634f5e1611ee7c375ec82cb8f78a1d171e2461a681db58cd851'),
    2334: (88, 'c6fb5e2bf5f482a952233ae5ba5451322968b0f2b4e2db4d2b2d4259e2d95de2'),
    2422: (77, '1a6ed981f2a0daa8224d25eac4b50b3b1588be26aab3392aab4b3f550936333a'),
    2499: (80, 'ffbbfdbdcd8d9a318de975f44cc22150ed0c87722b61be45aeacd4a72f6f4b24'),
    2579: (80, '4c19e3cb9bed053b5a56664bd1ce6db0119182c215eeabd0e8779f8961512136'),
    2659: (89, 'd13d45863ad019b0baa77440eddb953fbd283772068597539c4d8dcdf6699779'),
    2748: (80, '55f388b9a4c63d1ec5e3f16d0068775773043a414e16d3d80fceb028304486be'),
    2828: (80, 'cb8651866233feeba41bed74636d7bca22977787cdc2891baa9ade4af3fce136'),
    39997: (78, 'e52bceac5bce2e54ec9bceb81d0c2bc74cd1e63b279bf8326b358e4551c818e3'),
    40075: (81, 'b638566838177b4097dc7f7fa4b747ceaf166cdf807917140a86358f92b36a85'),
    40374: (80, '8c6f9b3563af40cff7a8dfef6db832a41ea5df8731781b34812b0097f38a901b'),
    40454: (78, '23edf535ee0261d18fba0ee246bb7c9b83d4d0ce70c5d832b7f749ba1e997f98'),
}
RAIN = (2088, 2334, 2659)
NIGHT = (2422, 2828)
HEIGHT, WIDTH, STRIP = 448, 640, 128
HEADER = struct.pack('<4sI', b'ATP\0', STRIP*HEIGHT)


def river(page, sector):
    # The sign moves eleven pixels to the left in the rainy shots.
    # Its top edge recedes from the viewer toward the right-hand post.
    dx = -11 if sector in RAIN else 0
    for x in range(100+dx, 265+dx):
        for y in range(79, 161):
            a = page.original[(78+y%3)*WIDTH+x]
            b = page.original[(162+y%12)*WIDTH+x]
            page.buf[y*WIDTH+x] = page.mix(a, b, (y-76)//5)
    ink = (166, 181, 218) if sector in NIGHT else (234, 234, 227)
    for text, y, width, height in (('MOEGINO', 88, 133, 19), ('Riverside Park', 125, 164, 23)):
        points = cardtype.write(text, 180+dx-width//2, y, width, height,
                                weight=.127, spacing=6 if y == 88 else 4.2, stretch=1.15)
        # The horizon is just above the lower edge of the board.
        tilted = {}
        for (u, v), density in points.items():
            shift, fraction = divmod((u-180-dx)*(193-y-height//2), 1420)
            extra = (density*fraction+710)//1420
            for row, amount in ((v+shift, density-extra), (v+shift+1, extra)):
                tilted[u, row] = tilted.get((u, row), 0) + amount
        page.stamp(tilted, (14, 14, 31), 1, 1)
        page.stamp(tilted, ink)


def strips(data):
    layout = struct.unpack_from('<4I', data)
    if layout == (16, 104, 128, 1168):
        count, first = 5, 1232
    elif layout == (16, 152, 176, 1216):
        count, first = 8, 1328
    elif layout == (16, 184, 208, 1248):
        count, first = 10, 1376
    else:
        raise ValueError("Bad sign directory")
    table = layout[-1]
    if struct.unpack_from('<I', data, table)[0] != count:
        raise ValueError("Bad background strip count")
    starts = []
    for i in range(count):
        pos, flag, fmt, width, height = struct.unpack_from('<I4H', data, table+4+12*i)
        if (flag, fmt, width, height) != (1, 1, STRIP, HEIGHT):
            raise ValueError("Bad background dimensions")
        starts.append(pos)
    starts.append(len(data)-4)
    if starts[0] != first or any(a >= b for a, b in zip(starts, starts[1:])):
        raise ValueError("Bad strip positions")
    return starts


def unpack(data):
    starts = strips(data)
    tiles = [atp.decode(HEADER+data[a:b], STRIP*HEIGHT)
             for a, b in zip(starts, starts[1:])]
    return b''.join(tile[y:y+STRIP] for y in range(0, STRIP*HEIGHT, STRIP)
                    for tile in tiles)


def translate(sector, data):
    raw = unpack(data)
    width = len(raw)//HEIGHT
    page = newyear.Card(raw, width, HEIGHT, list(scenery.palette(data)))
    if sector in sceneart.BACKGROUNDS:
        sceneart.plan(page, sceneart.BACKGROUNDS[sector][0])
    elif sector in notices.SOURCES:
        notices.translate(page, sector)
    elif sector < 3000:
        river(page, sector)
    else:
        campus(page, sector)
    return page


def encode(data, page):
    starts = strips(data)
    if page.width != STRIP*(len(starts)-1) or len(page.buf) != page.width*HEIGHT:
        raise ValueError("Sign and background sizes differ")
    result = bytearray(data)
    for index, (first, end) in enumerate(zip(starts, starts[1:])):
        pos = index*STRIP
        def column(buf):
            return b''.join(buf[y:y+STRIP] for y in range(pos, page.width*HEIGHT, page.width))
        raw = column(page.buf)
        if column(page.original) == raw:
            continue
        packed = atp.encode(raw)
        if len(packed)-8 > end-first or atp.decode(packed, STRIP*HEIGHT) != raw:
            raise ValueError(f"Cannot store sign strip {index}")
        result[first:end] = packed[8:].ljust(end-first, b'\0')
    return result


def replacements(iso, checksum):
    changes = {}
    extra = {n: (size, sha) for n, (_, size, sha) in sceneart.BACKGROUNDS.items()}
    for sector, (sectors, digest) in {**SOURCES, **notices.SOURCES, **extra}.items():
        offset = scenery.BASE + sector*2048
        iso.seek(offset)
        data = iso.read(2048*sectors)
        if hashlib.sha256(data).hexdigest() != digest or checksum(data[:-4]) != data[-4:]:
            raise ValueError(f"Unexpected sign scenery at {sector}")
        new = encode(data, translate(sector, data))
        new[-4:] = checksum(new[:-4])
        changes[offset] = new
    return changes


def edge(points, x):
    """Interpolate the outline of a figure in front of the sign."""
    for (u, top), (v, bottom) in zip(points, points[1:]):
        if u <= x < v:
            return top + (bottom-top)*(x-u)//(v-u)
    raise ValueError(f"Outside the sign at {x}")


def science(page, robots=False, empty=False):
    # Two students partly hide the board. Stop each row at the real
    # outline, including the gap between the heads and the hair tuft.
    outer_left = ((150, 638), (160, 638), (161, 566), (162, 552), (163, 547),
                  (167, 544), (170, 543), (176, 544), (181, 546), (185, 547),
                  (189, 544), (193, 539))
    outer_right = ((150, 462), (160, 462), (161, 570), (164, 571), (169, 569),
                   (174, 568), (179, 566), (183, 564), (187, 564), (190, 567),
                   (194, 574), (198, 578), (206, 584))
    left = ((150, 638), (161, 638), (162, 518), (163, 515), (166, 514),
            (170, 510), (177, 510), (180, 508), (186, 508), (189, 509),
            (192, 509), (195, 504), (198, 502), (202, 499), (206, 499))
    right = ((162, 529), (164, 531), (166, 531), (169, 534), (173, 536),
             (178, 535), (182, 535), (185, 533), (191, 534), (194, 537))
    for y in range(150, 206):
        if y < 161 or empty:
            runs = [(462, 638)]
        elif y == 161:
            runs = [(462, 566), (571, 638)]
        else:
            runs = [(462, edge(left, y)), (edge(outer_right, y), 638)]
            if y < 193:
                runs.append((edge(right, y), edge(outer_left, y)))
        for low, high in runs:
            for x in range(low, high):
                page.buf[WIDTH*y+x] = page.original[WIDTH*(144+(y+x//3)%5)+x]
    if empty:
        title = 'Combat Robots' if robots else 'High-Power Beam'
        labels = ((title, 463, 174, 171, 21),)
    elif robots:
        labels = (('Combat', 460, 177, 41, 11), ('Robots', 583, 176, 53, 13))
    else:
        labels = (('High', 461, 169, 38, 12), ('Power', 459, 187, 37, 12),
                  ('Beam', 585, 177, 51, 16))
    for text, x, top, width, h in (('Science Club Demo', 462, 147, 167, 11), *labels):
        page.pen(text, x, top, width, h, (23, 18, 26), weight=.147, spacing=5)


def cafe_windows(page):
    # Two halves on separate panes of glass above the school gate.
    for left, right, text in ((29, 53, 'CA'), (59, 83, 'FE')):
        for y in range(1, 24):
            for x in range(left, right):
                page.buf[WIDTH*y+x] = page.original[WIDTH*23+x]
        for k, letter in enumerate(text):
            page.pen(letter, left+1+12*k, 5, 10, 15, (157, 40, 158),
                     weight=.18, spacing=4, contrast=.12)


def campus(page, sector):
    # Follow the outlines of the students in front of the three signs.
    # Copy the texture of the surrounding paper from above the printed area.
    if sector == 39997:
        left, right, y, sample = 171, 313, 133, 119
        line = ((171, 170), (193, 170), (195, 162), (197, 157),
                (200, 159), (209, 161), (212, 162), (216, 161), (219, 170),
                (225, 170), (226, 158), (229, 154), (236, 152), (239, 155),
                (240, 165), (241, 170), (262, 170), (264, 160), (267, 158),
                (271, 157), (274, 159), (277, 164), (278, 170), (313, 170))
        labels = (('MOEGINO HIGH', 174, 113, 130, 12),
                  ('Sports Day', 173, 132, 135, 17))
    elif sector == 40075:
        cafe_windows(page)
        left, right, y, sample = 173, 310, 134, 118
        line = ((left, 169), (right, 169))
        labels = (('MOEGINO HIGH', 177, 123, 127, 13),
                  ('School Festival', 177, 145, 129, 16))
    else:
        return science(page)
    for x in range(left, right):
        end = edge(line, x)
        for row in range(y, end):
            page.buf[WIDTH*row+x] = page.original[WIDTH*(sample+row%5)+x]
    for text, x, top, width, h in labels:
        ink = cardtype.write(text, x, top, width, h, weight=.15, spacing=4.8,
                             contrast=.09, stretch=1.14)
        page.stamp(ink, (23, 18, 26))
