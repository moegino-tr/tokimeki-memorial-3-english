"""Science, Broadcasting and Astronomy Club performances in DATA5."""
import csv
import hashlib
import re
from pathlib import Path
from typing import NamedTuple

import chapters
import dialogue
import lexicon
import menu
import stars


TABLE = Path(__file__).resolve().parent/'story'/'exhibitions.csv'
FIELDS = ['sector', 'offset', 'kind', 'speaker', 'bytes', 'source_sha256', 'translation']
# Sector count, number of text spans, complete source block digest.
EVENTS = {
    0: (45, 12, 'f95478f4e2adcb58291eff24057ad8a5e3d28ed9ecb38ffbe29bbbd6c6ca22f2'),
    45: (79, 6, 'e88be6d788a7f1df40a58988d5ddba126f2b0c8f51d78aa48c308757ed8942d4'),
    124: (11, 69, 'e806c4d8aab1f8292f933382edf921f3e3eee78cdb3147d4837aad1d0fff259a'),
    135: (13, 30, '7e0af763211b11b86b79264f6684730507a100736577355f9b05e9f5f13f0797'),
    5152: (12, 34, '9c7acb29c531dd9b1fb03da25b27a2d266d382aa500d03bd78a8e29e61f24609'),
}
NAMES = {0x47: 'Yukiko', 0x48: 'Player', 0x49: 'Yukiko', 0x4a: 'Rika',
         0x4c: 'Chitose', 0x4d: 'Emi', 0x50: 'Hotaru'}


class Entry(NamedTuple):
    start: int
    size: int
    kind: str
    speaker: str
    digest: str
    text: str

    @property
    def end(self):
        return self.start+self.size


def read(path=TABLE):
    groups = {sector: [] for sector in EVENTS}
    with path.open(encoding='utf-8', newline='') as f:
        rows = csv.reader(f, strict=True)
        if next(rows, None) != FIELDS:
            raise ValueError("Wrong festival translation header")
        for key, address, kind, who, length, digest, text in rows:
            sector = int(key)
            if sector not in groups or not text:
                raise ValueError(f"Unexpected festival row {key}/{address}")
            entries = groups[sector]
            item = Entry(int(address, 16), int(length), kind, who, digest, text)
            if (not re.fullmatch('[0-9a-f]{64}', digest) or item.size < 2
                    or item.start < (entries[-1].end if entries else 0)
                    or item.end > EVENTS[sector][0]*menu.SECTOR-4):
                raise ValueError(f"Bad festival text span at {key}/{address}")
            entries.append(item)
    for key, entries in groups.items():
        if len(entries) != EVENTS[key][1]:
            raise ValueError(f"Wrong festival entry count in sector {key}")
    return groups


def encoded(item):
    # Two continuous readings of Yukiko's essay precede the timed, voiced
    # performances. These are long blocks with no individual page commands.
    if item.kind == 'essay':
        lines = item.text.split('\n')
        if not all(0 < len(line.replace('…', '...')) <= 36 for line in lines):
            raise ValueError("Check the essay margins")
        body = b'\r'.join(lexicon.encode(line) for line in lines)
        return body+dialogue.padding(item.size-len(body))
    if item.kind == 'guest':
        if item.text != 'Player '+item.speaker or item.speaker not in ('A', 'B'):
            raise ValueError("Wrong tongue twister contestant")
        return chapters.replacement('line', item.text, item.size)
    if item.kind not in ('line', 'speaker'):
        raise ValueError(f"Unknown festival entry type {item.kind}")
    return chapters.replacement(item.kind, item.text, item.size)


def localize(data, entries, sector):
    result = bytearray(data)
    last = None
    for item in entries:
        p, end = item.start, item.end
        old = data[p:end]
        at = f"{sector}/{p:x}"
        if hashlib.sha256(old).hexdigest() != item.digest or not chapters.WORDS.fullmatch(old):
            raise ValueError(f"Unexpected festival source at {at}")
        if old == b'\x81\x75':
            kind = 'speaker'
        elif data[end:end+7] == b'\x7d\x05\x09\x1b\x21\x53\0':
            kind = 'guest'
            if old != ('対戦者'+('Ａ' if item.speaker == 'A' else 'Ｂ')).encode('cp932'):
                raise ValueError(f"Contestant changed at {at}")
        elif sector == 124 and p in (0x2fd2, 0x31f5):
            kind = 'essay'
        else:
            kind = 'line'
        if item.kind != kind:
            raise ValueError(f"Expected {kind} at {at}")
        # 0x47 is the generic label on both forms of Yukiko's written
        # essay. Her voiced readings use the normal character code 0x49.
        if data[p-7:p-4] == b'\x09\x1b\x21' and data[p-3:p] == b'\0\x7d\x04':
            if item.speaker != NAMES.get(data[p-4]):
                raise ValueError(f"Wrong festival speaker at {at}")
        elif data[p-2:p] == b'\x7d\0':
            if item.speaker != 'Prompt':
                raise ValueError(f"Expected a birthday prompt at {at}")
        elif kind != 'guest' and (not last or last.speaker != item.speaker):
            raise ValueError(f"Changed speaker mid-sentence at {at}")
        if data[p-2:p] == b'\x7d\x04' or data[p-5:p] == b'\x09\x1b\x21\x53\0':
            if not item.text.startswith(': '):
                raise ValueError(f"Missing speaker separator at {at}")
        encoded_text = encoded(item)
        if len(encoded_text) != item.size:
            raise ValueError(f"Changed timing or branch alignment at {at}")
        result[p:end] = encoded_text
        last = item
    return result


def replacements(iso, data5, checksum):
    patches = {}
    for sector, entries in read().items():
        count, _, digest = EVENTS[sector]
        offset = data5+sector*menu.SECTOR
        iso.seek(offset)
        data = iso.read(count*menu.SECTOR)
        if hashlib.sha256(data).hexdigest() != digest or checksum(data[:-4]) != data[-4:]:
            raise ValueError(f"Unexpected festival overlay {sector}")
        result = localize(data, entries, sector)
        if sector == 5152:
            # The birthday dialogue shares a block with the existing
            # typewriter text. Apply both before computing its checksum.
            stars.layout(result)
        result[-4:] = checksum(result[:-4])
        patches[offset] = result
    return patches
