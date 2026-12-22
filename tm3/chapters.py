"""Verified in-place additions to the DATA3 scripts, indexed by disc location."""
import csv
import functools
import hashlib
import re
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

import dialogue
import lexicon

ROOT = Path(__file__).resolve().parent/'story'/'chapters'
DATE_TABLES = (
    'parks', 'hilltop', 'shops', 'arcade', 'flea', 'bridge', 'gardens', 'cinema',
    'concert', 'theater', 'stars', 'department', 'electric', 'bowling', 'ice',
    'museum', 'aquarium', 'pool', 'dome', 'cruise', 'rides', 'beach', 'mountain',
    'expo', 'zoo', 'raincheck', 'specialdate', 'fair', 'fireworks', 'mikoshi',
)
# An entry can be one part of a line, split by a name, speech cue or icon.
FIELDS = ['locations', 'kind', 'speaker', 'bytes', 'source_sha256', 'translation']
GLYPH = rb'[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]'
WORDS = re.compile(rb'(?:' + GLYPH + rb'|\r)+')
FAMILY = bytes.fromhex('09 1b 21 39 00')
GIVEN = bytes.fromhex('09 1b 21 3a 00')
FULL_NAME = '{family} {given}'
# Chitose quizzes the player in English. A style command on each side
# distinguishes the answers spoken in English from ordinary Japanese.
LESSON_START = bytes.fromhex('8177 1a1b20010000')
LESSON_END = bytes.fromhex('1a1b20000000 8178')
LESSON = re.compile(LESSON_START + rb'(?:' + GLYPH + rb')+' + LESSON_END)
# These appear inside option text. Keep the exact command bytes and order,
# letting the words around a name move to suit English word order.
INSERT = re.compile(rb'\x0b\x1b?\x21[\x39-\x46]\0|\xf0[\x40-\x4f]|\x1a\x1b\x20[\0\1]\0\0')
# In replies addressed to the girl herself, English often uses "you".
# The game still evaluates her name. This silent pair tells the menu
# printer to let the translated line supply the pronoun instead.
DIRECT = b'\xce\x1f'
QUESTION = re.compile(rb'\x02\x22(.{4})\0((?:' + GLYPH + rb')+\x81\x48)\0', re.S)
# The Christmas exchange fills in an item name between two text runs.
EXCHANGE = (b'\x5f\x1b\x20\xfd\xff\0' + '『'.encode('cp932')
            + b'\x1b\x21\x0a\x0a\x21\x35\0\x07\x0c\x80'
            + '』を手に入れた'.encode('cp932') + b'\x5f\x1b\x20\xfe\xff\0')


def skipped_questions(source):
    """Internal labels behind an unconditional jump ending just after the NUL."""
    for match in QUESTION.finditer(source):
        if int.from_bytes(match[1], 'little') != match.end() - match.start():
            continue
        try:
            match[2].decode('cp932')
        except UnicodeDecodeError:
            continue
        yield match.span(2)


def compact(source, translated):
    """Blank only skipped labels when the normal ATP stream won't fit."""
    result = bytearray(translated)
    for start, end in skipped_questions(source):
        if result[start-7:end+1] != source[start-7:end+1]:
            raise ValueError(f"Unexpected translation in skipped label at {start}")
        result[start:end] = b'\x81\x40' * ((end-start)//2)
    return bytes(result)


class Entry(NamedTuple):
    start: int
    size: int
    digest: str
    kind: str
    text: str

    @property
    def end(self):
        return self.start + self.size


@functools.lru_cache(maxsize=1)
def index():
    locations = defaultdict(list)
    paths = sorted(ROOT.glob('*.csv'))
    for required in ('phone', 'birthday', *DATE_TABLES, 'tea', 'classes', 'field',
                     'tourneys', 'schoolfest', 'fieldtrip', 'graduation', 'candy',
                     'festive', 'january', 'homewalk', 'gifts', 'endings',
                     'chitose', 'hotaru', 'rika', 'companions', 'yukiko',
                     'mari', 'emi', 'serika', 'kazumi', 'earlywalk', 'development'):
        if ROOT/(required+'.csv') not in paths:
            raise ValueError(f"Missing {required}.csv in story/chapters")
    for path in paths:
        with path.open(encoding='utf-8', newline='') as fp:
            rows = csv.DictReader(fp)
            if rows.fieldnames != FIELDS:
                raise ValueError(f"Unexpected columns in {path.name}")
            for row in rows:
                if (not row['locations'].split() or int(row['bytes']) < 2
                        or not re.fullmatch(r'[0-9a-f]{64}', row['source_sha256'])):
                    raise ValueError(f"Malformed entry in {path.name} at row {rows.line_num}")
                for pair in row['locations'].split():
                    sector, pos = map(int, pair.split('/'))
                    item = Entry(pos, int(row['bytes']), row['source_sha256'],
                                 row['kind'], row['translation'])
                    locations[sector].append(item)
    for sector, records in locations.items():
        records.sort()
        if not records or records[0].start < 0 or any(
                a.size <= 0 or a.end > b.start for a, b in zip(records, records[1:])):
            raise ValueError(f"Overlapping translations at sector {sector}")
    return {s: tuple(v) for s, v in locations.items()}


@functools.lru_cache(maxsize=65536)
def replacement(kind, text, size, commands=()):
    if kind == 'alias':
        # The email picker compares the interior of each suggestion
        # with the player's name. It also saves the expanded brackets.
        if not re.fullmatch(r'[A-Za-z0-9 .-]{1,8}', text) or text != text.strip():
            raise ValueError(f"Invalid screen name {text!r}")
        label = b'\x81\x77' + lexicon.encode(text) + b'\x81\x78'
        if (size-len(label)) % 2:
            raise ValueError("Odd screen name padding")
        return label + dialogue.padding(size-len(label))
    if kind == 'full':
        if text.count(FULL_NAME) != 1 or text.count('\n') > 2:
            raise ValueError(f"Invalid player introduction {text!r}")
        before, after = text.split(FULL_NAME)
        data = (lexicon.encode(before) + FAMILY + b'\x81\x40' + GIVEN
                + lexicon.encode(after))
        return data + dialogue.padding(size-len(data))
    if kind in ('spoken', 'lesson'):
        # In mode 1 the printer reads Latin glyphs from CP932 directly.
        # Packed dialogue here consumes screen space without drawing ink.
        budget = size if kind == 'spoken' else size - len(LESSON_START) - len(LESSON_END)
        if (budget % 2 or len(text)*2 > budget or not text.strip()
                or not re.fullmatch(r"[A-Za-z ,.'!?]+", text)):
            raise ValueError(f"Invalid English phrase {text!r}")
        marks = {"'": '’', ' ': '　'}
        body = ''.join(marks.get(c, chr(ord(c)+0xfee0)) for c in text)
        data = body.ljust(budget//2, '　').encode('cp932')
        return data if kind == 'spoken' else LESSON_START + data + LESSON_END
    if kind == 'speaker':
        if size != 2 or text != ': ':
            raise ValueError("Invalid speaker marker")
        return dialogue.COLON
    if kind == 'direct':
        if (len(commands) != 1 or not re.fullmatch(rb'\x0b\x1b\x21[\x3d-\x44]\0', commands[0])
                or not text.strip() or text != text.strip() or '@' in text
                or not re.fullmatch(r'[ -z]{1,24}', text) or size % 2 != 1):
            raise ValueError(f"Invalid direct address {text!r}")
        data = commands[0] + DIRECT + lexicon.line(text)
        return data + dialogue.padding(size-len(data))
    if kind == 'choice':
        if (text.count('@') != len(commands) or not text.strip()
                or any(not INSERT.fullmatch(c) for c in commands)
                or not re.fullmatch(r'[ -z]+', text)):
            raise ValueError(f"Missing name or incorrect choice {text!r}")
        width = len(text)
        styled = any(c[0] == 0x1a for c in commands)
        if styled:
            if tuple(commands) != (LESSON_START[2:], LESSON_END[:-2]):
                raise ValueError("Missing arcade title switches")
            width -= 2
        for c in commands:
            if c.startswith(b'\x0b'):
                index = c[-2] - 0x3d
                if 0 <= index < len(lexicon.FAMILY):
                    names = [lexicon.FAMILY[index], lexicon.GIVEN[index]]
                    forms = [n+s for n in names for s in lexicon.SUFFIX]
                    forms.extend(lexicon.NICKNAMES[8*index:8*(index+1)])
                    width += max(map(len, forms)) - 1
                else:
                    width += 9  # player name
        if width > 24:
            raise ValueError(f"Long choice {text!r}")
        # Standalone dialogue punctuation also signals a space after
        # optional names. Menu fragments have no such implicit space.
        def fragment(part):
            if part in (',', '.'):
                return bytes((0xce, ord(part)))
            return lexicon.line(part)

        words = iter(text.split('@'))
        data = fragment(next(words))
        for command in commands:
            part = next(words)
            if command == LESSON_START[2:]:
                data += command + replacement('spoken', part, len(part)*2)
            else:
                data += command + fragment(part)
        if text.endswith('@') and commands[-1].startswith(b'\x0b'):
            # The name lookup uses the next English pair as a language tag.
            data += dialogue.padding(2)
        # An odd amount of padding includes a CR. Unlike the dialogue
        # printer, a choice would display this as a real line break.
        if (size-len(data)) % 2:
            raise ValueError(f"Odd choice padding {text!r}")
        return data + dialogue.padding(size-len(data))
    elif kind == 'title':
        if not re.fullmatch(r'[ -z]{1,22}', text) or size % 2:
            raise ValueError(f"Invalid event title {text!r}")
        data = lexicon.encode(text)
        return data + dialogue.padding(size-len(data))
    elif kind == 'exchange':
        if (size, text) not in ((2, '['), (14, '] added')):
            raise ValueError("Unexpected gift exchange fragment")
        return ''.join('　' if c == ' ' else chr(ord(c)+0xfee0) for c in text).encode('cp932')
    elif kind in ('notice', 'contact', 'banner'):
        if (not text.strip() or not re.fullmatch(r'[ A-Za-z!:]+', text)
                or (kind == 'contact') != text.startswith(': ')):
            raise ValueError(f"Unexpected item notice {text!r}")
        wide = ''.join('　' if c == ' ' else chr(ord(c)+0xfee0) for c in text)
        if len(wide)*2 > size or size % 2:
            raise ValueError(f"Long item notice {text!r}")
        return wide.ljust(size//2, '　').encode('cp932')
    elif kind == 'addressed':
        data = lexicon.addressed(text, size)
        return data + dialogue.padding(size-len(data))
    elif kind != 'line':
        raise ValueError(f"Unrecognized text kind {kind}")
    data = lexicon.encode(text)
    return data + dialogue.padding(size-len(data))


# These commands can occur inside a single dialogue box. A voice clip,
# a saved name or an icon does not start a fresh set of three lines.
INLINE = re.compile(
    rb'(?:[\x08\x0b]\x1b\x21[\x39-\x48]\0|\xf0[\x40-\x4f]'
    rb'|\x1a\x1b\x20[\x00\x01]\0\0'
    rb'|\x0b\x1b\x21\x02\x01\x21\x3c\0|\x09\x1b\x21\x39\0'
    rb'|\x0f\x1b\x20\x3c\0\0'
    rb'|\x1b\x21\x0a\x0a\x21[\x33-\x36]\0\x07[\x62-\x66]\x80'
    rb'|\x0c\x1b\x21[\x17-\x1a]\0\x1b\x20\0\0\0'
    rb'|\x70\x1b\x20\0\0\0\x20.\0\0\x22.{4}\0'
    rb'|(?:\x78(?:\x1b\x20.{3}){6}){2}\x70(?:\x1b\x20.{3}){2}\x1b\x21.\0'
    rb'(?:\x78(?:\x1b\x20.{3}){6})?)*', re.S)


def check_lines(source, sector, fragments):
    """Check the complete text box, including thoughts split by names or dates."""
    last = None
    depth = 0
    for start, end, text in fragments:
        if last is None or start-last > 128 or not INLINE.fullmatch(source, last, start):
            if depth:
                raise ValueError(f"Unclosed parenthesis at {sector}/{first}")
            first = start
            breaks = 0
        breaks += text.count('\n')
        if breaks > 2:
            raise ValueError(f"Dialogue exceeds three lines at {sector}/{first} through {start}")
        for mark in re.findall(r'[()]', text):
            depth += 1 if mark == '(' else -1
            if depth < 0:
                raise ValueError(f"Unexpected closing parenthesis at {sector}/{start}")
        last = end
    if depth:
        raise ValueError(f"Unclosed parenthesis at {sector}/{first}")


# A speaker normally has an opening quote whose translation is the
# English label marker. Serika's aside at the amusement park begins with
# a parenthesis instead. Keep the marker separate from any phrase code.
CAST = re.compile(rb'\x09\x1b\x21[\x49-\x52]\0\x7d\x04')


def aside(text, size):
    if not text.startswith(': (') or not text.endswith(')'):
        raise ValueError("Missing speaker or parentheses in a voiced aside")
    data = dialogue.COLON + lexicon.encode(text[2:])
    return data + dialogue.padding(size-len(data))


def after_name(source, p, translated=None):
    """A name, optional line break and a voice cue can precede one reply."""
    split = int(p >= 17 and source[p-17] == 13)
    cue = source[p-23-split:p]
    if p < 23 + split or not re.fullmatch(
            rb'\x08\x1b\x21[\x3a\x3c\x48]\0\x81\x41\r?'
            rb'\x70\x1b\x20\0\0\0\x20[\x3b-\x44]\0\0\x22.{4}\0',
            cue, re.S):
        return False
    # The earlier walk-home script uses a different set of
    # variables for the two girls and the player's name.
    if cue[3] == 0x3a:
        if cue[-9] not in (0x3b, 0x3e):
            return False
    elif cue[-9] < 0x3d:
        return False
    return (translated is None or
            translated[p-18-split:p-16] == lexicon.line(',') + b'\r'*split)


def final_names(source, entries):
    """Include the comma only when a name at the end of a sentence is printed.

    The game may suppress the entire call to the name printer. In that
    case an ordinary comma on the previous word would be left hanging.
    Attach it to the name, and keep the punctuation after it either way.
    The voice cue and the command for the name stay in their original slots.
    """
    changes = {}
    for left, right in zip(entries, entries[1:]):
        if (left.kind != 'line' or right.kind != 'line' or
                not left.text.endswith((', ', ',')) or
                right.text.removesuffix('\n') not in lexicon.ENDINGS):
            continue
        gap = source[left.end:right.start]
        if not re.fullmatch(rb'(?:(?:\x78(?:\x1b\x20.{3}){6}){2}'
                            rb'\x70(?:\x1b\x20.{3}){2}\x1b\x21.\0'
                            rb'(?:\x78(?:\x1b\x20.{3}){6})?)?'
                            rb'\x08\x1b\x21[\x3a\x3c\x48]\0', gap, re.S):
            continue
        prefix = left.text.rstrip(' ')[:-1]
        body = lexicon.encode(prefix) if prefix else b''
        end = lexicon.ending(right.text)
        changes[left.start] = body + dialogue.padding(left.size-len(body))
        changes[right.start] = end + dialogue.padding(right.size-len(end))
    return changes


def apply(source, sector, base):
    entries = index().get(sector)
    if not entries:
        return base
    check_lines(source, sector, ((r.start, r.end, r.text) for r in entries
                                 if r.kind in ('line', 'addressed', 'spoken', 'full')))
    result = bytearray(base)
    if sector == 1724:
        # The Christmas host's two Japanese glyphs have extra spacing.
        # In English the same command splits the packed pairs "Ho" and "st".
        host = bytes.fromhex('7d04 5f1b200b0000 90b6936b 091b215300 5f1b20000000 8175')
        for start in (3663, 3753, 3979, 4129, 4203):
            if not base.startswith(host, start-8):
                raise ValueError(f"Unexpected Christmas host label at {sector}/{start}")
            result[start-3] = 0
    endings = final_names(source, entries)
    for item in entries:
        original = source[item.start:item.end]
        if (item.size < 2 or len(original) != item.size
                or original != base[item.start:item.end]
                or hashlib.sha256(original).hexdigest() != item.digest):
            raise ValueError(f"Source text changed at {sector}/{item.start}")
        commands = tuple(INSERT.findall(original)) if item.kind in ('choice', 'direct') else ()
        words = INSERT.sub(b'', original) if commands else original
        if item.kind == 'full':
            parts = original.split(FAMILY + GIVEN)
            if len(parts) != 2 or not all(WORDS.fullmatch(part) for part in parts):
                raise ValueError(f"Missing player name at {sector}/{item.start}")
            words = b''.join(parts)
        if not (LESSON if item.kind == 'lesson' else WORDS).fullmatch(words):
            raise ValueError(f"Unexpected command at {sector}/{item.start}")
        if (item.kind == 'spoken') != (
                source[item.start-6:item.start] == LESSON_START[2:]
                and source[item.end:item.end+6] == LESSON_END[:-2]):
            raise ValueError(f"Incorrect English font at {sector}/{item.start}")
        if item.kind in ('choice', 'direct', 'alias'):
            # Rika's hand-warmer reply lacks its closing bracket on this
            # disc. Preserve the same byte count and the next option ID.
            missing = (sector, item.start, item.digest) == (
                874, 12573, 'aa67da26f5db7792cc270dc93e56c96f35817a752a1476e56d87be503f7f0291')
            # Two uncompressed motion tests also end their last
            # two labels at the terminator without a closing bracket.
            if (sector, item.start) in ((13249, 333), (13249, 348), (13273, 327), (13273, 342)):
                missing = item.digest in (
                    '3e6f9e34f30eaebfe82cf990f8e28d5c9129e5f51a93d0833a0ae4e78fd0ed13',
                    '3119026a7337a373560679bcd2b769b87131de792ec9a0bf46cb7a55a9936952')
            if not original.startswith(b'\x81\x77') or not (missing or original.endswith(b'\x81\x78')):
                raise ValueError(f"Bad menu at {sector}/{item.start}")
        if item.kind == 'alias' and not (sector == 642 and 778 <= item.start <= 2681):
            raise ValueError(f"Unexpected screen name at {sector}/{item.start}")
        if item.kind == 'speaker' and original != b'\x81\x75':
            raise ValueError(f"Bad speaker at {sector}/{item.start}")
        if item.kind == 'addressed':
            # The spoken player name, comma and voice cue can be separate
            # commands. The script can break the line after the comma.
            p = item.start
            if not after_name(source, p, result):
                raise ValueError(f"Missing optional player name at {sector}/{p}")
        if item.kind == 'notice' and (
                source[item.start-9:item.start] != b'\x5f\x1b\x20\xfd\xff\0\x07\x0c\x80'
                or source[item.end:item.end+6] != b'\x5f\x1b\x20\xfe\xff\0'):
            raise ValueError(f"Incorrect item notice at {sector}/{item.start}")
        if item.kind == 'banner' and (
                source[item.start-6:item.start] != b'\x5f\x1b\x20\xfd\xff\0'
                or source[item.end:item.end+6] != b'\x5f\x1b\x20\xfe\xff\0'):
            raise ValueError(f"Incorrect banner at {sector}/{item.start}")
        if item.kind == 'exchange':
            start = item.start - (6 if item.size == 2 else 18)
            if start < 0 or not source.startswith(EXCHANGE, start):
                raise ValueError(f"Incorrect gift exchange at {sector}/{item.start}")
        if item.kind == 'title' and (
                source[item.start-6:item.start] != b'\x5f\x1b\x20\xff\xff\0'
                or source[item.end:item.end+6] != b'\x5f\x1b\x20\xfe\xff\0'):
            raise ValueError(f"Incorrect title at {sector}/{item.start}")
        if item.kind == 'contact' and (
                not re.fullmatch(rb'\x5f\x1b\x20\xfd\xff\0\x0b\x1b\x21[\x3d-\x44]\0',
                                 source[item.start-11:item.start])
                or source[item.end:item.end+6] != b'\x5f\x1b\x20\xfe\xff\0'):
            raise ValueError(f"Incorrect contact notice at {sector}/{item.start}")
        if item.start in endings:
            result[item.start:item.end] = endings[item.start]
        elif (item.kind == 'line' and original.startswith(b'\x81i')
                and CAST.fullmatch(source[item.start-7:item.start])):
            result[item.start:item.end] = aside(item.text, item.size)
        else:
            result[item.start:item.end] = replacement(item.kind, item.text, item.size, commands)
    for cue in CAST.finditer(source):
        if not result.startswith(dialogue.COLON, cue.end()):
            raise ValueError(f"Missing English speaker marker at {sector}/{cue.end()}")
    return bytes(result)
