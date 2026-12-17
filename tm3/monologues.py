"""Her diary in Extras. Eight independent dispatch tables in DATA5."""
import csv
import hashlib
import re
import struct
from pathlib import Path

import lettering
import lexicon
import menu


ROOT = Path(__file__).resolve().parent/'story'/'diary'
BOOKS = (
    ('yukiko', 0x20be4, 184), ('rika', 0x2e4bc, 215),
    ('mari', 0x3df84, 170), ('chitose', 0x4aebc, 238),
    ('emi', 0x5c26c, 248), ('serika', 0x76a7c, 170),
    ('kazumi', 0x838d4, 150), ('hotaru', 0x8df04, 245),
)
SEASONS = ('Spring', 'Summer', 'Autumn', 'Winter')
LABELS, PROGRAM, FIRST = 0x1f0c8, 0x20a40, 0x20bd0
WIDTH = 44
COMMANDS = {
    '{name}': b'\x08\x1b\x21\x3c\0', '{mail}': b'\x07\x52\x81',
    '{mari}': b'\x0b\x1b\x21\x3f\0',
    '{family}': b'\x09\x1b\x21\x39\0', '{given}': b'\x09\x1b\x21\x3a\0',
    '{dance}': b'\x1a\x1b\x20\x01\0\0',
}
# The handle picker can store the brackets as well as the eight letters.
# On an existing Japanese save all ten characters can be full width.
SIZES = dict(zip(COMMANDS, (10, 20, 15, 6, 6, 22)))
# Keep the author's own punctuation and emoticons from the game's font.
ICONS = {f'{{icon{i}}}': bytes((0xf0, 0x40+i)) for i in range(5)}
ICONS['{note}'] = '♪'.encode('cp932')
COMMANDS.update(ICONS)
SIZES.update(dict.fromkeys(ICONS, 2))
HIDDEN = {'{name:hide}': '{name}', '{mail:hide}': '{mail}'}
SIZES.update(dict.fromkeys(HIDDEN, 0))
TOKEN = re.compile('('+'|'.join(map(re.escape, SIZES))+')')
MUTE = b'\xf0\xfc'
DANCE_END = b'\x1a\x1b \0\0\0'
STOP = b'\x10\x0e'
CHART = {0: (0x1c30, 0x20b4), 1: (0x20c0, 0x26ff), 2: (0x2700, 0x353d),
         5: (0x3d70, 0x450d), 6: (0x4510, 0x4f11)}
COVERS = {1: (0x1a80, 0x25ca), 2: (0x25d0, 0x2ed7), 3: (0x2ee0, 0x3798),
          4: (0x37a0, 0x40d8), 5: (0x40e0, 0x48e2), 6: (0x48f0, 0x5262),
          7: (0x5270, 0x5c7a), 8: (0x5c80, 0x67aa), 9: (0x67b0, 0x6e64)}


# Local wrapper for the game's own monologue reader. The retail reader
# expands menu letters to full width. Use the second half of its 4 KiB
# buffer as a temporary, then convert the letters back to narrow ASCII
# for the scrolling page. Leave non-Latin player names in CP932.
NARROW = (
    0x27bdffd0,  # 120a40  addiu sp,sp,-48
    0xffbf0000,  # 120a44  sd ra,0(sp)
    0xffb00008,  # 120a48  sd s0,8(sp)
    0xffb10010,  # 120a4c  sd s1,16(sp)
    0xffb20018,  # 120a50  sd s2,24(sp)
    0xffb30020,  # 120a54  sd s3,32(sp)
    0x00a08025,  # 120a58  move s0,a1
    0x24b10800,  # 120a5c  addiu s1,a1,2048
    # Suppress the automatic suffix on each half of a full player name.
    0x3c080094,  # 120a60  lui t0,0x94
    0x91128049,  # 120a64  lbu s2,-32695(t0)
    0x9113804a,  # 120a68  lbu s3,-32694(t0)
    0x24090003,  # 120a6c  li t1,3
    0xa1098049,  # 120a70  sb t1,-32695(t0)
    0xa109804a,  # 120a74  sb t1,-32694(t0)
    0x0c095a6e,  # 120a78  jal 2569b8
    0x02202825,  # 120a7c  move a1,s1
    0x3c080094,  # 120a80  lui t0,0x94
    0xa1128049,  # 120a84  sb s2,-32695(t0)
    0xa113804a,  # 120a88  sb s3,-32694(t0)
    0x00409025,  # 120a8c  move s2,v0
    0x00009825,  # 120a90  move s3,zero
    0x92280000,  # 120a94  lbu t0,0(s1)
    0x1100002f,  # 120a98  beqz t0,120b58 <done>
    0x2d090080,  # 120a9c  sltiu t1,t0,128
    0x15200027,  # 120aa0  bnez t1,120b40 <single>
    0x92290001,  # 120aa4  lbu t1,1(s1)
    # A pair of F0 FC markers hides a repeated name for an English pronoun.
    0x240a00f0,  # 120aa8  li t2,240
    0x150a0006,  # 120aac  bne t0,t2,120ac8 <printable>
    0x240a00fc,  # 120ab0  li t2,252
    0x552a0004,  # 120ab4  bnel t1,t2,120ac8 <printable>
    0x00000000,  # 120ab8  nop
    0x3a730001,  # 120abc  xori s3,s3,0x1
    0x1000fff4,  # 120ac0  b 120a94 <again>
    0x26310002,  # 120ac4  addiu s1,s1,2
    0x5660fff2,  # 120ac8  bnezl s3,120a94 <again>
    0x26310002,  # 120acc  addiu s1,s1,2
    # Expand the packed player honorific when one follows a chosen name.
    0x2d0a00a0,  # 120ad0  sltiu t2,t0,160
    0x15400008,  # 120ad4  bnez t2,120af8 <wide>
    0x2d0a00e0,  # 120ad8  sltiu t2,t0,224
    0x11400006,  # 120adc  beqz t2,120af8 <wide>
    0x02202825,  # 120ae0  move a1,s1
    0x0c075cca,  # 120ae4  jal 1d7328
    0x02002025,  # 120ae8  move a0,s0
    0x00408025,  # 120aec  move s0,v0
    0x1000ffe8,  # 120af0  b 120a94 <again>
    0x26310002,  # 120af4  addiu s1,s1,2
    # Look up English glyphs in the same table that widens menu choices.
    0x00094a00,  # 120af8  sll t1,t1,0x8
    0x01284825,  # 120afc  or t1,t1,t0
    0x3c0a001d,  # 120b00  lui t2,0x1d
    0x254a7800,  # 120b04  addiu t2,t2,30720
    0x240b0020,  # 120b08  li t3,32
    0x954c0000,  # 120b0c  lhu t4,0(t2)
    0x11890009,  # 120b10  beq t4,t1,120b38 <found>
    0x254a0002,  # 120b14  addiu t2,t2,2
    0x256b0001,  # 120b18  addiu t3,t3,1
    0x2d6c007b,  # 120b1c  sltiu t4,t3,123
    0x1580fffa,  # 120b20  bnez t4,120b0c <seek>
    0x00000000,  # 120b24  nop
    0xa2080000,  # 120b28  sb t0,0(s0)
    0x26100001,  # 120b2c  addiu s0,s0,1
    0x10000002,  # 120b30  b 120b3c <pair>
    0x92280001,  # 120b34  lbu t0,1(s1)
    0x01604025,  # 120b38  move t0,t3
    0x26310001,  # 120b3c  addiu s1,s1,1
    0x5660ffd4,  # 120b40  bnezl s3,120a94 <again>
    0x26310001,  # 120b44  addiu s1,s1,1
    0xa2080000,  # 120b48  sb t0,0(s0)
    0x26100001,  # 120b4c  addiu s0,s0,1
    0x1000ffd0,  # 120b50  b 120a94 <again>
    0x26310001,  # 120b54  addiu s1,s1,1
    0xa2000000,  # 120b58  sb zero,0(s0)
    0x02401025,  # 120b5c  move v0,s2
    0xdfbf0000,  # 120b60  ld ra,0(sp)
    0xdfb00008,  # 120b64  ld s0,8(sp)
    0xdfb10010,  # 120b68  ld s1,16(sp)
    0xdfb20018,  # 120b6c  ld s2,24(sp)
    0xdfb30020,  # 120b70  ld s3,32(sp)
    0x03e00008,  # 120b74  jr ra
    0x27bd0030,  # 120b78  addiu sp,sp,48
    0x00000000,  # 120b7c  nop
)


def table(data, base, count):
    rows = []
    for n in range(count+1):
        p = base+5*n
        index, delta = struct.unpack_from('<BI', data, p)
        if (rows and (index <= rows[-1][0] or p+delta <= rows[-1][1])
                or (index == 255) != (n == count)):
            raise ValueError(f'Invalid monologue index at {p:x}')
        rows.append((index, p+delta))
    if rows[0][1] != base+5*(count+1) or data[rows[-1][1]+12:rows[-1][1]+14] != b'\r\0':
        raise ValueError(f'Invalid monologue bounds at {base:x}')
    return rows


def parts(raw):
    if raw[-7:-5] != b'\x02\x22' or raw[-1]:
        raise ValueError('Missing page jump')
    text = raw[:-7]
    # One retail page contains a second take beyond its stop command.
    # The reader stops at the first marker. Keep the boundary and translate
    # the unused take too, without adding it to what the player sees.
    head, mark, tail = text.partition(STOP)
    if tail and tail.count(STOP) != 1:
        raise ValueError('Invalid monologue ending')
    return head, mark, tail


def width(line):
    return sum(SIZES.get(t, len(t)) for t in TOKEN.split(line))


def wrap(text):
    """Prefer complete phrases, and avoid a lone word on the last line."""
    if (not text or text.strip() != text or '  ' in text
            or not re.fullmatch('[ -z]+', TOKEN.sub('X', text))):
        raise ValueError(f'Invalid diary text: {text!r}')
    words = text.split(' ')
    widths = list(map(width, words))
    scores = [0]*(len(words)+1)
    best = [len(words)]*len(words)
    for i in reversed(range(len(words))):
        n, score = -1, float('inf')
        for j in range(i, len(words)):
            n += widths[j]+1
            if n > WIDTH:
                break
            if j+1 == len(words):
                cost = 0 if not i else 2*max(0, 14-n)**2
            else:
                end = words[j].rstrip("'\"")
                penalty = 0 if end.endswith(('.', '!', '?')) else 25 if end.endswith(',') else 50
                cost = (WIDTH-n)**2+penalty
            trial = scores[j+1]+cost+100
            if trial < score:
                score, best[i] = trial, j+1
        if score == float('inf'):
            raise ValueError(f'Diary word too long: {words[i]}')
        scores[i] = score
    lines, i = [], 0
    while i < len(words):
        lines.append(' '.join(words[i:best[i]]))
        i = best[i]
    return lines


def encode(text, source):
    lines = wrap(text)
    used = [HIDDEN.get(t, t) for t in TOKEN.split(text) if t in SIZES]
    expected = [t for _, t in sorted((m.start(), t) for t, cmd in COMMANDS.items()
                                     for m in re.finditer(re.escape(cmd), source))]
    if expected != used:
        raise ValueError(f'Expected {expected}, got {used} in {text}')
    extra = sum(text.count(t)*(4+2*SIZES[base]) for t, base in HIDDEN.items())
    if sum(map(width, lines))*2+len(lines)+1+extra > 2048 or len(lines) > 26:
        raise ValueError(f'Diary page too long: {text}')
    commands = COMMANDS.copy()
    if '{dance}' in used:
        # Keep the original game's two different spellings, the arcade
        # game and its movie parody. Both have a special typeface.
        start = source.index(commands['{dance}'])
        end = source.index(DANCE_END, start)+len(DANCE_END)
        commands['{dance}'] = source[start:end]
    page = []
    for line in lines:
        data = bytearray()
        for t in TOKEN.split(line):
            if t in HIDDEN:
                data.extend(MUTE+commands[HIDDEN[t]]+MUTE)
            elif t in commands:
                data.extend(commands[t])
                if t == '{mari}':
                    # Mark the name as English even at the end of a row.
                    data.extend(b'\xce\x01')
            elif t:
                # A lone period in spoken dialogue reserves a trailing
                # space for EVS. Diary text has no voice cue.
                data.extend(b'\xce'+t.encode() if t in ('.', ',') else lexicon.line(t))
        page.append(bytes(data))
    return b'\r'.join(page)


def load(path, field, rows):
    values = {}
    with path.open(encoding='utf8', newline='') as f:
        data = csv.DictReader(f)
        if data.fieldnames != [field, 'source_sha256', 'english']:
            raise ValueError(f'Wrong columns in {path.name}')
        for row in data:
            key = int(row[field], 16 if field == 'offset' else 10)
            if (key not in rows or key in values or not row['english'] or None in row
                    or hashlib.sha256(rows[key]).hexdigest() != row['source_sha256']):
                raise ValueError(f'Check source for {path.name} {key}')
            values[key] = row['english']
    if values.keys() != rows.keys():
        raise ValueError(f'Missing entries in {path.name}')
    return values


def headings(data):
    targets, labels = {}, {}
    for n, (_, base, count) in enumerate(BOOKS):
        person, start, address = struct.unpack_from('<III', data, 0x1efb0+12*n)
        if person != n+1 or address != 0x100000+base-20:
            raise ValueError('Unexpected monologue directory')
        for idx in range(1, table(data, base, count)[-2][0]+1):
            p = start-0x100000+12*(idx-1)
            key, _, title = struct.unpack_from('<III', data, p)
            title -= 0x100000
            if key != idx or not LABELS <= title < FIRST:
                raise ValueError(f'Invalid title pointer at {p:x}')
            targets[p+8] = title
            labels[title] = bytes(data[title:data.index(0, title, FIRST)])
    if len(targets) != 1627 or len(labels) != 311:
        raise ValueError('Unexpected number of diary titles')
    values = load(ROOT/'titles.csv', 'offset', labels)
    pool = bytearray()
    remap = {}
    for key, label in sorted(values.items()):
        if not re.fullmatch(r'[ -z]{1,28}', label):
            raise ValueError(f'Invalid diary title: {label}')
        remap[key] = 0x100000+LABELS+len(pool)
        pool.extend(label.encode('ascii')+b'\0')
    if len(pool) > PROGRAM-LABELS or 4*len(NARROW) > FIRST-PROGRAM:
        raise ValueError('No space for monologue headings')
    for p, title in targets.items():
        struct.pack_into('<I', data, p, remap[title])
    data[LABELS:PROGRAM] = pool.ljust(PROGRAM-LABELS, b'\0')
    code = struct.pack(f'<{len(NARROW)}I', *NARROW)
    data[PROGRAM:FIRST] = code.ljust(FIRST-PROGRAM, b'\0')
    struct.pack_into('<I', data, 0x1750, 0x0c000000 | ((0x100000+PROGRAM) >> 2))

    # The list and the open book both build a season separator on the
    # stack. Extend the two-byte season to six bytes and shift the title.
    for i, season in enumerate(SEASONS):
        p = 0x1f038-i*8
        data[p:p+8] = season.encode('ascii')+b'\0\0'
    data[0x1f078:0x1f07b] = b', \0'
    for p in (0x2124, 0x2128, 0x212c, 0x23e8, 0x2474, 0x2478, 0x247c):
        data[p] += 4
    data[0x21c4] = 136


def book(data, who, base, count, english):
    rows = table(data, base, count)
    if set(english) != {idx for idx, _ in rows[:-1]}:
        raise ValueError(f'Wrong page IDs for {who}')
    start, stop = rows[0][1], rows[-1][1]
    pool = bytearray()
    for n, ((idx, a), (_, b)) in enumerate(zip(rows, rows[1:])):
        raw = bytes(data[a:b])
        head, marker, tail = parts(raw)
        if b-6+int.from_bytes(raw[-5:-1], 'little') != stop+14:
            raise ValueError(f'Invalid page destination {who}/{idx}')
        content = encode(english[idx], head)+marker
        if tail:
            if (who, idx) != ('yukiko', 104):
                raise ValueError('Unexpected unused take')
            content += lexicon.line("I love any kind of sweet, really. Hehe...")+STOP
        # Keep the switch labels, including the seven gaps and the default
        # case. Each replacement exits at the same address as the original.
        p = base+5*n
        struct.pack_into('<I', data, p+1, start+len(pool)-p)
        pool.extend(content)
        pool.extend(struct.pack('<BBIB', 2, 34, stop+14-(start+len(pool)+1), 0))
    if len(pool) > stop-start:
        raise ValueError(f'{who} needs {len(pool)}/{stop-start} bytes')
    data[start:stop] = pool.ljust(stop-start, b'\0')
    return stop-start-len(pool)


def banner(text, graph=False, compact=False):
    """Two strips of slanted lettering, with the original outline and shadow colors."""
    sx, sy, h, ink, border, radius = (3, 3, 32, 15, 2, 2) if graph else (3, 4, 56, 6, 10, 3)
    dots = [((x*7//8 if compact else x)+5+(8*sy-y)//5, y+(h-9*sy)//2)
            for x, y in lettering.pixels(text, sx, sy)]
    if (not dots or max(x for x, _ in dots)+radius+2 >= (192 if compact else 256) or
            max(y for _, y in dots)+radius+2 >= h):
        raise ValueError(f'Diary banner too long: {text}')
    art = [bytearray(256) for _ in range(h)]
    for color, shift in ((4 if not graph else 8, 2), (border, 0)):
        for x, y in dots:
            for dy in range(-radius, radius+1):
                side = radius-int(abs(dy) == radius)
                a = x+shift
                art[y+dy+shift][a-side:a+side+1] = bytes([color])*(side*2+1)
    for x, y in dots:
        art[y][x] = ink
    half = 64 if compact else 128
    return [row[:half] for row in art]+[row[half:half+128] for row in art]


def covers(sheet):
    # Each girl's full name occupies two adjacent pieces. A third and
    # fourth piece supply the shared possessive and title on page nine.
    menu.paste(sheet.tiles[9], 0, 0, banner("'s Diary"))
    for i, (first, last) in enumerate(zip(lexicon.GIVEN[:8], lexicon.FAMILY), 1):
        name = first+' '+last
        # The upper right quarter of Emi's sheet also supplies the
        # blank squares behind the moving seasonal pattern on every page.
        small = i == 5
        art = banner(name, compact=small)
        seam, lower = (64, 64) if small else (128, 56)
        width = lettering.measure(name, 3)
        if small:
            width = width*7//8
        menu.paste(sheet.tiles[i], 0, 0, art[:56])
        menu.paste(sheet.tiles[i], 0, lower, art[56:])
        # The page field is three bits. The high page bit lives with
        # the palette, so keep that byte as well as the original order.
        for prefix in (True, False):
            part = 0 if prefix != (i == 3) else 2
            page = i % 8 if prefix else 1
            left = -240 if prefix else -240+width+1
            w, y = (seam, lower) if prefix else (128, 56)
            sheet.strip(i, page, 0, 0, w, 56, 1, left, -32, first=part, last=False)
            sheet.strip(i, page, 0, y, 128, 56, 1, left+w, -32, first=part+1, last=part == 2)


def chart(sheet):
    art = banner('Heart Chart', True)
    menu.paste(sheet.tiles[2], 0, 0, art)
    # The instruction runs across three cells in the background.
    guide = bytearray([6])*320*23
    lettering.draw(guide, 320, 0, 2, 320, 'D-pad: Select    ○ Show/Hide', 14, None)
    for j in range(23):
        row = guide[j*320:j*320+320]
        a = sheet.tiles[0][28+j]
        # Preserve the curved white edge at the start of the prompt.
        start = 112 if j < 3 else 111
        a[start:] = row[start-110:18]
        sheet.tiles[0][92+j][:] = row[18:146]
        sheet.tiles[1][28+j][:] = row[146:274]
        sheet.tiles[1][92+j][:46] = row[274:]
    # The graph, unlike both the diary index and the story scripts,
    # places Izumi before Watarai.
    for i, person in enumerate((0, 1, 2, 3, 4, 5, 7, 6)):
        last = lexicon.FAMILY[person]
        page = sheet.tiles[5+i//6]
        x, y = i%2*64+3, (56+24*(i//2) if i < 6 else 0)+3
        art = menu.label(last.upper(), 53, 17, ink=1, edge=None, background=12)
        menu.paste(page, x, y, [row[1:-1] for row in art])


def replacements(iso, data5, checksum):
    address = data5+700*2048
    iso.seek(address)
    data = bytearray(iso.read(324*2048))
    if (hashlib.sha256(data).hexdigest() != '2c968cd434030754fa923c0ecbffcfb7f2d69e39bf98c84863d3174e476d69d3'
            or data[-4:] != checksum(data[:-4])):
        raise ValueError('Unknown monologue overlay')
    for base, bounds, draw in ((0x4b50, CHART, chart), (0xf8d0, COVERS, covers)):
        sheet = menu.Sheet(data, base, bounds)
        draw(sheet)
        sheet.save()
    headings(data)
    for who, base, count in BOOKS:
        rows = table(data, base, count)
        sources = {idx: data[a:b] for (idx, a), (_, b) in zip(rows, rows[1:])}
        values = load(ROOT/(who+'.csv'), 'id', sources)
        book(data, who, base, count, values)
    data[-4:] = checksum(data[:-4])
    return {address: data}
