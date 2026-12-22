"""Compress English dialogue and menu labels without moving script commands."""
import csv
import functools
import hashlib
import re
import struct
from pathlib import Path

import runtime

FAMILY = ('Makihara', 'Kawai', 'Oda', 'Aizawa', 'Tachibana', 'Shinjo',
          'Watarai', 'Izumi', 'Shiratori', 'Yabe')
GIVEN = ('Yukiko', 'Rika', 'Mari', 'Chitose', 'Emi', 'Serika',
         'Kazumi', 'Hotaru', 'Masaki', 'Takuo')
# The index in the game's relationship byte matters, including all eight
# nicknames per girl. Retain affectionate, playful and formal options.
NICKNAMES = (
    'Maki', 'Princess Yuki', 'Yuki-tan', 'Yuki-chan', 'Yukki', 'Yukko', 'Yukko-tan', 'Yukko-chan',
    'Rika-tan', 'Rika-chin', 'Rikacchi', 'Rikappi', 'Rika-P', 'Princess Rika', 'Rika-pon', 'Doc',
    'Mari-tan', 'Mari-chin', 'Princess Mari', 'Marippe', 'Marilyn', 'Lady Mari', 'My Queen', 'Mari-sama',
    'Chii', 'Chii-chan', 'Chitose-tan', 'Chitose-chin', 'Chitocchi', 'Princess Chii', 'Chitorin', 'Chitoyan',
    'Emmy', 'Emi-tan', 'Emicchi', 'Princess Emi', 'Emi-pon', 'Emirin', 'Tacchi', 'Master',
    'Setchin', 'Serika-tan', 'Serikacchi', 'Princess Seri', 'Seri-tan', 'Seri-chan', 'Seri-pon', 'Big Sis',
    'Kazu-chan', 'Kazu-P', 'Kazumi-tan', 'Kazumi-chin', 'Princess Kazu', 'Kazurin', 'Watapon', 'Boss',
    'Hotaryun', 'Hotarin', 'Hotaru-tan', 'Princess Hotaru', 'Hotarun', 'Hokkyun', 'Hotchi', 'Lady Hotaru',
)
SUFFIX = ('-san', '-chan', '-kun', '', '-kun', '-sama', '-dono', '-shi')
WORDS = Path(__file__).resolve().parent/'story'/'phrases.csv'
# The sixth LOAD entry on this disc is empty. The non-loaded VU overlay
# placeholders are zero on disk. Map only that unused area below .text,
# above the largest of the game's 0x100000 overlays (417 sectors).
HEADER = 52 + 5*32
OFFSET, ADDRESS, SIZE = 0x43e700, 0x1d5000, 0x2970
DECODER, NAMES, PROGRAM, WIDE = 0x2000, 0x2200, 0x2300, 0x2800
DIALOGUE, CASE = 0x28b8, 0x28fc
PREVIOUS = 0x22d0
PLAYER_SUFFIX = NAMES + 184
# Ends of sentences such as "Hey, Ito-kun." The grammar of the
# line is unchanged if the player switches off name pronunciation.
# The display call at 251868 recognizes these six suffixes by their
# locations, so the usual phrase matcher must never pick them.
PUNCTUATION = 0x1f36
ENDING_OFFSET = 0x1f76
ENDINGS = ('.', '!', '?', '...', '... ', '...!')
# DF 01..3A select the first letter or phrase of a reply that can follow
# a spoken player name. Each table entry is an ordinary two-byte code.
# Short phrases let even the tightest replies keep the name optional.
INITIALS = 0x1f8c
STARTS = tuple('abcdefghijklmnopqrstuvwxyz') + (
    'Despicable.', 'all ', 'ar', 'ba', 'can', 'do', 'fa', 'good',
    'great', 'have', 'her', 'ho', 'if', 'it', "it's", "let's ",
    'no', 'of ', 'sm', 'sorry', 'stay ', 'th', "that's ", "you're ",
    'we', 'wh', 'what ', 'you', 'you ', 'you know', "you're", "you've ",
)


@functools.lru_cache(maxsize=1)
def dictionary():
    bank = bytearray()
    codes = {}
    trie = {}

    def add(text):
        if text == '':
            return bytes(2)
        if text in codes:
            return codes[text]
        if not re.fullmatch(r'[ -z]{2,20}', text):
            raise ValueError(f"Invalid phrase {text!r}")
        # Halfword offsets 0..10FF use leads CF..DF. A zero trail would
        # prematurely terminate a string in one of the game's copy paths.
        if len(bank) % 512 == 0:
            bank.extend(bytes(2))
        token = (0xcf00 + len(bank)//2).to_bytes(2, 'big')
        bank.extend(text.encode('ascii') + bytes(1))
        if len(bank) % 2:
            bank.append(0)
        if len(bank) > PUNCTUATION:
            raise ValueError("English phrase list exceeds space")
        codes[text] = token
        node = trie
        for char in text:
            node = node.setdefault(char, {})
        node[None] = token
        return token

    # Saves can store an encoded alias, including the 'Chi' in
    # 'E China'. Keep that token in its old slot and put the revised
    # nickname 'Chii' in the phrase bank. The relationship ID is unchanged.
    forms = FAMILY + GIVEN + NICKNAMES + SUFFIX
    for form in forms:
        add('Chi' if form == 'Chii' else form)
    with WORDS.open(encoding='utf-8', newline='') as fp:
        for word, in csv.reader(fp):
            add(word)
    names = b''.join(add(t) for t in forms)
    bank.extend(bytes(ENDING_OFFSET-len(bank)))
    for value in ENDINGS:
        bank.extend(value.encode('ascii') + bytes(2-len(value)%2))
    if len(bank) != INITIALS:
        raise ValueError('Invalid name endings')
    return bytes(bank), names, trie


def ending(text):
    """A final punctuation mark can be followed by one line break."""
    word = text.removesuffix('\n')
    offset = ENDING_OFFSET
    for value in ENDINGS:
        if value == word:
            code = (0xcf00+offset//2).to_bytes(2, 'big')
            return code + (b'\r' if text != word else b'')
        offset += len(value)+2-len(value)%2
    raise ValueError(f'Unexpected name ending {text!r}')


@functools.lru_cache(maxsize=65536)
def line(text):
    """Minimum number of two-byte units. Prefer pairs to isolated letters."""
    if text in (',', '.'):
        # Preserve the two punctuation markers after optional spoken names.
        return bytes((0xa6 if text == ',' else 0xa7, 32))
    n = len(text)
    trie = dictionary()[2]
    out = [b''] * (n+1)
    for i in range(n-1, -1, -1):
        if i+1 < n:
            a, b = ord(text[i]), ord(text[i+1])
            best = bytes((0x90+(a >> 1), (a & 1)*128+b)) + out[i+2]
        else:
            best = bytes((0xce, ord(text[i]))) + out[i+1]
        if len(out[i+1])+2 < len(best):
            best = bytes((0xce, ord(text[i]))) + out[i+1]
        node = trie
        for j in range(i, n):
            node = node.get(text[j])
            if node is None:
                break
            if None in node and len(out[j+1])+2 < len(best):
                best = node[None] + out[j+1]
        out[i] = best
    return out[0]


def encode(text):
    if not text.strip() or not re.fullmatch(r"[ -z…\n]+", text):
        raise ValueError(f"Unsupported English: {text!r}")
    lines = text.replace('…', '...').split('\n')
    if len(lines) > 3 or max(map(len, lines)) > 36:
        raise ValueError(f"Check line wrapping: {text!r}")
    return b'\r'.join(line(t) for t in lines)


def addressed(text, size):
    """Encode the standalone sentence. Only its initial changes after a name."""
    encode(text)  # Apply the ordinary character, line and width checks.
    if not re.match('[A-Z]', text):
        raise ValueError(f"Expected a sentence after an optional name: {text!r}")
    first, *rest = text.replace('…', '...').split('\n')
    tail = b''.join(b'\r'+line(t) for t in rest)
    options = []
    for i, prefix in enumerate(STARTS, 1):
        if first.startswith(prefix[0].upper()+prefix[1:]):
            code = bytes((0xdf, i)) + line(first[len(prefix):]) + tail
            # One byte alone cannot hold a silent fill marker.
            if len(code) == size or len(code) <= size-2:
                options.append(code)
    if not options:
        raise ValueError(f"No room for reply to player: {text!r}")
    return min(options, key=len)


def punctuation():
    """Marks that cannot by themselves replace an unspoken name."""
    japanese = '　、。，．：；？！ー～…‥（）「」'.encode('cp932')
    # Fixed pairs, single letters, ellipses and silent padding all
    # appear in the script. The six name endings intentionally print
    # even without a name, so they stay out of this list.
    pairs = bytes.fromhex('a620 a720 ad20 a0a0 afa0 a72e ce21 ce3f ce02 ce03')
    dots = line('...')
    if len(dots) != 2:
        raise ValueError('Ellipsis must fit one token')
    table = japanese + pairs + dots + bytes(2)
    if len(table) > ENDING_OFFSET-PUNCTUATION:
        raise ValueError('Name punctuation table exceeds allocation')
    return table


def payload():
    bank, names, _ = dictionary()
    starts = b''.join(line(s) for s in STARTS)
    decoder = struct.pack(f'<{len(runtime.DECODER)}I', *runtime.DECODER)
    code = struct.pack(f'<{len(runtime.CODE)}I', *runtime.CODE)
    # The choice and banner path accepts only full-width characters.
    # Index by ASCII byte minus 32. CP932 uses a curved apostrophe.
    symbols = {' ': '　', "'": '’', '"': '”'}
    wide = ''.join(symbols.get(chr(i), chr(i + 0xfee0))
                   for i in range(32, 123)).encode('cp932')
    narrow = struct.pack(f'<{len(runtime.DIALOGUE)}I', *runtime.DIALOGUE)
    previous = struct.pack(f'<{len(runtime.PREVIOUS)}I', *runtime.PREVIOUS)
    case = struct.pack(f'<{len(runtime.CASE)}I', *runtime.CASE)
    if (len(names) != 184 or PROGRAM + len(code) > WIDE or WIDE + len(wide) > DIALOGUE
            or DIALOGUE + len(narrow) > CASE or CASE + len(case) > SIZE
            or len(bank) > INITIALS or len(starts) != 116 or INITIALS + len(starts) != DECODER
            or DECODER + len(decoder) != NAMES):
        raise ValueError("Incorrect English table or code size")
    endings = b''.join(line(suffix) + b'\0\0' for suffix in ('-kun', '-san'))
    if len(endings) != 8:
        raise ValueError("Player honorifics must each fit one token")
    students = b''.join(line(s).ljust(8, b'\0') for s in ('Girl', 'Boy'))
    symbols = punctuation()
    if any(bank[PUNCTUATION:ENDING_OFFSET]):
        raise ValueError('Name punctuation overlaps phrase data')
    bank = bank[:PUNCTUATION] + symbols + bank[PUNCTUATION+len(symbols):]
    head = bank.ljust(INITIALS, b'\0') + starts + decoder + names + endings + students
    if len(head) != PREVIOUS or len(head) + len(previous) > PROGRAM:
        raise ValueError("Unexpected previous line lookup size")
    head += previous
    blob = head.ljust(PROGRAM, b'\0') + code
    blob = (blob.ljust(WIDE, b'\0') + wide).ljust(DIALOGUE, b'\0') + narrow
    return blob.ljust(CASE, b'\0') + case


def first_name_left(iso, elf):
    """Match spoken names on saves with reversed written names and normal EVS.

    Each row has five (name, honorific) pointer pairs. Only the first
    pointer of a surname or given-name pair changes. Leave the save,
    nickname, silent forms and EVS voice selection alone.
    """
    start = elf + 0x426608 - 0x1d7f00
    rows = ('-SSNN', '-GNNN', '-SSNN', 'SSSN_', 'SSSGN', 'SSSNN', '-GGNN', '-SSGN')
    pointers = {'S': 0x9322b8, 'G': 0x9322bf, 'N': 0x9322c6, '-': 0x603250, '_': 0}
    swap = {'S': 'G', 'G': 'S'}
    result = {}
    iso.seek(start)
    for i, kind in enumerate(''.join(rows)):
        pair = iso.read(8)
        if len(pair) != 8 or struct.unpack_from('<I', pair)[0] != pointers[kind]:
            raise ValueError(f"Unexpected player name pointer at index {i}")
        if kind in swap:
            result[start + i*8] = struct.pack('<I', pointers[swap[kind]])
    return result


def install(iso, elf):
    result = {}
    def put(relative, original, new):
        iso.seek(elf + relative)
        if len(new) != len(original) or iso.read(len(original)) != original:
            raise ValueError(f"Unexpected text engine bytes at {relative:#x}")
        result[elf + relative] = new

    put(HEADER, struct.pack('<8I', 1, 0x43e480, 0, 0x77c850, 0, 0, 7, 4),
        struct.pack('<8I', 1, OFFSET, ADDRESS, ADDRESS, SIZE, SIZE, 5, 0x80))
    put(OFFSET, bytes(SIZE), payload().ljust(SIZE, b'\0'))
    # Convert one packed token at a time for the two centered text modes.
    # Their buffer and draw calls still expect full-width characters.
    offset = 0x30f2d8 - 0x1d7ec0
    iso.seek(elf + offset)
    original = iso.read(64)
    if hashlib.sha256(original).hexdigest() != '5adcdab09e647548a48d5c483f52933d5384c1b114d6d3da4233d304ac59be27':
        raise ValueError("Unexpected announcement routine")
    put(offset, original, struct.pack('<16I', *runtime.BANNER))
    # Each girl can address the player in five ways. Keep the original
    # pointers to the player's family, given or chosen name and translate
    # only the separate honorific, even when she says nothing else.
    for index, suffix in enumerate((' kk  ', ' k   ', ' kk  ', '     ',
                                    'ssss ', '     ', ' kk  ', ' kkk ')):
        for level, kind in enumerate(suffix):
            if kind == ' ':
                continue
            old = 0x603228 if kind == 'k' else 0x603238
            new = ADDRESS + PLAYER_SUFFIX + (0 if kind == 'k' else 4)
            put(0x42660c - 0x1d7f00 + 40*index + 8*level,
                struct.pack('<I', old), struct.pack('<I', new))
    # The full-width inline path needs space for up to 15 characters
    # plus a NUL. Verify the spare writable area used by this routine.
    iso.seek(elf + 0x612ad8 - 0x1d7f00)
    if iso.read(40) != bytes(40):
        raise ValueError("Unexpected name scratch space")

    def hook(site, target, old, delay=None):
        op = (0x0c000000 if delay is None else 0x08000000) | (target >> 2)
        fmt = '<I' if delay is None else '<II'
        patch = (op,) if delay is None else (op, delay)
        put(site-0x1d7ec0, struct.pack(fmt, *old), struct.pack(fmt, *patch))

    hook(0x1e93d0, ADDRESS + DECODER, (0x90870000, 0x24840001), 0x90870000)
    hook(0x30eeb8, 0x1d7300, (0x8e240000, 0x92030000), 0x8e240000)
    hook(0x256950, 0x1d7314, (0xa2240000, 0x26310001), 0x02002825)
    hook(0x256e5c, 0x1d73c8, (0x0c095b88,))
    hook(0x256818, 0x1d73f0, (0x0c095b88,))
    hook(0x297040, 0x1d7580, (0x0c095b42,))
    hook(0x256ba8, 0x1d75e0, (0x10000004, 0), 0)
    # The nickname menu first renders each entry to a 32-byte temporary
    # for comparison. Copy its original packed form into the generated
    # option list so that it still fits and is decoded once on display.
    hook(0x249df4, 0x1d7620, (0x0c095b42,))
    hook(0x249e04, 0x1d7644, (0x0c0abbdb,))
    # The nickname picker uses up to three columns. Give each English
    # letter half of a cell, including the blank columns between names.
    hook(0x252648, 0x1d76f0, (0x0c0c37ec,))
    hook(0x252658, 0x1d7670, (0x0c0c3ab0,))
    hook(0x20a340, 0x1d7770, (0x3c020072, 0x27bdfe80), 0x3c020072)
    for site, old, new in ((0x249e44, 0x03a0282d, 0x0240282d),
                           (0x249e78, 0x03a0202d, 0x0240202d)):
        put(site-0x1d7ec0, struct.pack('<I', old), struct.pack('<I', new))
    return result
