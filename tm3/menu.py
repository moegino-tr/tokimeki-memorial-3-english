"""English menu lettering for the Japanese SLPM-65080 disc.

Artwork is drawn at build time into the existing 4-bit textures. Palette layout,
sprite ordering, end flags, compression slots and address tables stay put.
"""
import hashlib
import re
import struct

import atp

# Each row of a letter is a five-bit mask, with the leftmost dot in bit 4.
FONT = {
    'A': (14,17,17,31,17,17,17), 'B': (30,17,17,30,17,17,30),
    'C': (14,17,16,16,16,17,14), 'D': (30,17,17,17,17,17,30),
    'E': (31,16,16,30,16,16,31), 'F': (31,16,16,30,16,16,16),
    'G': (14,17,16,23,17,17,15), 'H': (17,17,17,31,17,17,17),
    'I': (14,4,4,4,4,4,14),      'J': (7,2,2,2,2,18,12),
    'K': (17,18,20,24,20,18,17), 'L': (16,16,16,16,16,16,31),
    'M': (17,27,21,21,17,17,17), 'N': (17,25,25,21,19,19,17),
    'O': (14,17,17,17,17,17,14), 'P': (30,17,17,30,16,16,16),
    'Q': (14,17,17,17,21,18,13), 'R': (30,17,17,30,20,18,17),
    'S': (15,16,16,14,1,1,30),   'T': (31,4,4,4,4,4,4),
    'U': (17,17,17,17,17,17,14), 'V': (17,17,17,17,17,10,4),
    'W': (17,17,17,21,21,27,17), 'X': (17,17,10,4,10,17,17),
    'Y': (17,17,10,4,4,4,4),     'Z': (31,1,2,4,8,16,31),
    '/': (1,1,2,4,8,16,16),      ' ': (0,)*7,
    '(': (2,4,8,8,8,4,2),        ')': (8,4,2,2,2,4,8),
    '!': (4,4,4,4,4,0,4),        '&': (12,18,20,8,21,18,13),
}


def label(text, w, h, ink=15, edge=2, background=0, height=14, gap=1):
    """Center a word in its cell with an optional one-pixel keyline."""
    columns = []
    for letter in text:
        if columns:
            columns.extend([0] * gap)
        for bit in (3, 2, 1) if letter in 'I ' else (4, 3, 2, 1, 0):
            columns.append(sum(((row >> bit) & 1) << j
                               for j, row in enumerate(FONT[letter])))
    width = min(len(columns)*2, w-2)
    if width < len(columns) or height > h-2:
        raise ValueError(f"Label too large: {text} in {w}x{h}")
    dots = [(x+(w-width)//2, y+(h-height)//2)
            for y in range(height) for x in range(width)
            if columns[x*len(columns)//width] & (1 << (y*7//height))]
    image = [bytearray([background])*w for _ in range(h)]
    if edge is not None:
        for x, y in dots:
            for row in image[y-1:y+2]:
                row[x-1:x+2] = bytes([edge])*3
    for x, y in dots:
        image[y][x] = ink
    return image


def paste(tile, x, y, image):
    for j, row in enumerate(image, y):
        if not (0 <= j < 128 and 0 <= x <= 128-len(row)):
            raise ValueError("Menu artwork outside texture")
        tile[j][x:x+len(row)] = row


def unpack(data):
    raw = atp.decode(b'ATP\0\0\x20\0\0' + data, 8192)
    dots = bytearray(v for pair in raw for v in (pair & 15, pair >> 4))
    return [dots[i:i+128] for i in range(0, len(dots), 128)]


def pack(tile, size):
    raw = bytes(a | b << 4 for row in tile for a, b in zip(row[::2], row[1::2]))
    stream = atp.encode(raw)[8:]
    if len(stream) > size or unpack(stream) != tile:
        raise ValueError(f"Invalid menu texture, packed {len(stream)}/{size}")
    return stream.ljust(size, b'\0')


# Original relative stream starts and exclusive ends, through the ATP
# terminator only. Bytes before the next aligned slot can be nonzero.
HUD = {0: (0x1e40, 0x2b1b), 1: (0x2b20, 0x38f0), 2: (0x38f0, 0x44d8)}
PLAN = {0: (0x1310, 0x1ee4)}
DAYS = {0: (0x750, 0x120c)}
TITLE = {0: (0x750, 0x1635), 1: (0x1640, 0x2080), 2: (0x2080, 0x2b18)}
FILES = {3: (0x2cf0, 0x3556), 5: (0x3b60, 0x429d)}
EVS_CARD = {3: (0x2ef0, 0x33d5)}
KEYS = {1: (0x1640, 0x242e)}
ALT_KEYS = {1: (0x1410, 0x21dc), 2: (0x21e0, 0x2b6a)}
CLUB = {0: (0x17d0, 0x2743), 1: (0x2750, 0x357f), 2: (0x3580, 0x4322),
        3: (0x4330, 0x5143), 4: (0x5150, 0x5e0c)}
ITEMS = {1: (0x1a40, 0x248b)}
PHONE = {2: (0x2020, 0x3265), 3: (0x3270, 0x4215)}
OUTFIT = {2: (0x3e70, 0x4974), 3: (0x4980, 0x5355)}


class Sheet:
    def __init__(self, data, base, bounds):
        self.data, self.base, self.bounds = data, base, bounds
        self.tiles = {}
        table = base + self.word(base+12)
        for page, (start, end) in bounds.items():
            entry = struct.unpack_from('<I4H', data, table+4+12*page)
            if (page >= self.word(table) or entry != (start, 1, 0, 128, 128)
                    or base+end > len(data)):
                raise ValueError(f"Unexpected texture table at {table:x}")
            self.tiles[page] = unpack(data[base+start:base+end])

    def word(self, offset):
        return struct.unpack_from('<I', self.data, offset)[0]

    def strip(self, index, page, x, y, w, h, count, dx, dy, first=0, last=True):
        """Keep the sprite list length and palette, mapping consecutive parts."""
        if index >= self.word(self.base+16):
            raise ValueError("Invalid menu sprite")
        start = self.base + self.word(self.base+20+4*index)
        for j in range(count):
            pos = start + (first+j)*16
            if bool(self.data[pos+15] & 128) != (last and j == count-1):
                raise ValueError(f"Unexpected length of sprite {index}")
            a, b = j*w//count, (j+1)*w//count
            struct.pack_into('<6hB', self.data, pos, x+a, y, b-a, h, dx+a, dy, page*32)

    def save(self):
        for page, (start, end) in self.bounds.items():
            self.data[self.base+start:self.base+end] = pack(self.tiles[page], end-start)


def status(sheet):
    stats, clubs, date = (sheet.tiles[i] for i in range(3))
    for x, y, word in ((0, 50, 'LIT'), (57, 50, 'ART'), (0, 75, 'PE'),
                       (38, 75, 'STRESS'), (0, 100, 'HP'), (38, 100, 'GRIT')):
        paste(stats, x, y, label(word, 38, 25))
    # The original science and humanities labels share their second glyph.
    # Repack the club names to free a cell for the second half of SCI.
    paste(clubs, 0, 0, [bytes(128)]*128)
    names = ('NO CLUB', 'COUNCIL', 'TRACK', 'SCIENCE', 'RADIO', 'ASTRO',
             'DRAMA', 'BASEBALL', 'SOCCER', 'TENNIS', 'AIKIDO')
    for i, word in enumerate(names):
        x, y = i%2*57, i//2*20
        paste(clubs, x, y, label(word, 57, 20))
        sheet.strip(25+i, 1, x, y, 57, 20, 3, 0, 2)
    sci = label('SCI', 38, 25)
    paste(stats, 38, 50, [row[:19] for row in sci])
    paste(clubs, 57, 100, [row[19:] for row in sci])
    sheet.strip(15, 1, 57, 100, 19, 25, 1, 19, 0, first=1)
    # YYYY/MM/DD (W). Day suffix and Sunday previously shared one cell.
    paste(date, 42, 25, label('/', 14, 25))
    sheet.strip(49, 2, 42, 25, 14, 25, 1, 56, 0, first=1, last=False)
    sheet.strip(49, 1, 76, 100, 14, 25, 1, 98, 0, first=2, last=False)
    for i, word in enumerate('SMTWTFS', 4):
        paste(date, i%9*14, i//9*25+25, label(word, 14, 25))
    # Palette 2, ink 15. Match the calendar's light blue SAT heading
    # without changing the dark outline, alpha or the Sunday palette.
    ink = sheet.base + 0x1b8c
    if sheet.data[ink:ink+4] != bytes.fromhex('4050b880'):
        raise ValueError("Unexpected Saturday palette")
    sheet.data[ink:ink+3] = bytes.fromhex('50c0d4')


def plan(sheet):
    for i, word in enumerate(('WEEK', 'TODAY')):
        paste(sheet.tiles[0], i*60, 0, label(word, 60, 28, edge=1, height=18))
        sheet.strip(4+i, 0, i*60, 0, 60, 28, 5, -30, -14)


def weekdays(sheet):
    for i, word in enumerate(('MON', 'TUE', 'WED', 'SUN', 'THU', 'FRI', 'SAT')):
        paste(sheet.tiles[0], i%4*30, i//4*32+1, label(word, 30, 30, edge=1))
    paste(sheet.tiles[0], 40, 64, label('OFF', 40, 40, 14, 1, height=21))


def placement(sheet):
    tile = sheet.tiles[1]
    # The upper bar has a bevel outside the inscription. Keep it and
    # the alternating backgrounds for the rows of furniture.
    for row in tile[7:33]:
        row[:] = bytes([7])*128
    paste(tile, 0, 7, label('PLACE ITEMS', 128, 26, 15, 1, 7, height=17))
    for y, word, first, dx in ((40, 'NAME', 67, -174), (64, 'PLACED', 69, 183)):
        paste(tile, 64, y, label(word, 48, 22, 1, 13))
        sheet.strip(0, 1, 64, y, 48, 22, 2, dx, -155, first=first, last=first == 69)


ZODIAC = {2: (0x19f0, 0x20e6), 3: (0x20f0, 0x2808), 4: (0x2810, 0x2f96)}
SIGNS = ('CAPRICORN', 'AQUARIUS', 'PISCES', 'ARIES', 'TAURUS', 'GEMINI',
         'CANCER', 'LEO', 'VIRGO', 'LIBRA', 'SCORPIO', 'SAGITTARIUS')


def zodiac(sheet):
    # Twelve pairs of flaps. The intermediate image shows the next
    # sign at the top and the previous one at the bottom. The last
    # four share a page with numbers, whose tiles must stay intact.
    faces = []
    for name in SIGNS:
        face = label(name, 64, 24, 15, None, 2, height=14)
        for y, ink in ((0, 3), (11, 0), (12, 5), (23, 0)):
            face[y] = bytearray(ink if d == 2 else 9 for d in face[y])
        faces.append(face)
    for i, face in enumerate(faces):
        other = faces[(i+1) % len(faces)]
        mid = other[:6] + [bytes([color])*64 for color in (3, 1)] + face[2:11:3]
        mid += [face[10]] + face[12:]
        page, y = ((3, 24*i) if i < 5 else (4, 24*(i-5)) if i < 10 else (2, 72+24*(i-10)))
        paste(sheet.tiles[page], 0, y, face)
        paste(sheet.tiles[page], 64, y, mid)


FORTUNE = {33: (0xa600, 0xae0b), 34: (0xae10, 0xb1c4)}


def fortune(sheet):
    # The slip unrolls from the top. Keep both ends of the roller,
    # the hands and the falling petals which share the rank page.
    for y, word in ((9, 'GREAT'), (43, 'LUCK!')):
        paste(sheet.tiles[33], 11, y, label(word, 62, 34, 5, None, 15, height=22))
    suffix = label('TH', 36, 64, 2, None, height=39, gap=2)
    paste(sheet.tiles[34], 55, 0, [bytes(k for i in row for k in (i, i)) for row in suffix])


def title(sheet):
    # The selected state draws just the foreground in a brighter palette.
    # The first 20 rows of page 1 belong to the existing PRESS START prompt.
    for i, (word, shadows, letters) in enumerate((
            ('START', 2, 7), ('OPTIONS', 2, 5), ('EXTRAS', 1, 3), ('NETWORK', 3, 6))):
        page, y = (1, 20+28*i) if i < 3 else (2, 0)
        paste(sheet.tiles[page], 0, y, label(word, 108, 26, ink=1, edge=10, gap=2))
        paste(sheet.tiles[0], 0, 20*i, label(word, 108, 20, edge=3, background=1, gap=2))
        sheet.strip(4+i, page, 0, y, 108, 26, shadows, -52, -11, last=False)
        sheet.strip(4+i, 0, 0, 20*i, 108, 20, letters, -54, -10, first=shadows)
        sheet.strip(9+i, 0, 0, 20*i, 108, 20, letters, -54, -10)


def file_columns(data):
    """Move the button artwork, its dim background and the selection frames together."""
    # The background uses left edges in SAVE, COPY, LOAD, CLEAR order.
    # Disabled buttons are translucent, so a misplaced copy shows through.
    for i, left in enumerate((47, 47, 143, 143)):
        width, _, x = struct.unpack_from('<3h', data, 0x2d258 + 16*i)
        if (width, x) != (92, left):
            raise ValueError("Unexpected Data Select background")

    # The foreground and pink frames use centers. NEW shares SAVE's
    # position but has a separate frame.
    for center, background, positions in (
            (89, 0x2d25c, (0x30d04, 0x30d1c, 0x30f38, 0x30f40, 0x30f50)),
            (193, 0x2d27c, (0x30d10, 0x30d28, 0x30f48, 0x30f58))):
        for offset in (background, background+16):
            struct.pack_into('<h', data, offset, center-46)
        for offset in positions:
            struct.pack_into('<f', data, offset, center)


def file_layout(data):
    """Keep the hand between the centered labels on Data Select."""
    if hashlib.sha256(data[0x4ec:0x580]).hexdigest() != (
            '59f5357bce7696e02af14b558730ff6dc97d9e7045a50d2d7fbdc06075671e1c'):
        raise ValueError("Unexpected Data Select controls")

    file_columns(data)

    # The pad snaps to the inner edge of a selection when pointing
    # across the gap. Leave 48 pixels for the hand in either direction.
    # Mouse mode keeps the full 92-pixel width. Share NEW/SAVE's call
    # to fit both layouts before the original slot registration loop.
    struct.pack_into('<13I', data, 0x4ec,
                     0x3c020094, 0x90425ff4,  # cursor movement setting
                     0x24110001,              # s1 = 1 for the following loop
                     0x2412ffec, 0x2414000e,  # pad: trim 20 on left, 14 on right
                     0x0002900b, 0x0002a00b,  # mouse: zero both trims
                     0x2415005c, 0x02b4a823,  # s5 = right width
                     0x3c020013, 0x9450269a,  # s0 = in-game flag
                     0x0010202b, 0x24840001)  # a0 = NEW (1) or SAVE (2)
    # Register (id, x, y, width, height) in the original order.
    left = 0x2405002b, 0x2647005c   # x = 43, width = 92 + s2
    right = 0x26850093, 0x02a03821  # x = 147 + s4, width = s5
    for offset, (x, width), y in ((0x520, left, 34), (0x53c, left, 48),
                                   (0x554, right, 48), (0x56c, right, 34)):
        struct.pack_into('<5I', data, offset, x, 0x24060000+y, width, 0x0c0bfc6a, 0x2408000c)
    struct.pack_into('<2I', data, 0x534, 0x1600000c, 0x24040004)  # skip COPY/CLEAR in game
    struct.pack_into('<I', data, 0x550, 0x24040005)  # CLEAR
    struct.pack_into('<I', data, 0x568, 0x24040003)  # LOAD


def files(sheet):
    tile = sheet.tiles[3]
    for i, word in enumerate(('SAVE', 'COPY', 'LOAD', 'CLEAR', 'NEW')):
        # Preserve the rounded ends and the highlight across each button.
        art = label(word, 72, 20, ink=1, edge=15)
        for j, row in enumerate(art, i*25+2):
            tile[j][30:102] = bytes(v or tile[j][30] for v in row)
    no_button(sheet.tiles[5], 73)


def no_button(tile, top):
    # On Yes the same hand obscures the N in No. Keep the shaded
    # letters and borrow a clean sample from the left of the button.
    for row in tile[top:top+14]:
        row[54:120] = row[41:54] + row[48:54] + row[54:101]


def evs_card(sheet):
    no_button(sheet.tiles[3], 22)


def keys(sheet, white):
    tile = sheet.tiles[1]
    for i, word in enumerate(('KANJI', 'CONV', 'ABC', 'HIRA', 'BACK', 'SYM',
                              'KATA', 'DONE', 'DEL', 'INPUT MODE', 'LIST')):
        if i >= 9 and not white:
            break
        x, y, w = (i%3*40, i//3*26, 40) if i < 9 else (0, 78+(i-9)*26, 80)
        art = label(word, w-2, min(24, 127-y), ink=8, edge=None if white else 15,
                    background=15 if white else 0)
        paste(tile, x+1, y+1, art)
    if not white:
        # The Rename screen draws Cancel in two pieces, using the same
        # image with a different palette when the hand points to it.
        tile = sheet.tiles[2]
        art = label('CANCEL', 70, 21, ink=15, edge=None, background=9, height=16)
        for y, row in enumerate(art):
            tile[61+y][86:128] = row[:42]
            tile[93+y][87:115] = row[42:]


def posters(sheet):
    # Each small poster has three animation frames. Frame one is a single
    # sprite. The other two reuse its left half and swap the right half.
    for word, page, x, y, w, top, h, ink, bg, second, third in (
            ('DRAMA', 0, 0, 0, 48, 43, 20, 13, 12, (48, 0), (72, 0)),
            ('COUNCIL', 0, 0, 64, 48, 0, 18, 13, 12, (48, 64), (72, 64)),
            ('SOCCER', 1, 0, 0, 48, 0, 18, 14, 15, (48, 0), (72, 0)),
            ('BASEBALL', 1, 0, 64, 48, 0, 18, 1, 15, (96, 0), (48, 64)),
            ('RADIO', 2, 0, 0, 64, 14, 20, 1, 8, (0, 48), (32, 48)),
            ('AIKIDO', 2, 64, 0, 64, 12, 22, 15, 13, (64, 48), (96, 48)),
            ('SCIENCE', 3, 0, 0, 64, 0, 20, 14, 1, (0, 48), (32, 48)),
            ('ASTRO', 3, 64, 0, 64, 13, 20, 14, 12, (64, 48), (96, 48)),
            ('TENNIS', 4, 0, 0, 48, 44, 20, 14, 13, (48, 0), (72, 0)),
            ('TRACK', 4, 0, 64, 64, 0, 21, 14, 15, (64, 64), (96, 64))):
        tile = sheet.tiles[page]
        # BASEBALL needs all 47 columns of the font, including its spacing.
        art = label(word, max(49, w), h, ink, None, bg)
        paste(tile, x, y+top, [row[:w] for row in art])
        for px, py in (second, third):
            paste(tile, px, py+top, [row[w//2:w] for row in art])


def inventory(sheet):
    tile = sheet.tiles[1]
    paste(tile, 0, 0, label('ITEMS', 128, 40, 15, 1, 6, height=21, gap=3))
    for word, x, y, w in (('USE', 40, 80, 36), ('EQUIP', 0, 104, 36),
                          ('PLACE', 2, 80, 36), ('GIFT', 38, 104, 42),
                          ('NAME', 80, 104, 38)):
        paste(tile, x, y, label(word, w, 20, 1, 15))
    # Join the two widely spaced characters of the Name column heading.
    sheet.strip(0, 1, 80, 104, 38, 20, 2, -99, -154, first=67)


def contacts(sheet):
    # The ten contacts and the mail-order store use separate character
    # sprites in two pages. Leave the number symbols from y=72 intact.
    names = ('YUKIKO MAKIHARA', 'RIKA KAWAI', 'MARI ODA', 'CHITOSE AIZAWA',
             'EMI TACHIBANA', 'SERIKA SHINJO', 'KAZUMI WATARAI',
             'HOTARU IZUMI', 'MASAKI SHIRATORI', 'TAKUO YABE', 'MOEGINO SHOP')
    counts = (5, 4, 4, 5, 3, 4, 5, 5, 4, 4, 6)
    paste(sheet.tiles[2], 0, 0, [bytes(128)] * 128)
    paste(sheet.tiles[3], 0, 0, [bytes(128)] * 72)
    paste(sheet.tiles[3], 0, 72, [bytes(40)] * 24)
    for i, word in enumerate(names):
        page, y = 2 + i//7, i%7 * 18
        paste(sheet.tiles[page], 0, y, label(word, 120, 18, ink=2, edge=13))
        sheet.strip(6+i, page, 0, y, 120, 18, counts[i], 0, 3)


def outfit(sheet):
    # The heading is a single line split at the edge of the source tile.
    heading = label('OUTFIT CHECK', 176, 40, ink=10, edge=15, height=21)
    paste(sheet.tiles[2], 0, 0, [row[:128] for row in heading])
    paste(sheet.tiles[2], 0, 40, [row[128:] for row in heading])
    for i, word in enumerate(('ACCESSORY', 'TOP', 'BOTTOMS', 'SHOES')):
        paste(sheet.tiles[3], 0, 20*i, label(word, 56, 20, ink=2, edge=14))


def system_buttons(data):
    # Unlike the compressed sheets, the system menu stores raw pages.
    # Some labels wrap onto the next row of the texture. Each list below
    # follows the strips in display order, including the extra Room menu.
    layouts = (
        ('SAVE/LOAD', [(0, 0, 40, 120)]),
        ('ITEMS', [(0, 0, 75, 128), (0, 104, 0, 24)]),
        ('REDECORATE', [(1, 0, 0, 128), (1, 0, 30, 40)]),
        ('PROFILES', [(1, 41, 30, 87), (1, 0, 60, 113)]),
        ('OPTIONS', [(1, 0, 90, 120)]),
        ('EVS SETUP', [(2, 0, 0, 120)]),
    )
    pixels = bytearray(v for b in data for v in (b & 15, b >> 4))
    for word, strips in layouts:
        width = sum(strip[-1] for strip in strips)
        art = label(word, width, 29, edge=3, height=18, gap=2)
        for row, line in enumerate(art):
            # Index 6 matches the flat center of the unlettered button caps.
            fill = 6
            start = 0
            for page, x, y, w in strips:
                i = page*16384 + 128*(y+row) + x
                pixels[i:i+w] = bytes(v or fill for v in line[start:start+w])
                start += w
    return bytes(lo | hi << 4 for lo, hi in zip(pixels[::2], pixels[1::2]))


# Addresses in the loaded executable. The small help windows accept ASCII.
COMMANDS = {
    0x601e48: "Founders' Day", 0x601e58: 'Day off', 0x601e68: 'Fall Equinox',
    0x601e78: 'Spring Equinox', 0x601e88: 'Foundation Day', 0x601e98: 'Coming of Age Day',
    0x601ea8: "New Year's Day", 0x601eb0: "Emperor's Birthday", 0x601ec0: 'Labor Thanksgiving',
    0x601ed0: 'Culture Day', 0x601ee0: 'Health & Sports Day', 0x601ef0: "Elders' Day",
    0x601f00: 'Marine Day', 0x601f08: "Children's Day", 0x601f18: 'Holiday',
    0x601f28: 'Constitution Day', 0x601f38: 'Greenery Day',
    0x603338: 'Class trip', 0x603348: 'Exams', 0x603350: 'Club',
    0x603358: 'System', 0x603368: 'Info', 0x603370: 'Relax',
    0x603380: 'PE', 0x603388: 'Art', 0x603390: 'Science', 0x603398: 'Lit',
    0x6033a0: 'Date', 0x6033a8: 'Call', 0x6033b0: 'Hobby', 0x6033b8: 'Rest',
    0x6033c0: 'Sci Prep', 0x6033d0: 'Lit Prep', 0x607908: 'None',
    0x607918: 'Halloween', 0x607928: 'Shrine parade', 0x607938: 'Shrine fair',
    0x607940: 'Class trip', 0x607950: 'Double date', 0x607960: 'Practice match',
    0x607970: 'Club practice', 0x607980: 'Swim meet', 0x607990: 'Sports Day',
    0x607998: 'Fireworks', 0x6079a8: 'Exam results', 0x6079b8: 'Festival prep',
    0x6079c8: 'School festival', 0x6079d0: 'Nationals', 0x6079e0: 'Soccer tournament',
    0x6079f8: 'Baseball Cup', 0x607a08: 'Astronomy awards', 0x607a18: 'Council awards',
    0x607a28: 'Drama awards', 0x607a38: 'Radio awards', 0x607a48: 'Science awards',
    0x607a58: 'Training camp', 0x607a60: 'College / job exams', 0x607a78: 'Career advice',
    0x607a88: 'Final exams', 0x607a98: 'Graduation', 0x607aa0: 'New Year',
    0x607aa8: 'Christmas Eve', 0x607ab8: 'White Day', 0x607ac8: "Valentine's Day",
    0x607ae0: 'New term', 0x607ae8: 'Opening day', 0x607af0: 'My birthday',
    0x604a30: '    Camp', 0x604a40: 'Makeup class', 0x604a50: 'Winter break',
    0x604a60: 'Summer break', 0x604a70: 'Spring break',
}

# DATA5.BIN addresses, including reverse-ordered birthday and zodiac tables.
PROFILE = {
    0x373850: 'Tennis', 0x373860: 'Aikido', 0x373870: 'Track', 0x373878: 'Soccer',
    0x373888: 'Basebl.', 0x373890: 'Astro', 0x373898: 'Council', 0x3738a0: 'Drama',
    0x3738a8: 'Radio', 0x3738b0: 'Science', 0x3738b8: 'No club',
    0x373920: 'Not enough space.\r', 0x373938: 'Checking memory card...\r',
    0x373960: 'Update system data?\r', 0x373980: 'Create system data?\r',
    0x3739a0: 'Creating system data...\r', 0x3739c8: 'Updating system data...\r',
    0x3739f0: 'Card formatted.\r', 0x373a08: 'Format this card?\r',
    0x373a20: 'Formatting card...\r', 0x373a40: 'Load EVS?',
    0x373a60: '\x13\x03Cannot create system data.',
    0x373a88: '\x13\x03Cannot update system data.',
    0x373ab0: 'Copy anyway?', 0x373ad0: 'Save anyway?', 0x373af0: 'Deleted.',
    0x373b00: 'Copied.', 0x373b18: 'Loaded', 0x373b28: 'Loaded.',
    0x373b40: 'Saved game data only.\rKeep playing?',
    0x373b80: 'Saved.\rKeep playing?',
    0x373ba8: 'Delete this save?',
    0x373bc8: '\x13\x03Overwrite\x13\x07 with this copy?',
    0x373bf8: 'Copy here?', 0x373c18: 'Load this save?', 0x373c38: 'Save here?',
    0x373c58: '\x13\x03Overwrite\x13\x07 this save?',
    0x373ca0: 'Copy where?', 0x373cb8: 'Copy which save?',
    0x373cd8: 'Delete which save?', 0x373cf8: 'Load which save?',
    0x373d18: 'Save where?', 0x373d30: 'Checking files...',
    0x373d50: '\x13\x03Format failed.', 0x373d70: '\x13\x03Corrupt data.',
    0x373d90: '\x13\x03Delete failed.', 0x373dc8: '\x13\x03Copy failed.',
    0x373e08: '\x13\x03Load failed.', 0x373e48: '\x13\x03Save failed.',
    0x373da8: 'Deleting...', 0x373de8: 'Copying...', 0x373e28: 'Loading...',
    0x373e68: 'Saving...', 0x373e88: 'Delete a save', 0x373ea0: 'Copy a save',
    0x373eb8: 'Load a save', 0x373ed0: 'Save here',
    0x374120: '  Corrupt save',
    # The game inserts the last two right-hand labels at fixed byte offsets.
    0x374190: '%cDate:   %d/%d/%d', 0x3741b0: '%cName:   %s  %s',
    0x3741c8: '%cNick:   %s', 0x3741d8: '%cBirth:  %d/%d  %s',
    0x3741f8: '%cBlood:  %s', 0x374210: '%cLit Lv   %.2d  HP     :%.3d',
    0x374230: '%cSci Lv   %.2d  Grit   :%.3d',
    0x374250: '%cArt Lv   %.2d         :%.3d',
    0x374270: '%cPE Lv    %.2d         :%.3d', 0x374290: 'Stress',
    0x3742a0: 'Slot 1%s', 0x3742b8: 'Slot 2%s',
    0x3742d0: '\x13\x07[ MEMORY CARD SLOT ', 0x3742e8: '1]', 0x3742f0: '2]',
    0x3742f8: '\x13\x07System data loaded.\r[ MEMORY CARD SLOT ',
    0x3b9a28: 'Name:', 0x3b9a30: 'Nick:', 0x3b9a40: 'Search:',
    0x3b9a50: 'Birth:', 0x3b9a78: 'Blood:', 0x3b9b10: 'Name: %s %s',
    0x3b9b20: 'Nick: %s', 0x3b9b30: 'Birth: %s %s', 0x3b9b40: 'Blood: %s',
    0x3b9b50: 'Blood: %s', 0x3b9bb0: 'Standard', 0x3b9bc0: 'Easy',
}

# The cursor and the live birthday readout advance two bytes per character.
# Keep the month, day, blood type and zodiac cells in full-width CP932.
CELLS = {
    **{0x3738c0+8*i: v for i, v in enumerate(
        'Sag Sco Lib Vir Leo Can Gem Tau Ari Pis Aqu Cap'.split())},
    **{0x3b9468+8*i: v for i, v in enumerate(('AB', 'O', 'B', 'A'))},
    **{0x3b9488+8*i: v for i, v in enumerate(
        'Mar Feb Jan Dec Nov Oct Sep Aug Jul Jun May Apr'.split())},
    **{0x3b94e8+8*i: f'{31-i:2d}' for i in range(31)},
}


def name_labels(data):
    """Show which half of the name is being edited, in EVS row order."""
    if (hashlib.sha256(data[0xc568:0xc838]).hexdigest() !=
            '247830749af3e12333837c442a7abde1bbb1748739ed05bf0023d1864e0f37aa'
            or data[0x77a28:0x77a50] !=
            b'Name:\0\0\0Nick:\0\0\0' + bytes(8) + b'Search:\0' + bytes(8)):
        raise ValueError("Unexpected name entry layout")

    # Use the spare bytes after Nick and Search. Align all three colons.
    # Keep Name while editing the separate nickname on the right.
    for pos, word in ((0x77a28, b'Last:'), (0x77a38, b'First:'), (0x77a48, b'Name:')):
        data[pos:pos+8] = word.rjust(6) + b'\0\0'

    # Both labels are plain strings. Pass them directly to the printer
    # instead of formatting them on the stack. This frees enough room to
    # select the label without moving either name buffer or its cursor.
    data[0xc7d0:0xc7f0] = data[0xc7c4:0xc7e4]  # same two name draws
    struct.pack_into('<11I', data, 0xc7a4,
                     0x92220060, 0x2442fffd,  # field 3/4/5 -> index 0/1/2
                     0x2c430003, 0x0003100a,  # use Last during the fade-in
                     0x00021100, 0x00a23021, 0x24c67a28,  # 0x177a28 + 16*index
                     0x24040030, 0x2407ffff, 0x0c04314c, 0x24050014)  # x=48, y=20
    struct.pack_into('<3I', data, 0xc7f0, 0x3c060017, 0x24040179, 0x24c67a30)  # Nick


def birthday_layout(data):
    """Align the setup overlay's text, selectable areas and cursor sprites."""
    routines = data[0xc170:0xc2b0] + data[0xc990:0xcc38] + data[0xefd8:0xf5b0]
    if (hashlib.sha256(routines).hexdigest() !=
            '7bb88d8d54d5fced50db43788f20f33964beca47020060a3e71b6983a1dba159'
            or data[0x77a60:0x77a68] != b'%s%s\0\0\0\0'):
        raise ValueError("Unexpected birthday selection layout")

    # Month names always occupy three cells. Blood types lost the 型
    # suffix, leaving one letter for A/B/O and two for AB.
    data[0xf0d0] = 3
    struct.pack_into('<I', data, 0xf294, 0x24100002)  # s0 = 2 for AB
    data[0xf268] = 1

    # Right-align the day in two cells. Inset by half a 23-pixel cell
    # in the old three-cell column for text, hit area and both outlines.
    data[0xf3d8] = 2
    data[0xf40c] = 1
    for pos in (0xf3f8, 0xf450, 0xf4cc, 0xf524):
        data[pos] = 56 + 11

    # The birthday sprite bank has a solid tile at width 1. Reuse the
    # keyboard's one-cell outline there. Compute the pulse in v0 so t0
    # can hold (width < 2). Keep the keyboard and wider frames intact.
    struct.pack_into('<4I', data, 0xc1dc, 0x000310c0, 0x2e480002, 0x24443fff, 0x28430000)
    struct.pack_into('<I', data, 0xc200, 0x11000002)  # beqz t0, 0xc20c

    # The live readout advances in 24-pixel cells. Separate month and
    # day by a full-width space and drop the indent for short Japanese
    # zodiac names now that all twelve abbreviations are three letters.
    data[0x77a60:0x77a68] = b'%s\x81@%s\0\0'
    struct.pack_into('<I', data, 0xca78, 0x1000000b)

    # Draw three background cells for month and sign, two for day and
    # blood. Count down in s1 and skip both shorter fields on pass 3.
    struct.pack_into('<2I', data, 0xcb54, 0x24110002, 0x0000802d)
    struct.pack_into('<3I', data, 0xcb64, 0, 0x2631ffff, 0)
    struct.pack_into('<5I', data, 0xcb94, 0x06200009, 0x260200f0, 0x44826000,
                     0x0240202d, 0x46806320)
    struct.pack_into('<4I', data, 0xcbe8, 0x0620000b, 0x44906000, 0x0240202d, 0x46806320)
    # s0 includes the blood field's x origin (515). Advance to the
    # next column by adding 24 - 515 in the branch delay slot.
    struct.pack_into('<3I', data, 0xcc0c, 0, 0x1000ffd3, 0x2610fe15)


def string(data, text, wide=False):
    old = data.split(b'\0', 1)[0]
    size = (len(old)+8) & ~7
    new = (''.join('　' if c == ' ' else chr(ord(c)+0xfee0) for c in text).encode('cp932')
           if wide else text.encode('ascii'))
    if old.startswith(b'\x13\xa7'):
        new = old[:2] + new
    tokens = rb'%[.0-9]*[csd]|\r|\x13.'
    if (not old or len(new) >= size or len(data) < size or any(data[len(old):size])
            or re.findall(tokens, old) != re.findall(tokens, new)):
        raise ValueError(f"Invalid menu string {text!r}")
    return new.ljust(size, b'\0')


SECTOR = 2048
DATA4 = 1495407*SECTOR
BIAS = 0x1d7f00
RESIDENT = ((0x39a100, HUD, status), (0x3a10e0, PLAN, plan), (0x42a0f0, DAYS, weekdays),
            (0x4b96a0, CLUB, posters), (0x4c0f10, ITEMS, inventory),
            (0x4d5c60, PHONE, contacts), (0x5fa990, EVS_CARD, evs_card))


# Each schedule row has 21 bytes including the terminator. Regroup
# the ASCII strings in their two original banks to fit full names.
HOLIDAYS = (0x601e48, 0x601f48)
SCHEDULE = (0x607908, 0x607b00)


def calendar_names(iso, elf):
    result = {}

    def verify(address, size, digest):
        iso.seek(elf+address-BIAS)
        data = iso.read(size)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected calendar data at {address:x}")
        return data

    for (start, end), table, step, count, bank_hash, table_hash in (
            (HOLIDAYS, 0x413814, 4, 17,
             '36a72f51203c382be658289d0714c101fb07fcb47aeee4f23e1b9696c5c30ab1',
             '7b35d2da7162b1579940ec9550f5c1151c066ca6b8968d6c8a6835d8eadc8597'),
            (SCHEDULE, 0x4db3ec, 8, 44,
             '9818d687a8b58c2cbe976d4f6204ae9027de74435eb9b77b70ebac1a16710661',
             '45a26548979085100bb68e65656de239e68fd0cf59435965ee2aa5c8570ac779')):
        verify(start, end-start, bank_hash)
        raw = verify(table, step*(count-1)+4, table_hash)
        keys = [struct.unpack_from('<I', raw, i*step)[0] for i in range(count)]
        if set(keys) != {p for p in COMMANDS if start <= p < end}:
            raise ValueError("Calendar table does not match its names")
        bank = bytearray()
        locations = {}
        for p in sorted(set(keys)):
            word = COMMANDS[p].encode('ascii')
            if not 1 <= len(word) <= 19 or b'\0' in word:
                raise ValueError(f"Invalid calendar label at {p:x}")
            if p == 0x607a18:
                # Leave the Council awards string at its original address.
                if len(bank) > p - start:
                    raise ValueError("Calendar names overlap Council awards")
                bank.extend(bytes(p-start-len(bank)))
            locations[p] = start+len(bank)
            bank.extend(word + bytes(step//2 - len(word) % (step//2)))
        if len(bank) > end-start:
            raise ValueError(f"Calendar labels need {len(bank)} of {end-start} bytes")
        result[elf+start-BIAS] = bank.ljust(end-start, b'\0')
        for i, p in enumerate(keys):
            result[elf+table-BIAS+i*step] = struct.pack('<I', locations[p])
    return result


def event_labels(iso, elf):
    # Both rows append a suffix to the given name. Share the original
    # 24 bytes between them, keeping each string eight-byte aligned.
    labels = elf + 0x607b00 - BIAS
    table = elf + 0x4db3d8 - BIAS
    iso.seek(labels)
    if iso.read(24) != ('誕生日'.encode('cp932').ljust(8, b'\0') +
                       'とデート'.encode('cp932').ljust(16, b'\0')):
        raise ValueError("Unexpected calendar labels")
    iso.seek(table)
    if iso.read(16) != bytes.fromhex('01015b00 087b6000 02013801 007b6000'):
        raise ValueError("Unexpected calendar pointers")
    return {labels: b"'s birthday".ljust(16, b'\0') + b' (date)\0',
            table+4: struct.pack('<I', 0x607b10)}


def activity_labels(iso, elf):
    # The box above a highlighted icon used floor(bytes / 2) * 24.
    # Count 12 pixels per byte so the last half-width letter fits too.
    # The game's scale, opening animation and border stay the same.
    patches = {}
    for pc, old, new in ((0x25a084, 0x00138042, 0x00138000),   # srl s0,s3,1 -> sll s0,s3,0
                         (0x25a0f8, 0x3c0141c0, 0x3c014140)):  # 24.0 -> 12.0
        offset = elf + pc - 0x1d7ec0
        iso.seek(offset)
        if iso.read(4) != struct.pack('<I', old):
            raise ValueError(f"Unexpected activity label instruction at {pc:x}")
        patches[offset] = struct.pack('<I', new)
    return patches


def break_label(raw):
    # This banner has a 16-byte stack buffer. Its colour prefix takes
    # three bytes and the terminator takes one. A 14-letter label such
    # as "Makeup classes" would overwrite the saved register after it.
    if (hashlib.sha256(raw).hexdigest() !=
            '790d7f73b2f237e10add6c660b543f4cf2e4fb6c5a6a7ad937b3e7d77629ea24'
            or any(len(COMMANDS[i].encode('ascii')) > 12
                   for i in range(0x604a30, 0x604a80, 16))):
        raise ValueError("Unexpected school break banner")
    # Reveal three English letters on each original animation step.
    # Fold y - 13 + 3 into y - 10 and centre a 12-letter label at x-75.
    result = bytearray(raw)
    struct.pack_into('<I', result, 0, 0x3c014120)
    struct.pack_into('<3I', result, 24, 0x86480076, 0x00081840, 0x3c014296)
    struct.pack_into('<2I', result, 48, 0x01034021, 0)
    return bytes(result)


def running_date(iso, elf):
    # The running date is built separately from sprite 49. Its byte codes
    # are sprite IDs + 0x30, except 0x20 (space).
    patches = {}
    for pc, old, new in ((0x27b580, 0x60, 0x20), (0x27b5dc, 0x63, 0x60)):
        offset = elf + pc - 0x1d7ec0
        iso.seek(offset)
        if iso.read(4) != struct.pack('<I', 0x24020000 | old):
            raise ValueError(f"Unexpected date instruction at {pc:x}")
        patches[offset] = bytes([new])
    # Both weekend initials are S. Use the HUD's blue palette on Saturday
    # and the game's normal day-off flag (red or white) on every other day.
    # Reuse s4 for the trailing space and keep the date pointer in s2.
    offset = elf + 0x27b614 - 0x1d7ec0
    iso.seek(offset)
    if iso.read(60) != struct.pack(
            '<15I', 0x24020062, 0xa222007f, 0x24630024, 0x8e22005c, 0xa223007e,
            0x0c08bbea, 0x84440000, 0x8e23005c, 0x24420062, 0xa2220081,
            0x0c08c34a, 0x94640000, 0x10000041, 0xa22200c1, 0):
        raise ValueError("Unexpected running date formatter")
    patches[offset] = struct.pack(
        '<15I',
        0x24130006,  # li s3,6 (Saturday)
        0xa234007f,  # sb s4,0x7f(s1)
        0x24630024,  # addiu v1,v1,0x24
        0x8e32005c,  # lw s2,0x5c(s1)
        0xa223007e,  # sb v1,0x7e(s1)
        0x0c08bbea,  # jal 0x22efa8 (weekday)
        0x86440000,  # lh a0,0(s2)
        0x24430062,  # addiu v1,v0,0x62
        0xa2230081,  # sb v1,0x81(s1)
        0x10530003,  # beq v0,s3,0x27b648
        0x24020002,  # li v0,2 (blue)
        0x0c08c34a,  # jal 0x230d28 (day off)
        0x96440000,  # lhu a0,0(s2)
        0x10000040,  # b 0x27b74c
        0xa22200c1)  # sb v0,0xc1(s1)
    return patches


def replacements(iso, elf, data5, setup, checksum):
    patches = {}
    offset = elf + 0x27e7ac - 0x1d7ec0
    iso.seek(offset)
    patches[offset] = break_label(iso.read(80))
    patches.update(event_labels(iso, elf))
    patches.update(activity_labels(iso, elf))
    patches.update(running_date(iso, elf))
    patches.update(calendar_names(iso, elf))
    for address, text in COMMANDS.items():
        if any(lo <= address < hi for lo, hi in (HOLIDAYS, SCHEDULE)):
            continue
        offset = elf + address - BIAS
        iso.seek(offset)
        patches[offset] = string(iso.read(40), text)
    offset = elf + 0x4b15d0 - BIAS
    iso.seek(offset)
    patches[offset] = system_buttons(iso.read(3*8192))
    for address, bounds, draw in RESIDENT:
        offset = elf + address - BIAS
        iso.seek(offset)
        block = bytearray(iso.read(max(end for start, end in bounds.values())))
        sheet = Sheet(block, 0, bounds)
        draw(sheet)
        sheet.save()
        patches[offset] = block

    sources = {
        data5+4018*SECTOR: '5e3028a694f72121a724fa06c8e5d2ca0174bf7b7f0f39dadbf623c7e7553dfc',
        DATA4+6299*SECTOR: '90fa527a5a2ab6a647540fb13396fbe6de29b5038810c3c9cdd0969a9d49b529',
        DATA4+11600*SECTOR: 'e8fb85861b717d5d306fe7e031a6dfd186d24f5921b2b0420ac004f5031d4e24',
    }
    for offset, size, layouts in (
            (setup[0], 414, ((0x2ca50, FILES, files),)),
            (data5+4892*SECTOR, 260, ((0x26a80, TITLE, title),
                                      (0x37470, ALT_KEYS, lambda s: keys(s, False)))),
            (data5+4018*SECTOR, 417, ((0x22a0, {1: (0x3970, 0x423e)}, placement),)),
            (DATA4+6299*SECTOR, 6, ((0, ZODIAC, zodiac),)),
            (DATA4+11600*SECTOR, 23, ((0, FORTUNE, fortune),)),
            (DATA4+11848*SECTOR, 5, ((0, KEYS, lambda s: keys(s, True)),))):
        iso.seek(offset)
        data = bytearray(setup[1] if offset == setup[0] else iso.read(size*SECTOR))
        if len(data) != size*SECTOR or checksum(data[:-4]) != data[-4:]:
            raise ValueError(f"Invalid menu overlay at {offset}")
        if offset in sources and hashlib.sha256(data).hexdigest() != sources[offset]:
            raise ValueError(f"Unexpected source for menu at {offset}")
        if offset == setup[0]:
            file_layout(data)
            birthday_layout(data)
            for address, text in (PROFILE | CELLS).items():
                i = data5 + address - offset
                value = string(data[i:i+80], text, address in CELLS)
                data[i:i+len(value)] = value
            name_labels(data)
        for base, bounds, draw in layouts:
            sheet = Sheet(data, base, bounds)
            draw(sheet)
            sheet.save()
        data[-4:] = checksum(data[:-4])
        patches[offset] = data
    return patches
