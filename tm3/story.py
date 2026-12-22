"""Read SLPM-65080, extract story candidates or build a separate preview ISO."""
import argparse
import csv
import hashlib
import os
import re
import struct
import tempfile
from pathlib import Path

import activities
import arcade
import atp
import bios
import captions
import chapters
import cinema
import dialogue
import afterwords
import exhibitions
import extras
import gameweb
import hobbies
import inventory
import latin
import lexicon
import webart
import menu
import memorycard
import scenery
import placards
import signs
import minigames
import minivoices
import models
import monologues
import newyear
import options
import places
import posters
import profiles
import school
import schoolhall
import topics

ROOT = Path(__file__).resolve().parent
SHA256 = '4d01b6f3feabb7b990f0704ef22b6f9a308805cd4484067d696e9922cf57425b'
SECTOR = 2048
# All locations are specific to the exact ISO above. DATA3 offsets in the
# executable count sectors from DATA3.BIN, not from the start of the disc.
ELF = 382 * SECTOR
DATA3 = 1886190 * SECTOR
DIRECTORIES = ((0x199008, 0x19A748), (0x19B360, 0x1B2468), (0x41D4C0, 0x422870))
DATA5 = 1899754 * SECTOR
DATES = (0, 4, 8, 14, 20, 24, 36, 44, 51, 55, 80, 100, 109, 132, 139, 148,
         155, 161, 166, 172, 176, 185, 194, 200, 208, 215, 221, 225, 334, 336, 371)
CLUBS = range(1113, 1133)
# The motion, scene and minigame tests at directory indices 1767..1790
# are plain scripts followed by padding and a checksum. They have no
# event flag. Editing their text doesn't make them available in play.
UNPACKED = (13248, 13249, 13255, 13256, 13257, 13258, 13273, 13277, 13279,
            13284, *range(13291, 13304), 13324)
# Three walk-home scripts per girl, in the same order as the speaker table.
WALKS = (1289, 1830, 1835, 1294, 786, 791, 1299, 2191, 2196, 1304, 89, 94,
         1309, 13002, 13006, 1313, 12701, 12706, 1318, 13374, 13379, 1323, 450, 455)
SCENES = (*DATES, 1506, 13304, *CLUBS, *WALKS)
# Deliberately excludes the private glyphs F0xx and all low-byte instructions.
TEXT = re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|\r)+')
FAMILY = chapters.FAMILY
GIVEN = chapters.GIVEN
FULL_NAME = chapters.FULL_NAME
SPEAKER = re.compile(rb'\x09\x1b\x21[\x49-\x52]\x00\x7d\x04\x81\x75')
CHOICES = (2138, 2159, 3374, 3391, 3410)


def sha256(stream):
    digest = hashlib.sha256()
    while chunk := stream.read(4 << 20):
        digest.update(chunk)
    return digest.hexdigest()


def directory(iso):
    entries = {}
    for start, end in DIRECTORIES:
        iso.seek(ELF + start)
        for loc, size, flags in struct.iter_unpack('<IHH', iso.read(end - start)):
            if loc >> 24 != 4:
                continue
            sector = loc & 0xffffff
            value = size * SECTOR, (flags & 0x1fff) * SECTOR
            if entries.setdefault(sector, value) != value:
                raise ValueError(f"Conflicting sizes at DATA3 sector {sector}")
    return entries


def checksum(payload):
    return struct.pack('<I', sum(x for x, in struct.iter_unpack('<I', payload)) & 0xffffffff)


def read_block(iso, sector, size):
    iso.seek(DATA3 + sector * SECTOR)
    block = iso.read(size)
    if len(block) != size or checksum(block[:-4]) != block[-4:]:
        raise ValueError(f"Bad block checksum at DATA3 sector {sector}")
    return block[:-4]


def extract(iso, dest):
    """Export candidates only. Commands, names and duplicate lines need review."""
    count = streams = 0
    with dest.open('x', newline='', encoding='utf-8-sig') as out:
        writer = csv.writer(out)
        writer.writerow(['sector', 'offset', 'bytes', 'source_sha256', 'original'])
        for sector, (size, limit) in sorted(directory(iso).items()):
            data = read_block(iso, sector, size)
            if data.startswith(b'ATP\0'):
                data = atp.decode(data, limit)
                streams += 1
            for match in TEXT.finditer(data):
                raw = match.group()
                text = raw.decode('cp932', 'replace')
                if len(raw) < 4 or '\ufffd' in text or not re.search('[ぁ-んァ-ヶ]', text):
                    continue
                writer.writerow([sector, match.start(), len(raw), hashlib.sha256(raw).hexdigest(),
                                 text.replace('\r', '\n')])
                count += 1
    print(f"Decoded {streams} ATP streams. Wrote {count} candidate spans including duplicates.")


def lettering(text):
    # Plain ASCII at the start of a script instruction is executable. The
    # game's text scanner at 0x256618 accepts pairs with bit 7 set, plus CR.
    punctuation = {"'": '’', ' ': '　', '\n': '\r', '…': '…'}
    if not text.strip() or not re.fullmatch(r"[a-zA-Z0-9 .:,/!?()'…\n-]+", text):
        raise ValueError(f"Unsupported text: {text!r}")
    if len(text.split('\n')) > 3 or max(map(len, text.split('\n'))) > 21:
        raise ValueError(f"Check line wrapping: {text!r}")
    return ''.join(punctuation.get(c, chr(ord(c) + 0xfee0)) for c in text).encode('cp932')


def jump(delta):
    # Script opcode 02 adds a signed expression to the instruction address.
    # 22 = little-endian 32-bit literal. Zero terminates the expression.
    return b'\x02\x22' + struct.pack('<i', delta) + b'\0'


def indexed_entries(sector, source=None):
    # Deduplicate only explicitly reviewed locations. A matching line in
    # an unrelated script may be a different character or a debug prompt.
    entries = []
    kind, allowed = ('club', CLUBS) if sector in CLUBS else ('walk', WALKS)
    with (ROOT/'story'/(kind + 's.csv')).open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            for pair in row['locations'].split():
                script, offset = map(int, pair.split('/'))
                if script not in allowed:
                    raise ValueError(f"Unexpected {kind} location {pair}")
                if script != sector:
                    continue
                if source is not None:
                    span = TEXT.match(source, offset)
                    if not span or hashlib.sha256(span[0]).hexdigest() != row['source_sha256']:
                        raise ValueError(f"Wrong {kind} text at {pair}")
                entries.append((offset, row['translation']))
    return sorted(entries)


def translations(sector):
    if sector in CLUBS or sector in WALKS:
        yield from indexed_entries(sector)
        return
    title = 'chitose' if sector in DATES else 'opening'
    key = 'alternate' if sector == 13304 else 'offset'
    shift = 65 if sector == 44 else 0
    with (ROOT/'story'/(title + '.csv')).open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            yield int(row[key]) + shift, row['translation']


def is_choice(sector, offset, original):
    if sector in WALKS:
        return original.endswith(b'\x81\x78')  # Closing menu bracket.
    return sector in DATES and offset - (65 if sector == 44 else 0) in CHOICES


def phone_notice(source, sector, offset, end):
    # The centered "number saved" banner has its own full-width renderer.
    # 5F ... FD FF opens it, followed by a character name, then the suffix.
    if sector not in WALKS or source[end:end+6] != b'\x5f\x1b\x20\xfe\xff\0':
        return False
    prefix = source[offset-11:offset]
    if prefix[:9] != b'\x5f\x1b\x20\xfd\xff\0\x0b\x1b\x21' or not 0x3d <= prefix[9] <= 0x44 or prefix[10]:
        raise ValueError(f"Missing phone notice name at {sector}/{offset}")
    return True


def span(source, sector, offset, text):
    if sector in (1506, 13304) and (offset == 345 or FULL_NAME in text):
        # Each of the six introductions has two adjacent commands between
        # pieces of dialogue. Keep both, with space to separate the names.
        names = 353 if offset == 345 else TEXT.match(source, offset).end()
        after_names = names + len(FAMILY + GIVEN)
        if source[names:after_names] != FAMILY + GIVEN or text.count(FULL_NAME) != 1:
            raise ValueError("Opening name commands changed")
        end = 413 if offset == 345 else TEXT.match(source, after_names).end()
        before, after = text.split(FULL_NAME)
        replacement = dialogue.encode(before) + FAMILY + b'\x81\x40' + GIVEN + dialogue.encode(after)
        return end, replacement + dialogue.padding(end - offset - len(replacement))
    match = TEXT.match(source, offset)
    if not match:
        raise ValueError(f"Invalid text at {sector}/{offset}")
    choice = is_choice(sector, offset, match[0])
    if choice and sector in WALKS:
        if not match[0].startswith(b'\x81\x77'):
            # The original says "ask <name> out". In this short list the
            # girl is already speaking. Use "her" as in the phone menu.
            # Run the original name command at its original address. Its
            # following language tag tells the menu to omit the name.
            name = 0x3d + WALKS.index(sector) // 3
            command = b'\x0b\x1b\x21' + bytes((name, 0))
            if source[offset-7:offset] != b'\x81\x77' + command:
                raise ValueError(f"Missing choice name at {sector}/{offset}")
            packed = chapters.replacement('direct', text, len(match[0])+5, (command,))
            return match.end(), packed[5:]
        # The same option parser expands short English text for
        # “Walk together” and “Decline” when she asks you. Keep the
        # original option slots, including the eight-byte refusal.
        if match[0] in ('『そのまま帰る』'.encode('cp932'), '『一緒に帰る』'.encode('cp932'),
                        '『断る』'.encode('cp932'), '『悪いけど、忙しいんだ』'.encode('cp932')):
            return match.end(), chapters.replacement('choice', text, len(match[0]))
    if choice or phone_notice(source, sector, offset, match.end()):
        # Keep the original width for static menus and centered notices.
        label = lettering(text)
        extra = len(match.group()) - len(label)
        if extra < 0 or extra % 2:
            raise ValueError(f"Changed menu width at {sector}/{offset}")
        return match.end(), label + b'\x81\x40' * (extra // 2)
    if chapters.after_name(source, offset):
        # Capitalize the standalone version. A pronoun "I" or a proper
        # name retains its capital even after "Ito-kun, ".
        if not re.match(r"(?:I|Rika|Mari)\b", text):
            return match.end(), lexicon.addressed(text, len(match[0]))
    # A final pair in the original preview adds a space after an
    # unpaired letter. Keep that for punctuation such as the comma
    # after a spoken name. Before a name we can already have a
    # separating space, or an opening parenthesis that must touch it.
    tail = text.rsplit('\n', 1)[-1]
    # A date has two number commands with a literal slash between them.
    # Keep the slash to one glyph so May 20 reads 5/20.
    if (tail.endswith((' ', '(')) and len(tail) % 2) or text == '/':
        return match.end(), lexicon.encode(text)
    encoded = dialogue.encode(text)
    spare = len(match[0]) - len(encoded)
    if (sector in WALKS or sector in CLUBS or sector in DATES) and (spare < 0 or spare == 1):
        # Tight fixed slots can use the same phrase bank as the later
        # chapters. Preserve the original two-byte entry points.
        shorter = lexicon.encode(text)
        if len(shorter) < len(encoded):
            encoded = shorter
    return match.end(), encoded


def preview_text(source, sector, limit):
    result = bytearray(source)
    last = count = 0
    fragments = []
    indexed = sector in CLUBS or sector in WALKS
    entries = indexed_entries(sector, source) if indexed else translations(sector)
    for offset, text in entries:
        if offset < last:
            raise ValueError(f"Overlapping text at {sector}/{offset}")
        last, new = span(source, sector, offset, text)
        if not is_choice(sector, offset, source[offset:last]):
            fragments.append((offset, last, text))
        elif sector in WALKS and not source.startswith(b'\x81\x77', offset):
            # Only the opening bracket changes before the name command.
            result[offset-7:offset-5] = dialogue.padding(2)
        if new.startswith(b'\xdf') and not chapters.after_name(source, offset, result):
            raise ValueError(f"Missing comma after player name at {sector}/{offset}")
        room = last - offset
        pad = room - len(new)
        if pad >= 0 and pad != 1:
            new += dialogue.padding(pad)
        else:
            if room < 7 or sector in DATES or indexed:
                raise ValueError(f"Cannot redirect {sector}/{offset}: {len(new)} in {room}")
            # Use only the unused tail of the game's existing allocation.
            # Each return points at the very next original instruction.
            target = len(result)
            result.extend(new)
            result.extend(jump(last - len(result)))
            new = jump(target - offset).ljust(room, b'\0')
        result[offset:last] = new
        count += 1
    # Each preview starts at the beginning of a script. Preserve the
    # speaker command and mark only the opening quote of translated lines.
    for header in SPEAKER.finditer(source, 0, last):
        result[header.end()-2:header.end()] = dialogue.COLON
    chapters.check_lines(source, sector, fragments)
    if not count or len(result) > limit:
        raise ValueError(f"Missing translations or exceeded {limit} bytes at sector {sector}")
    return bytes(result)


def sectors():
    return tuple(dict.fromkeys((*SCENES, *chapters.index())))


def translate(source, sector, limit):
    base = preview_text(source, sector, limit) if sector in SCENES else source
    if sector not in SCENES and sector not in chapters.index():
        raise ValueError(f"Missing translations at sector {sector}")
    return chapters.apply(source, sector, base)


def pack_script(source, sector, size, limit):
    script = translate(source, sector, limit)
    packed = atp.encode(script)
    # The walk-home scripts use the same loader. Keep their full dialogue
    # in place by using the existing extended format when the standard
    # stream fills its sectors. Never compact their original control data.
    if len(packed) > size - 4 and (sector in WALKS or sector in chapters.index()):
        packed = atp.encode_extended(script)
        if len(packed) > size - 4 and sector in chapters.index():
            script = chapters.compact(source, script)
            packed = atp.encode_extended(script)
    if len(packed) > size - 4 or atp.decode(packed, limit) != script:
        raise ValueError(f"Cannot fit or re-read sector {sector}: {len(packed)}/{size-4}")
    return script, packed


def setup(iso):
    # NUL-terminated strings in a single uncompressed overlay. Keep every
    # existing address, with space for a terminator inside the aligned slot.
    start = 1668 * SECTOR
    iso.seek(DATA5 + start)
    block = iso.read(414 * SECTOR)
    if checksum(block[:-4]) != block[-4:]:
        raise ValueError("Bad setup checksum")
    payload = bytearray(block[:-4])
    memorycard.setup(payload, lettering)
    options.setup(payload)
    for offset, size, text in [(3619968, 32, 'New game?'), (3620592, 32, 'Start game'),
                               (3906280, 8, ' No'), (3906288, 8, 'Yes'),
                               (3906296, 24, 'Create EVS?')]:
        i = offset - start
        value = lettering(text)
        if len(value) >= size or payload[i+size-1] != 0:
            raise ValueError(f"Invalid setup slot {offset}")
        payload[i:i+size] = value.ljust(size, b'\0')
    return DATA5 + start, bytes(payload) + checksum(payload)


def play_controller(iso):
    """In Play! keep the controller in pressure mode after a minigame.

    After the 100 m dash, Play! 0.70 keeps reporting controller type 0x79.
    The game's repeated request to leave pressure mode then blocks ordinary
    button input. Skip just that call, leaving pressure setup, button reads
    and the branch delay slot untouched. The standard build keeps the call.
    """
    pos = ELF + 0x1dd088 - 0x1d7ec0
    iso.seek(pos-24)
    block = iso.read(44)
    if (hashlib.sha256(block).hexdigest() !=
            'c8897706bc827d6a494575d2dc20ece53f387ee5736c469b6b97e7090e6c3c08'
            or block[24:28] != struct.pack('<I', 0x0c000000 | (0x2d87e0 >> 2))):
        raise ValueError("Unexpected controller mode routine")
    return {pos: bytes(4)}


def replacements(iso, *, play=False, first_name_left=False):
    entries = directory(iso)

    patches = dialogue.executable(iso, ELF)
    if first_name_left:
        patches.update(lexicon.first_name_left(iso, ELF))
    patches.update(latin.replacements(iso, ELF))
    if play:
        patches.update(play_controller(iso))
    patches.update(menu.replacements(iso, ELF, DATA5, setup(iso), checksum))
    extras.localize(patches[DATA5+4892*SECTOR], checksum)
    scenery.subtitle(patches[DATA5+4892*SECTOR], checksum)
    cinema.localize(patches[DATA5+4892*SECTOR], checksum)
    schoolhall.localize(iso, ELF, patches)
    inventory.localize(iso, ELF, patches)
    patches.update(gameweb.bookmarks(iso, ELF, lettering))
    patches.update(webart.replacements(iso, checksum))
    patches.update(hobbies.replacements(iso, DATA5, checksum, TEXT))
    patches.update(inventory.replacements(iso, ELF, lettering))
    patches.update(profiles.replacements(iso, ELF))
    patches.update(bios.replacements(iso, ELF))
    patches.update(afterwords.replacements(iso, ELF, DATA5, checksum))
    patches.update(exhibitions.replacements(iso, DATA5, checksum))
    patches.update(memorycard.replacements(iso, ELF, DATA5, checksum, lettering))
    patches.update(scenery.replacements(iso, checksum))
    patches.update(scenery.legend(iso, checksum))
    patches.update(captions.planetarium(iso, DATA5, checksum))
    patches.update(placards.replacements(iso, checksum))
    patches.update(signs.replacements(iso, checksum))
    patches.update(options.replacements(iso, checksum))
    patches.update(posters.replacements(iso, checksum))
    patches.update(minigames.replacements(iso, checksum))
    patches.update(arcade.replacements(iso, minigames.BASE, checksum))
    patches.update(models.replacements(iso, minigames.BASE, checksum))
    patches.update(monologues.replacements(iso, DATA5, checksum))
    patches.update(activities.replacements(iso, DATA5, checksum, lettering, dash_captions=play))
    patches.update(newyear.replacements(iso, checksum))
    patches.update(school.replacements(iso, ELF, TEXT, lettering))
    minivoices.localize(patches, ELF)
    patches.update(school.postcards(iso, DATA5, checksum))
    patches.update(places.replacements(iso, ELF, lettering))
    patches.update(places.teams(iso, ELF, DATA5, checksum))
    patches.update(topics.replacements(iso, ELF))
    date_source = None
    for sector in sectors():
        size, limit = entries[sector]
        old = read_block(iso, sector, size)
        if sector in UNPACKED:
            if size != limit or old.startswith(b'ATP'):
                raise ValueError(f"Expected uncompressed script at sector {sector}")
            payload = translate(old, sector, limit)
            patches[DATA3 + sector * SECTOR] = payload + checksum(payload)
            continue
        source = atp.decode(old, limit)
        if sector == 0:
            date_source = [TEXT.match(source, i).group() for i, _ in translations(0)]
        elif sector in DATES:
            if [TEXT.match(source, i).group() for i, _ in translations(sector)] != date_source:
                raise ValueError(f"Date text changed at sector {sector}")
        script, packed = pack_script(source, sector, size, limit)
        if sector in (1506, 13304) and (script.count(FAMILY + b'\x81\x40' + GIVEN) != 6
                                    or FAMILY + GIVEN in script):
            raise ValueError(f"Missing player name separator at sector {sector}")
        payload = packed.ljust(size - 4, b'\0')
        patches[DATA3 + sector * SECTOR] = payload + checksum(payload)
    return patches


def build(iso, path, *, play=False, first_name_left=False):
    if path.exists():
        raise FileExistsError(path)
    # A same-filesystem hard link publishes the complete verified file in
    # one operation and fails if another process took the name meanwhile.
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        # Check the destination filesystem before writing a whole disc.
        probe = Path(temp)/'probe'
        probe.touch()
        try:
            os.link(probe, Path(temp)/'linked')
        except OSError as exc:
            raise OSError(f"Cannot create a hard link on the output drive: {exc}") from exc
        partial = Path(temp)/'preview.partial'
        digest = write_preview(iso, partial, play=play, first_name_left=first_name_left)
        os.link(partial, path)
    print(f"Preview ISO SHA-256 {digest}")


def write_preview(iso, path, *, play=False, first_name_left=False):
    patches = replacements(iso, play=play, first_name_left=first_name_left)
    digest = hashlib.sha256()
    iso.seek(0)
    with path.open('xb') as out:
        def emit(data):
            digest.update(data)
            out.write(data)

        for offset, patch in sorted(patches.items()):
            if iso.tell() > offset:
                raise ValueError(f"Overlapping patch at {offset}")
            while iso.tell() < offset:
                chunk = iso.read(min(4 << 20, offset - iso.tell()))
                if not chunk:
                    raise ValueError("Short ISO read")
                emit(chunk)
            emit(patch)
            iso.seek(len(patch), 1)
        while chunk := iso.read(4 << 20):
            emit(chunk)
    with path.open('rb') as check:
        if sha256(check) != digest.hexdigest():
            raise ValueError("Output verification failed")
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--output', type=Path, help='new preview ISO')
    group.add_argument('--extract', type=Path, help='new private Japanese CSV')
    parser.add_argument('--play', action='store_true',
                        help='use the Play! 0.70 controller fix and enable 100 m dash captions')
    parser.add_argument('--first-name-left', action='store_true',
                        help='for existing saves with first name on the left and surname read first by EVS')
    args = parser.parse_args()
    if args.extract and (args.play or args.first_name_left):
        parser.error('--play and --first-name-left require --output')
    with args.original.open('rb') as iso:
        if sha256(iso) != SHA256:
            parser.error('Expected original SLPM-65080 ISO with SHA-256 ' + SHA256)
        if args.extract:
            extract(iso, args.extract)
        else:
            build(iso, args.output, play=args.play, first_name_left=args.first_name_left)


if __name__ == '__main__':
    main()
