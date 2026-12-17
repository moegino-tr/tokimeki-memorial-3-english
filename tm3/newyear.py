"""Localize the messages printed on New Year's cards in DATA4.

The original disc supplies the illustrations, paper and pen colors. Portraits
use two adjacent strips. Only the visible area of strip two belongs to the
card. The compressed lengths exclude each stream's original alignment bytes.
"""
import struct

import atp
import cardtype
import menu


# Sector count and compressed sizes. 6351, 6381, 6519, 6670 and 6674
# already have English greetings. Preserve those five cards byte for byte.
CARDS = {
    6340: (11, (21712,)),
    6366: (15, (29540,)),
    6395: (14, (12923, 14438)),
    6409: (10, (9302, 9188)),
    6419: (27, (53187,)),
    6446: (26, (28363, 23576)),
    6472: (23, (28179, 17544)),
    6495: (11, (19921,)),
    6506: (7, (13183,)),
    6513: (6, (11257,)),
    6544: (10, (18419,)),
    6554: (13, (13762, 11886)),
    6567: (10, (18510,)),
    6577: (31, (33391, 27720)),
    6608: (25, (26973, 22486)),
    6633: (13, (13078, 11635)),
    6646: (9, (16282,)),
    6655: (7, (13259,)),
    6662: (8, (14381,)),
    6681: (28, (32078, 24425)),
    6709: (14, (14319, 11747)),
    6723: (7, (12890,)),
    6730: (31, (33258, 28771)),
    6761: (22, (24304, 18346)),
    6783: (9, (8741, 7341)),
}


def strips(sector, data):
    """Read the original sprite, palette and texture directory."""
    count, sizes = CARDS[sector]
    portrait = len(sizes) == 2
    w, h = (128, 281) if portrait else (320, 193)
    width = 128 + struct.unpack_from('<H', data, 44)[0] if portrait else w
    palette, directory = struct.unpack_from('<II', data, 8)
    entries, = struct.unpack_from('<I', data, directory)
    if (len(data) != 2048*count or width != (207 if sector == 6472 else 228 if portrait else 320)
            or entries != len(sizes) or directory - palette != 528
            or struct.unpack_from('<HH', data, 28) != (w, h)):
        raise ValueError(f"Unexpected card format at {sector}")
    start = 640 if portrait else 608
    for i, size in enumerate(sizes):
        meta = struct.unpack_from('<I4H', data, directory+4+i*12)
        if meta != (start, 1, 1, w, h) or start+size > len(data)-4:
            raise ValueError(f"Unexpected card strip {i} at {sector}")
        yield start, size, w, h, width
        start = (start+size+15) & ~15


def colors(data):
    palette, = struct.unpack_from('<I', data, 8)
    words = struct.unpack_from('<256H', data, palette+16)
    # The GS swaps the middle two groups of eight in each 32-entry bank.
    for i in range(256):
        v = words[i ^ 24 if i & 24 in (8, 16) else i]
        yield tuple(((v >> bit) & 31) * 255 // 31 for bit in (0, 5, 10))


class Card:
    def __init__(self, data, width, height, palette):
        self.original = data
        self.buf = bytearray(data)
        self.width = width
        self.height = height
        self.palette = palette
        # Prefer an index already used for a color on this sheet.
        self.index = {palette[i]: i for i in sorted(set(data))}
        self.inks = tuple(self.index.items())

    def shade(self, color):
        if isinstance(color, int):
            return color
        if color not in self.index:
            r, g, b = color
            self.index[color] = min(self.inks, key=lambda t: (
                (t[0][0]-r)**2 + (t[0][1]-g)**2 + (t[0][2]-b)**2))[1]
        return self.index[color]

    def mix(self, a, b, opacity):
        if a == b or opacity < 2:
            return a
        if opacity >= 15:
            return b
        return self.shade(tuple((x*(16-opacity)+y*opacity+8)//16
                                for x, y in zip(self.palette[a], self.palette[b])))

    def fill(self, rect, color):
        left, top, right, bottom = rect
        for y in range(top, bottom):
            p = self.width*y
            self.buf[p+left:p+right] = bytes([self.shade(color)])*(right-left)

    def paper(self, rect, source):
        """Repeat a clean sample of the same card's paper beneath the ink."""
        left, top, right, bottom = rect
        x0, y0, w, h = source
        for y in range(top, bottom):
            row = (y0+(y-top) % h)*self.width+x0
            pat = self.original[row:row+w]
            start = y*self.width+left
            self.buf[start:start+right-left] = (pat*(1+(right-left)//w))[:right-left]

    def lift(self, rect, ink, margin=1, vertical=False, textured=False):
        """Lift only ink-colored pixels, borrowing paper along the grain."""
        left, top, right, bottom = rect
        stride = self.width
        match = {i for i, c in enumerate(self.palette) if ink(*c)}
        mask = set()
        for y in range(top, bottom):
            for x in range(left, right):
                if self.original[y*stride+x] not in match:
                    continue
                for v in range(max(top, y-margin), min(bottom, y+margin+1)):
                    mask.update(range(v*stride+max(left, x-margin), v*stride+min(right, x+margin+1)))
        if textured:
            # On fibrous stock, a solid run would leave streaks. Borrow
            # nearby flecks of paper in each direction instead.
            for p in mask:
                y, x = divmod(p, stride)
                angle = (p*37 ^ (p >> 2)) & 7
                points = ((1, 0), (1, 1), (0, 1), (-1, 1),
                          (-1, 0), (-1, -1), (0, -1), (1, -1))
                for radius in range(1, max(self.width, self.height)):
                    for dx, dy in points[angle:] + points[:angle]:
                        a, b = x + radius*dx, y + radius*dy
                        if (0 <= a < stride and 0 <= b < self.height
                                and b*stride+a not in mask):
                            self.buf[p] = self.original[b*stride+a]
                            break
                    else:
                        continue
                    break
                else:
                    raise ValueError("No paper sample nearby")
            return
        step = stride if vertical else 1
        for p in mask:
            if p-step in mask and (vertical or p % stride):
                continue
            limit = len(self.buf) if vertical else p - p % stride + stride
            end = p+step
            while end < limit and end in mask:
                end += step
            first = p-step if p >= step and (vertical or p % stride) else end
            last = end if end < limit else first
            if first >= limit:
                raise ValueError("No paper sample along this line")
            a, b = self.original[first], self.original[last]
            for v in range(p, end, step):
                self.buf[v] = a if v-p < end-v else b

    def stamp(self, points, color, dx=0, dy=0):
        ink = self.shade(color)
        for (x, y), coverage in points.items():
            if not (0 <= x+dx < self.width and 0 <= y+dy < self.height):
                raise ValueError(f"Postcard lettering outside page at {(x+dx, y+dy)}")
            pos = (y+dy)*self.width + x+dx
            self.buf[pos] = self.mix(self.buf[pos], ink, coverage)

    def pen(self, text, x, y, width, height, color, *, shadow=None, **style):
        points = cardtype.write(text, x, y, width, height, **style)
        if shadow:
            self.stamp(points, *shadow)
        self.stamp(points, color)
        return points


def translate(sector, page):
    """Hand-set the message in the space left by each illustration."""
    pen, lift, fill, paper = page.pen, page.lift, page.fill, page.paper
    w = page.width
    book = dict(contrast=0.48, weight=0.11, tilt=0.08)
    roundhand = dict(weight=0.145, tilt=0.06, bounce=0.85)
    casual = dict(weight=0.155, tilt=0.105, bounce=1.55)
    brush = dict(weight=0.15, contrast=0.48, tilt=0.05, spacing=5.5)
    charcoal = (51, 49, 55)
    if sector == 6340:
        paper((76, 46, 248, 97), (50, 47, 24, 46))
        paper((164, 100, 233, 121), (136, 102, 26, 17))
        paper((128, 124, 255, 149), (130, 97, 29, 26))
        pen('Happy New Year!', 56, 52, 206, 15, (94, 85, 90), **roundhand)
        pen("Let's stay close, okay?", 54, 78, 210, 12, (94, 85, 90), **roundhand)
        pen('2003', 163, 105, 71, 11, (159, 174, 41), **roundhand)
        pen('Yukiko Makihara', 115, 129, 141, 12, (177, 97, 121), **roundhand)
    elif sector == 6366:
        fill((20, 145, 308, 189), 3)
        gold = (255, 227, 135)
        pen('How have you been?', 20, 148, 226, 13, gold, align=0, **book)
        pen("I'm quite splendid myself.", 46, 170, 252, 13, gold, align=1, **book)
    elif sector == 6395:
        lift((74, 21, 216, 231), lambda r, g, b: g < 220 and abs(r-g) < 14)
        pen('Happy', 83, 39, 131, 27, charcoal, **brush)
        pen('New Year', 28, 83, 191, 27, charcoal, **brush)
        pen('Warmest wishes', 12, 142, 183, 15, charcoal, **book)
        pen('for the year ahead.', 9, 169, 163, 13, charcoal, **book)
        pen('Emi Tachibana', 12, 215, 122, 12, charcoal, **book)
    elif sector == 6409:
        lift((22, 17, 209, 265), lambda r, g, b: g < 203)
        pen('Happy', 53, 41, 136, 27, 4, **brush)
        pen('New Year', 20, 84, 188, 27, 4, **brush)
        pen("Let's make it", 15, 146, 198, 17, 4, **book)
        pen('a good one.', 15, 175, 198, 17, 4, **book)
        pen('Serika Shinjo', 18, 234, 141, 14, 4, **book)
    elif sector == 6419:
        paper((21, 28, 304, 82), (114, 84, 50, 37))
        paper((167, 85, 297, 126), (129, 85, 33, 40))
        paper((121, 127, 287, 149), (121, 152, 43, 10))
        pen('Happy New Year', 19, 38, 281, 27, (189, 255, 169),
            shadow=((36, 72, 46), 2, 3), weight=0.18, tilt=0.13, bounce=2.1, spacing=5)
        pen('2003', 158, 92, 140, 21, (255, 243, 104), **casual)
        pen('How many mochi', 121, 128, 173, 14, (189, 253, 226), **casual)
        pen('did you eat?', 119, 149, 164, 13, (189, 253, 226), **casual)
    elif sector == 6446:
        for rect in ((181, 7, 212, 219), (139, 41, 174, 277),
                     (57, 114, 95, 273), (14, 149, 50, 252)):
            lift(rect, lambda r, g, b: r > 202 and g > 226 and b > 231 and (g > 244 or g >= r),
                 textured=True)
        ink = (255, 255, 255)
        shade = ((90, 134, 159), 1, 1)
        pen('Happy', 115, 22, 105, 22, ink, shadow=shade, **book)
        pen('New Year', 100, 58, 121, 20, ink, shadow=shade, **book)
        pen('Thank you for', 8, 122, 204, 16, ink, shadow=shade, **book)
        pen('everything last year.', 8, 149, 204, 14, ink, shadow=shade, **book)
        pen("Here's to another.", 8, 184, 168, 14, ink, shadow=shade, **book)
        pen('Hotaru Izumi', 9, 239, 141, 14, ink, shadow=shade, **book)
    elif sector == 6472:
        paper((107, 4, 185, 160), (108, 4, 2, 156))
        paper((53, 84, 85, 242), (7, 100, 14, 63))
        paper((10, 179, 49, 270), (85, 174, 18, 90))
        for y, text in zip((20, 68, 115), ('Happy', 'New', 'Year')):
            pen(text, 107, y, 77, 19 if text == 'Happy' else 22, 2,
                shadow=((241, 184, 35), 2, 2), **brush)
        for y, text in zip((112, 138, 164, 190), ("Here's", 'to another', 'fine', 'year.')):
            pen(text, 5, y, 95, 15, (58, 54, 48), **book)
        pen('Masaki Shiratori', 9, 244, 183, 16, (58, 54, 48), **book)
    elif sector == 6495:
        fill((0, 72, 320, 98), 255)
        fill((51, 106, 288, 134), 255)
        for y in range(72, 134):
            if not 98 <= y < 106:
                x = 104 - (y-72)*3//4
                fill((x, y, x+5, y+1), 55)
                fill((322-x, y, 327-x, y+1), 55)
        pen('So much happened last year!', 2, 74, 316, 17, 1, weight=0.18)
        pen("Here's to another one!", 49, 109, 241, 15, 1, weight=0.16)
        fill((1, 98, 319, 100), 1)
        fill((35, 132, 287, 134), 1)
    elif sector == 6506:
        fill((88, 54, 238, 81), 245)
        fill((90, 90, 253, 114), 245)
        fill((142, 114, 254, 159), 245)
        pen('Happy New Year', 88, 57, 149, 15, (135, 190, 234), shadow=(2, 1, 1), **roundhand)
        pen("Let's make this a good", 64, 84, 194, 11, (122, 122, 122), **roundhand)
        pen('year too!', 69, 101, 184, 11, (122, 122, 122), **roundhand)
        pen('2004', 146, 119, 78, 11, (130, 207, 248), shadow=(2, 1, 1), **roundhand)
        pen('Yukiko Makihara', 121, 141, 141, 11, (243, 131, 184), **roundhand)
    elif sector == 6513:
        fill((34, 77, 124, 94), 146)
        fill((182, 77, 290, 94), 146)
        pen('HAPPY', 35, 79, 86, 13, (91, 78, 66), stretch=1.3, **casual)
        pen('YEAR!!', 186, 79, 100, 13, (91, 78, 66), stretch=1.3, **casual)
    elif sector == 6544:
        lift((222, 171, 290, 193), lambda r, g, b: g < 165 and b > g+26, vertical=True)
        pen('Chitose', 222, 176, 69, 12, 29, shadow=(250, 1, 1), **casual)
    elif sector == 6554:
        lift((74, 12, 215, 269), lambda r, g, b: g < 170, textured=True)
        pen('Happy', 100, 30, 120, 24, 3, **brush)
        pen('New Year', 23, 85, 182, 25, 3, **brush)
        for y, line in zip((140, 168, 196), ('I look forward to', 'another year of', 'your friendship.')):
            pen(line, 11, y, 206, 15, 3, **book)
        pen('Emi Tachibana', 55, 231, 142, 13, 3, **book)
    elif sector == 6567:
        lift((76, 36, 240, 102), lambda r, g, b: g < 190, textured=True)
        lift((177, 150, 304, 178), lambda r, g, b: g < 176, textured=True)
        pen('Happy New Year', 15, 45, 290, 25, 15, **brush)
        pen('Jan. 1, 2004', 54, 85, 212, 16, 15, **book)
        pen('Serika Shinjo', 151, 154, 155, 15, 15, **book)
    elif sector == 6577:
        paper((52, 12, 179, 40), (52, 2, 126, 10))
        paper((60, 248, 181, 277), (59, 234, 116, 13))
        pen('Happy', 48, 11, 134, 20, 9, stretch=1.25, **casual)
        pen('New Year!', 56, 251, 123, 18, 9, **casual)
    elif sector == 6608:
        lift((19, 13, 217, 276), lambda r, g, b: g < 219, textured=True)
        ink = (144, 148, 208)
        pen('Happy', 15, 34, 198, 24, ink, **book)
        pen('New Year', 15, 73, 198, 24, ink, **book)
        pen("Let's stay close", 10, 141, 208, 16, ink, **book)
        pen('this year, too.', 10, 171, 208, 16, ink, **book)
        pen('Hotaru Izumi', 10, 236, 208, 15, ink, **book)
    elif sector == 6633:
        # Reconstruct the curve of the rising sun from the untouched edge.
        for y in range(32, 74):
            half = round(51*(1-((y-47)/41)**2)**0.5)
            paper((16, y, 217, y+1), (1, y, 15, 1))
            fill((116-half, y, 116+half, y+1), (215, 166+(y-32)*2, 73))
        paper((1, 101, w, 157), (220, 101, 8, 56))
        fill((22, 183, 212, 212), 250)
        fill((112, 239, w, 272), 250)
        gold = cardtype.write('Happy New Year', 7, 36, 214, 22, **brush)
        for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1), (2, 3)):
            page.stamp(gold, (60, 47, 43), dx, dy)
        page.stamp(gold, (251, 215, 151))
        reflection = {(x+(y % 7)//4, 187-y): opacity for (x, y), opacity in gold.items()}
        page.stamp(reflection, (182, 189, 175))
        pen("Here's to another", 7, 172, 214, 15, charcoal, **book)
        pen('fine year!!', 7, 196, 214, 15, charcoal, **book)
        pen('Masaki Shiratori', 39, 243, 179, 14, charcoal, align=1, **book)
    elif sector == 6646:
        for y in range(22, 56):
            fill((13, y, 303, y+1), 246)
            for a, b in ((35, 71), (122, 203), (312, 320)):
                first = a - (y-21)*(a-35)//126
                last = b - (y-21)*(b-35)//126 if b < 320 else 320
                fill((first, y, last, y+1), 67)
        for y in range(86, 120):
            fill((118, y, 295, y+1), 67)
            end = 173 - (y-85)*2
            if end > 118:
                fill((118, y, end, y+1), 246)
            start = 237 + (120-y)*5
            if start < 295:
                fill((start, y, 295, y+1), 246)
        for y in range(132, 165):
            fill((139, y, 316, y+1), 246)
            end = 187 - (y-131)*5
            if end > 139:
                fill((139, y, end, y+1), 67)
        pen("Let's make this year count!", 4, 28, 312, 17, 9, weight=0.2, bounce=1.25)
        pen('HAPPY NEW YEAR!', 95, 92, 217, 19, 140, shadow=(19, 1, 2), weight=0.19)
        pen('Takuo Yabe!', 128, 136, 187, 21, 19, weight=0.19, bounce=0.65)
    elif sector == 6655:
        fill((72, 79, 239, 101), 182)
        fill((165, 120, 247, 140), 182)
        fill((229, 170, 308, 188), 134)
        pen("Let's do our best this year!", 56, 83, 208, 12, (126, 115, 124), **roundhand)
        pen('Yukiko Makihara', 142, 122, 103, 10, (137, 127, 133), **roundhand)
        pen('2005', 227, 172, 74, 11, (166, 213, 162), shadow=(248, 1, 1), **roundhand)
    elif sector == 6662:
        # Follow the scatter of Rika's tiles. Keep her signature and
        # formulae in their original hand.
        for ch, (x, y) in zip('HAPPYNEWYEAR', (
                (59, 38), (85, 26), (122, 39), (158, 36), (185, 38),
                (35, 68), (73, 67), (122, 59),
                (146, 73), (179, 69), (222, 82), (273, 55))):
            fill((x, y, x+17, y+15), 72)
            fill((x+6, y+9, x+17, y+15), 40)
            pen(ch, x, y+2, 17, 11, (250, 247, 251), weight=0.17)
    elif sector == 6681:
        lift((16, 12, 219, 271), lambda r, g, b: g < 173 and b < 172 and abs(r-g) < 30,
             textured=True)
        pen("Season's", 9, 25, 210, 24, 4, **brush)
        pen("Greetings", 9, 64, 210, 24, 4, **brush)
        for y, line in zip((120, 143, 171, 194), (
                'Thank you for your', 'kindness last year.',
                'I hope I may count', 'on it again.')):
            pen(line, 9, y, 190, 14, 4, **book)
        pen('Emi Tachibana', 43, 248, 147, 14, 4, **book)
    elif sector == 6709:
        lift((25, 22, 211, 263), lambda r, g, b: g < 171, textured=True)
        pen('Happy', 48, 37, 161, 26, 9, **brush)
        pen('New Year', 19, 81, 190, 26, 9, **brush)
        pen("Hope it's a good", 9, 146, 210, 16, 6, **book)
        pen('one for you.', 9, 175, 210, 16, 6, **book)
        pen('Serika Shinjo', 10, 236, 155, 14, 6, **book)
    elif sector == 6723:
        # Restore the circular spots which run behind the orange crayon.
        for rect in ((25, 17, 202, 65), (32, 88, 180, 126),
                     (38, 133, 174, 181), (237, 160, 314, 180)):
            keep = [(y*w+x, page.original[y*w+x]) for y in range(rect[1], rect[3])
                    for x in range(rect[0], rect[2])
                    if (y >= 174 and x < 46) or x > 301 and y >= 175
                    or (x > 283 and y < 166) or (x > 269 and y < 161)]
            fill(rect, 247)
            for cx, cy, rx, ry, color in (
                    (65, 41, 24, 22, 169), (138, 16, 13, 12, 142), (186, 48, 24, 21, 125),
                    (85, 106, 16, 14, 192), (116, 144, 19, 18, 142),
                    (28, 148, 20, 18, 125), (186, 177, 17, 16, 192),
                    (46, 189, 17, 15, 169), (313, 185, 8, 10, 142)):
                for y in range(max(rect[1], cy-ry), min(rect[3], cy+ry+1)):
                    dx = round(rx*(1-((y-cy)/ry)**2)**0.5)
                    left, right = max(rect[0], cx-dx), min(rect[2], cx+dx)
                    if left < right:
                        fill((left, y, right, y+1), color)
            for pos, index in keep:
                page.buf[pos] = index
        chunky = dict(weight=0.18, tilt=0.08, bounce=2.8, stretch=1.2)
        pen('Happy', 16, 24, 184, 28, 31, **chunky)
        pen('New', 27, 84, 153, 28, 31, **chunky)
        pen('Year!', 20, 139, 165, 28, 31, **chunky)
        pen('Kazumi', 228, 163, 87, 13, 31, **casual)
    elif sector == 6730:
        lift((31, 64, 95, 260), lambda r, g, b: g < 174 and b < 176, textured=True)
        pen('Happy', 7, 89, 113, 18, 4, **book)
        pen('New Year!', 7, 120, 113, 17, 4, **book)
        for y, line in zip((164, 187, 210, 233), ("Here's to", 'another', 'year', 'together!!')):
            pen(line, 5, y, 92, 14, 4, **book)
    elif sector == 6761:
        for y in range(7, 183):
            for x in range(134, 213):
                fade = min(1, ((y+((x*3+y*7) % 11)-5)/184)**2)
                blue = 139+87*fade if x < 207 else 205+21*fade
                page.buf[y*w+x] = page.shade((222, round(148+78*fade), round(blue)))
        paper((120, 7, 134, 169), (114, 13, 6, 143))
        paper((213, 7, 222, 175), (220, 8, 7, 152))
        lift((8, 18, 114, 168), lambda r, g, b: g < 175, textured=True)
        paper((10, 160, 44, 179), (48, 141, 8, 15))
        pen('New', 126, 45, 94, 29, 4, shadow=(51, 3, 3), **brush)
        pen('Year', 126, 106, 94, 29, 4, shadow=(51, 3, 3), **brush)
        for y, line in zip((25, 52, 79, 106), ('My best', 'wishes for', 'the year', 'ahead!!')):
            pen(line, 5, y, 116, 15, 26, **book)
        pen('Masaki Shiratori', 7, 146, 162, 12, 26, **book)
    elif sector == 6783:
        lift((63, 16, 174, 106), lambda r, g, b: r > 170 and g < 183)
        fill((15, 120, 213, 196), 237)
        fill((29, 244, 199, 271), 237)
        pen('JOY', 64, 42, 108, 36, 22, weight=0.26, bounce=3)
        pen("Don't forget Yabe", 10, 133, 208, 17, 12, weight=0.18)
        pen('this year either!!', 10, 166, 208, 17, 12, weight=0.18)
        pen('2005!', 35, 249, 159, 19, 91, weight=0.23, stretch=1.5, tilt=0.19)
    else:
        raise ValueError(f"Unknown card at {sector}")


def artwork(sector, data):
    images = tuple(strips(sector, data))
    _, _, w, h, width = images[0]
    planes = []
    header = struct.pack('<4sI', b'ATP\0', w*h)
    for start, size, *_ in images:
        planes.append(atp.decode(header + data[start:start+size], w*h))
    picture = b''.join(b''.join(tile[y*w:(y+1)*w] for tile in planes)[:width] for y in range(h))
    page = Card(picture, width, h, tuple(colors(data)))
    translate(sector, page)
    if (len(page.buf) != width*h or page.buf == picture or not set(page.buf) <= set(picture)):
        raise ValueError(f"Invalid card pixels at {sector}")
    for i, ((start, size, *_), plane) in enumerate(zip(images, planes)):
        buf = bytearray(plane)
        visible = min(w, width - i*w)
        for y in range(h):
            at = y*width+i*w
            buf[y*w:y*w+visible] = page.buf[at:at+visible]
        yield start, size, bytes(buf)


def replacements(iso, checksum):
    patches = {}
    for sector, (count, _) in CARDS.items():
        offset = menu.DATA4 + sector*menu.SECTOR
        iso.seek(offset)
        block = bytearray(iso.read(count*menu.SECTOR))
        if len(block) != count*menu.SECTOR or checksum(block[:-4]) != block[-4:]:
            raise ValueError(f"Bad New Year's card at {sector}")
        for start, size, buf in artwork(sector, bytes(block)):
            packed = atp.encode(buf)
            if len(packed) > size+8 or atp.decode(packed, len(buf)) != buf:
                raise ValueError(f"Card at {sector}+{start} needs {len(packed)-8}/{size} bytes")
            block[start:start+size] = packed[8:].ljust(size, b'\0')
        block[-4:] = checksum(block[:-4])
        patches[offset] = block
    return patches
