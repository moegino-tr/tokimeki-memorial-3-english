"""Translate the graduation scroll without changing who appears or how the story ends."""
import csv
import hashlib
import re
import struct
from pathlib import Path

import lexicon

PATH = Path(__file__).resolve().parent/'story'/'reflection.csv'
# Offsets within DATA5 sector 148. The first script is shared. The next
# eight are selected by a pointer table in the order of the girls' IDs.
STARTS = (0x83018, 0x860d0, 0x868e0, 0x87220, 0x87a68,
          0x88130, 0x887e0, 0x89780, 0x89f30)
END = 0x8ac58
TEXT_HASH = '76e82f40e1d63484cc86505804a965d81bda397ae86c3f9d5f83f86ea19c5998'
MAP_HASH = 'fdee7b1ee8a2eaf66c60ad1b78c8a2a985661bd8afff6c3966595e3f2664ec85'
COPY_HASH = '23e446285121d7c0b67b3d6d1df1d84d4042eaff02821d71c1f76a46b9dc442f'
WIDTH = 44

# The normal story reader fills the first 8 KiB buffer with packed text
# and name tokens. Replace the Japanese two-byte copy at 0x108240, whose
# ASCII path would never advance. Expand into the second buffer and wrap
# at word boundaries. The existing counter and scroller read the CRs.
SCROLL = (
    # The shared leaf decoder only clobbers v0 and t0..t3. Reserve 20 bytes for the last phrase.
    0x03e07825,  # 108240  move t7,ra
    0x00807025,  # 108244  move t6,a0
    0x248d1feb,  # 108248  addiu t5,a0,8171
    # Input tokens are two bytes except for the one-byte paragraph breaks.
    0x90a80000,  # 10824c  lbu t0,0(a1)
    0x008d482b,  # 108250  sltu t1,a0,t5
    0x1120000e,  # 108254  beqz t1,108290 <done>
    0x00000000,  # 108258  nop
    0x1100000c,  # 10825c  beqz t0,108290 <done>
    0x2409000d,  # 108260  li t1,13
    0x11090006,  # 108264  beq t0,t1,108280 <br>
    0x00000000,  # 108268  nop
    0x0c075cca,  # 10826c  jal 1d7328
    0x00000000,  # 108270  nop
    0x24a50002,  # 108274  addiu a1,a1,2
    0x1000fff4,  # 108278  b 10824c <token>
    0x00402025,  # 10827c  move a0,v0
    0xa0880000,  # 108280  sb t0,0(a0)
    0x24a50001,  # 108284  addiu a1,a1,1
    0x1000fff0,  # 108288  b 10824c <token>
    0x24840001,  # 10828c  addiu a0,a0,1
    # Keep the original explicit breaks. Remember the most recent space in t3.
    0xa0800000,  # 108290  sb zero,0(a0)
    0x01c04025,  # 108294  move t0,t6
    0x2409000d,  # 108298  li t1,13
    0x240a0020,  # 10829c  li t2,32
    0x01005825,  # 1082a0  move t3,t0
    0x910c0000,  # 1082a4  lbu t4,0(t0)
    0x1180000d,  # 1082a8  beqz t4,1082e0 <end>
    0x010e6823,  # 1082ac  subu t5,t0,t6
    0x11890008,  # 1082b0  beq t4,t1,1082d4 <hard>
    0x018a6026,  # 1082b4  xor t4,t4,t2
    0x010c580a,  # 1082b8  movz t3,t0,t4
    0x2dad002c,  # 1082bc  sltiu t5,t5,44
    0x15a0fff8,  # 1082c0  bnez t5,1082a4 <loop>
    0x25080001,  # 1082c4  addiu t0,t0,1
    # Replace the space with CR and include the whole last word in the next line.
    0xa1690000,  # 1082c8  sb t1,0(t3)
    0x1000fff4,  # 1082cc  b 1082a0 <row>
    0x256e0001,  # 1082d0  addiu t6,t3,1
    0x25080001,  # 1082d4  addiu t0,t0,1
    0x1000fff1,  # 1082d8  b 1082a0 <row>
    0x01007025,  # 1082dc  move t6,t0
    0x01e00008,  # 1082e0  jr t7
    0x01e0f825,  # 1082e4  move ra,t7
    0x00000000,  # 1082e8  nop
    0x00000000,  # 1082ec  nop
)


def encode(text):
    """A vertical bar is a hard break. A final period occupies exactly one glyph."""
    if (not text or not text.strip('|') or not re.fullmatch(r'[ -z|]+', text) or '  ' in text
            or ' |' in text or '| ' in text or '|||' in text
            or any(len(t) > WIDTH for t in text.replace('|', ' ').split())):
        raise ValueError(f'Check graduation text: {text!r}')
    tokens = []
    for line in text.split('|'):
        if line in ('.', ','):
            tokens.append(bytes((0xce, ord(line))))
        else:
            tokens.append(lexicon.line(line))
    # A bare CR before any text is a script instruction, so begin such
    # paragraphs with an invisible token to keep the intended blank line.
    return (b'\xce\x02' if text.startswith('|') else b'') + b'\r'.join(tokens)


def messages(data, path=PATH):
    result = {}
    with path.open(newline='', encoding='utf8') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ['offset', 'size', 'source_sha256', 'english']:
            raise ValueError('Wrong graduation script columns')
        for row in reader:
            pos = int(row['offset'], 16)
            size = int(row['size'])
            if (pos in result or None in row or size <= 0 or not STARTS[0] <= pos < END
                    or hashlib.sha256(data[pos:pos+size]).hexdigest() != row['source_sha256']):
                raise ValueError(f'Unexpected graduation text at {pos:x}')
            result[pos] = (size, row['english'])
    locations = b''.join(struct.pack('<II', p, size) for p, (size, _) in sorted(result.items()))
    if len(result) != 449 or hashlib.sha256(locations).hexdigest() != MAP_HASH:
        raise ValueError('Missing or moved graduation text')
    return result


def instructions(data, start, stop):
    """Parse this overlay's script subset. Yield each offset, end, opcode and branch list.

    A branch is a pair of addresses, the signed displacement and its base.
    Switch cases count from the case byte, conditionals from the displacement,
    and calls and unconditional branches from the opcode itself.
    """
    p = start
    while p < stop:
        i = p
        op = data[p]
        p += 1
        edges = []
        if op >= 0x80 or op == 13:
            p = i
            while p < stop and (data[p] >= 0x80 or data[p] == 13):
                p += 1 if data[p] == 13 else 2
            op = 'break' if data[i:p].strip(b'\r') == b'' else 'text'
        elif data[i:i+5] == b'\x7e\x1b\x21\x0e\0':
            p = i+5
            while p < stop:
                key = data[p]
                edges.append((p+1, p))
                p += 5
                if key == 255:
                    break
            else:
                raise ValueError(f'Unterminated graduation switch at {i:x}')
        elif op == 0x1b:
            # Expressions end in a zero byte. Skip immediate operands,
            # including any zeros in the value itself.
            while p < stop and data[p]:
                p += {0x20: 3, 0x21: 2}.get(data[p], 1)
            p += 1
        elif op in (0x1d, 0x1e):
            edges.append((p, p))
            p += 4
        elif op in (2, 3) and i+7 <= stop and data[p] == 0x22 and data[i+6] == 0:
            edges.append((p+1, i))
            p += 6
        elif op == 7:
            p += 2
        elif op == 0x7d and p < stop and data[p] == 0:
            p += 1
        elif (op == 11 and p+4 <= stop and data[p:p+2] == b'\x1b\x21'
              and 61 <= data[p+2] <= 68 and not data[p+3]):
            p += 4
        elif op not in (0, 1, 4, 14, 15, 16):
            raise ValueError(f'Unknown graduation opcode {op:x} at {i:x}')
        if p > stop:
            raise ValueError(f'Truncated graduation command at {i:x}')
        yield i, p, op, edges


def compile_script(data, start, stop, entries):
    """Keep the entry point and relocate branches, including Emi's missing caption."""
    block = bytearray()
    positions = {}
    branches = []
    for i, end, op, edges in instructions(data, start, stop):
        positions[i] = len(block)
        if op == 'text':
            size, text = entries[i]
            if size != end-i:
                raise ValueError(f'Graduation text crosses a command at {i:x}')
            block.extend(encode(text))
        else:
            for field, base in edges:
                target = base + struct.unpack_from('<i', data, field)[0]
                branches.append((len(block)+field-i, len(block)+base-i, target))
            block.extend(data[i:end])
            if i == 0x8815a:
                # All four of Emi's career lists can pick 164, but the
                # original scroll omits that key. The unused block selects
                # her existing two dojo phrases. Keep the default case.
                if op != 0x7e or data[i+5:end:5] != bytes((162, 163, 161, 2, 3, 5, 6, 160, 255)):
                    raise ValueError('Unexpected career switch for Emi')
                field, base, default = branches.pop()
                block[base:base] = bytes((164, 0, 0, 0, 0))
                branches.extend(((field, base, 0x8820c), (field+5, base+5, default)))
            if op == 11 and end < stop and data[end] == 16:
                # When the chosen name is a subroutine's entire output
                # there is no English token for the name hook to detect.
                block.extend(b'\xce\x02')
    if len(block) > stop-start:
        raise ValueError(f'Graduation script {start:x} is {len(block)-(stop-start)} bytes too big')
    for field, base, dest in branches:
        if dest not in positions:
            raise ValueError(f'Branch into the middle of graduation text at {dest:x}')
        struct.pack_into('<i', block, field, positions[dest]-base)
    return block.ljust(stop-start, b'\0')


def localize(data):
    if (hashlib.sha256(data[STARTS[0]:END]).hexdigest() != TEXT_HASH
            or hashlib.sha256(data[0x8240:0x82f0]).hexdigest() != COPY_HASH
            or struct.unpack_from('<8I', data, 0x82ff4) != tuple(0x100000+p for p in STARTS[1:])):
        raise ValueError('Unexpected graduation scroll data')
    entries = messages(data)
    for start, stop in zip(STARTS, STARTS[1:]+(END,)):
        data[start:stop] = compile_script(data, start, stop, entries)
    struct.pack_into('<44I', data, 0x8240, *SCROLL)
