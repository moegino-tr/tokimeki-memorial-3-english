"""The Extras menus, graduation record picker and Sound Mode in DATA5."""
import hashlib
import struct

import lettering
import lexicon
import menu


INDEX = {5: (0x5d50, 0x63e3), 6: (0x63f0, 0x6b4e)}
GAMES = {4: (0x4230, 0x4dd1), 5: (0x4de0, 0x58ee), 6: (0x58f0, 0x6134)}
ENDINGS = {7: (0x54e0, 0x6120), 8: (0x6120, 0x6dd3), 10: (0x7620, 0x7af9)}
TALK = {7: (0x5a70, 0x65a1), 8: (0x65b0, 0x6fc9), 10: (0x7810, 0x7f08)}
DEMOS = {5: (0x3e30, 0x462a), 6: (0x4630, 0x4f12), 7: (0x4f20, 0x5679)}

CAST = ('Akemi Kanda', 'Kanako Hattori', 'Ryoko Hashimoto', 'Sayoko Kawaguchi',
        'Mio Yasuda', 'Junko Minagawa', 'Miki Machii', 'Chizu Kataoka',
        'Takahiro Imamura', 'Hirofumi Tanaka')
NAMES = tuple(f'{first} {last}' for first, last in zip(lexicon.GIVEN[:8], lexicon.FAMILY))
GAME_NAMES = ('100 m Dash', '3-Leg Race', 'Tug-of-War', 'Air Hockey', 'Smart Ball',
              'Frog Toss', 'Bowling', 'Ghost House', 'Pillow Fight')


def assign(sheet, index, first, count, page, y, width, height, dx, dy,
           last=True, x=0, split=False):
    # Preserve the flags, palette and total number of primitives. The
    # high bit of the page number shares a byte with the palette.
    start = sheet.base+sheet.word(sheet.base+20+4*index)+16*first
    for j in range(count):
        part = start+j*16
        if (sheet.data[part+13] & 1 != page >> 3 or sheet.data[part+14]
                or bool(sheet.data[part+15] & 128) != (last and j == count-1)):
            raise ValueError(f'Check Extras graphic {index}, part {first+j}')
        if split:
            # Long labels fit in two rows. A third piece, where present,
            # takes the right half of the second row.
            seam = width//2
            a = 0 if not j else seam+(j-1)*seam//(count-1)
            b = seam if not j else seam+j*seam//(count-1)
            tx, ty = x+(a % seam), y+height*bool(j)
        else:
            a, b = j*width//count, (j+1)*width//count
            tx, ty = x+a, y
        if not 0 <= tx < tx+b-a <= 128 or not 0 <= ty < ty+height <= 128:
            raise ValueError(f'Invalid Extras strip at {part:x}')
        struct.pack_into('<6hB', sheet.data, part, tx, ty, b-a, height, dx+a, dy, page%8*32)


def caption(sheet, page, x, y, width, height, text, ink, sy=2, split=False):
    image = bytearray(width*height)
    lettering.draw(image, width, 0, (height-sy*9)//2, width, text,
                   ink, None, scale=2, sy=sy, stroke=0)
    rows = [image[i:i+width] for i in range(0, len(image), width)]
    if split:
        rows = [r[:width//2] for r in rows]+[r[width//2:] for r in rows]
    menu.paste(sheet.tiles[page], x, y, rows)


def index(sheet):
    # Inactive buttons are baked into sprite 0, even when locked. The
    # three live states use the same letters with different palettes.
    for label, item, page, y, pos, dy, count in (
            ('Heart Chart', 70, 5, 0, 169, -146, 2),
            ('Diary', 76, 5, 48, 162, -106, 1),
            ('Endings', 79, 5, 72, 163, -67, 2),
            ('Free Talk', 73, 6, 48, 165, -24, 3),
            ('Demos', 138, 6, 24, 151, 14, 2),
            ('Minigames', 82, 5, 96, 60, 54, 1),
            ('Sound Mode', 85, 6, 0, 61, 94, 2)):
        caption(sheet, page, 0, y, 128, 24, label, 7)
        assign(sheet, 0, pos, count, page, y, 128, 24, -216, dy, last=pos == 169)
        for k in range(3):
            assign(sheet, item+k, 4+bool(k), count, page, y, 128, 24, -64, -12+(k == 2))


def minigames(sheet):
    for i, label in enumerate(GAME_NAMES):
        page, y = ((4, i*32) if i < 4 else (5, (i-4)*32) if i < 7 else (6, (i-7)*32))
        caption(sheet, page, 0, y, 128, 32, label, 4, sy=3)
        for k in range(3):
            idx = i*3+1+k
            # The second and third slots have extra pieces for their frames.
            start = {6: 25, 7: 16}.get(idx, 10 if k == 0 else 13)
            assign(sheet, idx, start, 1+(i >= 3), page, y, 128, 32,
                   -64+2*(k == 2), (-17, -18, -15)[k])


def names(sheet, labels):
    for i, label in enumerate(labels[:8]):
        page, y = 7+i//4, 32*(i%4)
        rows = menu.label(label.upper(), 184, 16, ink=1, edge=None)
        menu.paste(sheet.tiles[page], 0, y, [row[:92] for row in rows]+[row[92:] for row in rows])
        for k in range(3):
            idx = 1+i*3+k
            first = 12 if k else 4
            extra = i in ((0, 6, 7) if labels[:8] == NAMES else (1,))
            assign(sheet, idx, first, 2+extra, page, y, 184, 16,
                   -92+2*(k == 2), -8+2*(k == 2), split=True)
    # The hidden names and frame share much of page ten. Use only the
    # rectangular area to the right of the vertical line, below the lock.
    for i, label in enumerate(labels[8:]):
        y = 40+i*32
        rows = menu.label(label.upper(), 184, 16, ink=1, edge=None)
        menu.paste(sheet.tiles[10], 16, y, [row[:92] for row in rows]+[row[92:] for row in rows])
        for k in range(3):
            assign(sheet, 30+i*3+k, 12 if k else 4, 2, 10, y, 184, 16,
                   -92+2*(k == 2), -8+2*(k == 2), split=True, x=16)


def demos(sheet):
    # Page five also supplies the animated frame at x=96, y=64.
    for i, (label, page, y, width) in enumerate((
            ('Fireworks', 5, 32, 128), ('Roller Coaster', 5, 64, 160),
            ("New Year's", 7, 72, 128), ('Planetarium', 6, 0, 128),
            ('Fortune', 6, 32, 128), ('Beam Cannon', 6, 64, 128),
            ('Robot Start', 7, 0, 128), ('Speeches', 7, 24, 128),
            ('Tongue Twisters', 6, 88, 176))):
        h = 20 if i == 8 else 24
        caption(sheet, page, 0, y, width, h, label, 1, split=width > 128)
        for k in range(3):
            assign(sheet, 1+3*i+k, 5, 1 if i == 2 else 2, page, y, width, h,
                   -width//2+2*(k == 2), -h//2+2*(k == 2), last=k != 1,
                   split=width > 128)


SHEETS = (
    (0x5c6a0, INDEX, index),
    (0x3a9f0, GAMES, minigames),
    (0x41220, ENDINGS, lambda s: names(s, NAMES+('Bad Ending',))),
    (0x53260, TALK, lambda s: names(s, CAST)),
    (0x49c90, DEMOS, demos),
)

# The first two titles and some later ones already use Latin letters.
# Only title pointers move. Each resource ID and unlock condition stays
# attached to its original number, including the reprises.
TRACKS = (
    'Title/Seven Rainbow', 'Name Entry',
    'When the Petals Fall', 'On the Hill of Legend...', 'Option/Seven Rainbow',
    'Extras', 'Hero', 'Wait for Me at the Cafe', 'Password to Love',
    'The Dazzling Heroine', 'Positively Positive!!', 'A Moment of Grace',
    'Light and Shadow', 'Heart First, Head High', 'rallentando',
    'Flamenco Fever', 'Flannel, a Paper Bag and Me',
    'Spring has come', 'A Gentle Breeze', 'Will It Clear Up Soon?',
    'Mid Summer Affair', 'On the Tree-Lined Avenue', 'Diamond Dust',
    'Chips Under the Kotatsu', 'Test Time! Can I Do It?', 'Fairy Tale World',
    'Sports Theme', 'Um... Can I Hold Your Hand?', 'Look What I Found!',
    'Starlight/Seven Rainbow', 'Quit Drooling!', 'What the...?!',
    "Let's All Go!", 'City Lights/Seven Rainbow', 'School Festival Theme',
    'Combine!! And Fire!!', "It's a X'mas!!", "Sweetest X'mas", 'Sacred Ground',
    'Hot Pot Sounds Good, Too', "My New Year's Resolution...",
    'Playing It Clever', 'Playing It Clever Part 2', 'A Rush of Cool Air',
    'How Come?/Seven Rainbow', 'A Stroll/Seven Rainbow',
    'Sudden Sorrow/Seven Rainbow', 'Golden View/Seven Rainbow',
    'Polka Dot Mug/Seven Rainbow', 'Hey, Granny...', 'When We Shone',
    'Ta-Daa!', 'Hey, Let Me See!', 'W-Watch Out!!', 'It Was a Secret...',
    'No Way!', 'I Can Be Honest', 'How I Really Feel', 'The Color of the Rose...',
    'Love Is Forever...', "No One's Home Today...", 'Someday/Seven Rainbow',
    'Looking for You', 'A Moment of Relief', 'What Can I Say...?',
    'Drifting Apart', 'Little by Little...', 'Crystal Clear Skies',
    "Uh-Oh, I'm in Trouble!", 'Soft Sea Breeze', 'Restless',
    'Deadly Fight with a Monster', 'Higher&Higher', 'The Untold Truth',
    'What Should I Do...?', "I'm Not Lonely!", "I Can't Forget...",
    'Twilight', 'What Stays with Me', 'Soft Light', 'Confession/Hero',
    'Fan Roll/Seven Rainbow',
) + tuple(f'{game} - {cue}' for game in ('Sports Day', 'Air Hockey')
          for cue in ('Rules', 'Play', 'Win', 'Loss')) + (
    'Minigames - Title / Partner', 'Minigames - Choose an Item',
) + tuple(f'{game} - {cue}' for game in ('Smart Ball', 'Frog Toss', 'Bowling')
          for cue in ('Rules', 'Play', 'Win', 'Loss')) + (
    'Ghost House', 'Ghost House - Win', 'Ghost House - Loss',
    'Pillow Fight - Rules', 'Pillow Fight - Partners', 'Pillow Fight - Play',
    'Pillow Fight - Win', 'Pillow Fight - Loss',
)

MESSAGES = (
    'Checking memory card...',
    'Load graduation data.\rWhich file?',
    '  Load this record?',
    'Loading record...',
    'Record loaded.',
    'Could not load record.',
    'Change the title.\rWhich file?',
    '  Change the title?',
    'Move a record.\rWhich file?',
    'Where should the\rrecord go?',
    '?', '?',
    '  Overwrite this\rgraduation record?',
    'Moving record...\rDo not insert or remove\rthe memory card.',
    'Record moved.',
    'Could not move record.',
    'Not enough space.\rMoving a record takes\rat least 86 KB free.',
    'Load', 'Rename', 'Move',
)
VERSIONS = ('Take 1', 'Take 2', 'Bonus', 'Ending', 'Shiratori', 'Yabe', 'Other')
TUNES, SONGS, END = 0x3a2e0, 0x6dfd0, 0x6e998


def replace(data, start, end, value):
    if len(value) >= end-start:
        raise ValueError(f'Too long for {start:x}: {value!r}')
    data[start:end] = value.ljust(end-start, b'\0')


def catalog(data):
    if len(TRACKS) != 112:
        raise ValueError('Wrong track count')
    bank = bytearray()
    for i, label in enumerate(TRACKS):
        pos = TUNES+16*i
        old = struct.unpack_from('<I', data, pos)[0]-0x100000
        if not SONGS <= old < END or not 0 < len(label) <= 28:
            raise ValueError(f'Check track {i+1}')
        struct.pack_into('<I', data, pos, 0x100000+SONGS+len(bank))
        bank.extend(label.encode('ascii')+b'\0')
    replace(data, SONGS, END, bank)


# Seven Rainbow in the movie player. The routine at 0x11fa48 centers
# by byte count in a 48-column line. Timing points live immediately
# after the table, so move only the eleven string pointers.
SUBTITLES = (
    "I loved how you lit up sharing your dreams",
    "I loved to sit and listen without a word",
    "I never say enough (It's gonna be all right)",
    "Oh, and you get the wrong idea...",
    "Tell me, Rainbow, Seven Rainbow",
    "Why couldn't I tell you then and there",
    "that it was you I loved? (Why couldn't I?)",
    "Let's make up, Rainbow, Seven Rainbow",
    '''"That's better." You made my day.''',
    "Chin up! Let's give today our all!",
    "I'm so glad I'm alive!!",
)


def subtitles(data):
    if (len(SUBTITLES) != 11 or hashlib.sha256(data[0x6aa00:0x6aa48]).hexdigest() !=
            'acdfab9f36bd5f6bd351b0241adb55cbf2f2aa6937867cc8066b202aefb09cc5' or
            hashlib.sha256(data[0x6f370:0x6f510]).hexdigest() !=
            '5553bb2471d6940dc34862e807e6ebfdc170ab9043c31cc980d41c3dada016a1'):
        raise ValueError("Unexpected song captions")
    pool = bytearray()
    for i, text in enumerate(SUBTITLES):
        if not 1 <= len(text) <= 48 or not text.isascii() or not text.isprintable():
            raise ValueError(f'Invalid song caption {i+1}')
        struct.pack_into('<I', data, 0x6aa00+4*i, 0x16f370+len(pool))
        pool.extend(text.encode('ascii')+b'\0')
    if len(pool) > 0x1a0:
        raise ValueError("Song captions exceed their bank")
    data[0x6f370:0x6f510] = pool.ljust(0x1a0, b'\0')


def prompts(data):
    def labels(table, end, words):
        for i, word in enumerate(words):
            p = struct.unpack_from('<I', data, table+4*i)[0]-0x100000
            if not (end-0x600 <= p < end and 0 < len(word) and
                    max(map(len, word.split('\r'))) <= 24):
                raise ValueError(f'Check Extras message {i+1}')
            replace(data, p, end, word.encode('ascii'))
            end = p

    labels(0x5c528, 0x6eac8, VERSIONS)
    labels(0x63204, 0x6f098, MESSAGES[:17])
    labels(0x63248, 0x6f0c8, MESSAGES[17:])
    replace(data, 0x6de50, 0x6de70, b'\x13\x03Could not save\x13\x07 the title.')
    replace(data, 0x6de70, 0x6de88, b'Title saved.')
    replace(data, 0x6de88, 0x6def8,
            b'\x13\x03Saving the new title...\x13\x07\rDo not insert or remove the memory card.')
    replace(data, 0x6df48, 0x6df58, b'Normal')
    # With Yes selected the moving hand covers the first 36 pixels of
    # the other answer. Keep No visible in both positions.
    replace(data, 0x6ec00, 0x6ec08, b' Yes')
    replace(data, 0x6ec08, 0x6ec10, b'   No')
    replace(data, 0x6ec18, 0x6ec38, b'\x13\x80%cLoad EVS data?')
    replace(data, 0x6ec40, 0x6ec90,
            b'\x13\x80%cUse a controller for minigames.\rA USB mouse will not work.')
    # PS2 browser caption. The game itself makes it full width. File
    # paths, recorded names and the slot number are independent of it.
    replace(data, 0x6f0c8, 0x6f0f0, b'Tokimemo 3Grad File %d')
    replace(data, 0x6f148, 0x6f150, b'No.%d%s')
    replace(data, 0x6f150, 0x6f160, b'Move %d to %d%s')
    replace(data, 0x6f160, 0x6f170, b'Swap %d & %d%s')
    replace(data, 0x6f1b8, 0x6f1c8, b'\x13\x03Damaged data')
    # Leave the five numbered prompts narrow, like the unnumbered ones.
    if struct.unpack_from('<I', data, 0x14db0)[0] != 0x0c07ae62:
        raise ValueError('Unexpected graduation message formatter')
    data[0x14db0:0x14db4] = bytes(4)


def localize(data, checksum):
    """Extend the same title overlay that already holds the Start and ABC art."""
    if (len(data) != 260*2048 or checksum(data[:-4]) != data[-4:] or
            hashlib.sha256(data[0x3a2e0:0x6f200]).hexdigest() !=
            '54e26523c3917d94c88d294a5af9a6f2819c9cb1fe32dc6ee759a401e075990d'):
        raise ValueError('Unknown Extras data')
    catalog(data)
    prompts(data)
    subtitles(data)
    for start, bounds, draw in SHEETS:
        sheet = menu.Sheet(data, start, bounds)
        draw(sheet)
        sheet.save()
    data[-4:] = checksum(data[:-4])
