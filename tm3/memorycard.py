"""Startup, voice names (EVS) and memory card messages for SLPM-65080."""
import hashlib
import re
import struct

import lexicon
import menu


BOOT_HASH = '68e93fb99a054c0b74bfa10a4188df27d1281b92e8341b78ddca9e4e5d07b5a2'
EVS_START, EVS_END = 0x60e680, 0x60ec10
EVS_HASH = 'd787528fcd95e7cfc79f9443f90c4cb9bd9dee407cd7736fa082fc8ca49d9262'
POINTERS = 0x5fdd70
POINTER_HASH = '27c88ee01b97bd8c3d992826d91634b5f31838aaba895b560a93579582a5611a'
SETUP = (
    (0x30f78, 0x31138, '5bf5c308ccf3a39fc00ccc9b013945a10900bddfe0df098933a268f71d8a4470'),
    (0x32040, 0x32090, '7141c69287fed5e4a414bdc8e25d63c3accad1f42d8dbf3fa111dc672a5d845a'),
    (0x4e910, 0x4e938, '3f865fdfdfab6fe046be47414a43b51bd1246fb7f63466f6c132e9be9dc1146c'),
    (0x6beb8, 0x6bf14, '7364b944732b263e27aece6207d21a30f8e68d4e3bdb050477e177fae9fbeaa1'),
    (0x9d310, 0x9d578, 'dd1eb7efda86034659494c9359c6c323d63f042d49e61135e121c4bf2bb38561'),
    (0x9d5a8, 0x9d5d0, 'b7ad4a5b6dc4347bc64082aac9254289f8567c169248e4e6193973d22f16c399'),
)
BOOT = (
    'Checking memory card...',
    'Reading memory card...',
    'System data loaded from slot 1.',
    'System data loaded from slot 2.',
    'Could not \x13\x03load\x13\x07 system data.',
    'Skipping system data.',
    'No memory card inserted.\r',
    'Not enough space on the card in slot 1.\r',
    'Not enough space on the card in slot 2.\r',
    'Neither card has enough free space.\r',
    'Start without loading system data?'
)
EDITOR = (
    'Save your current EVS data.',
    'Load EVS data from a memory card.',
    'Create new EVS data.',
    'Edit how each girl says your name.',
    'Choose whose voice to edit.',
    'Use these pronunciations\rto create EVS data?',
    'Start the game without EVS?',
    'Creating EVS data...',
    'EVS data ready.',
    'Save your new EVS data?',
    'Playing',
    'Looking up the pronunciation...',
)
# The game adds "Slot 1" or "Slot 2" only to the first six messages.
VOICE = (
    ' - Checking card...',
    '\rSave EVS data here?',
    '\rOverwrite EVS data?',
    '\rLoad EVS data?',
    ' is not formatted.\rAll data will be lost.\rFormat this card?',
    ' is too full.\rSaving EVS data needs\rat least 1381 KB of\rfree space.',
    'Formatting...\rDo not insert or remove\rthe memory card.',
    'Save EVS data.\rChoose a card slot.',
    'Load EVS data.\rChoose a card slot.',
    'Saving EVS data...\rDo not insert or remove\rthe memory card.',
    'Loading EVS data...\rDo not insert or remove\rthe memory card.',
    'EVS data saved.',
    'EVS data loaded.',
    'Could not save EVS data.',
    'Could not load EVS data.',
    'Formatting failed.',
    'No memory card inserted.',
)


def verify(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Unexpected memory card data')


def put(data, start, end, value):
    """Keep the old address, colour controls, arguments and room for a NUL."""
    old = data[start:end]
    if isinstance(value, str):
        value = value.encode('ascii')
    tokens = rb'%[csdX]|\x13.'
    if (not 0 <= start < end <= len(data) or not 0 < len(value) < end-start
            or 0 in value or 0 not in old or any(old[old.index(0):])
            or re.findall(tokens, old) != re.findall(tokens, value)):
        raise ValueError(f'Check memory card string at {start:x}')
    data[start:end] = value.ljust(end-start, b'\0')


def labels(data, pointers, base, low, end, words, width):
    """Each table runs from the last string in its bank to the first."""
    if len(pointers) != len(words):
        raise ValueError('Wrong number of card messages')
    for address, text in zip(pointers, words):
        start = address-base
        if not low <= start < end or max(map(len, text.split('\r'))) > width:
            raise ValueError(f'Check prompt at {address:x}')
        put(data, start, end, text)
        end = start
    if end != low:
        raise ValueError('Incomplete card messages')


def boot(data):
    verify(data, BOOT_HASH)
    table = struct.unpack_from('<11I', data, 0x1738)
    labels(data, table[:6], 0x100000, 0x1820, 0x1990, BOOT[:6], 40)
    labels(data, table[6:], 0x100000, 0x1990, 0x1b28, BOOT[6:], 40)
    # The choice of format depends on which of the two files need space.
    put(data, 0x1768, 0x1790, 'System data needs at least 112 KB.')
    put(data, 0x1790, 0x17b8, 'Game saves need at least 160 KB.')
    put(data, 0x17b8, 0x17d8, 'Start anyway?')
    put(data, 0x1b28, 0x1b30, '   No')
    put(data, 0x1b30, 0x1b38, ' Yes')
    put(data, 0x1b38, 0x1b60, '%s%s\r%s\r%s')
    put(data, 0x1b60, 0x1b80, '%s%s\r%s')


def setup(data, lettering):
    for start, end, digest in SETUP:
        verify(data[start:end], digest)
    put(data, 0x30f78, 0x30fb8, '\x13\x03Wait!\x13\x07 Do not insert or remove\rthe memory card.')
    put(data, 0x30fb8, 0x30ff8, 'No memory card inserted.')
    put(data, 0x30ff8, 0x31068, ' is too full.\rA game save needs at least 160 KB.')
    put(data, 0x31068, 0x31100, ' is too full.\rSystem data needs at least 112 KB.')
    put(data, 0x31100, 0x31138, ' is not formatted.')
    # The PS2 browser breaks the title at byte 20. Only the numbered
    # save title runs through the game's full-width conversion first.
    put(data, 0x32040, 0x32068, 'Tokimemo 3Save %d')
    put(data, 0x32068, 0x32090, lettering('Tokimemo 3System'))
    put(data, 0x4e910, 0x4e938, 'No match for this reading.')
    for i, name in enumerate(lexicon.GIVEN[:8]):
        addr = struct.unpack_from('<I', data, 0x6bebc+4*i)[0]-0x100000
        if addr != 0x9d380-i*16:
            raise ValueError('Wrong EVS name slot')
        put(data, addr, addr+16, name)
    put(data, 0x9d390, 0x9d3a0, b"\x13\x27New")
    labels(data, struct.unpack_from('<12I', data, 0x6bee4), 0x100000,
           0x9d3a0, 0x9d578, EDITOR, 42)
    put(data, 0x9d5a8, 0x9d5c0, b'\x13\xa7%cName: %s %s')
    put(data, 0x9d5c0, 0x9d5d0, b'\x13\xa7%cNick: %s')


# The older card screen uses two printers. Prompts at 0x313b20
# are passed to the pair-based dialogue buffer. Slot labels and
# formatted dates are ordinary byte strings with colour controls.
NOTICES = (
    (0x60ec50, 'Saving...'), (0x60ec68, 'Save failed.'),
    (0x60ec80, 'Loading...'), (0x60ec98, 'Load failed.'),
    (0x60ecb0, 'Damaged data.'), (0x60ecc8, 'Formatting card...'),
    (0x60ece8, 'Format failed.'), (0x60ed08, 'Checking files...'),
    (0x60ed28, 'Save?  Yes / No'), (0x60ed48, 'Format card?  Yes / No'),
    (0x60ed68, 'Load?  Yes / No'),
)
STATUS = (
    (0x60edc0, '\x13%cSlot 1'), (0x60edd0, '\x13%cSlot 2'),
    (0x60ede0, '\x13\x07Save'), (0x60edf0, '\x13\x0fLoad'),
    (0x60ee00, '\x13\x0fSave'), (0x60ee10, '\x13\x07Load'),
    (0x60ee20, 'Free: ----'), (0x60ee38, 'Free: %d'),
    (0x60ee48, '\x13\x08?'), (0x60ee50, '\x13\x07Empty'),
    (0x60ee58, '\x13\x07Used'), (0x60ee60, '\x13\x01OK'),
    (0x60ee68, '\x13\x03Bad'), (0x60ee70, '\x13\x08Empty'),
    (0x60ee78, '\x13\x08Used'), (0x60ee80, '\x13\x0bBad'),
)
DETAILS = ((0x60eec8, '\x13\x03Damaged file'), (0x60eee8, '%X/%X/%X\r  %X:%X:%X'))


def other_screens(iso, elf, lettering):
    result = {}

    def checked(start, end, digest):
        offset = elf+start-menu.BIAS
        iso.seek(offset)
        data = bytearray(iso.read(end-start))
        verify(data, digest)
        result[offset] = data
        return data

    for group, end, digest in (
            (NOTICES, 0x60ed90, '395cf6c467faea4825d9e965d0270538ce1c583f64dbcd5c8ccd24f34230e728'),
            (STATUS, 0x60ee88, 'c412339c6e56b0e165a4000c09ee038ebb157a7e60d7245df8fbdb5e086f3450'),
            (DETAILS, 0x60ef10, 'db8cf61aed06cd4a8d77058fa7720c0dfb66a8cafdf4dbce69cf077e4e9bf511')):
        start = group[0][0]
        data = checked(start, end, digest)
        for i, (p, text) in enumerate(group):
            limit = group[i+1][0] if i+1 < len(group) else end
            value = lexicon.encode(text) if group is NOTICES else text
            put(data, p-start, limit-start, value)
    # Default icon.sys titles. Keep the fixed 20-byte first line
    # and the full-width file number, including both brackets.
    title = lettering('Tokimemo 3')
    if len(title) != 20:
        raise ValueError('Bad memory card title length')
    for start, size, digest in (
            (0x5feda0, 24, 'fbc737677672404966241a73497d9a7bc3253e8682b2a4711407e78aade59761'),
            (0x60efc8, 32, '51044db667ea9eeb1861e206b746261203913f48847590f74f237c12a7cce45e')):
        data = checked(start, start+size, digest)
        data[:20] = title
    return result


def voice(data, pointers, lettering):
    verify(data, EVS_HASH)
    verify(pointers, POINTER_HASH)
    labels(data, struct.unpack_from('<17I', pointers, 4), EVS_START,
           0, 0x60eab8-EVS_START, VOICE, 25)

    def field(start, end, text):
        put(data, start-EVS_START, end-EVS_START, text)

    field(0x60eac0, 0x60eae8, lettering('Tokimemo 3EVS'))
    field(0x60eb08, 0x60eb18, b'\x13\x80%cSlot %s%s')
    field(0x60eb18, 0x60eb20, '1')
    field(0x60eb20, 0x60eb28, '2')
    field(0x60ebd0, 0x60ebe0, 'Updated')
    field(0x60ebe0, 0x60ec00, b'\x13\x80%cName: %s %s\rNick: %s')
    field(0x60ec00, 0x60ec10, b'\x13\x83%cBad data')


def replacements(iso, elf, data5, checksum, lettering):
    first = data5+1664*menu.SECTOR
    iso.seek(first)
    block = bytearray(iso.read(4*menu.SECTOR))
    boot(block)
    block[-4:] = checksum(block[:-4])
    iso.seek(elf+POINTERS-menu.BIAS)
    pointers = iso.read(18*4)
    second = elf+EVS_START-menu.BIAS
    iso.seek(second)
    messages = bytearray(iso.read(EVS_END-EVS_START))
    voice(messages, pointers, lettering)
    return {first: block, second: messages, **other_screens(iso, elf, lettering)}
