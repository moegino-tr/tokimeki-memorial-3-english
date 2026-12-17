"""The relationship list and school profiles opened from System.

The game decides which facts the player knows. There are three possible
two-line notes per person, separate from the unlockable gallery bios.
"""
import hashlib
import struct

import lexicon
import menu


NOTES = (
    ('Shy and reserved.', 'Gets tongue-tied around boys.'),
    ('Loves tinkering with gadgets', 'and trying odd experiments.'),
    ('Mom acts. Dad directs films.', 'Proudest girl in school?'),
    ('Loves to talk. Can set up', 'a joke or land it herself.'),
    ('Loves Japanese traditions.', 'Her family brews sake.'),
    ('Naps on the roof every day.', 'When does she study?'),
    ('Juggles part-time jobs, so', "she can't go far for fun."),
    ('Looks quiet. A star athlete', 'with top grades, too.'),
    ('Handsome and great at sports.', 'Popular with the girls.'),
    ("A well-off doctor's son.", 'Loves photography.'),

    ('Loves cute things, romance', 'and places with animals.'),
    ('Loves robot anime', 'and video games.'),
    ('Likes beautiful places.', "Can't stand poor taste."),
    ('Tries every new trend.', "Doesn't miss a single one."),
    ('Knows calligraphy, flower', 'arranging and martial arts.'),
    ('Likes quiet spots with', 'wildlife and greenery.'),
    ('Loves a lively festival', 'or a good bargain.'),
    ('Not a fan of crowds?', 'Likes peace and quiet.'),
    ('Utterly sure of himself.', 'A little vain, maybe.'),
    ('Odd talents include', '"instant focus."'),

    ('Not much of an athlete,', 'but loves watching sports.'),
    ('For some reason she avoids', 'places with animals...'),
    ('Knows all about art.', 'Everyday life, less so.'),
    ('Struggles at school,', 'except in English.'),
    ('Calm. Rarely gets angry.', "Some say she's a bit ditzy."),
    ('A gifted athlete,', 'but in no school clubs.'),
    ('Works all over town. Where', 'will you see her next?'),
    ('Plays piano for fun. I hear', 'she writes her own music.'),
    ('Girls adore him. Has few', 'friends among the guys.'),
    ('Easy to talk to.', 'Popular with the girls.'),
)
SIGNS = ('Virgo', 'Taurus', 'Leo', 'Gemini', 'Aqu.', 'Aries', 'Sag.',
         'Libra', 'Cap.', 'Scorpio')
CLUBS = ('None', 'Science', 'Radio', 'Drama', 'Council', 'Astro',
         'Baseball', 'Soccer', 'Track', 'Aikido', 'Tennis')

SHEET = 0x4dc970
BOUNDS = {1: (0x2960, 0x3693), 2: (0x36a0, 0x4517)}
DATA, END = 0x4f6000, 0x4f6b40
WORDS, TABLE = 0x4f6198, 0x4f69d8
DETAILS = WORDS
NAMES, LAST = 0x607ec0, 0x6080d8
BLACK = b'\x14\x13\xd7\x80'
BLUE = b'\x14\x13\xc7\x80'


def chart_layout(iso, elf):
    # The hand at the end of the left row obscures the next surname.
    # Bring the hand back eight pixels within the highlight. For the
    # names only, x | 40 keeps 40 on the left and moves 326 to 366.
    # LH and SRA 1 give the same signed half-height y in one less step.
    cursor = elf + 0x29c0ac - 0x1d7ec0
    draw = elf + 0x29de18 - 0x1d7ec0
    iso.seek(cursor)
    if iso.read(4) != struct.pack('<I', 0x24070118):
        raise ValueError("Unexpected Heart Chart hand")
    iso.seek(draw)
    if iso.read(20) != bytes.fromhex('0200a696 0000a586 00340600 14fb0b0c 43340600'):
        raise ValueError("Unexpected Heart Chart name position")
    return {cursor: struct.pack('<I', 0x24070110),
            draw: struct.pack('<5I', 0x86a60002, 0x86a50000, 0x34a50028,
                              0x0c0bfb14, 0x00063043)}


def date_stamps(tile):
    # Each bond and each note has its own "as of" date in smaller type.
    # Sprites 18..22 are the year, month, day, suffix and leading dots.
    # Enclose the date in parentheses. Keep all ten digit cells intact.
    for x, y, mark in ((104, 64, '/'), (112, 64, '/'), (112, 32, ')'),
                       (120, 32, ' '), (120, 64, '(')):
        menu.paste(tile, x, y+12, menu.label(mark, 8, 20, ink=2, edge=12, height=17))


def headings(sheet):
    first, second = sheet.tiles[1], sheet.tiles[2]
    # Keep the beveled caps at both ends of the blue and pink keys.
    for y, word in ((0, 'LIKE'), (32, 'DISLIKE')):
        menu.paste(first, 12, y+6, menu.label(word, 62, 20, background=6))
    menu.paste(first, 0, 96, menu.label('PROFILE', 120, 32, height=20))
    menu.paste(first, 0, 64, menu.label('HEART', 72, 32, height=20))
    menu.paste(second, 0, 64, menu.label('CHART', 84, 32, height=20))
    date_stamps(first)
    menu.paste(second, 86, 75, menu.label('BOMB', 42, 21, ink=1, edge=12))
    # The retail day and "as of" suffix occupy adjacent cells. Keep the
    # numeric year, month and day where the game draws them.
    menu.paste(second, 0, 0, menu.label('/', 24, 32, height=20))
    menu.paste(second, 24, 0, menu.label('/', 24, 32, height=20))
    menu.paste(second, 48, 0, [bytes(48)]*32)
    for index, start in ((0, 74), (1, 72)):
        sheet.strip(index, 1, 0, 96, 120, 32, 6, -242, -142, first=start, last=False)
        # Only this 34-pixel section separates the name from the phone
        # number. Give Masaki Shiratori room for his full name.
        p = sheet.base + sheet.word(sheet.base+20+4*index) + 70*16
        if struct.unpack_from('<6h', sheet.data, p) != (16, 72, 4, 34, -91, -109):
            raise ValueError("Unexpected profile divider")
        struct.pack_into('<h', sheet.data, p+8, -49)
    # The overview has only four pieces. Crop the blank margins.
    sheet.strip(3, 1, 4, 64, 64, 32, 2, -266, -142, first=80, last=False)
    sheet.strip(3, 2, 10, 64, 64, 32, 2, -198, -142, first=82)
    sheet.strip(2, 2, 0, 64, 84, 32, 2, -192, -142, first=80, last=False)
    sheet.strip(2, 1, 0, 64, 72, 32, 5, -270, -142, first=82)


# Change only the detail card's name table and the x coordinates of its
# variable fields. Both branches of the name and sign lookups matter,
# including the unknown-birthday path and the original one-kanji Scorpio.
FIELDS = {
    0x29c888: (0x24020058, 74), 0x29c898: (0x24020058, 74),
    0x29c8d8: (0x8c4260e0, DETAILS & 0xffff),
    0x29c8a4: (0x24040044, 154), 0x29c98c: (0x24020072, 191),
    0x29ca5c: (0x24020044, 65), 0x29ca88: (0x2402005b, 65),
    0x29cab4: (0x2403005b, 65),
    0x29cac8: (0x240300b7, 208), 0x29cafc: (0x240200a0, 201),
    0x29cb2c: (0x240200a0, 134), 0x29cb80: (0x24020089, 134),
}


# Both exam displays receive a 28-byte row. Its first field is the
# classmate ID. The name at +12 is also used by the game, so leave the
# row and its sort keys intact. Only change the copy for display.
# For 1..10, take the full name from the profile, dropping the color
# commands and left margin. For the player, try the given name first,
# then a space and the family name. Match each pair against the same
# character table used for English choices. If any letter is Japanese,
# display the original name exactly as entered, in its original order.
BOARD = 0x4f6920
COPY = 0x0c000000 | (BOARD >> 2)
NAMES_ON_BOARD = (
    0x94a2fff4,  # 4f6920  lhu v0,-12(a1)
    0x1040000b,  # 4f6924  beqz v0,4f6954
    0x00024080,  # 4f6928  sll t0,v0,0x2
    0x3c09004f,  # 4f692c  lui t1,0x4f
    0x01284821,  # 4f6930  addu t1,t1,t0
    0x8d256198,  # 4f6934  lw a1,24984(t1)
    0x24080020,  # 4f6938  li t0,32
    0x24a50004,  # 4f693c  addiu a1,a1,4
    0x90a90000,  # 4f6940  lbu t1,0(a1)
    0x1109fffe,  # 4f6944  beq t0,t1,4f6940
    0x24a50001,  # 4f6948  addiu a1,a1,1
    0x080abcdb,  # 4f694c  j 2af36c
    0x24a5ffff,  # 4f6950  addiu a1,a1,-1
    0x00801025,  # 4f6954  move v0,a0
    0x3c030093,  # 4f6958  lui v1,0x93
    0x246322bf,  # 4f695c  addiu v1,v1,8895
    0x246dfff9,  # 4f6960  addiu t5,v1,-7
    0x3c0e001d,  # 4f6964  lui t6,0x1d
    0x906c0000,  # 4f6968  lbu t4,0(v1)
    0x11800012,  # 4f696c  beqz t4,4f69b8
    0x906b0001,  # 4f6970  lbu t3,1(v1)
    0x000b5a00,  # 4f6974  sll t3,t3,0x8
    0x018b6025,  # 4f6978  or t4,t4,t3
    0x25c97800,  # 4f697c  addiu t1,t6,30720
    0x240a0020,  # 4f6980  li t2,32
    0x95280000,  # 4f6984  lhu t0,0(t1)
    0x110c0007,  # 4f6988  beq t0,t4,4f69a8
    0x25290002,  # 4f698c  addiu t1,t1,2
    0x254a0001,  # 4f6990  addiu t2,t2,1
    0x2948007b,  # 4f6994  slti t0,t2,123
    0x1500fffa,  # 4f6998  bnez t0,4f6984
    0x00000000,  # 4f699c  nop
    0x080abcdb,  # 4f69a0  j 2af36c
    0x00000000,  # 4f69a4  nop
    0x24630002,  # 4f69a8  addiu v1,v1,2
    0xa04a0000,  # 4f69ac  sb t2,0(v0)
    0x1000ffed,  # 4f69b0  b 4f6968
    0x24420001,  # 4f69b4  addiu v0,v0,1
    0x11a00004,  # 4f69b8  beqz t5,4f69cc
    0x240a0020,  # 4f69bc  li t2,32
    0x01a01825,  # 4f69c0  move v1,t5
    0x1000fff9,  # 4f69c4  b 4f69ac
    0x00006825,  # 4f69c8  move t5,zero
    0xa0400000,  # 4f69cc  sb zero,0(v0)
    0x03e00008,  # 4f69d0  jr ra
    0x00801025,  # 4f69d4  move v0,a0
)

# The results column has 150 pixels. Use the full-screen clip and a
# nine-pixel advance (up to 16 letters), then restore the original scale.
# Write the original 300.0 score position directly to make room for the
# restore. The makeup sheet has two much wider columns.
BOARD_EDITS = {
    0x2a0fa8: (0x0c0abcdb, COPY), 0x2a13a4: (0x0c0abcdb, COPY),
    0x2a13ac: (0x3c013f80, 0x3c013f40), 0x2a13cc: (0x0c0bfb50, 0x0c0bfbb0),
    0x2a13f8: (0x3c014396, 0x3c024396), 0x2a13fc: (0x44810000, 0xae220000),
    0x2a1400: (0x00000000, 0x3c090090), 0x2a1404: (0xe6200000, 0x3c0a3f80),
    0x2a141c: (0x00000000, 0xad2a705c),
}


def record(text, color=BLACK):
    if not text.isascii() or not text.isprintable():
        raise ValueError(f'Invalid profile line {text!r}')
    return color + text.encode('ascii') + b'\0'


def notes():
    """Use surnames on the list and full names in the wider detail view."""
    pool = bytearray(44)
    struct.pack_into('<I', pool, 0, 0x607f60)

    def append(line, color):
        p = WORDS + len(pool)
        pool.extend(record(line, color))
        return p

    for i, (given, family) in enumerate(zip(lexicon.GIVEN, lexicon.FAMILY), 1):
        full = f'{given} {family}'
        if len(full) > 16 or len(family) > 10:
            raise ValueError(f'Name too long: {full}')
        struct.pack_into('<I', pool, 4*i, append(full.center(16).rstrip(), BLACK))
    pointers = bytearray()
    for pair in NOTES:
        if len(pair) != 2 or max(map(len, pair)) > 29:
            raise ValueError(f'Check note layout: {pair}')
        for line in pair:
            pointers.extend(struct.pack('<I', append(line, BLUE)))
    if len(pointers) != 240 or len(pool) > BOARD-WORDS:
        raise ValueError(f'Profile notes need {len(pool)}/{BOARD-WORDS} bytes')
    if (lexicon.ADDRESS+lexicon.WIDE != 0x1d7800 or WORDS != 0x4f6198
            or BOARD+4*len(NAMES_ON_BOARD) != TABLE):
        raise ValueError('Exam display lookup layout changed')
    pool = pool.ljust(BOARD-WORDS, b'\0')
    pool.extend(struct.pack(f'<{len(NAMES_ON_BOARD)}I', *NAMES_ON_BOARD))
    return pool, pointers


def replacements(iso, elf):
    patches = {}

    def source(start, end, expected):
        offset = elf + start - menu.BIAS
        iso.seek(offset)
        data = bytearray(iso.read(end-start))
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f'Unexpected profiles at {start:x}')
        patches[offset] = data
        return data

    art = source(SHEET, SHEET+0x4517, '5ffa691fc38d017cad0c4919b6d1eaf8e544151784999dd59adbce8741ed1065')
    sheet = menu.Sheet(art, 0, BOUNDS)
    headings(sheet)
    sheet.save()
    patches.update(chart_layout(iso, elf))
    data = source(DATA, END, 'b0bdc22bc8962e1db00ebf819af36b618618f88c4e6ac4699086b501191cf228')
    names = source(NAMES, LAST, '3bda8be50379fe2cd96f41862f037a558e8476bf0737635099dce9e6dcdf70a3')
    for pc, (old, new) in BOARD_EDITS.items():
        offset = elf + pc - 0x1d7ec0
        iso.seek(offset)
        if iso.read(4) != struct.pack('<I', old):
            raise ValueError(f'Unexpected exam display at {pc:x}')
        patches[offset] = struct.pack('<I', new)
    for pc, (old, value) in FIELDS.items():
        offset = elf + pc - 0x1d7ec0
        iso.seek(offset)
        if iso.read(4) != struct.pack('<I', old):
            raise ValueError(f'Unexpected profile field at {pc:x}')
        patches[offset] = struct.pack('<H', value)
    for start, size, text in (
            (0x00, 16, 'Phone:'), (0x10, 16, 'Bond:'),
            (0x20, 24, 'Ht:       cm'), (0x38, 8, 'B:'),
            (0x40, 8, 'W:'), (0x48, 8, 'H:'), (0x50, 16, 'Notes'),
            (0x60, 24, 'Birthday  /'), (0x78, 16, 'Type'),
            (0x88, 8, 'Cl'), (0x90, 8, 'ub'), (0x98, 8, ':'),
            (0xa0, 8, ''), (0xa8, 8, ''), (0xb0, 16, 'Rival')):
        value = record(text, data[start:start+4])
        if len(value) > size:
            raise ValueError(f'Long profile caption: {text}')
        data[start:start+size] = value.ljust(size, b'\0')
    # The month, slash and day are separate objects. The slash is the
    # last character of the birthday caption. Keep it between the digits.
    for i, x in ((7, 61), (8, 149), (9, 65), (10, 87), (11, 109)):
        struct.pack_into('<H', data, 0xad0+8*i, x)
    for i, family in enumerate(lexicon.FAMILY):
        offset = (9-i)*16
        names[offset:offset+16] = record(family).ljust(16, b'\0')
    for start, stop, table, words in (
            (0x607f68, 0x608000, 0x114, SIGNS),
            (0x608000, 0x608028, 0x140, ('A', 'B', 'AB', 'O')),
            (0x608028, 0x6080d8, 0x150, CLUBS)):
        pool = bytearray()
        for i, word in enumerate(words):
            struct.pack_into('<I', data, table+4*i, start+len(pool))
            pool.extend(record(word, BLUE))
        if len(pool) > stop-start:
            raise ValueError('Profile lookup overflow')
        names[start-NAMES:stop-NAMES] = pool.ljust(stop-start, b'\0')
    data[WORDS-DATA:TABLE-DATA], data[TABLE-DATA+8:0xad0] = notes()
    return patches
