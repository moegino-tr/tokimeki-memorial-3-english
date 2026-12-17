"""Menu, control and result sprites for the remaining DATA1 minigames."""
import hashlib
import struct

import atp
import cardtype
import lexicon
import newyear


# The game selects these rectangles directly from the minigame overlays.
# Keep the table, palette, dimensions, unused bytes and sector count intact.
# Sector count, compressed bytes, start, width, height, original SHA-256.
SHEETS = {
    6484: (61, 123145, 608, 512, 512,
           '1fae476b08d9b9b6b3c8b34fd66d9d51e3046c3fa89ca64d1a0e78ebeb3a4adc'),
    6545: (32, 63611, 608, 512, 256,
           '1740972be29058710a8ffff4f5664a743d071876eea9ff15c2c276b2787f217c'),
    6577: (43, 87007, 608, 512, 512,
           '0d6410290bf36807c81ed735613517e557a8bd3ef71013e65cf47c016d379146'),
    7173: (30, 59857, 608, 512, 512,
           '9d9f9fd256394eeca459ab65f98e4fd0c119522c73ad3d7b14d07c47cbb28c57'),
    7203: (38, 76569, 608, 512, 512,
           '7d9224ee6796a110285a07291b08f63fe7009b8a65b4460a5253cd26c8e1228e'),
    7241: (61, 123137, 608, 512, 512,
           '6d9a04a8ad4fc28364a3f7a76c0a4240905f73c0b45c9007d8f0319315d84bf4'),
    7302: (32, 63611, 608, 512, 256,
           '1740972be29058710a8ffff4f5664a743d071876eea9ff15c2c276b2787f217c'),
    7124: (7, 12306, 608, 512, 256,
           '3ee9ecdcca4f52ba295a11dbf2e763c0af6a6e5be48705620bff1f39f9000c1b'),
    7131: (28, 55206, 608, 512, 512,
           '0d5da577e1feac501ca91819bdff0e5ae85676990911028ff1f80cf306af0f93'),
    7159: (14, 27215, 608, 512, 512,
           '5071f5da441d6f691dd339f7e3256d098f07ad1aab25bcfa31b7e0530abdc47e'),
    8108: (24, 46691, 608, 512, 512,
           '3496e2b622b1aec72ff038587bb0b1262f022ea9e3bbe4cc384124981eae8a53'),
    8132: (18, 35495, 608, 512, 512,
           'd3b62f0da681a913ccfc64712a3d0ea85bab95015088f9fe189684f592f6430c'),
    8150: (18, 34415, 608, 512, 512,
           '8c88265f1ac0baeac96576c23e647c6f511435eb3e2d0c4269203d1f0f93c6ab'),
    9641: (8, 15438, 608, 256, 256,
           '30b3b08d643fc4dc3571a192743a9e940163283b618f4aad62240f4ba97b36b7'),
    10571: (29, 57525, 1120, 512, 256,
           '84b2c5a85b9fd1aa30e087cbf511026fe0fdfeb79d46e8a3ad489245731904ca'),
    10600: (81, 163725, 608, 512, 512,
           '783d9ab5ca9e7f2e76f3551a12557772bd7d700dac4627275e63949a81753232'),
    10681: (30, 60629, 608, 512, 512,
           'f5c236c90a6669ac3aeb58efe010e4c4a389d73d6dfc062e3eb39f5ccb295afa'),
    10711: (53, 106329, 608, 512, 512,
           '77215b88aeb853a6985a2755bec09a12989e95d7206df58b666bc610edc5b975'),
    10764: (45, 90741, 1120, 512, 512,
           'a08e31ab12a4dd28cda8ed55104689fb81712fa4b444a839c72d7995578782bd'),
    11505: (50, 100544, 608, 512, 512,
           '7a2f0ea6b6e27121f049f3a1bf8b4dc99d9779265d51aa96c6818f184057e037'),
}


class Sheet(newyear.Card):
    def shade(self, value):
        if isinstance(value, int) and value > 255:
            value = (value >> 16, (value >> 8) & 255, value & 255)
        return super().shade(value)

    def __init__(self, raw, width, height, palette):
        super().__init__(raw, width, height, palette)
        # Zero is the transparent border, even on a near-black background.
        self.inks = tuple((palette[i], i) for i in sorted(set(raw)) if i)
        self.index = dict(self.inks)

    def box(self, x, y, w, h, text, *, ink, edges=(), height=None, weight=.175,
            tilt=0, bounce=0, spacing=5.4, stretch=1.1, arch=0, erase=True):
        """Draw one sprite. Some are narrow slices of a moving title."""
        if x < 0 or x+w > self.width or y < 0 or y+h > self.height:
            raise ValueError(f'Invalid minigame rectangle for {text!r}')
        if erase:
            self.fill((x, y, x+w, y+h), 0)
        border = max((s for s, c in edges), default=0)
        height = height or int((h-2*border-1)/(1+weight))
        descenders = round(5*height/14) if any(k in text for k in 'gjpqy') else 0
        baseline = y+(h-height-descenders-arch)//2
        raw = cardtype.write(text, x+border+1, baseline+arch, w-2*border-2, height,
                             weight=weight, tilt=tilt, bounce=bounce,
                             spacing=spacing, stretch=stretch)
        dots = {(i, j-round(arch*4*(i-x)*(w-i+x)/(w*w))): m
                for (i, j), m in raw.items() if m >= 4}
        if not dots:
            raise ValueError(f'Empty label for {text!r}')

        def set_pixel(i, j, color, alpha=16):
            if not x <= i < x+w or not y <= j < y+h:
                raise ValueError(f'Clipped {text!r} at {(i, j)} in {(x, y, w, h)}')
            shade = self.shade(color)
            p = j*self.width+i
            if self.buf[p] and alpha < 15:
                shade = self.mix(self.buf[p], shade, alpha)
            self.buf[p] = shade

        # Paint each horizontal run once so the outline also follows
        # the counters inside letters like O and P.
        runs = {}
        for i, j in dots:
            if (i-1, j) in dots:
                continue
            end = i+1
            while (end, j) in dots:
                end += 1
            runs[i, j] = end
        for radius, color in edges:
            for dy in range(-radius, radius+1):
                r = int((radius*radius+radius-dy*dy)**.5)
                for (i, j), end in runs.items():
                    for column in range(i-r, end+r):
                        set_pixel(column, j+dy, color)
        for (i, j), density in dots.items():
            level = min(len(ink)-1, max(0, (j-baseline)*len(ink)//(height+arch)))
            set_pixel(i, j, ink[level], density)

    def wood(self, x, y, w, h, text, height, *, red=False):
        """Clean the interior without covering the bevel on the wooden panel."""
        p = self.width
        saved = self.original
        sample = [saved[(y+k)*p+x+2:(y+k)*p+x+w-2] for k in (2, 3, h-4, h-3)]
        for k in range(3, h-3):
            i = (y+k)*p+x+2
            self.buf[i:i+w-4] = sample[k % len(sample)]
        self.box(x+2, y+2, w-4, h-4, text, height=height, weight=.18,
                 erase=False, ink=(0xd52a20, 0x9c0707) if red else BLACK,
                 edges=((1, 0xffecb0),))


DARK = (0x282421, 0x040202, 0x402713)
BLACK = (0x303033, 0x080808)
RED = (0xff6052, 0xee1010, 0xc10000)
GOLD = (0xffea90, 0xe6b635, 0xfff1cf)
PAPER = (0xfffce6, 0xffefa4, 0xffd688)


def charm(s, x, y, text):
    # The 38x48 Study and Luck patches replace the Health tag on the
    # same charm, at an angle. Letter each one on that same piece of silk.
    for row in range(48):
        for col in range(38):
            p = (y+row)*s.width+x+col
            # Register to the original thread border. The bottom left
            # and top right corners still show the green body beneath.
            u = col-18-(row-23)*.314
            if abs(u) < 17 and 1 <= row <= 46:
                s.buf[p] = s.shade((124+row%5, 77+row//7, 124+row%7))
                if abs(row-23.5) in (12.5, 17.5) and abs(u) < 9:
                    s.buf[p] = s.shade(0xba975e)
    strokes = cardtype.write(text, 4, 17, 30, 11, weight=.135, spacing=5.1)
    face = {(x+i, y+j-round((i-18)*.19)): v for (i, j), v in strokes.items()}
    s.stamp(face, 0x531f54, 0, 1)
    s.stamp(face, 0xfff782)


def prizes(s, sector):
    if sector in (6484, 7241):
        # Love in Bloom and A Man's Glory, the two enka singer portraits.
        s.paper((142, 12, 198, 172), (143, 5, 51, 6))
        for text, y, h in (('Love', 28, 24), ('in', 71, 14), ('Bloom', 105, 22)):
            s.pen(text, 145, y, 50, h, 0x9c0020, shadow=(0xfff3cc, 1, 1),
                  tilt=.08, weight=.105, spacing=3.8)
        s.fill((285, 6, 328, 89), 0x08395a)
        # The lower characters cross the cream lapel. Match the two
        # colors on either side of its edge and retain the pale fold.
        for y in range(86, 182):
            edge = max(281, 294-(y-128)*.25, 296-(y-121)*1.07)
            for x in range(285, 333):
                p = y*s.width+x
                if y < 92 and x > 326:
                    continue
                if x < edge-.5:
                    s.buf[p] = s.shade(0x08395a)
                elif y >= 91:
                    # Blend into the untouched fabric to the right.
                    mix = min(16, max(0, x-318))
                    shade = min(255, 210+round(2.75*(x-edge)))
                    fold = max(0, round(78-3.3*abs(y-161-(x-295)*.8)))
                    v = shade-fold
                    paper = s.shade((v, v, v-6))
                    src = s.original[y*s.width+333]
                    s.buf[p] = s.mix(paper, src, mix)
        for text, y, h in (('A', 12, 20), ("Man's", 42, 18), ('Glory', 69, 18)):
            s.pen(text, 287, y, 41, h, 0xfff721, shadow=(0x080808, 1, 2),
                  weight=.11, spacing=3.6)
        # Retain the red hot spring symbol on the family voucher.
        s.fill((7, 333, 119, 366), 0xffffff)
        s.fill((10, 391, 120, 405), 0xffffff)
        for word, y, h in (('HOT SPRING', 335, 11), ('GETAWAY', 351, 11), ('FAMILY PASS', 393, 9)):
            s.pen(word, 11, y, 105, h, 0xff0000, weight=.2, stretch=1.22)
    elif sector in (6545, 7302):
        s.lift((341, 11, 456, 61), lambda r, g, b: r > g+26 and r > b+26,
               margin=3, vertical=True)
        for word, y, width in (('HAWAII', 9, 91), ('FLIGHTS', 27, 94), ('FAMILY PASS', 46, 110)):
            s.box(398-width//2, y, width, 17, word, ink=(0xfe0909,),
                  height=10, weight=.18, stretch=1.25, edges=((2, 0xffffff),), erase=False)
        for x, y, word in ((148, 180, 'Health'), (436, 208, 'Luck'), (474, 208, 'Study')):
            charm(s, x, y, word)
    elif sector in (6577, 7173):
        # Miniatures on the prize counter, at two scales.
        small = sector == 6577
        for label, rect in (('HAWAII', (46, 207, 106, 219) if small else (58, 259, 135, 275)),
                            ('HOT SPRINGS', (24, 226, 89, 247) if small else (31, 283, 109, 310))):
            x, y, right, bottom = rect
            s.lift(rect, lambda r, g, b: r > g+21 and r > b+21, margin=1, textured=True)
            s.pen(label, x+3, y+1, right-x-6, 6 if small else 8, 0x951808,
                  weight=.19, tilt=.24, stretch=1.15)
            if label != 'HAWAII':
                s.pen('FAMILY PASS', x, y+(13 if small else 17), right-x-10,
                      4 if small else 6, 0x981518, weight=.2, tilt=.23)
    elif sector == 7203:
        s.box(0, 464, 510, 48, 'Choose a prize to redeem!', ink=(0xffdd0b, 0xffc804),
              edges=((4, 0xe32b00),), height=24, weight=.24, spacing=6.4, stretch=1.2)
        # One layout shows the points first. The celebration draws just
        # the part starting at x=353, so the message works on its own too.
        s.fill((320, 276, 353, 320), 0)
        for y in (291, 301):
            s.fill((324, y-3, 350, y+7), 0x147429)
            s.fill((327, y, 347, y+4), 0xf8de31)
        s.box(353, 276, 141, 44, 'Yours!', ink=(0xfff26a, 0xf8de31), height=28,
              weight=.23, edges=((4, 0x147429),), stretch=1.3)


def frogs(s, sector):
    if sector == 7124:
        # The triangular Start button to the left is part of the prompt.
        s.box(52, 0, 246, 50, 'to cancel', ink=PAPER, height=31,
              edges=((5, 0x076482),), tilt=.06, weight=.2, stretch=1.2)
    elif sector == 7131:
        # Fill in the lily pad under the old title. Keep the notch.
        for y in range(86):
            for x in range(36, 473):
                i = y*s.width+x
                a = ((x-252)/252)**2+((y-76)/36)**2
                if a > 1 or (y >= 79 and x >= 140+(108-y)*2 and x < 172+(110-y)):
                    s.buf[i] = 0
                else:
                    s.buf[i] = s.shade(0x408514 if a > .92 else 0x66ee16)
        rim = ((7, 0xffb334), (5, 0xffedb8), (2, 0x005200))
        s.box(20, 1, 464, 92, 'FROG TOSS', ink=(0x63fa32, 0x58fa27, 0xbfff29),
              edges=rim, height=57, weight=.205, tilt=.045, bounce=3, erase=False)
        # Four independently positioned letters in the tutorial heading.
        for j, ch in enumerate('HELP'):
            s.box(364+j%2*74, 256+j//2*74, 74, 74, ch, ink=(0xcafa57, 0x65f127),
                  height=47, weight=.23, edges=rim)
    else:
        for x, y, w, h, word, active in (
                (0, 432, 108, 28, 'Start', False), (0, 460, 86, 28, 'Help', False),
                (108, 432, 168, 42, 'Start', True), (276, 432, 136, 42, 'Help', True)):
            s.box(x, y, w, h, word, ink=(0x88ff11,) if active else (0x356a14,),
                  edges=((4, 0xffa800), (3, 0xffecd0), (1, 0x005200)) if active else
                        ((3, 0xffa800), (2, 0xffecd0)),
                  height=21 if active else 13, weight=.205, stretch=1.45)


def bowling(s, sector):
    if sector == 8108:
        s.box(0, 0, 246, 76, 'SO FAR', ink=(0xffffff, 0xfffbb1, 0xffea40),
              edges=((4, 0xe2a307),), weight=.22, height=52)
    elif sector == 8150:
        # The original reads PLAYER WIN and PLAYER LOSE. Each entire
        # result is a single sprite, with no inserted name or number.
        s.box(312, 234, 153, 85, 'WINS', ink=(244, 232, 197, 153, 113, 82, 64, 58),
              edges=((6, 14),), height=53, tilt=.08, weight=.205, spacing=6.2)
        s.box(296, 325, 194, 88, 'LOSES', ink=(225, 183, 144, 110, 103, 92, 83),
              edges=((7, 5),), height=53, tilt=.08, weight=.205, spacing=6.2)
        s.box(0, 0, 138, 50, 'START', ink=(0xffeda7, 0xff741b),
              edges=((4, 0xb6001b),), height=31, weight=.203)
        s.box(138, 0, 262, 50, 'to cancel', ink=PAPER,
              edges=((4, 0x106283),), height=31, weight=.2, stretch=1.25)
    else:
        # Reconstruct the arc behind the lettering, retaining the star,
        # the pair of pins and both bowling balls.
        for y in range(115, 219):
            for x in range(156, 486):
                if (y >= 166 and x < 149+(y-164)*.98 or
                        x >= 483-max(0, (y-166)*.76) or
                        (x-476)**2+(y-145)**2 <= 16**2 or
                        (x-492)**2+(y-161)**2 <= 16**2):
                    continue
                i = y*s.width+x
                v = y-round(0.00155*(x-333)**2)
                if v > 203:
                    continue
                s.buf[i] = s.shade(0 if v < 122 else 0x117d30 if v < 126 else
                                   0xe9fa15 if v < 143 else 0x5bdd04 if v < 161 else
                                   0x00bc39 if v < 179 else 0xeafa17 if v < 199 else 0x0c863d)
        # Keep both pins just above the left end of the lettering.
        for y in range(115, 167):
            for x in range(198, 233):
                i = y*s.width+x
                if s.original[i] and (y < 134 or 198+(y-121)*.3 < x < 223+(y-126)*.27):
                    s.buf[i] = s.original[i]
        s.box(181, 137, 287, 85, 'BOWLING', ink=(0xffdb65, 0xff9736, 0xff270a, 0xed0000),
              edges=((5, 0x11265d), (3, 0xffffff)), height=44, weight=.198, arch=20,
              spacing=6.3, erase=False)
        for y, w, h, word, active in ((396, 104, 24, 'Start', False),
                                      (421, 144, 32, 'Start', True),
                                      (454, 82, 24, 'Help', False),
                                      (479, 116, 32, 'Help', True)):
            s.box(368, y, w, h, word.upper(), ink=RED if active else (0xff575a,),
                  height=17 if active else 12, weight=.22, stretch=1.5,
                  edges=((3, 0xffffa6),))


def ghost(s):
    # Repaint the ribbon under the letters. Keep the original blue and
    # brass highlights near the top of the title and above the compass.
    for i in range(91*s.width):
        x, y = i % s.width, i // s.width
        red, green, blue = s.palette[s.original[i]]
        if red > 2*green and red > blue or max(red, green, blue) < 62:
            s.buf[i] = 0
            if s.original[i] and (x-121)**2*5 + (y-40)**2*40 < 125**2*5:
                s.buf[i] = s.shade(0x2129cb)
    s.box(0, 3, 256, 80, 'Ghost House', ink=(0xec1414, 0xc50000, 0x880000),
          edges=((4, 0x101010),), height=37, spacing=6.6, weight=.143, bounce=3, erase=False)
    for y, w, text in ((100, 124, 'Start'), (130, 103, 'Help'), (196, 225, 'START to cancel')):
        s.box(0, y, w, 28, text, ink=(0x43c500,) if y == 196 else (0xe00000, 0xaac2d2),
              height=15, edges=((2, 0x101010),), stretch=1.55, weight=.197)


def draw(sector, data, raw):
    _, _, start, w, h, _ = SHEETS[sector]
    if len(raw) != w*h:
        raise ValueError(f'Wrong minigame dimensions at {sector}')
    if start == 608:
        palette = tuple(newyear.colors(data))
    else:
        def color(index):
            i = index ^ 24 if index & 24 in (8, 16) else index
            return tuple(data[80+4*i:83+4*i])
        palette = tuple(color(i) for i in range(256))
    s = Sheet(raw, w, h, palette)
    if sector in (6484, 6545, 6577, 7173, 7203, 7241, 7302):
        prizes(s, sector)
    elif sector in (7124, 7131, 7159):
        frogs(s, sector)
    elif sector in (8108, 8132, 8150):
        bowling(s, sector)
    elif sector == 9641:
        ghost(s)
    else:
        pillows(s, sector)
    return bytes(s.buf)


def pillows(s, sector):
    def label(x, y, w, h, text, selected=False, height=None):
        # The selection changes both size and colour. Keep a high contrast
        # gold border in both states and the horizontal shadow at its foot.
        inner = height or int((h-5)*.62)
        s.box(x, y, w, h, text, ink=RED if selected else DARK, height=inner,
              weight=.18 if inner > 15 else .19, spacing=5.5,
              edges=((3 if h > 29 else 2, 0x573000),
                     (2 if h > 29 else 1, 0xf5c568)), stretch=1.24)

    if sector == 10571:
        # Five independent pieces fly in. The two pillows are separate.
        for x, w, h, text in ((1, 67, 91, 'PI'), (69, 73, 89, 'LL'), (143, 77, 90, 'OW'),
                              (221, 90, 88, 'FIG'), (312, 96, 90, 'HT')):
            s.box(x, 1, w, h, text, ink=(0xff9999, 0xff7979, 0xec4949), height=49,
                  edges=((5, 0x602008), (4, 0xd49745), (2, 0x430808)), weight=.17,
                  bounce=3, tilt=.045, spacing=6)
        label(0, 93, 194, 25, 'Press START')
        label(107, 154, 140, 24, '1P & 2P vs CPU', True)
        label(107, 182, 97, 24, '1P vs 2P', True)
        for a, b, text in (
                ((409, 30, 94, 25), (208, 118, 126, 34), '1 Player'),
                ((409, 56, 94, 25), (334, 118, 126, 34), '2 Players'),
                ((358, 92, 83, 26), (0, 152, 103, 33), 'Start'),
                ((276, 93, 82, 25), (104, 118, 104, 34), 'Rules'),
                ((194, 93, 81, 25), (0, 118, 104, 34), 'Options'),
                ((0, 220, 81, 26), (0, 185, 104, 33), 'Exit'),
                ((205, 182, 97, 24), (296, 208, 136, 32), '1P vs 2P'),
                ((247, 154, 140, 24), (107, 208, 192, 32), '1P & 2P vs CPU')):
            label(*a, text)
            label(*b, text, True)
    elif sector == 10600:
        for a, b, text in (
                ((0, 0, 134, 38), (134, 0, 156, 44), 'Sound'),
                ((0, 38, 100, 38), (136, 44, 118, 44), 'Camera'),
                ((0, 76, 136, 42), (136, 88, 158, 46), 'CPU Skill'),
                ((0, 118, 130, 40), (155, 134, 152, 48), 'Handicap'),
                ((338, 274, 72, 40), (155, 182, 82, 46), 'Rumble'),
                ((0, 159, 154, 40), (144, 228, 188, 48), 'Controls'),
                ((290, 0, 164, 40), (300, 40, 205, 45), 'Title Screen'),
                ((0, 199, 72, 40), (116, 277, 130, 44), 'Stereo'),
                ((72, 199, 72, 38), (80, 321, 128, 44), 'Mono'),
                ((0, 239, 72, 42), (0, 365, 84, 46), 'Normal'),
                ((72, 237, 70, 40), (84, 365, 84, 46), 'Fixed'),
                ((0, 281, 38, 40), (237, 182, 44, 46), 'Lo'),
                ((38, 281, 38, 40), (281, 182, 44, 46), 'Mid'),
                ((76, 277, 40, 40), (254, 44, 46, 44), 'Hi'),
                ((0, 321, 40, 42), (246, 276, 46, 46), 'On'),
                ((40, 321, 40, 40), (292, 276, 46, 46), 'Off'),
                ((325, 170, 168, 40), (198, 384, 208, 48), 'Options')):
            label(*a, text, height=min(20 if a[2] > 83 else 14, int(a[2]/len(text)*1.05)))
            label(*b, text, True, height=min(24 if b[2] > 83 else 17, int(b[2]/len(text)*1.15)))
        label(0, 411, 198, 56, 'Options')
        label(208, 322, 254, 62, 'Controls')
        label(307, 112, 198, 56, 'How to Play', height=24)
        for x, y, word in ((0, 467, 'Grab/Toss'), (200, 432, 'Special'), (200, 472, 'Jump')):
            for i in (0, 1):
                s.wood(x+100*i, y, 100, 40, word, 15, red=bool(i))
    elif sector == 10681:
        label(268, 0, 240, 28, 'START to cancel')
        label(268, 28, 56, 27, 'Tip!')
        label(268, 116, 198, 56, 'How to Play', height=24)
    elif sector == 10711:
        # The results animate at over twice the original size. Leave the
        # lower part clear so the stamps land above the four player labels.
        for top, h, t in ((30, 46, 'Win'), (76, 45, 'Loss')):
            s.fill((374, top, 458, top+h), 0)
            label(391, top+3, 50, 24, t, t == 'Win', 14)
        s.fill((345, 299, 503, 345), 0)
        label(379, 299, 90, 34, 'Draw', height=18)
        label(0, 272, 200, 56, 'Results')
        for y, w, text in ((88, 362, 'Items collected'), (134, 270, 'Pillow hits'),
                           (180, 244, 'Final rank'), (226, 206, 'Total')):
            s.wood(0, y, w, 46, text, 23)
        s.wood(270, 134, 88, 26, 'Time left', 13)
    elif sector == 10764:
        label(308, 128, 166, 86, 'End')
        label(307, 216, 167, 84, 'Start')
        label(306, 382, 205, 48, '1 Player')
        label(306, 431, 205, 48, '2 Players')
        for j, ch in enumerate('SUM'):
            s.box(416, 315+20*j, 30, 20, ch, height=12, ink=DARK,
                  edges=((2, 0xd9a75a),), weight=.22, stretch=1.4)
    elif sector == 11505:
        # The selection screen uses the ten profiles (overlay 2082),
        # independently of the eight opponents on the air hockey sheet.
        for i, (first, last) in enumerate(zip(lexicon.GIVEN, lexicon.FAMILY)):
            s.box(i//5*240, 240+i%5*50, 240, 50, first+' '+last,
                  ink=(0xffffff,), edges=((5, 0xffe8da), (3, 0xb05241)), height=23,
                  weight=.15, spacing=6.1, stretch=1.06)
        for x, color in ((0, 0xdf2113), (190, 0xf3830a)):
            # Keep Circle, the unpressed button and its gold highlight.
            for j in range(173, 212):
                off = j*512+x
                for u in range(79, 146):
                    s.buf[off+u] = s.mix(s.original[off+43], s.original[off+148],
                                         ((u-43)*16+52)//105)
            s.box(x+82, 174, 62, 36, 'OK', height=21, ink=(color,),
                  edges=((3, 0xffffff),), erase=False, weight=.2, stretch=1.4)
    else:
        raise ValueError(f'Unknown minigame sheet {sector}')


def replacements(iso, base, checksum):
    patches = {}
    for sector, (count, room, start, w, h, digest) in SHEETS.items():
        offset = base + 2048*sector
        iso.seek(offset)
        data = bytearray(iso.read(2048*count))
        if (hashlib.sha256(data).hexdigest() != digest or checksum(data[:-4]) != data[-4:]
                or struct.unpack_from('<II4H', data, start-16) != (1, start, 1, 1, w, h)):
            raise ValueError(f'Unexpected minigame texture at {sector}')
        header = struct.pack('<4sI', b'ATP\0', w*h)
        raw = atp.decode(header+data[start:start+room], w*h)
        english = draw(sector, data, raw)
        compressed = atp.encode(english)[8:]
        if len(compressed) > room or atp.decode(header+compressed, w*h) != english:
            raise ValueError(f'Minigame sheet {sector} needs {len(compressed)}/{room} bytes')
        data[start:start+room] = compressed.ljust(room, b'\0')
        data[-4:] = checksum(data[:-4])
        patches[offset] = data
    return patches
