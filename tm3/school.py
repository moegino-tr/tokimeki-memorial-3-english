"""Short scripts in the executable and the New Year overlay, outside DATA3."""
import hashlib

import chapters
import dialogue
import lexicon
import menu

# Address of the first printed character, original byte count, English.
# A colon follows the name supplied by the game. Keep all name, location,
# stat and item lookups in place, even when they split a sentence in two.
LINES = {
    0x4c3fc1: (28, "The stress got to me."),
    0x4c4001: (20, "I feel calmer now."),
    0x4c4039: (20, "I hurt myself."),
    0x4c4071: (14, "All healed up!"),
    0x4c40a1: (22, "I got sick..."),
    0x4c40d9: (14, "I'm better!"),
    0x4c4109: (20, "Makeup class all week."),
    0x4c4141: (20, "No more makeup classes!"),
    0x4c41ca: (20, "Spring break starts!"),
    0x4c424c: (20, "Summer break starts!"),
    0x4c42d2: (20, "Winter break starts!"),
    0x4c43ba: (26, "Back to school today!"),
    0x4c444a: (20, "A new term begins!"),
    0x4c4481: (26, "I'm feeling run-down."),
    0x4c44b9: (20, "Back to normal!"),

    0x4c46a6: (24, ": Which club should I join?"),
    0x4c46eb: (20, ": I joined the Science Club!"),
    0x4c471c: (20, ": I joined the Radio Club!"),
    0x4c474d: (20, ": I joined the Drama Club!"),
    0x4c477e: (20, ": I'm on Student Council!"),
    0x4c47af: (20, ": I joined the Astronomy Club!"),
    0x4c47e0: (20, ": I'm on the baseball team!"),
    0x4c4811: (24, ": I'm on the soccer team!"),
    0x4c4846: (20, ": I'm on the track team!"),
    0x4c4877: (22, ": I joined the Aikido Club!"),
    0x4c489d: (22, ": I'm on the tennis team!"),
    0x4c48e5: (20, ": No clubs I can join."),
    0x4c491d: (51, ": I graduate tomorrow.\nBit late to join a club."),
    0x4c49fd: (30, ": Nothing left to do."),

    0x4c4aa2: (2, '"'),
    0x4c4aae: (12, '" used.'),
    0x4c4aeb: (4, "HP +"), 0x4c4af9: (8, "."),
    0x4c4b2c: (4, "HP -"), 0x4c4b3a: (8, "."),
    0x4c4b7e: (8, "Stress +"), 0x4c4b90: (8, "."),
    0x4c4bc3: (8, "Stress -"), 0x4c4bd5: (8, "."),
    0x4c4c19: (14, "PE level +"), 0x4c4c31: (8, "."),
    0x4c4c64: (14, "PE level -"), 0x4c4c7c: (8, "."),
    0x4c4cac: (16, "Prep boosted."),
    0x4c50b5: (32, ": Nothing to put in my room."),
    0x4c50fb: (18, ": (Time to change.)"),

    0x4c5193: (32, ": (Where were we meeting?)"),
    0x4c5394: (34, ": (Did I get the place wrong?)"),
    0x4c5467: (26, ": (A little longer...)"),
    **{a: (12, ": (Okay!\n") for a in (0x4c5279, 0x4c5532, 0x4c561b, 0x4c57fc)},
    **{a: (12, ", here I come!)") for a in (0x4c528a, 0x4c5543, 0x4c562c, 0x4c580d)},
    0x4c56d0: (53, ": (Where is she...?\nGuess I'll head home.)"),
    0x4c5a56: (68, ": (Oh, right. Tachibana\ncan't make it. Guess I'll go.)"),
    0x4c5af1: (66, ": (Oh, right. Tachibana\ngot hurt. Guess I'll head home.)"),
    0x4c5c1c: (70, ": (Oh, right. Izumi couldn't\nmake it. Guess I'll head home.)"),
    0x4c5c7d: (53, ": (Where is she...?\nGuess I'll head home.)"),
    0x4c5d44: (51, ": (Walk home alone again?\nMaybe I'll ask someone.)"),
    0x4c5f04: (35, ": (Nah. Straight home it is.)"),
    0x4c5f52: (2, ": (I'll wait for "),
    0x4c5f59: (18, ".)"),
    0x4c5fd9: (47, ": (Nobody came...\nGuess I'll walk home alone.)"),
    0x4c6091: (47, ": (Nobody came...\nGuess I'll walk home alone.)"),
    0x4c6108: (25, ": (Oh, here comes "),
    0x4c6126: (16, "! Perfect.)"),

    0x4c67e5: (24, "Day 1 - Japanese"),
    0x4c682d: (24, "Day 2 - Math"),
    0x4c6875: (24, "Day 3 - English"),
    0x4c68bd: (24, "Day 4 - Science"),
    0x4c6905: (24, "Day 5 - Art"),
    0x4c697d: (16, ": I'm doomed..."),
    0x4c699d: (24, ": That went badly."),
    0x4c69c5: (16, ": Not bad."),
    0x4c69e5: (14, ": Pretty good."),
    0x4c6a03: (14, ": Nailed it!"),
    0x4c6a21: (12, ": Perfect!"),
    0x4c6a66: (30, ": (Who should I call?)"),
}

# The topic prompt is handed directly to the message queue at 0x257310.
# The other slots are embedded script commands, including an early mock
# invitation that still refers to a calendar and map. Nothing is unlocked.
TOPIC = (0x4267c0, '（なにを話そうかな？）', ': (What should I say?)')
EXTRA_LINES = {
    0x4c6490: (34, ": Wanna go on a date sometime?"),
    0x4c64bb: (43, ": When?\nNormally I'd use the calendar."),
    0x4c6577: (41, ": Where to?\nNormally I'd use the map."),
    0x4c66fb: (16, ": Wanna go to "),
    0x4c6710: (12, " on XX/XX?"),
    0x4c6725: (16, ": Sure!"),
    0x4c673e: (24, ": Then it's a date!"),
    0x4c675f: (20, ": Okay! Bye-bye!"),
    0x4c6790: (14, ": (Can't wait!)"),
    0x4c6b01: (6, "Click!"),
    0x4c706c: (16, "Brrring..."),
    0x4c70ae: (41, ": (Nobody home?\nGuess I'll give up.)"),

    0x4c719e: (26, "Pick a planetarium show."),
    0x4c744e: (28, "Whose speech will you hear?"),
    0x4c77de: (34, "Choose a tongue twister."),
    0x4c79de: (38, "Choose a robot startup scene."),
    0x4c7be6: (38, "Choose a Beam Cannon scene."),
    0x4c7e9e: (40, "New Year's cards from which year?"),
    0x4d3416: (40, "Pick a Smart Ball board."),
}

# These longer choices use the same packed format as the DATA3 menus.
# Each row stays in its original space between the selection ID and NUL.
EXTRA_OPTIONS = {
    0x4c64ef: (18, "Next day off"),
    0x4c6504: (20, "Next Sunday"),
    0x4c651b: (24, "Sunday after next"),
    0x4c65a9: (14, "Riverside Park"),
    0x4c65ba: (14, "Hilltop Park"),
    0x4c65cb: (18, "Shopping District"),
    0x4c65e0: (18, "Arcade"),
    0x4c65f5: (10, "Dome"),
    0x4c6602: (12, "Dept. Store"),
    0x4c6611: (10, "Theme Park"),
    0x4c661e: (10, "Art Museum"),
    0x4c662b: (10, "Aquarium"),

    0x4c728a: (20, "Stars of the North"),
    0x4c72ae: (20, "The Summer Triangle"),
    0x4c72d2: (24, "The Leonid Meteors"),
    0x4c72fa: (14, "The Winter Triangle"),
    0x4c730b: (8, "Back"),
    0x4c756c: (24, "Yukiko 1"),
    0x4c7594: (24, "Yukiko 2"),
    0x4c75bc: (12, "Rika"),
    0x4c75d8: (14, "Chitose"),
    0x4c75f6: (10, "Emi"),
    0x4c7610: (14, "Hotaru"),
    0x4c7621: (8, "Back"),
    **{address: (14, "Scene 1") for address in (0x4c78a2, 0x4c7aa6, 0x4c7cae)},
    **{address: (14, "Scene 2") for address in (0x4c78c0, 0x4c7ac4, 0x4c7ccc)},
    **{address: (8, "Back") for address in (0x4c78d1, 0x4c7ad5, 0x4c7cdd)},
    0x4c7f02: (10, "Year 1"),
    0x4c7f0f: (10, "Year 2"),
    0x4c7f1c: (10, "Year 3"),
    0x4d3488: (24, "Board 1"),
    0x4d34a3: (24, "Board 2"),
    0x4d34be: (24, "Board 3"),
}


def other_scripts(iso, elf, pattern):
    address, japanese, english = TOPIC
    offset = elf + address - menu.BIAS
    original = japanese.encode('cp932')
    iso.seek(offset)
    data = dialogue.encode(english)
    if iso.read(len(original)+1) != original + b'\0' or len(data) != len(original):
        raise ValueError("Unexpected conversation prompt")
    result = {offset: data}
    for start, end, digest in (
            (0x4c6488, 0x4c67c8, '4bcb72ced0b4b2320e2cb2b9f15ae84febe27f45ac7fa6d52e02371a22c11818'),
            (0x4c6a90, 0x4c8040, '3810bc4a49b480ac5cd6db0936580b4dde8046f0bcc5d9a3e59625047a67f3e8'),
            (0x4d33f8, 0x4d3518, '0eb8d7ebc21738b548a70303e404ce7d68ea0b4529551cc2a55c75e0907cd2e2')):
        iso.seek(elf + start - menu.BIAS)
        if hashlib.sha256(iso.read(end-start)).hexdigest() != digest:
            raise ValueError(f"Unexpected resident script at {start:x}")
    for address, (size, text) in {**EXTRA_LINES, **EXTRA_OPTIONS}.items():
        offset = elf + address - menu.BIAS
        iso.seek(offset-7)
        data = iso.read(size+9)
        match = pattern.match(data, 7)
        if not match or len(match[0]) != size:
            raise ValueError(f"Unexpected resident text span at {address:x}")
        if address in EXTRA_OPTIONS:
            if data[-2] or not (match[0].startswith(b'\x81w') and match[0].endswith(b'\x81x')):
                raise ValueError(f"Wrong option boundary at {address:x}")
            result[offset] = chapters.replacement('choice', text, size)
        else:
            if text.startswith(':') and data[:7] not in (
                    b'\x09\x1b\x21\x48\0\x7d\x04', b'\x09\x1b\x21\x49\0\x7d\x04'):
                raise ValueError(f"Missing speaker at {address:x}")
            encoded = (dialogue.COLON + lexicon.encode(text[2:])
                       if text.startswith(': ') else dialogue.encode(text))
            result[offset] = encoded + dialogue.padding(size-len(encoded))
    return result


# Options bypass the dialogue printer. Dynamic meeting-point options already
# contain the opening quote and the game's lookup of the place name.
OPTIONS = {
    0x4c498a: (12, "Attend"), 0x4c4999: (12, "Quit"),
    0x4c4a38: (22, "Use item"), 0x4c4a51: (24, "Don't use"),
    0x4c53bf: (16, "Wait"), 0x4c5e52: (12, "Leave"),
}
PLACES = (0x4c51c3, 0x4c51ec, 0x4c5215, 0x4c53e5, 0x4c540e, 0x4c5437)
CLASSMATES = tuple(0x4c5d97+25*i for i in range(8))

# Command 80c6 constructs this choice in memory, independently of the
# script's skipped Japanese labels. The selection IDs are 2, 4, 3, 6.
EXHIBITS = {
    0x602080: ('科学部', 'Science'),
    0x602070: ('演劇部', 'Drama'),
    0x602060: ('放送部', 'Broadcasting'),
    0x602050: ('天文部', 'Astronomy'),
}

RESULTS = {
    0: (0xf50, 0x19ea), 1: (0x19f0, 0x2441), 2: (0x2450, 0x2b9d),
    7: (0x5d70, 0x65ce), 8: (0x65d0, 0x7045),
    9: (0x7050, 0x79f3), 10: (0x7a00, 0x8260),
}


def results(data):
    if hashlib.sha256(data).hexdigest() != (
            '7698da05ddbd77e66d54edfb20988896b1944b8ff42a5cf0ef9c23ebf57c452a'):
        raise ValueError('Unexpected exam board')
    sheet = menu.Sheet(data, 0, RESULTS)
    title = menu.label('FINAL EXAM RESULTS', 256, 48, ink=1, edge=None,
                       background=12, height=26, gap=2)
    menu.paste(sheet.tiles[0], 0, 80, [r[:128] for r in title])
    menu.paste(sheet.tiles[1], 0, 0, [r[128:] for r in title])
    # This 512px row is stored as a stack of four strips. Keep the
    # two-pixel rules and all column positions, including the rank cell.
    table = sheet.tiles[2]
    for x, w, name in ((18, 46, 'RANK'), (66, 150, 'NAME'), (218, 54, 'TOTAL'),
                       (274, 46, 'JPN'), (322, 46, 'MATH'), (370, 46, 'ENG'),
                       (418, 46, 'SCI'), (466, 46, 'ART')):
        for y, row in enumerate(menu.label(name, w, 28, 1, None, 13, 17), 2):
            for j, px in enumerate(row, x):
                table[y+32*(j//128)][j % 128] = px
    # The makeup-class notice has a patterned background. The retail
    # renderer repeats the right border, after column 455. The month
    # and two day numbers are live values in the last line.
    def letter(x, y, w, h, name, height):
        for j, row in enumerate(menu.label(name, w, h, ink=1, edge=None, height=height), y):
            for i, ink in enumerate(row, x):
                line = sheet.tiles[7+i//128][j]
                if ink:
                    line[i % 128] = ink
                elif line[i % 128] not in (6, 7, 14):
                    # Only erase lettering. Use the clean left margin on
                    # this scanline to continue the printed dot pattern.
                    line[i % 128] = sheet.tiles[7][j][36+(i-36) % 32]

    # The calendar remains visible in the upper left of this notice.
    letter(116, 21, 318, 40, '', 26)
    letter(238, 21, 196, 40, 'MAKEUP CLASSES', 26)
    letter(68, 71, 388, 28, 'STUDENTS LISTED BELOW MUST ATTEND', 17)
    letter(103, 104, 75, 24, 'DATES', 15)
    letter(211, 104, 25, 24, '/', 15)
    letter(273, 104, 50, 24, 'TO', 15)
    letter(354, 104, 86, 24, '', 15)
    sheet.save()
    return data


def line_bytes(text, size):
    """Keep the name separator. Use the phrase bank for the longer labels."""
    # The two bytes before the locker name belong to the player.
    # His own name needs no speaker lookup. The phrase table can
    # fit the entire opening phrase in that one slot.
    if size == 2 and text == ": (I'll wait for ":
        return lexicon.encode(text)
    encoded = dialogue.encode(text)
    if len(encoded) > size or size-len(encoded) == 1:
        if text.startswith(': '):
            return dialogue.COLON + lexicon.encode(text[2:])
        return lexicon.encode(text)
    return encoded


def replacements(iso, elf, pattern, lettering):
    offset = elf + 0x4f8070 - menu.BIAS
    iso.seek(offset)
    result = {offset: results(bytearray(iso.read(0x8260)))}
    result.update(other_scripts(iso, elf, pattern))
    # The classroom list is a set of bare name expressions. The name
    # routine chooses English when a packed token follows the expression.
    # Replace only the Japanese quotation marks with silent tokens.
    for i, start in enumerate(CLASSMATES):
        offset = elf + start - menu.BIAS
        iso.seek(offset)
        name = bytes([11, 27, 33, 61+i, 0])
        if iso.read(10) != b'\x81\x77'+name+b'\x81\x78\0':
            raise ValueError(f"Unexpected classroom expression {i}")
        result[offset] = result[offset+7] = dialogue.padding(2)
    for address, (original, text) in EXHIBITS.items():
        offset = elf + address - menu.BIAS
        iso.seek(offset)
        data = lexicon.encode(text)
        if (iso.read(16) != f'『{original}』'.encode('cp932').ljust(16, b'\0')
                or len(data) >= 16 or b'\0' in data):
            raise ValueError(f"Invalid festival choice at {address:x}")
        result[offset] = data.ljust(16, b'\0')
    slots = {**LINES, **OPTIONS, **{a: (14, None) for a in PLACES}}
    for address, (size, text) in sorted(slots.items()):
        offset = elf + address - menu.BIAS
        iso.seek(offset-7)
        data = iso.read(size+9)
        source = pattern.match(data, 7)
        if not source or len(source[0]) != size:
            raise ValueError(f"Wrong script boundary at {address:x}")
        if address in LINES:
            if text.startswith(':') and data[:7] not in (
                    b'\x09\x1b\x21\x48\0\x7d\x04', b'\x09\x1b\x21\x45\0\x7d\x04'):
                raise ValueError(f"Missing player name at {address:x}")
            encoded = line_bytes(text, size)
            if size-len(encoded) < 0 or size-len(encoded) == 1:
                raise ValueError(f"Text does not fit at {address:x}: {text!r}")
            result[offset] = encoded + dialogue.padding(size-len(encoded))
        else:
            if data[-2] or not source[0].endswith(b'\x81\x78'):
                raise ValueError(f"Missing option terminator at {address:x}")
            value = lettering(text) if text else source[0][-2:]
            if len(value) > size or (size-len(value)) % 2:
                raise ValueError(f"Option does not fit at {address:x}")
            result[offset] = value + b'\x81\x40' * ((size-len(value))//2)
    return result


# DATA5 sector 3933. The game supplies the sender name before each
# reaction and, for five cards, repeats it in the middle of the line.
REACTIONS = {
    # Year 1
    0x0e00: (43, "'s card.\nSuch soft, warm colors."),
    0x0e4f: (53, "'s card.\nWhat's this got to do with\nNew Year's? Oh well."),
    0x0ea8: (64, "'s card.\nTh-that's... well, she's got\na style all her own..."),
    0x0f0c: (27, "'s card.\nLively! So "),
    0x0f2c: (10, "."),
    0x0f5a: (51, "'s card.\nThat brushwork has such charm."),
    0x0fb1: (36, "'s card.\nJust words?\nThat's "),
    0x0fda: (14, " for you..."),
    0x100c: (43, "'s card.\nMochi... How many did I eat?"),
    0x105b: (39, "'s card.\nI love those colors."),
    0x10a6: (47, "'s card.\nJust being polite, I guess."),
    0x10f9: (33, "'s card.\nW-wow. Bold..."),
    # Year 2
    0x113e: (53, "'s card.\nWhat a cute little drawing."),
    0x1197: (23, "'s card.\nWell...\nThat's "),
    0x11b3: (18, " for you..."),
    0x11e9: (55, "'s card.\nOne of a kind... What a sense\nof style."),
    0x1244: (17, "'s card.\nSo "),
    0x125a: (20, "!"),
    0x1292: (54, "'s card.\nAll by hand?\nThat must've taken ages."),
    0x12ec: (41, "'s card.\nA bit... plain, I guess."),
    0x1339: (64, "'s card.\nCute drawing. I wonder if\nshe did it herself."),
    0x139d: (53, "'s card.\nSimple, but those colors\nare gorgeous."),
    0x13f6: (49, "'s card.\nBet he did these in bulk."),
    0x144b: (43, "'s card.\nAs fired up as ever..."),
    # Year 3
    0x149a: (53, "'s card.\nWhat a cute little drawing."),
    0x14f3: (62, "'s card.\nNot very New Year's, is it?\nOh well."),
    0x1555: (51, "'s card.\nThat's a sharp design..."),
    0x15ac: (45, "'s card.\nWow, that design really pops!"),
    0x15fd: (49, "'s card.\nEvery word picked with care.\nThat's just like her."),
    0x1652: (31, "'s card.\nI mean...\nthat's "),
    0x1676: (14, "."),
    0x16a8: (43, "'s card.\nSuch a cute drawing."),
    0x16f7: (37, "'s card.\nLovely colors."),
    0x1740: (47, "'s card.\nHe phones it in every year."),
    0x1793: (41, "'s card.\nAs wild as ever..."),
}


def postcards(iso, data5, checksum):
    offset = data5 + 3933*2048
    iso.seek(offset)
    source = iso.read(8192)
    if hashlib.sha256(source).hexdigest() != '803aa50f1d99c08327759a30dcbe7aa3676729048f45237d4cb9a2fb95fd25e7':
        raise ValueError("Unexpected postcard script")
    block = bytearray(source[:-4])
    for start, (size, text) in REACTIONS.items():
        if text.startswith("'s card."):
            if block[start-7:start-5] != b'\x81\x75':
                raise ValueError("Missing player quote before card")
            block[start-7:start-5] = dialogue.COLON
        if not chapters.WORDS.fullmatch(block[start:start+size]):
            raise ValueError(f"Non-text in card at {start:x}")
        block[start:start+size] = chapters.replacement('line', text, size)
    return {offset: bytes(block) + checksum(block)}
