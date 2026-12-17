"""Graduation records and system data in the ending overlay."""
import hashlib
import struct

import extras
import lexicon


TITLE = 0x60e528
TITLE_SIZE = 160
TITLE_HASH = 'b76bd093699efd733f2a47d50b56903e456584d52a8199e43e306ae7348b780e'
RECORDS = (
    'Save graduation data.\rChoose a card slot.',
    'Checking memory card...',
    'Save graduation data.\rChoose a file.',
    'Save to file ',
    'Overwrite file ',
    'Saving...\rDo not insert or remove\rthe memory card.',
    'Graduation record saved.',
    'Could not save\rgraduation record.',
    'Card not formatted.\rFormatting erases data.\rFormat this card?',
    'Formatting...\rDo not insert or remove\rthe memory card.',
    'Formatting failed.',
    'Quit without saving\rgraduation data?',
    'No memory card inserted.',
    'Not enough space.\rA graduation record\rneeds at least 86 KB\rof free space.',
)

SYSTEM = (
    'Save system data?',
    'Save system data.\rChoose a memory card slot.',
    'No memory card inserted.',
    '\rChecking memory card...',
    '\rSave system data to this card?',
    '\rNot enough space. System data\rneeds at least 112 KB of free space.',
    'Saving system data...\rDo not insert or remove the memory card.',
    '\rSystem data saved.',
    'Could not save system data.',
    '\rCard not formatted. All data will be lost.\rFormat this card?',
    'Formatting...\rDo not insert or remove the memory card.',
    '\rFormatting failed.',
    '\rUpdate the system data on this card?',
    'Updating system data...\rDo not insert or remove the memory card.',
    '\rSystem data updated.',
    'Could not update system data.',
)
PREFIXED = (4, 5, 6, 8, 10, 12, 13, 15)
# Leave room for the pointing hand to the right of the active button.
ANSWERS = (' Yes', '   No', 'Slot 1', '   Slot 2')
REGIONS = (
    (0x7038, 0x706c, '57cd0416f36c2f58e04f26da1a9ba27b95aa6df7f80ea98cd8f17d03ffc50051'),
    (0x82f40, 0x82f7c, 'c6911dfa5f472f3c99aa973986d965f2d3d835fb1878929a33e41dd921417369'),
    (0x8ac58, 0x8acb0, '5d604f9760887d4984df14b19a247904de9392a56563089bc7ce31897cc0f512'),
    (0x93930, 0x94260, 'efcf3be00f62f906956eb6028fb157d46a60aa2f896d79dbb76bfaad24226887'),
)


def wide(text):
    return ''.join('　' if c == ' ' else chr(ord(c)+0xfee0) for c in text).encode('cp932')


def titles(data):
    """Names shown by the graduation picker, stored in newly created records."""
    if hashlib.sha256(data).hexdigest() != TITLE_HASH:
        raise ValueError('Unexpected graduation titles')
    # The Rename editor counts and erases two bytes at a time. It
    # accepts at most 12 wide characters, including the prefix.
    prefix = wide('Grad ')
    for i, name in enumerate(reversed(lexicon.GIVEN[:8])):
        value = wide(name)
        if len(prefix)+len(value) > 24:
            raise ValueError('Graduation label exceeds the save field')
        extras.replace(data, 16*i, 16*i+16, value)
    # Keep the original blank string for records without a partner.
    extras.replace(data, 144, TITLE_SIZE, prefix)


def localize(data):
    for start, end, digest in REGIONS:
        if hashlib.sha256(data[start:end]).hexdigest() != digest:
            raise ValueError(f'Unexpected graduation record data at {start:x}')

    def table(base, end, words, width):
        for i, line in enumerate(words, 1):
            p = struct.unpack_from('<I', data, base+i*4)[0]-0x100000
            if (not 0x93930 <= p < end or '%' in line or not line
                    or max(map(len, line.split('\r'))) > width):
                raise ValueError(f'Bad graduation prompt {p:x}')
            extras.replace(data, p, end, line.encode('ascii'))
            end = p

    table(0x82f40, 0x93c50, RECORDS, 24)
    table(0x8ac58, 0x94160, SYSTEM, 42)
    # The system save dialog adds the slot number to these eight prompts.
    if tuple(i for i, t in enumerate(SYSTEM, 1) if t.startswith('\r')) != PREFIXED:
        raise ValueError('Unexpected slot number on a system save prompt')
    for pos, size, label in zip((0x94170, 0x94168, 0x94188, 0x94178), (8, 8, 16, 16), ANSWERS):
        extras.replace(data, pos, pos+size, label.encode())
    extras.replace(data, 0x94198, 0x941b8, b'\x13\x80%cMemory card slot %s%s')
    extras.replace(data, 0x941b8, 0x941c0, b'1')
    extras.replace(data, 0x941c0, 0x941c8, b'2')
    extras.replace(data, 0x93ca8, 0x93cc0, b'\x13\x03Damaged data')

    # For the two numbered questions the original says "1 [save here?]".
    # Reverse just the two print arguments, then leave the result narrow.
    # No change to the selected file, confirmation or card operation.
    extras.replace(data, 0x93c98, 0x93ca0, b'%s%d?')
    struct.pack_into('<I', data, 0x704c, 0x92290067)  # lbu t1,0x67(s1)
    struct.pack_into('<I', data, 0x7058, 0x8ce62f40)  # lw a2,0x2f40(a3)
    struct.pack_into('<I', data, 0x7060, 0x2527fff1)  # addiu a3,t1,-15
    struct.pack_into('<I', data, 0x7064, 0)           # omit widening

    # Display titles only. The card browser breaks at byte 20, after
    # ten wide letters. Only the graduation writer widens its own "%d".
    extras.replace(data, 0x93c58, 0x93c80, b'Tokimemo 3Grad File %d')
    extras.replace(data, 0x941e0, 0x94210, wide('Tokimemo 3System'))
