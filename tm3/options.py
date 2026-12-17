"""Options and voice setup, shared by the title and System menus."""
import hashlib
import struct

import lexicon
import menu


# Relative to the setup overlay at DATA5 sector 1668. The two animated
# sample messages on the speed tab are separate from the actual labels.
CAPTIONS = {
    0x31678: 'Reset all options\rto their defaults?',
    0x316a8: 'Choice window', 0x316b8: 'Text speed',
    0x316c8: 'This is a choice window.',
    0x316e8: 'This is the text speed...',
    0x31728: 'Text appears instantly.',
    0x323c8: '\x13\x07Show', 0x323d0: '\x13\x07Hide',
    0x323f8: 'Slow', 0x32400: 'Fast',
    # The large pointing hand covers the first one or two letters of
    # the adjacent option. Leave space inside each fixed selection.
    0x32438: '\x13\x07   A', 0x32448: '\x13\x07   B',
    0x32468: 'Skip motion', 0x32480: 'Activity speed',
    0x32498: '\x13\x07  1x', 0x324a8: '\x13\x07   2x', 0x324b8: '\x13\x07   Skip',
    0x324f0: '\x13\x07Left', 0x32500: '\x13\x07Right',
    0x32518: '\x13\x07Glass', 0x32528: '\x13\x07 Solid',
    0x32540: 'Vibration', 0x32558: 'Mouse buttons',
    0x32568: 'Cursor movement', 0x32580: 'Cursor speed',
    0x32598: '\x13\x07Slow', 0x325a0: '\x13\x07 Med', 0x325a8: '\x13\x07 Fast',
    0x325c0: '\x13\x07Pad', 0x325c8: '\x13\x07Mouse',
    0x325e0: '\x13\x07Lefty', 0x325f0: '\x13\x07Righty',
    0x32638: '\x13\x07Off', 0x32640: '\x13\x07  Mono', 0x32650: '\x13\x07 Stereo',
}


def alphabet(data):
    # SLPM-65080, setup overlay. Start the three personal name fields
    # on ABC (mode 3). Keep both kana tables, kanji conversion, symbols,
    # cursor position, and the separate EVS pronunciation screen intact.
    pos = 0x11808
    old = bytes.fromhex('9a0000a6 40002326 0c000224 940002a6 2d202002 a40000a2 980000a6')
    if data[pos:pos+len(old)] != old:
        raise ValueError("Unexpected name entry initializer")
    # s0 points to the aligned name entry object. Combine the two
    # halfword stores at +98 and +9A in little-endian order, moving
    # addiu v1,s1,64 just before its only use. v0 is reset at +8.
    struct.pack_into('<II', data, pos, 0x3c020003, 0xae020098)
    data[pos+24:pos+28] = old[4:8]


# The sound editor works in hiragana, even when the display name uses ABC.
# Display one key label per slot, retaining the game's Japanese input,
# sound lookup and save format. Lowercase vowels and y denote small kana.
# x2 is small tsu. It doubles the next consonant (Sa x2 Ka = sakka).
# The game can also supply kana that are not on the editor keyboard.
READINGS = (
    'a A i I u U e E o O Ka Ga Ki Gi Ku Gu Ke Ge Ko Go '
    'Sa Za Shi Ji Su Zu Se Ze So Zo Ta Da Chi Ji x2 Tsu Zu Te De To Do '
    'Na Ni Nu Ne No Ha Ba Pa Hi Bi Pi Fu Bu Pu He Be Pe Ho Bo Po '
    'Ma Mi Mu Me Mo ya Ya yu Yu yo Yo Ra Ri Ru Re Ro wa Wa Wi We Wo N'
).split()


def pronunciation(data):
    # The address table and all 20 source rows are shared with the
    # Japanese name keyboards. Change just the two EVS drawing loops.
    if (hashlib.sha256(data[0x14a8c:0x14c74]).hexdigest() !=
            'dede3a80fd763d1e84fbbd2e291fafcc7789acf33a4931883a92177fe8ec1361'
            or len(data) != 414*2048-4 or any(data[0xcee80:])):
        raise ValueError("Unexpected EVS drawing code or overlay padding")
    table = b''.join(word.encode().center(3) if len(word) == 1 else word.encode().ljust(3)
                     for word in READINGS)
    if len(READINGS) != 83 or len(table) != 249:
        raise ValueError("Unexpected pronunciation key size")

    def patch(pos, *code):
        struct.pack_into(f'<{len(code)}I', data, pos, *code)

    # Keep the first three colour bytes in the field's stack buffer.
    # Draw at the existing 24-unit pitch. The helper advances s0 once.
    draw = 0x0c000000 | (0x1cee80 >> 2)
    patch(0x14a8c, 0x3c013f28, 0x44816000, 0x3c013f90, 0, 0x44816800)
    patch(0x14af4, 0x2626001c, 0x27a40003, 0, 0, 0, 0, 0, 0, 0x4615a500, draw, 0x03a0382d)

    # Draw one key per call, on the cursor's original 23-unit grid.
    # s4 holds the x coordinate. Reset the table pointer before each row.
    patch(0x14c04, 0x3c013f20, 0x44816000, 0x3c013f70, 0x0c0bfbb0, 0x44816800,
          0x26f40035, 0x03a0382d, 0x0280282d, 0x26660083, draw, 0x03a0202d,
          0x92020000, 0x1440fff9, 0x26940017)
    patch(0x14c64, 0x26f7008a)  # next group, x += 138
    patch(0x14c6c, 0x1480ffd7)  # go back to 0x114bcc

    # The final 512-byte sound conversion buffer starts at +0xcec78.
    # Use the sector padding after it, stopping before the checksum.
    patch(0xcee80,
          0x92020000, 0x92030001, 0x26100002,  # read high and low, s0 += 2
          0x00024a00, 0x01234825, 0x25297d61,  # subtract CP932 0x829f
          0x3129ffff, 0x2d2a0053, 0x15400005, 0x24080001,
          0xa0820000, 0xa0830001, 0x1000000f, 0xa0800002,  # keep marks
          0x00095040, 0x012a4821, 0x3c0a001d, 0x012a4821,
          0x9122ef00, 0x9123ef01, 0x912aef02,  # 0x1cef00 + 3*index
          0xa0820000, 0xa0830001, 0xa08a0002, 0x24080003,
          0x2d4b0021, 0x000b5840, 0x00ab2821,  # centre shorter labels
          0xa0800003, 0x080bfb14, 0x2404001c)  # draw at 0x2fec50
    data[0xcef00:0xceff9] = table


def setup(data):
    alphabet(data)
    pronunciation(data)
    for i, text in CAPTIONS.items():
        if i == 0x324b8:
            # 2x occupies the first eight bytes of its 16-byte slot.
            # Give Skip those remaining eight to clear the pointing hand.
            if (data[i-8:i] != bytes(8) or data[i:i+8] != b'\x13\x07\x8f\xc8\x97\xaa\0\0'
                    or struct.unpack_from('<I', data, 0x324c8)[0] != 0x1324b8):
                raise ValueError('Unexpected animation options')
            data[i-8:i+8] = text.encode('ascii').ljust(16, b'\0')
            struct.pack_into('<I', data, 0x324c8, 0x1324b0)
            continue
        value = menu.string(data[i:i+64], text)
        data[i:i+len(value)] = value


TABS = ('TEXT', 'ICON LAYOUT', 'ANIMATION', 'CURSOR', 'WINDOW COLOR',
        'CONTROLLER', 'BACKGROUND', 'SOUND', 'VOICE / EVS', 'DEFAULTS')


def controls(sheet):
    for i, word in enumerate(TABS):
        tile, y = sheet.tiles[3+i//5], 25*(i % 5)
        # Extend the clean gradient at the edge across the lettering.
        art = menu.label(word, 128, 24, ink=2, edge=14, height=14)
        for j, row in enumerate(art):
            tone = tile[y+j][127]
            tile[y+j][:] = bytes(c or tone for c in row)
    for y, word in ((0, 'VOICE'), (82, 'SFX')):
        menu.paste(sheet.tiles[7], 4, y+4, menu.label(
            word, 48, 32, ink=15, edge=4, background=8, height=18))


def voices(sheet):
    tile = sheet.tiles[0]
    for y in (0, 40):
        art = menu.label('VOICE', 66, 16, ink=6, edge=None)
        for j, row in enumerate(art):
            tone = tile[y+2+j][10]
            tile[y+2+j][7:73] = bytes(c or tone for c in row)
    # Rows use the same index order as the address book. Leave the thin
    # horizontal dividers on the first and last rows untouched.
    for i, name in enumerate((*lexicon.FAMILY, 'Other')):
        page = 0 if i == 10 else 1 + i//5
        y = 104 if i == 10 else (4 if i == 0 else 2 if i < 5 else 0) + 23*(i % 5)
        menu.paste(sheet.tiles[page], 0, y, menu.label(
            name.upper(), 112, 22, ink=1, edge=None, background=14))


def evs(sheet):
    # The editor composes its own Yes and No out of two layers. Move
    # only the No lettering so the cursor beside Yes cannot cover it.
    sheet.strip(37, 1, 0, 108, 74, 12, 1, 31, 4, first=1)
    for y, word in ((0, 'BACK'), (14, 'CREATE')):
        # Clear the pointing hand when CREATE is selected.
        left = 27 if y == 0 else 0
        art = menu.label(word, 74-left, 14, ink=9, edge=None, height=11)
        menu.paste(sheet.tiles[2], 0, y, [bytes(left)+row for row in art])
    # Each field uses a different left half and a shared right half.
    for x, y, word in ((0, 65, 'NICK'), (43, 65, 'FIRST'),
                       (0, 96, 'LAST'), (43, 96, 'NAME')):
        menu.paste(sheet.tiles[2], x, y, menu.label(
            word, 42, 30, ink=9, edge=None, background=8))
    for i, word in enumerate(('SAVE', 'LOAD', 'NEW', 'EDIT')):
        menu.paste(sheet.tiles[4], 0, 16*i, menu.label(
            word, 74, 16, ink=9, edge=None, height=12))
    # These cassette stickers have a different order from the voice menu.
    for i, name in enumerate(('Makihara', 'Tachibana', 'Oda', 'Watarai',
                              'Kawai', 'Shinjo', 'Aizawa', 'Izumi')):
        menu.paste(sheet.tiles[5], 25, i*16, menu.label(
            name.upper(), 54, 16, ink=1, edge=None, height=11))


SHEETS = (
    (11763, 13, 'ddfe1d0cf5a321845ebf85c3baa8d5d6849ee6cf55fa4b907ed3851807ca12ad',
     evs, {2: (0x2dd0, 0x3989), 4: (0x41f0, 0x49b3), 5: (0x49c0, 0x543f)}),
    (11853, 15, '0753620e79280d09f95ff02a3e4f38cdbd4d303d0a6906558e2030601ccbb97e',
     controls, {3: (0x3860, 0x496b), 4: (0x4970, 0x5ae0), 7: (0x6e20, 0x76cb)}),
    (11868, 9, '6f41cb907613409c29f46b78c6c3a1e0359357c015356c2e638cc6cf8358c980',
     voices, {0: (0xc40, 0x13ad), 1: (0x13b0, 0x2133), 2: (0x2140, 0x2fb7)}),
)


def replacements(iso, checksum):
    patches = {}
    for sector, count, digest, draw, bounds in SHEETS:
        offset = menu.DATA4 + sector*menu.SECTOR
        iso.seek(offset)
        data = bytearray(iso.read(count*menu.SECTOR))
        if hashlib.sha256(data).hexdigest() != digest or checksum(data[:-4]) != data[-4:]:
            raise ValueError(f'Unexpected options artwork at {sector}')
        sheet = menu.Sheet(data, 0, bounds)
        draw(sheet)
        sheet.save()
        data[-4:] = checksum(data[:-4])
        patches[offset] = data
    return patches
