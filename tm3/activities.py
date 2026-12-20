"""The optional how-to-play sequences in DATA5, and both prize displays."""
import hashlib
import struct

import fieldday
import inventory
import lexicon
import menu
import minivoices


# Each minigame has its own printer. In particular the frog game breaks
# lines on LF, bowling draws individual strings at fixed y coordinates,
# and the next two games use the regular dialogue engine.
FROGS = {
    0xf438: "How to play",
    0xf408: "The power meter is on the right.",
    0xf3e0: "Frog count: lower left.",
    0xf3b0: "Score: lower right.",
    0xf370: "Use the D-pad to aim\nthe frog's platform.",
    0xf338: "Hold Circle to build up power.",
    0xf2f8: "Release Circle to set the power\nand launch the frog.",
    0xf298: "Land on a lily pad to earn\nthe points printed on it.",
    0xf270: "The game ends on your last jump.",
    0xf208: "Check the goal at the start.\nReach it by your last jump!",
    0xf1f0: "That's it. Good luck!",
}

BOWLING = {
    0xd120: "How to bowl",
    0xd110: "Top right",
    0xd0f8: "Your score",
    0xd0e8: "Top left",
    0xd0c8: "Power meter",
    0xd0b8: "Bottom left",
    0xd090: "Direction of spin",
    0xd068: "As you move side to side,",
    0xd048: "press Circle at the right time",
    0xd028: "to pick a starting spot.",
    0xd000: "As you turn,",
    0xcfe0: "to aim your throw.",
    0xcfc0: "As the power meter moves,",
    0xcfa0: "to set your power.",
    0xcf78: "As you start your swing,",
    0xcf58: "use the directional buttons",
    0xcf38: "to add spin before release.",
    0xcf18: "Power and spin both affect",
    0xcef8: "how the ball curves.",
    0xcee0: "Find the right mix!",
    0xcec0: "The higher score wins",
    0xcea0: "after ten frames.",
}

MAZE = {
    0x17800: "How to play",
    0x17818: "The mini-map is at the top left.",
    0x17840: "The timer's at the top right.",
    0x17868: "Find your way out of the maze\nbefore time runs out.",
    0x178b8: "Press Up to move forward\none space.",
    0x178f0: "Stand still and press Circle\nto see the map.",
    0x17938: "The map only shows places\nyou've already been.",
    0x17978: "Press Left or Right\nto turn 90 degrees.",
    0x179c0: "Press Down to back up one space.",
    0x179f8: "Watch out for ghosts!\nTouch one and you're back\nat the start.",
    0x17a68: "Look for a switch on the floor.\nStep on it to activate it.",
    0x17ae0: "You need that switch to open\nthe gate in front of the exit.",
    0x17b40: "That's it. Good luck!",
    0x17b58: "Once you escape or time runs\nout, you can see your results.",
    0x17bb0: "The results screen retraces\nyour path through the maze.",
}

# A separate menu draws a sleepy heading above GAME START, TUTORIAL
# and OPTION at 0x1129bc. It uses the plain printer, not the script.
PILLOW_MODE = b"Pick a mode... *yawn*"


PILLOWS = {
    0x268c8: "First, the rules.",
    0x26860: "Team up with a partner.\nGrab pillows and quilts off\nthe floor and let them fly!",
    0x26830: "The team with the most\npoints wins.",
    0x267d8: "Earn points for each hit,\neach bonus item you pick up and\nthe stamina you have left.",
    0x26788: "Work with your partner to\nrack up points and win!",
    0x26768: "Now for the controls.",
    0x26730: "Press X near a pillow\nto pick it up.",
    0x266f0: "With a pillow in hand,\npress X to throw it.",
    0x266a8: "With your hands free,\npress Circle to jump.",
    0x26658: "Hold a pillow and press L1\nto use your character's\nspecial throw.",
    0x26630: "The hero doesn't have one.",
    0x265f0: "You can't use a special throw\nwhile the meter is red.",
    0x26598: "The meter fills over time.\nWhen it turns yellow, your\nspecial throw is ready!",
    0x26578: "That's it for pillow fights!",
}

PRIZES = (*range(186, 192), *range(211, 226))
PRIZE_TABLES = {2859: 0xe890, 3093: 0xe5c8}
DIRECT = {
    2108: {0x17e08: 'Press Circle.'},
    2336: {0x0b2c8: 'Press Circle.'},
    3093: FROGS,
    3364: BOWLING,
}
SCRIPT = {3457: MAZE, 3797: PILLOWS}
SOURCES = {
    2082: (26, '974aac5f994fe5da51452029bfd2b06182eeb5c5fdd426df695a6e34672c04f9'),
    2108: (228, '8db193475013debae413f47782c949e9edbb3527b7bacf2b4d67871eb0e52098'),
    2336: (189, 'fd67e794043ac47aa833b19cfdc5428bbfe8e81855530b629ddcf36e9b2f840e'),
    2525: (119, '0f6a3779245ab69bc46fca0b19dac43e8f5bb0291edb10b5ca275f270286e3e7'),
    2644: (215, '437e059de09bb66c5e2f82580fbb548ec536ef076422d31d01f7c1d9ecb67bff'),
    2859: (234, '764704cf890ce8dea0f62e3d632bc03658050bfdad76dec23bbe8ee9dd43c57b'),
    3093: (271, '59d7d82fcc9bd0b3f19e53944af195f897c7ac113b4dbfbc27695254ceff969c'),
    3364: (93, '99f7e42923434e8f86031a5c064dbf5bb57a56e1892547fd7912a08cef36b161'),
    3457: (340, '43351b12e7e03455e62de79eb00671439ef5613bb489eb0465b2f486010f1960'),
    3797: (136, 'e128dc7f46dc603396f2dd14a6b82c6a8638052ae66e4f371878786499fb7683'),
}


def put(data, offset, value, size=None):
    if size is None:
        size = (data.index(0, offset)-offset+8) & ~7
    end = offset+size
    if (not value or len(value) >= size or b'\0' in value
            or not data[offset] or any(data[data.index(0, offset, end):end])):
        raise ValueError(f"Minigame text doesn't fit at {offset:x}: {value!r}")
    data[offset:end] = value.ljust(size, b'\0')


def pillow_title(data):
    # The five animated pieces in arcade.pillows spell PI / LL / OW
    # and FIG / HT. Use one word space. Only change the horizontal
    # centers, keeping both pillows and the original 15-pixel offset.
    for base, shift in ((0x22b20, 15), (0x23f58, 0), (0x240e0, 0)):
        for i, (old, new) in enumerate(((125, 145), (205, 207), (285, 275),
                                        (375, 381), (485, 467))):
            pos = base + 24*i
            if struct.unpack_from('<II', data, pos) != (old+shift, 60):
                raise ValueError("Unexpected Pillow Fight title position")
            struct.pack_into('<I', data, pos, new+shift)


def fill(data, sector, lettering):
    for i, text in DIRECT.get(sector, {}).items():
        if max(map(len, text.split('\n'))) > 32 or len(text.split('\n')) > 5:
            raise ValueError(f'Long minigame label: {text}')
        put(data, i, text.encode('ascii'))
    for i, text in SCRIPT.get(sector, {}).items():
        if max(map(len, text.split('\n'))) > 32:
            raise ValueError(f'Long minigame message: {text}')
        put(data, i, lexicon.encode(text))
    if sector == 3797:
        put(data, 0x25a80, PILLOW_MODE, 32)
        pillow_title(data)
    if sector in PRIZE_TABLES:
        for i, item in enumerate(PRIZES):
            # Both displays center their prize by counting pairs of bytes.
            put(data, PRIZE_TABLES[sector]+32*i, lettering(inventory.ITEMS[item-1][0]), 32)


def replacements(iso, data5, checksum, lettering, *, dash_captions=False):
    patches = {}
    for sector, (size, digest) in SOURCES.items():
        address = data5+sector*menu.SECTOR
        iso.seek(address)
        data = bytearray(iso.read(size*menu.SECTOR))
        if hashlib.sha256(data).hexdigest() != digest or data[-4:] != checksum(data[:-4]):
            raise ValueError(f'Unknown minigame overlay {sector}')
        fill(data, sector, lettering)
        # The 100 m dash can freeze on a PS2 as the first PA caption appears.
        # Keep its original frame and audio calls, as in the v0.7.1 fix.
        # The translated prompt above and the other events work in both builds.
        if sector != 2108 or dash_captions:
            fieldday.install(data, sector)
            minivoices.install(data, sector)
        data[-4:] = checksum(data[:-4])
        patches[address] = data
    return patches
