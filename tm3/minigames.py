"""Instruction cards, score displays and minigame dialogue in DATA1."""
import struct

import atp
import lettering

BASE = 1511783 * 2048
WIDTH, HEIGHT = 512, 384

# Sector count, original stream size, title edge and body ink, vertical
# bounds of the instructions. The pad pictures and guide lines stay put.
CARDS = {
    1051: (34, 0x10408, 1, 1, 80, 236, (
        'Tap Circle and X as fast as you can.',
        'Press harder to pick up speed.',
        'That costs more stamina, though!',
        'Run out of stamina and you slow down.',
        'Pace yourself all the way to the finish.',
        'Two false starts and you are out!',
    )),
    3284: (35, 0x10da5, 1, 1, 72, 260, (
        'Alternate L1 and R1 in time',
        "with your partner's calls.",
        'Press firmly to pick up speed.',
        'A light tap gives you less speed.',
        'Lose the rhythm and you may trip!',
        'If you fall, tap L1 and R1 rapidly',
        'to get back on your feet.',
    )),
    4136: (29, 0xe14a, 5, 5, 84, 220, (
        'Move your mallet with the left stick',
        'or the directional buttons.',
        'Press Circle to shoot.',
        'Be ahead when time runs out!',
    )),
    5232: (30, 0xe66f, 5, 5, 78, 186, (
        'Watch for three different symbols.',
        'As each one reaches the timing bar,',
        'press the matching button to clear it.',
        'Each hit makes you pull the rope!',
    )),
    6426: (31, 0xef79, 1, 1, 86, 209, (
        'Hold Circle to build up power.',
        'Release Circle to launch the ball.',
        'Use just enough power to reach the hole!',
    )),
}


def translate(sector, source):
    _, _, rim, ink, top, bottom, lines = CARDS[sector]
    buf = bytearray(source)
    if len(buf) != WIDTH*HEIGHT:
        raise ValueError("Invalid instruction card size")

    def erase(x, y, w, h, sample):
        # Sample along the original vertical gradient in an empty margin.
        for row in range(y, y+h):
            off = row * WIDTH
            buf[off+x:off+x+w] = bytes([source[off+sample]])*w

    def label(text, x, y, w):
        lettering.draw(buf, WIDTH, x, y, w, text, ink, 255)

    erase(124, 8, 264, top-8, 70)
    erase(99, 60, 314, top-60, 70)
    lettering.draw(buf, WIDTH, 124, 20, 264, 'HOW TO PLAY', 255, rim, 4, 5, 3)
    erase(14, top, 484, bottom-top, 12)
    for i, text in enumerate(lines):
        center = top+(bottom-top)*(2*i+1)//(2*len(lines))
        label(text, 16, center-8, 480)
    if sector == 1051:
        erase(252, 286, 144, 29, 248)
        erase(252, 315, 190, 28, 248)
        erase(389, 308, 46, 7, 248)
        label('Vary your', 249, 295, 140)
        label('pressure!', 253, 318, 179)
    elif sector == 3284:
        erase(250, 300, 169, 23, 425)
        erase(419, 303, 6, 20, 426)
        erase(250, 323, 197, 27, 249)
        label('Alternate', 251, 304, 162)
        label('L1 and R1!', 251, 327, 193)
    elif sector == 4136:
        erase(34, 260, 132, 67, 33)
        erase(386, 262, 75, 66, 384)
        label('Left stick', 32, 264, 137)
        label('or D-pad', 32, 285, 137)
        label('to move', 32, 306, 137)
        label('Circle', 382, 265, 83)
        label('to', 382, 286, 83)
        label('shoot', 382, 307, 83)
    elif sector == 5232:
        erase(251, 256, 116, 21, 250)
        erase(394, 256, 80, 21, 391)
        erase(29, 317, 196, 44, 27)
        erase(361, 316, 102, 44, 360)
        label('Timing bar', 246, 259, 130)
        label('Symbol', 389, 259, 90)
        label('Match buttons', 26, 320, 202)
        label('to the symbols', 26, 341, 202)
        label('Time', 359, 319, 108)
        label('each hit', 359, 340, 108)
    elif sector == 6426:
        erase(253, 257, 136, 27, 249)
        erase(253, 284, 182, 28, 249)
        label('Hold Circle', 251, 263, 137)
        label('to charge up', 253, 288, 181)
    return bytes(buf)


# These use 16-bit palettes. The game draws separate pieces of each sheet
# at different times, including one common suffix for all four places.
# Values are sectors, original stream bytes, width and height.
LABELS = {
    950: (2, 1570, 128, 128),
    992: (5, 8230, 512, 256),
    1006: (13, 25988, 256, 256),
    1019: (9, 17651, 256, 256),
    1028: (13, 25613, 256, 256),
    1041: (10, 19604, 256, 256),
    3256: (3, 4678, 256, 256),
    3259: (3, 4263, 256, 256),
    3262: (2, 1570, 128, 128),
    3264: (5, 8230, 512, 256),
    3270: (4, 5529, 256, 256),
    3274: (6, 10235, 256, 256),
    3280: (4, 6467, 256, 256),
    4093: (22, 42548, 512, 256),
    5200: (9, 16077, 512, 256),
    5224: (4, 7138, 256, 256),
    6457: (27, 54324, 512, 512),
}


RACE_TILES = {1006: (0, 0), 1019: (0, 256), 1028: (256, 0), 1041: (256, 256)}


def race_tile(sector, source):
    """The other dash instructions form a single card in four quadrants."""
    x, y = RACE_TILES[sector]
    # The four palettes are identical. Lay out letters across tile edges
    # once in card coordinates, then return only the corresponding quadrant.
    buf = bytearray(512*512)
    for row in range(256):
        a = (y+row)*512+x
        buf[a:a+256] = source[row*256:(row+1)*256]

    def paint(left, top, right, bottom, ink):
        for line in range(top, bottom):
            buf[line*512+left:line*512+right] = bytes([ink]) * (right-left)

    # Restore the indigo-to-white bands behind the type. Leave the swirls,
    # controller, leader lines and printed CHECK tab in place.
    paint(132, 64, 395, 87, 141)
    paint(132, 87, 395, 111, 146)
    paint(132, 111, 401, 133, 240)
    paint(132, 133, 395, 138, 121)
    ramp = (152, 155, 158, 160, 126, 126, 104, 166, 167, 130, 194, 133, 213, 87, 216, 219)
    for line in range(138, 330):
        i, step = divmod(max(0, line-144), 12)
        first, second = ramp[i], ramp[min(i+1, len(ramp)-1)]
        if 201 <= line < 226:
            # The longest line reaches the edges of the frame.
            for edge in (16, 491):
                a, b = line*512+edge, 197*512+edge
                buf[a:a+5] = buf[b:b+5]
        # A staggered transition softens the steps between palette entries.
        row = bytes(second if (col*5+line*3) % 12 < step else first
                    for col in range(12))
        buf[line*512+21:line*512+491] = (row*40)[:470]
    paint(313, 358, 465, 400, 224)
    lettering.draw(buf, 512, 128, 78, 262, 'HOW TO PLAY', 3, 137, 4, 6, 3)
    lines = (
        'Tap Circle and X rapidly to run.',
        'Press harder to gain speed faster.',
        'Hard presses drain more stamina.',
        'Run out and you slow to a crawl.',
        'Two false starts and you are out!',
        'Pace yourself all the way to the finish.',
    )
    for i, text in enumerate(lines):
        lettering.draw(buf, 512, 24, 147+i*30, 464, text, 109, 3, 2, 2, 2)
    lettering.draw(buf, 512, 314, 361, 151, 'No need to', 109, 3)
    lettering.draw(buf, 512, 314, 382, 151, 'alternate!', 109, 3)
    return b''.join(buf[a:a+256] for a in range(y*512+x, (y+256)*512+x, 512))


def labels(sector, source):
    _, _, stride, height = LABELS[sector]
    if len(source) != stride*height:
        raise ValueError("Invalid minigame sheet size")
    if sector in RACE_TILES:
        return race_tile(sector, source)
    buf = bytearray(source)

    def clear(x, y, w, h):
        for row in range(y, y+h):
            start = row*stride+x
            buf[start:start+w] = bytes(w)

    def label(text, x, y, w, sx, sy, edge, ramp, outline=2):
        # Keep the banded shading and the dark border of the source lettering.
        lettering.draw(buf, stride, x, y, w, text, ramp[0], edge, sx, sy, outline)
        base = x+(w-lettering.measure(text, sx))//2
        for i, j in lettering.pixels(text, sx, sy):
            buf[(y+j)*stride+base+i] = ramp[min(len(ramp)-1, j*len(ramp)//(7*sy))]

    if sector in (950, 3262):
        clear(0, 0, 128, 128)
        label('PLACE', 0, 36, 119, 3, 7, 15, (12, 11, 9, 7, 5, 3, 2), 3)
    elif sector in (992, 3264):
        # Each digit has its own 120-pixel square. Shift the intact
        # digit a few pixels to leave room for its ordinal suffix. The
        # game animates the common PLACE badge separately.
        shades = ((13, (19, 14, 9, 5, 3, 243, 246)),
                  (38, (40, 39, 37, 35, 34, 30, 32)),
                  (63, (65, 68, 64, 56, 53, 46, 47)),
                  (216, (222, 225, 215, 208, 205, 193, 194)))
        for i, (suffix, (edge, colors)) in enumerate(zip(('ST', 'ND', 'RD', 'TH'), shades)):
            left = i*120
            for row in range(120):
                a = row*stride+left
                if any(source[a:a+12]):
                    raise ValueError('Unexpected position of place digits')
                buf[a:a+120] = source[a+12:a+120]+bytes(12)
            label(suffix, left+85, 12, 34, 2, 4, edge, colors)
        clear(0, 120, 360, 120)
        label('PLACE', 0, 156, 119, 3, 7, 216, (222, 225, 215, 207, 197, 194, 195), 3)
        label('DQ', 121, 133, 232, 16, 13, 168, (170, 174, 169, 166, 165, 162, 160), 6)
    elif sector in (3256, 3259):
        # White, index 15, runs from the left to the right inside edge.
        for row in range(20, 208):
            start = row * stride
            line = source[start:start+stride]
            a, b = line.find(b'\x0f'), line.rfind(b'\x0f')
            # At these tangencies the old letter touches the inside border.
            if sector == 3256 and 24 <= row <= 38:
                a = len(line)-len(line.lstrip(bytes(1)))+3
            if sector == 3256 and 196 <= row <= 204:
                b = max(b, 165-(row-196))
            if sector == 3259 and 188 <= row <= 191:
                b = 182-(row-188)
            if a < 0 or a >= b:
                raise ValueError("Unexpected callout shape")
            buf[start+a:start+b] = b'\x0f' * (b-a)
        if sector == 3256:
            label('ONE!', 24, 78, 164, 7, 10, 8, (7, 9, 14, 1, 10, 3, 11), 5)
        else:
            label('TWO!', 36, 94, 168, 8, 10, 2, (3, 10, 11, 6, 12, 9), 5)
    elif sector in (3270, 3274, 3280):
        # The two pairs of dialogue on a sheet are independent. Keep the
        # comic anger marks outside the lettering.
        ramp = (14, 15, 17, 18)
        if sector == 3270:
            clear(35, 174, 195, 82)
            label('On second', 38, 185, 185, 3, 4, 25, ramp)
            label('thought, no!', 36, 218, 194, 3, 4, 25, ramp)
        elif sector == 3274:
            clear(30, 32, 205, 75)
            clear(36, 178, 196, 78)
            label("You can't be", 32, 36, 202, 3, 4, 25, ramp)
            label('serious!', 32, 72, 202, 4, 4, 25, ramp)
            label('If you will', 38, 184, 191, 3, 4, 25, ramp)
            label('excuse me!', 38, 220, 191, 3, 4, 25, ramp)
        else:
            clear(7, 38, 235, 67)
            clear(10, 126, 235, 78)
            label("I'm through", 10, 41, 228, 3, 4, 25, ramp)
            label('with this!', 10, 73, 228, 3, 4, 25, ramp)
            label("I'm out", 20, 135, 216, 4, 4, 25, ramp)
            label('of here!', 20, 168, 216, 4, 4, 25, ramp)
    elif sector == 4093:
        # Air hockey. The ninth cell already says Player.
        for i, name in enumerate(('Kawai', 'Oda', 'Shinjo', 'Izumi',
                                  'Tachibana', 'Aizawa', 'Makihara', 'Watarai')):
            col, row = i % 3 * 171, i // 3 * 85
            clear(col, row, 170, 85)
            sx = min(5, 155 // lettering.measure(name, 1))
            label(name, col+1, row+13, 166, sx, 7, 7,
                  (153, 199, 222, 251, 254), 3)
    elif sector == 5200:
        clear(8, 2, 174, 194)
        label('WIN', 9, 15, 172, 10, 10, 5, (27, 73, 109, 137, 155, 167), 5)
        label('LOSE', 9, 115, 172, 7, 10, 81, (14, 31, 49, 77, 104, 139, 156), 5)
    elif sector == 5224:
        clear(0, 0, 256, 256)
        ramp = (3, 5, 7, 10, 11, 14, 15)
        label('START', 22, 23, 213, 7, 12, 1, ramp, 5)
        label('FINISH', 22, 152, 213, 6, 11, 1, ramp, 5)
    elif sector == 6457:
        clear(0, 464, 512, 48)
        label('CHOOSE A PRIZE', 0, 470, 512, 5, 5, 219, (82, 106, 113), 3)
        # The prize cost is a number followed by two 30 by 30 cells.
        clear(423, 0, 30, 60)
        for y in range(-13, 14):
            for x in range(-13, 14):
                r = x*x+y*y
                if r <= 169:
                    shine = (x+4)**2 + (y+5)**2
                    buf[(15+y)*stride+438+x] = (181 if r > 115 else 104 if shine < 15
                                                else 82 if y < 1 else 113)
        for y in (38, 47):
            for j in range(6):
                start = (y+j)*stride + 426
                buf[start:start+24] = bytes([181] + [82 if 0 < j < 5 else 181]*22 + [181])
    return bytes(buf)


def replacements(iso, checksum):
    patches = {}
    for sector, (count, size, *meta) in {**CARDS, **LABELS}.items():
        offset = BASE + 2048*sector
        iso.seek(offset)
        data = bytearray(iso.read(2048*count))
        if sector in CARDS:
            width, height, start, draw = WIDTH, HEIGHT, 1120, translate
        else:
            width, height = meta
            start, draw = 608, labels
        if (len(data) != count*2048 or checksum(data[:-4]) != data[-4:] or
                struct.unpack_from('<II4H', data, start-16) != (1, start, 1, 1, width, height)):
            raise ValueError(f"Unexpected minigame sheet at {sector}")
        header = struct.pack('<4sI', b'ATP\0', width*height)
        raw = atp.decode(header + data[start:start+size], width*height)
        new = draw(sector, raw)
        stream = atp.encode(new)[8:]
        if len(stream) > size or atp.decode(header+stream, width*height) != new:
            raise ValueError(f"Bad sheet at {sector}, packed {len(stream)}/{size}")
        data[start:start+size] = stream.ljust(size, b'\0')
        data[-4:] = checksum(data[:-4])
        patches[offset] = data
    return patches
