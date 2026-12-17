"""Indexed textures from the in-game computer, DATA4.BIN.

A page has five separately compressed 128 x 320 strips. The last 64
columns are outside the viewport. Preserve those columns, the palette,
sprite geometry, sector count and bytes following the original streams.
"""
import struct

import atp
import cardtype
import lettering
import menu
import newyear

WIDTH, HEIGHT, STRIDE = 576, 320, 128
SIZE = STRIDE*HEIGHT
HEADER = struct.pack('<4sI', b'ATP\0', SIZE)

# Only the assets named by the retail directory. The unused drafts in
# the gaps, including pages stamped "provisional", aren't in this table.
# Sector: (allocated sectors, stream sizes excluding alignment).
PAGES = {
    12634: (62, (26018, 27475, 27077, 30868, 13491)),
    12696: (27, (9042, 12210, 14015, 12945, 5150)),
    12723: (17, (3181, 5697, 11572, 11544, 1395)),
    12740: (11, (6648, 4418, 2814, 3696, 2788)),
    12751: (23, (7106, 11143, 13740, 7920, 5096)),
    12774: (22, (6441, 10874, 12714, 8448, 4477)),
    12796: (18, (7936, 9645, 7415, 7435, 1944)),
    12846: (44, (17955, 22205, 18615, 20798, 7714)),
    12890: (35, (13046, 17018, 17202, 16933, 6155)),
    12925: (38, (14172, 15495, 15211, 24507, 6470)),
    12963: (33, (10406, 14623, 20561, 13682, 5378)),
    12996: (39, (14961, 17312, 16736, 20960, 7584)),
    13035: (20, (4469, 8120, 12449, 9729, 4736)),
    13055: (21, (4338, 8950, 13116, 10019, 4719)),
    13076: (21, (4722, 8065, 13035, 9280, 4741)),
    13097: (21, (4961, 7710, 13156, 10490, 5180)),
    13118: (20, (4424, 7509, 12117, 9292, 4758)),
    13138: (21, (4468, 8255, 12634, 10238, 4711)),
    13159: (21, (4488, 8538, 12852, 10667, 4737)),
    13180: (22, (4399, 8967, 12938, 11200, 4753)),
    13202: (22, (4348, 8899, 13560, 10225, 4725)),
    13224: (21, (4467, 8107, 12293, 10180, 4748)),
    13245: (20, (4304, 8534, 12492, 9568, 4750)),
    13265: (20, (4510, 7945, 11912, 10422, 4682)),
    13285: (43, (12649, 15654, 21615, 25787, 9351)),
    13328: (51, (19972, 16217, 26690, 25795, 12985)),
    13379: (17, (5056, 4529, 10309, 9262, 2711)),
    13396: (22, (5848, 4932, 13398, 16091, 3324)),
    13418: (18, (6681, 5365, 9855, 9285, 3583)),
    13436: (23, (7046, 5635, 13148, 13919, 4822)),
    13459: (19, (7041, 6690, 8193, 10873, 3461)),
    13478: (23, (7636, 7021, 11828, 14192, 4147)),
    13501: (32, (16458, 16036, 13760, 10631, 6739)),
    13533: (30, (16716, 16308, 11253, 10757, 3263)),
    13563: (26, (13542, 19238, 5967, 9824, 3050)),
    13614: (19, (10918, 12259, 6476, 3419, 4062)),
    13633: (19, (8484, 9422, 9698, 7284, 1259)),
    13652: (15, (6208, 7174, 4765, 8783, 1041)),
    13667: (19, (5746, 6580, 5274, 18264, 1601)),
    13686: (14, (6327, 6912, 4790, 7516, 747)),
    13767: (20, (4814, 11373, 12582, 7675, 2798)),
    13787: (18, (8544, 9888, 8093, 6682, 2216)),
    13805: (20, (9201, 10201, 8798, 7279, 2854)),
    13825: (20, (8900, 11730, 9138, 7209, 2236)),
    14222: (34, (13699, 15629, 17617, 13356, 7682)),
    14256: (30, (11667, 13382, 15814, 10943, 6583)),
    14286: (36, (14386, 16317, 18124, 14171, 8140)),
    14322: (28, (10386, 12934, 15144, 10307, 5945)),
    14350: (41, (16571, 18891, 20426, 16052, 9404)),
    14391: (38, (14881, 17606, 18806, 14617, 8622)),
    14429: (35, (13511, 16213, 18199, 13107, 7724)),
    14464: (35, (13841, 16243, 18293, 13475, 7978)),
    14499: (36, (14099, 16787, 18069, 14495, 8514)),
    14535: (36, (13903, 16733, 17834, 14760, 8414)),
    14571: (32, (11040, 13761, 16509, 14938, 7937)),
    14603: (33, (15874, 13584, 13453, 13581, 8706)),
    14636: (35, (10533, 18333, 18972, 13957, 6643)),
    14671: (38, (17261, 17420, 16185, 15823, 7879)),
    14709: (28, (7737, 11036, 13642, 15845, 7500)),
    14737: (32, (14627, 16413, 13661, 12961, 6243)),
    14769: (33, (10433, 16148, 15454, 15185, 7644)),
    14802: (35, (15904, 18318, 15257, 14109, 6516)),
    14837: (32, (13604, 12801, 17860, 12478, 6769)),
    14869: (37, (15513, 18404, 16120, 14661, 9621)),
    14906: (33, (10864, 16196, 18049, 13123, 6783)),
    14939: (32, (14675, 14158, 13244, 13456, 6858)),
    14971: (23, (10535, 9615, 11618, 10032, 2942)),
    14994: (28, (13753, 15081, 12291, 9851, 3782)),
    15022: (22, (11158, 10631, 6217, 11691, 3929)),
    15044: (20, (10758, 13624, 8685, 3314, 1362)),
    15064: (40, (13059, 20599, 19318, 20420, 5677)),
    15104: (28, (12392, 20540, 13097, 7341, 2016)),
    15132: (42, (25778, 28301, 17846, 10210, 1995)),
    15174: (29, (14888, 22862, 4760, 11150, 3568)),
    15203: (23, (8877, 18122, 10166, 5339, 2060)),
    15226: (32, (16565, 16208, 13856, 12715, 4720)),
    15258: (34, (14491, 15271, 16394, 14782, 5708)),
    15292: (6, (2358, 2794, 2700, 2064, 815)),
    15298: (19, (9527, 8634, 8268, 7627, 3141)),
    15317: (18, (9513, 8664, 7649, 6979, 2530)),
    15335: (19, (9622, 8603, 7541, 8449, 2219)),
    15354: (20, (9863, 8960, 9206, 8048, 3112)),
    15374: (29, (10003, 13513, 13223, 13001, 6550)),
    15403: (22, (7943, 12821, 8726, 10562, 2893)),
    15425: (28, (12708, 16058, 11543, 11758, 3383)),
    15453: (23, (11374, 10542, 10787, 10207, 2773)),
    15476: (24, (9195, 13502, 10045, 10375, 3002)),
    15500: (23, (10456, 12970, 8496, 10158, 2906)),
    15523: (24, (8333, 7336, 13726, 12743, 4486)),
    15547: (28, (11799, 14373, 13138, 11818, 3528)),
    15575: (26, (13788, 12459, 10531, 10829, 3590)),
    15601: (29, (13493, 12525, 12063, 12162, 5973)),
    15630: (30, (10056, 10768, 13285, 16182, 8053)),
    15660: (31, (11395, 15925, 13775, 14284, 5580)),
    15691: (19, (6827, 9733, 10951, 7029, 2680)),
    15710: (18, (5610, 5853, 11581, 8970, 2998)),
    15728: (22, (8803, 11300, 12424, 7845, 2477)),
    15750: (21, (7738, 9889, 12020, 9086, 2681)),
    15771: (19, (5395, 6725, 11648, 8891, 2995)),
    15790: (21, (8030, 10260, 10591, 8628, 2477)),
    15811: (21, (7263, 10397, 11718, 8763, 2551)),
    15832: (18, (5953, 6175, 11642, 8716, 2734)),
    15850: (21, (7947, 10456, 11208, 8082, 2491)),
    15871: (21, (6774, 10387, 12041, 9543, 2626)),
    15892: (18, (5847, 6129, 11617, 8802, 2976)),
    15910: (22, (8516, 11035, 11655, 9077, 2501)),
    15932: (21, (7770, 10704, 11457, 8769, 2805)),
    15953: (19, (6400, 6570, 11528, 8896, 3064)),
    15972: (22, (8508, 11392, 12135, 7658, 2741)),
    15994: (20, (7467, 9958, 11802, 7759, 2562)),
    16014: (18, (5967, 5728, 11617, 8775, 3009)),
    16032: (22, (9284, 11208, 11240, 6989, 3111)),
    16054: (25, (3570, 15427, 20208, 9214, 539)),
    16079: (44, (18117, 27656, 26303, 12043, 3786)),
    16192: (21, (8158, 7548, 10016, 14701, 717)),
    16213: (25, (8210, 6743, 11742, 19623, 2962)),
    16238: (23, (7788, 7793, 13469, 16019, 570)),
    16261: (9, (2266, 4318, 5183, 2612, 770)),
    16270: (9, (3395, 4631, 5283, 1932, 696)),
    16279: (7, (1462, 3799, 4381, 2093, 730)),
    16286: (12, (4674, 5837, 6719, 3653, 827)),
    16298: (13, (4440, 7245, 7569, 3711, 622)),
    16311: (9, (3389, 4652, 5468, 1853, 623)),
    16320: (10, (2679, 4384, 5785, 3339, 1196)),
    16330: (10, (2853, 4722, 5498, 3302, 893)),
    16340: (10, (3497, 4800, 5631, 3030, 753)),
    16350: (9, (3106, 4637, 5158, 2357, 843)),
    16359: (8, (2179, 3535, 4541, 2200, 837)),
    16367: (9, (2868, 4360, 4953, 2434, 673)),
}


def rgb(t):
    return tuple(bytes.fromhex(t)) if isinstance(t, str) else t


class Page(newyear.Card):
    def __init__(self, data, palette):
        super().__init__(data, WIDTH, HEIGHT, palette)

    def fill(self, rect, color):
        x, y, r, b = rect
        if not 0 <= x < r <= WIDTH or not 0 <= y < b <= HEIGHT:
            raise ValueError(f"Bad page rectangle {rect}")
        super().fill(rect, rgb(color))

    def sample(self, x, y):
        if not 0 <= x < WIDTH or not 0 <= y < HEIGHT:
            raise ValueError(f"Sample outside website: {x},{y}")
        return self.original[y*WIDTH+x]

    def wash(self, rect, *, across=False):
        """Continue the colors of the surrounding paper under a caption."""
        x, y, r, b = rect
        if not 0 < x < r < WIDTH or not 0 < y < b < HEIGHT:
            raise ValueError(f"Bad page gradient {rect}")
        width = r-x if across else b-y
        for i in range(y, b) if across else range(x, r):
            a, z = ((self.sample(x-1, i), self.sample(r, i)) if across else
                    (self.sample(i, y-1), self.sample(i, b)))
            start, step = (WIDTH*i+x, 1) if across else (WIDTH*y+i, WIDTH)
            for n in range(width):
                self.buf[start+n*step] = self.mix(a, z, (n+1)*16//(width+1))

    def blend(self, rect, *, corners=None):
        """Interpolate from the corners of a low-contrast paper gradient."""
        x, y, r, b = rect
        if not 0 <= x < r <= WIDTH or not 0 <= y < b <= HEIGHT:
            raise ValueError(f"Bad paper rectangle {rect}")
        if corners is None:
            corners = ((x, y), (r-1, y), (x, b-1), (r-1, b-1))
        tl, tr, bl, br = (self.sample(i, j) for i, j in corners)
        for dy in range(b-y):
            a = self.mix(tl, bl, dy*16//(b-y))
            z = self.mix(tr, br, dy*16//(b-y))
            i = (y+dy)*WIDTH+x
            self.buf[i:i+r-x] = bytes(self.mix(a, z, dx*16//(r-x)) for dx in range(r-x))

    def round_box(self, rect, radius, color):
        x, y, r, b = rect
        if radius < 1 or radius*2 > min(r-x, b-y):
            raise ValueError("Invalid corners")
        for row in range(y, b):
            dy = max(0, radius - min(row-y+1, b-row))
            inset = radius - int((radius*radius-dy*dy)**.5)
            self.fill((x+inset, row, r-inset, row+1), color)

    def fade(self, rect, color, opacity):
        """Soften the watermark underneath body text, keeping the palette."""
        x, y, r, b = rect
        if not 0 <= x < r <= WIDTH or not 0 <= y < b <= HEIGHT or not 0 <= opacity <= 16:
            raise ValueError("Invalid tinted area")
        key = self.shade(rgb(color))
        lut = bytes(self.mix(i, key, opacity) for i in range(256))
        for row in range(y, b):
            base = row*WIDTH
            self.buf[base+x:base+r] = self.buf[base+x:base+r].translate(lut)

    def body(self, rect, text, color, *, scale=2, gap=5, left=True, pad=4, bg=None):
        """Wrap paragraphs in the site's original column. Honor manual breaks."""
        x, _, r, _ = rect
        lines = []
        for paragraph in text.split('\n'):
            line = ''
            for word in paragraph.split():
                trial = (line+' '+word).strip()
                if line and lettering.measure(trial, scale) > r-x-2*pad:
                    lines.append((line, scale, color))
                    line = word
                else:
                    line = trial
            lines.append((line, scale, color))
        self.panel(rect, bg, *lines, gap=gap, left=left, pad=pad)

    def headline(self, x, y, w, h, text, ink, outline=None, shade=None, **style):
        """Letter larger titles with a rounded pen and optional keyline."""
        points = cardtype.write(text, x, y, w, h, **style)
        if shade is not None:
            self.stamp(points, rgb(shade), 2, 3)
        if outline is not None:
            for dx, dy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                self.stamp(points, rgb(outline), dx, dy)
        self.stamp(points, rgb(ink))

    def type(self, x, y, w, text, scale, color, edge=None, *, left=False, shadow=None):
        """Pixel lettering at the target resolution. Squeeze only horizontally."""
        color = self.shade(rgb(color))
        columns = lettering.measure(text, 1)
        margin = 2 if edge or shadow else 0
        width = min(columns*scale, w-2*margin)
        if (width < columns or not text.strip() or not 0 <= x < x+w <= WIDTH
                or width*2 < columns*scale):
            raise ValueError(f"Check page text: {text!r} at {x},{y}, width {w}")
        start = x+margin if left else x+(w-width)//2
        dots = [(i, j) for a, b in lettering.pixels(text, 1)
                for i in range(start+a*width//columns, start+(a+1)*width//columns)
                for j in range(y+b*scale, y+(b+1)*scale)]
        if not all(margin <= j < HEIGHT-margin for i, j in dots):
            raise ValueError(f"Off page: {text!r}")
        if shadow is not None:
            shade = self.shade(rgb(shadow))
            for i, j in dots:
                self.buf[(j+2)*WIDTH+i+2] = shade
        if edge is not None:
            ink = self.shade(rgb(edge))
            for i, j in dots:
                for row in range(j-1, j+2):
                    at = row*WIDTH+i-1
                    self.buf[at:at+3] = bytes([ink])*3
        for i, j in dots:
            self.buf[j*WIDTH+i] = color

    def panel(self, rect, bg, *lines, gap=4, left=False, pad=3):
        """Replace a block of type, centering the new rows in its original spot."""
        x, y, r, b = rect
        if bg is not None:
            self.fill(rect, bg)
        sizes = [(9 if any(c in t for c in 'gjpqy') else 7)*s for t, s, *_ in lines]
        height = sum(sizes) + gap*(len(lines)-1)
        if b-y < height:
            raise ValueError(f"No room: {lines[0][0]!r} needs {height}/{b-y}")
        y += (b-y-height)//2
        for (text, scale, color, *edge), dy in zip(lines, sizes):
            self.type(x+pad, y, r-x-2*pad, text, scale, color, *edge, left=left)
            y += dy + gap


def strips(sector, data):
    count, lengths = PAGES[sector]
    if (len(data) != count*2048 or struct.unpack_from('<4I', data, 8) != (128, 1168, 1, 24)
            or struct.unpack_from('<I', data, 1168)[0] != 5):
        raise ValueError(f"Unknown web page {sector}")
    start = 1232
    for i, size in enumerate(lengths):
        meta = struct.unpack_from('<I4H', data, 1172+12*i)
        if meta != (start, 1, 1, 128, 320) or start+size > len(data)-4:
            raise ValueError(f"Unexpected web strip at {sector}+{start}")
        yield start, size
        start += (size+15) & ~15


def palette(data):
    # Indexed PS2 palettes swap the middle eight colors in each half-bank.
    for i in range(256):
        pos = 144 + 4*(i^24 if i & 24 in (8, 16) else i)
        yield tuple(data[pos:pos+3])


def surface(tiles):
    return b''.join(b''.join(tile[i:i+STRIDE] for tile in tiles)[:WIDTH]
                    for i in range(0, SIZE, STRIDE))


def render(sector, data, paint, *, quick=True):
    images = list(strips(sector, data))
    tiles = [atp.decode(HEADER + data[p:p+n], SIZE) for p, n in images]
    original = surface(tiles)
    page = Page(original, tuple(palette(data)))
    paint(sector, page)
    if (len(page.buf) != WIDTH*HEIGHT or page.buf == original
            or not set(page.buf) <= set(original)):
        raise ValueError(f"Invalid web artwork on page {sector}")
    for i, (tile, (p, n)) in enumerate(zip(tiles, images)):
        w = min(STRIDE, WIDTH-i*STRIDE)
        pic = bytearray(tile)
        for y in range(HEIGHT):
            q = WIDTH*y+STRIDE*i
            pic[STRIDE*y:STRIDE*y+w] = page.buf[q:q+w]
        if pic == tile:
            yield data[p:p+n]
        else:
            packed = atp.encode(pic, quick=quick)
            if atp.decode(packed, SIZE) != pic:
                raise ValueError(f"Web compression failed at {sector}+{p}")
            yield packed[8:]


def repack(sector, data, encoded, checksum):
    images = list(strips(sector, data))
    if len(encoded) != len(images) or not all(encoded):
        raise ValueError(f"Missing web strip on page {sector}")
    end = sum(images[-1])
    result = bytearray(data)
    if all(len(raw) <= size for raw, (_, size) in zip(encoded, images)):
        for (p, n), raw in zip(images, encoded):
            result[p:p+n] = raw.ljust(n, b'\0')
    else:
        # A longer strip can borrow space from a shorter one. Addresses
        # in this directory are relative to the beginning of the image.
        offset = images[0][0]
        result[offset:end] = bytes(end-offset)
        for i, raw in enumerate(encoded):
            if offset+len(raw) > end:
                raise ValueError(f"Web page {sector} needs {offset+len(raw)}/{end} bytes")
            struct.pack_into('<I', result, 1172+12*i, offset)
            result[offset:offset+len(raw)] = raw
            offset += (len(raw)+15) & ~15
    result[-4:] = checksum(result[:-4])
    return bytes(result)


def paint(sector, page):
    import homepages
    import watcher
    import webclubs
    import webzines
    if sector in watcher.ISSUES:
        watcher.paint(sector, page)
    elif 14971 <= sector <= 15660:
        webclubs.paint(sector, page)
    elif sector >= 15691:
        webzines.paint(sector, page)
    else:
        homepages.paint(sector, page)


def replacements(iso, checksum):
    patches = {}
    for sector in PAGES:
        if sector == 12723:  # Moegino Shoes is already in English.
            continue
        count, sizes = PAGES[sector]
        offset = menu.DATA4 + sector*menu.SECTOR
        iso.seek(offset)
        data = iso.read(count*menu.SECTOR)
        if len(data) != count*menu.SECTOR or checksum(data[:-4]) != data[-4:]:
            raise ValueError(f"Invalid web data at {sector}")
        encoded = list(render(sector, data, paint))
        # Flat page backgrounds usually leave plenty of room for a fast
        # greedy parse. Dense photographs may need the minimum-bit parse.
        end = sum(list(strips(sector, data))[-1])
        used = 1232 + sum((len(raw)+15) & ~15 for raw in encoded[:-1]) + len(encoded[-1])
        if used > end:
            encoded = list(render(sector, data, paint, quick=False))
        patches[offset] = repack(sector, data, encoded, checksum)
    return patches
