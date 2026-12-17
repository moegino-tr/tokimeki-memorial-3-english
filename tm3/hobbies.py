"""Hobby notebook in DATA5 overlay 483. All offsets here are overlay-relative."""
import hashlib
import struct

import dialogue
import gameweb
import inventory
import lexicon
import menu

BASE = 0x100000
FIRST, LAST = 0x28d68, 0x29b50
CATEGORIES = ('Gardening', 'Fishing', 'Sewing', 'Books', 'Art', 'Cooking',
              'Games', 'Digging', 'Walks', 'Models', 'Pets', 'Music', 'Web')
# Unlike the inventory table, the art lesson puts Tachibana before Shinjo.
SUBJECTS = ('Makihara', 'Kawai', 'Oda', 'Aizawa', 'Tachibana', 'Shinjo', 'Watarai', 'Izumi')
CD_ORDER = ('Classical', 'Jazz', 'Rock', 'Idol', 'Anime/game')
ACTIONS = (
    ('Get a gardening guide', 'Buy gardening tools', 'Grow roses', 'Grow mums',
     'Grow tulips', 'Grow a cactus', 'Grow aloe', 'Grow azaleas', 'Grow camellias',
     'Grow coffee', 'Grow orchids', 'Grow a mandrake'),
    ('Get a fishing guide', 'Buy fishing gear', 'Fish in the sea', 'Fish in the river'),
    ('Get a sewing guide', 'Buy a sewing kit', 'Sew a dust cloth', 'Make a felt wallet',
     'Sew a pillowcase', 'Get a fashion magazine', 'Knit gloves', 'Knit a scarf',
     'Knit a sweater'),
    # Writing uses a different order from the shop and reading lists.
    (*(f'{verb} {book}' for verb in ('Buy', 'Read')
       for book in ('a romance', 'a mystery', 'poetry', 'a fairy tale')),
     'Write poetry', 'Write a fairy tale', 'Write a mystery', 'Write a romance'),
    ('Get an art guide', 'Buy art supplies', 'Draw Shiratori', 'Draw Yabe',
     'Draw the harbor', 'Draw the mountains', 'Make a sculpture',
     'Ink: Blue Sky, White Clouds', 'Ink: Happy New Year',
     *(f'Draw {name}' for name in SUBJECTS)),
    ('Get a cookbook', 'Get a dessert guide', 'Bake cookies', 'Bake a cake',
     'Make ice cream', 'Make potato chips', 'Pack a bento with love',
     'Study tea blending', 'Blend my own tea', 'Study coffee brewing',
     'Brew my own coffee', 'Make the ultimate bento', 'Make the ultimate ice cream'),
    ('Get a game catalog', 'Buy a strategy guide',
     *(f'{verb} {game}' for game in ('shooter', 'fighting game', 'dating sim',
                                     'strategy game', 'epic RPG')
       for verb in (('Buy an' if game == 'epic RPG' else 'Buy a'), 'Beat the', 'Master the'))),
    ('Get a shovel', 'Dig for relics'),
    ('Explore the Hills', 'Explore Town'),
    ('Get a model guide',
     *(f'{verb} {model}{suffix}' for model in inventory.MODELS
       for verb, suffix in (('Buy', ' kit'), ('Build', ''))),
     'Assemble Great Heartbreak Bot'),
    ('Buy a birdcage', 'Buy a budgie', 'Buy toys', 'Pamper my bird', 'Buy a mate'),
    ('Get a CD catalog',
     *(f'{verb} {genre} Set {level}' for level in (1, 2, 3)
       for verb in ('Buy', 'Listen to') for genre in CD_ORDER)),
    ('Surf the web',),
)


def notebook(data):
    """Change only the text pool and its references. Keep IDs and conditions."""
    if (hashlib.sha256(data[0x24280:0x24990]).hexdigest() !=
            'a064a9d5d0302972155b023705181d586dd6fa7a5db7cb571c9d80b132ead81d' or
            hashlib.sha256(data[FIRST:LAST]).hexdigest() !=
            '89662ebbd8a3cbbab7ebae6c0d1c98868f1093da9d519fd039b01222caa40ece'):
        raise ValueError("Unexpected hobby table")
    pool = bytearray()

    def label(p, text):
        old, = struct.unpack_from('<I', data, p)
        if not FIRST <= old-BASE < LAST or not 0 < len(text) <= 32 or '\0' in text:
            raise ValueError(f"Invalid hobby label at {p:#x}: {text!r}")
        struct.pack_into('<I', data, p, BASE+FIRST+len(pool))
        pool.extend(text.encode('ascii') + b'\0')

    index = 0
    for category, group in enumerate(ACTIONS):
        label(0x24280+4*category, CATEGORIES[category])
        for text in group:
            p = 0x242c0 + 12*index
            if struct.unpack_from('<HH', data, p) != (index+1, category):
                raise ValueError(f"Wrong hobby action {index+1}")
            label(p+4, text)
            index += 1
    if index != 145 or len(ACTIONS) != len(CATEGORIES) or len(pool) > LAST-FIRST:
        raise ValueError(f"Hobby table needs {len(pool)}/{LAST-FIRST} bytes")
    data[FIRST:LAST] = pool.ljust(LAST-FIRST, b'\0')


# Two paths announce changes on the centered message strip. The game
# inserts the item, place, page or conversation topic between fragments.
NOTICES = {
    p+delta: (n, text) for delta in (0, 0x260) for p, n, text in (
        (0x29c91, 14, ' found!'), (0x29cc3, 12, ' used.'),
        (0x29cf6, 12, 'Spot: '), (0x29d05, 14, ' found!'),
        (0x29d3a, 2, '['), (0x29d3f, 22, '] new site!'),
        (0x29d7c, 6, '+  '), (0x29d85, 16, ' (topic)'),
    )
}

# All offsets are in the decompressed overlay, outside the selected
# activity and unlock records. Preserve every command and byte count.
LINES = {
    0x2a0c6: (18, ': I grew roses.'),
    0x2a13e: (18, ': I grew mums.'),
    0x2a1b6: (26, ': I grew tulips.'),
    0x2a236: (22, ': I grew a cactus.'),
    0x2a2b6: (20, ': I grew aloe.'),
    0x2a32e: (20, ': I grew azaleas.'),
    0x2a3a6: (20, ': I grew camellias.'),
    0x2a41e: (22, ': I grew coffee.'),
    0x2a4de: (18, ': I grew orchids.'),
    0x2a56e: (26, ': I grew a mandrake.'),
    0x2a636: (20, ': Not a bite.'),
    0x2a6ae: (16, ': Got a bream!'),
    0x2a726: (18, ': Got a marlin!'),
    0x2a7be: (24, ': A leaky kettle...'),
    0x2a83e: (16, ': A shark?!'),
    0x2a90e: (24, ': A coelacanth?!'),
    0x2a96e: (20, ': Not a bite.'),
    0x2a9e6: (16, ': Got a carp!'),
    0x2aa5e: (24, ': Got a black bass!'),
    0x2aafe: (16, ': A... boot.'),
    0x2abde: (20, ': Made a dust cloth!'),
    0x2ac6e: (26, ': I made a felt wallet.'),
    0x2ad06: (20, ': Pillowcase done!'),
    0x2adbe: (16, ': I made gloves!'),
    0x2ae4e: (20, ': I knit a scarf.'),
    0x2aede: (20, ': I knit a sweater.'),
    0x2b056: (24, ': I finished the romance.'),
    0x2b0b6: (24, ': I finished the mystery.'),
    0x2b116: (20, ': I read all the poems.'),
    0x2b16e: (20, ': I read the tale.'),
    0x2b1fe: (20, ': My poems are done!'),
    0x2b29e: (20, ': My tale is done!'),
    0x2b316: (24, ': My mystery is done!'),
    0x2b3be: (24, ': My romance is done!'),
    0x2b5a6: (20, ': I drew the harbor.'),
    0x2b61e: (20, ': I drew the mountains.'),
    0x2b696: (28, ': My very own sculpture!'),
    0x2b716: (34, ': I inked Blue Sky, White Clouds.'),
    0x2b7b6: (30, ': I inked Happy New Year.'),
    0x2c8ee: (37, ': I baked cookies.\n...Or tried to.'),
    0x2c996: (20, ': I baked cookies!'),
    0x2ca46: (35, ': I baked a cake.\n...I ruined it.'),
    0x2cae6: (18, ': I baked a cake!'),
    0x2cb96: (43, ': I made ice cream.\n...What a mess.'),
    0x2cc3e: (26, ': I made ice cream!'),
    0x2ccf6: (35, ': I made chips.\n...Burnt them.'),
    0x2cd96: (18, ': I made chips!'),
    0x2ce2e: (49, ': I packed a bento with love.\n...And botched it.'),
    0x2cec6: (32, ': I packed a bento with love.'),
    0x2cf4e: (38, ': I studied how to blend tea.'),
    0x2cff6: (34, ': I made my own tea blend.'),
    0x2d096: (30, ': I studied how to brew coffee.'),
    0x2d146: (26, ': I brewed my own coffee.'),
    0x2d21e: (24, ': The ultimate bento!'),
    0x2d2f6: (32, ': The ultimate ice cream!'),
    0x2ddb6: (24, ': Nothing here.'),
    0x2de36: (32, ': I dug up a rusty headband.'),
    0x2debe: (30, ': An ancient fake beauty mark?'),
    0x2df46: (30, ': A killer koala figurine!'),
    0x2dfce: (38, ': A clay woman with koala hair!'),
    0x2e05e: (28, ': An alien made of clay!'),
    0x2e0de: (24, ': A fossilized tree!'),
    0x2e15e: (22, ': A rusty old bell!'),
    0x2e1de: (28, ': My test from grade school?!'),
    0x2e29e: (28, ': A meat-eating dino fossil!'),
    0x2fbbe: (51, ': Combine!\nGreat Heartbreak Bot is complete!'),
    0x30b36: (24, ': I found nothing.'),
}

# The game still supplies the name chosen in the player's save. The
# Japanese source has two bytes before the name, then the rest of the line.
for p in (0x2b4a6, 0x2b526, 0x2b996, 0x2bb9e, 0x2bda6, 0x2bfae, 0x2c1b6,
          0x2c3be, 0x2c5c6, 0x2c7ce):
    LINES[p] = (2, ': ')
    LINES[p+7] = (18, "'s portrait: done!")
for p in (0x2b8c6, 0x2bab6, 0x2bcbe, 0x2bec6, 0x2c0ce, 0x2c2d6,
          0x2c4de, 0x2c6e6):
    LINES[p] = (2, ': ')
    LINES[p+7] = (35, "'s portrait...\nI messed it up.")

for game, (p, n) in zip(('shooter', 'fighting game', 'dating sim', 'strategy game', 'RPG'),
                        ((0x2d426, 36), (0x2d626, 30), (0x2d81e, 30), (0x2da16, 30), (0x2dc0e, 30))):
    LINES[p] = LINES[p+0x88] = (n, f': I beat the {game}!')
    LINES[p+0x120] = (n-2, f': Mastered the {game}!')
for model, (p, n) in zip(inventory.MODELS, (
        (0x2ecc6, 30), (0x2edae, 40), (0x2ee9e, 44), (0x2ef8e, 38), (0x2f1b6, 36),
        (0x2f3d6, 38), (0x2f5fe, 34), (0x2f81e, 36), (0x2fa3e, 40))):
    LINES[p] = (n, f': I finished my {model} model!')
for level, base in enumerate((0x30026, 0x3046e, 0x3092e), 1):
    for genre, (off, n) in zip(CD_ORDER, (
            (0, 38), (0x70, 34), (0xd8, 34), (0x140, 36), (0x1a8, 40))):
        LINES[base+off] = (n, f': I played all of {genre} Set {level}!')


def results(data, pattern):
    if hashlib.sha256(data[LAST:0x312c0]).hexdigest() != (
            '03d6aaad12317a2c37a768b1385c58e75bb0523590aca934658c165f14333570'):
        raise ValueError("Unexpected hobby results")
    for p, (n, text) in (LINES | NOTICES).items():
        m = pattern.match(data, p)
        if not m or len(m[0]) != n:
            raise ValueError(f"Hobby script boundary changed at {p:#x}")
        if p in NOTICES:
            value = ''.join('　' if c == ' ' else chr(ord(c)+0xfee0)
                            for c in text.ljust(n//2)).encode('cp932')
        else:
            raw = lexicon.encode(text)
            value = raw + dialogue.padding(n-len(raw))
        if len(value) != n:
            raise ValueError(f"Hobby text exceeds slot at {p:#x}")
        data[p:p+n] = value


# The small blue notebook and the pink progress display use separate
# lettering. Keep the original shadow pieces on the selected blue tab.
TABS = ('GARDEN', 'FISH', 'SEW', 'BOOKS', 'ART', 'COOK', 'GAMES',
        'DIG', 'WALK', 'MODELS', 'PETS', 'MUSIC', 'WEB')
PAGES = {
    2: (0x52e0, 0x6200), 3: (0x6200, 0x6f43),
    7: (0x8890, 0x9707), 8: (0x9710, 0xa48f), 9: (0xa490, 0xb1f0),
    10: (0xb1f0, 0xc0b5), 11: (0xc0c0, 0xd04f),
}


def tab(word, large):
    # Both book spines slope down to the right. Shear the white lettering
    # to match, with a second, darker outline on the large raised type.
    w, h, height = (76, 42, 21) if large else (62, 25, 14)
    ink = menu.label(word, w-4, height+2, 15, 10 if large else 6, height=height)
    rows = [bytearray(w) for _ in range(h)]
    for y, row in enumerate(ink):
        for x, v in enumerate(row, 2):
            dy = y + (x//5 + 1 if large else x//7)
            if large and v == 10:
                for r in rows[dy:dy+4]:
                    for c in range(x-1, x+2):
                        if r[c] == 0:
                            r[c] = 5
            if v:
                rows[dy][x] = v
    return rows


def tabs(sheet):
    def replace(index, color, number, page, x, y, w, h):
        # Page numbers extend one bit into the low bit of the palette
        # byte. The highlighted sprites interleave shadows and letters.
        p = sheet.base + sheet.word(sheet.base+20+index*4)
        parts = []
        for _ in range(8):
            if sheet.data[p+13] & 0xfe == color:
                parts.append(p)
            if sheet.data[p+15] & 128:
                break
            p += 16
        if len(parts) != number:
            raise ValueError(f"Wrong hobby tab layout at {index}")
        for j, pos in enumerate(parts):
            l, r = w*j//number, w*(j+1)//number
            struct.pack_into('<6h2B', sheet.data, pos, x+l, y, r-l, h,
                             l-w//2-2, -(h//2), (page & 7)*32, color | (page >> 3))

    big = ((7, 0), (7, 42), (7, 84), (8, 0), (8, 42), (8, 84), (9, 0),
           (10, 0), (10, 42), (10, 84), (11, 0), (11, 42), (11, 84))
    for page in (2, 7, 8, 10, 11):
        menu.paste(sheet.tiles[page], 0, 0, [bytes(128)]*128)
    for i, word in enumerate(TABS):
        page, x, y = (2, 64*(i//5), 25*(i%5)) if i < 10 else (3, 0, 25*(i-10))
        menu.paste(sheet.tiles[page], x, y, tab(word, False))
        for index in (21+i, 34+i):
            count = (2, 2, 2, 2, 2, 2, 3, 2, 2, 2, 3, 4, 3)[i]
            replace(index, 0x90, 4 if index == 46 else count, page, x, y, 62, 25)
        page, y = big[i]
        menu.paste(sheet.tiles[page], 0, y, tab(word, True))
        count = (1, 3, 3, 2, 2, 4, 1, 1, 3, 2, 2, 5, 6)[i]
        replace(130+i, 0xd0, count, page, 0, y, 76, 42)


def replacements(iso, data5, checksum, pattern):
    offset = data5 + 483*2048
    iso.seek(offset)
    data = bytearray(iso.read(217*2048))
    if len(data) != 217*2048 or checksum(data[:-4]) != data[-4:]:
        raise ValueError("Invalid hobby overlay")
    gameweb.news(data)
    notebook(data)
    results(data, pattern)
    for i, text in ((0x36b58, 'None'), (0x36b68, 'Off')):
        value = menu.string(data[i:i+16], text, wide=True)
        data[i:i+len(value)] = value
    for base, bounds, draw in ((0xa600, gameweb.PAGES, gameweb.headers),
                               (0x170e0, PAGES, tabs), (0x312c0, menu.OUTFIT, menu.outfit)):
        sheet = menu.Sheet(data, base, bounds)
        draw(sheet)
        sheet.save()
    data[-4:] = checksum(data[:-4])
    return {offset: bytes(data)}
