"""Test the preview with routines from the user's disc (optional Unicorn 2.1.4)."""
import argparse
import datetime
import hashlib
import re
import struct
import textwrap
from pathlib import Path

import unicorn as uc
from unicorn import mips_const as reg

import activities
import afterwords
import atp
import bios
import captions
import chapters
import cinema
import credits
import dialogue
import exhibitions
import extras
import fieldday
import minivoices
import models
import gameweb
import graduation
import hobbies
import inventory
import lexicon
import memorycard
import menu
import monologues
import places
import profiles
import reflection
import school
import schoolhall
import stars
import story
import topics
import webart

INPUT, SCRIPT, STATE = 0x1000000, 0x1040000, 0x1140000
# Independently reviewed SLPM-65080 setup block, including the selection
# buttons, prompts, birthday tables, padding and checksum. No precedes Yes.
SETUP_SHA256 = 'b7789a6141c0e9daf55c25c709e69be1837914262e05e8019d238316eed2e882'
SYSTEM_SHA256 = '455fe5eef93c0368aab9e230040ecb7df779d2c5c1241a37586abec9b8c41ccb'
CLUB_HEADERS = (4, 3, 4, 13, 2, 15, 15, 15, 6, 13, 3, 3, 4, 3, 3, 15, 15, 15, 4, 3)
WALK_HEADERS = (150, 150, 137, 166, 166, 158, 142, 142, 134, 143, 143, 133,
                121, 121, 119, 141, 141, 131, 140, 140, 133, 153, 153, 139)

# Fixed disc positions and original compressed stream sizes. These also
# check the opaque bytes between the end markers and the next alignment.
TEXTURES = (
    ((1495407+6299)*2048, ((0x19f0, 1782), (0x20f0, 1816), (0x2810, 1926))),
    ((1495407+11600)*2048, ((0xa600, 2059), (0xae10, 948))),
    ((1899754+4018)*2048+0x22a0, ((0x3970, 2254),)),
    (2626048, ((0x1e40, 0xcdb), (0x2b20, 0xdd0), (0x38f0, 0xbe8))),
    (2654688, ((0x1310, 0xbd4),)),
    (3215856, ((0x750, 0xabc),)),
    (3803040, ((0x17d0, 0xf73), (0x2750, 0xe2f), (0x3580, 0xda2),
               (0x4330, 0xe13), (0x5150, 0xcbc))),
    (3833872, ((0x1a40, 0xa4b),)),
    (3919200, ((0x2020, 0x1245), (0x3270, 0xfa5))),
    (3947120, ((0x2960, 0xd33), (0x36a0, 0xe77))),
    (4059504, ((0xf50, 0xa9a), (0x19f0, 0xa51), (0x2450, 0x74d), (0x5d70, 0x85e),
               (0x65d0, 0xa75), (0x7050, 0x9a3), (0x7a00, 0x860))),
    (5118608, ((0x2ef0, 0x4e5),)),
    (3891685376 + 0xa600, ((0x30e0, 0xa38), (0x3b20, 0xcae), (0x47d0, 0xcc6),
                            (0x54a0, 0xb16), (0x5fc0, 0x6e6))),
    (3891685376 + 0x170e0, ((0x52e0, 0xf20), (0x6200, 0xd43), (0x8890, 0xe77),
                             (0x9710, 0xd7f), (0xa490, 0xd60), (0xb1f0, 0xec5), (0xc0c0, 0xf8f))),
    (3891685376 + 0x312c0, ((0x3e70, 0xb04), (0x4980, 0x9d5))),
    (3892129792 + 0x4b50, ((0x1c30, 0x484), (0x20c0, 0x63f), (0x2700, 0xe3d),
                           (0x3d70, 0x79d), (0x4510, 0xa01))),
    (3892129792 + 0xf8d0, ((0x1a80, 0xb4a), (0x25d0, 0x907), (0x2ee0, 0x8b8),
                           (0x37a0, 0x938), (0x40e0, 0x802), (0x48f0, 0x972),
                           (0x5270, 0xa0a), (0x5c80, 0xb2a), (0x67b0, 0x6b4))),
    (3894112256 + 0x2ca50, ((0x2cf0, 0x866), (0x3b60, 0x73d))),
    (3899779072 + 0x172a0, ((0x200, 0x791), (0x9a0, 0xa86),
                             (0x1430, 0x97e), (0x1db0, 0xb49))),
    (3900715008 + 0x26a80, ((0x750, 0xee5), (0x1640, 0xa40), (0x2080, 0xa98))),
    (3900715008 + 0x37470, ((0x1410, 0xdcc), (0x21e0, 0x98a))),
    (3900715008 + 0x3a9f0, ((0x4230, 0xba1), (0x4de0, 0xb0e), (0x58f0, 0x844))),
    (3900715008 + 0x41220, ((0x54e0, 0xc40), (0x6120, 0xcb3), (0x7620, 0x4d9))),
    (3900715008 + 0x49c90, ((0x3e30, 0x7fa), (0x4630, 0x8e2), (0x4f20, 0x759))),
    (3900715008 + 0x53260, ((0x5a70, 0xb31), (0x65b0, 0xa19), (0x7810, 0x6f8))),
    (3900715008 + 0x5c6a0, ((0x5d50, 0x693), (0x63f0, 0x75e))),
    (3086858240, ((0x1640, 0xdee),)),
    (3086684160, ((0x2dd0, 0xbb9), (0x41f0, 0x7c3), (0x49c0, 0xa7f))),
    (3086868480, ((0x3860, 0x110b), (0x4970, 0x1170), (0x6e20, 0x8ab))),
    (3086899200, ((0xc40, 0x76d), (0x13b0, 0xd83), (0x2140, 0xe77))),
)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def wide(text):
    punctuation = {' ': '　', "'": '’', '"': '”'}
    return ''.join(punctuation.get(c, chr(ord(c)+0xfee0)) for c in text).encode('cp932')


def check_setup(preview):
    # Fixed physical location, independent of the builder's offsets.
    preview.seek(3894112256)
    block = preview.read(847872)
    check(hashlib.sha256(block).hexdigest() == SETUP_SHA256,
          "Setup prompts or surrounding data differ from the reviewed preview")
    preview.seek(3770064)
    check(hashlib.sha256(preview.read(24576)).hexdigest() == SYSTEM_SHA256,
          "System menu differs from the reviewed preview")
    check_file_layout(preview, block)
    check_name_layout(preview, block)
    check_birthday_layout(preview, block)


def check_file_layout(preview, block):
    """Run the Data Select button setup for pad and mouse in both menus."""
    # The game draws the background under the buttons even during play.
    # Match each button to its background rectangle by texture row.
    sheet = 0x2ca50
    background = sheet + struct.unpack_from('<I', block, sheet+20)[0]
    for part, button, row in ((103, 2, 0), (104, 4, 24), (105, 3, 49), (106, 5, 74)):
        _, v, width, _, left = struct.unpack_from('<5h', block, background+16*part)
        x, = struct.unpack_from('<f', block, 0x30d04+12*(button-2))
        frame, = struct.unpack_from('<f', block, 0x30f30+8*button)
        check(v == row and width == 92 and left+width/2 == x == frame,
              f"Data Select button {button} does not line up with its background")
    machine = Machine(preview)
    cpu = machine.cpu
    cpu.mem_write(0x100000, block)
    for mouse in (0, 1):
        left, right, width = (92, 147, 92) if mouse else (72, 161, 78)
        for playing in (0, 1):
            cpu.mem_write(0x945ff4, bytes([mouse]))
            cpu.mem_write(0x13269a, struct.pack('<H', playing))
            cpu.mem_write(0x907068, bytes(40))
            machine.run(0x1004ec, stop_before=0x100580)
            areas = [struct.unpack('<4hB', cpu.mem_read(0x907068+i*10, 9))
                     for i in range(4)]
            expected = [(43, 34, left, 12, 1+playing)]
            if not playing:
                expected.extend([(43, 48, left, 12, 4), (right, 48, width, 12, 5)])
            expected.append((right, 34, width, 12, 3))
            check([area for area in areas if area[-1]] == expected,
                  f"Data Select hit areas changed (mouse={mouse}, playing={playing})")


def check_name_layout(preview, block):
    """Trace the active prompt, cursor and three unchanged display-name fields."""
    machine = Machine(preview)
    cpu = machine.cpu
    cpu.mem_write(0x100000, block)
    draws, cursor = [], []

    def record(cpu, pc, *_):
        if pc == 0x10c368:
            if cpu.reg_read(reg.UC_MIPS_REG_A3):
                x = cpu.reg_read(reg.UC_MIPS_REG_F12)
                cursor.append(struct.unpack('<f', struct.pack('<I', x & 0xffffffff))[0])
            return
        x, y, ptr = (cpu.reg_read(r) for r in
                     (reg.UC_MIPS_REG_A0, reg.UC_MIPS_REG_A1, reg.UC_MIPS_REG_A2))
        text = bytes(cpu.mem_read(ptr, 12)).split(b'\0', 1)[0]
        draws.append((x, y, text))

    # Stub only the pulse timer and the three rendering calls.
    for pc in (0x2d55e0, 0x10c368, 0x10c530, 0x10c478):
        cpu.mem_write(pc, struct.pack('<II', 0x03e00008, 0))
        if pc != 0x2d55e0:
            cpu.hook_add(uc.UC_HOOK_CODE, record, begin=pc, end=pc)
    for field, label, start in ((2, b' Last:', 121), (3, b' Last:', 121),
                                (4, b'First:', 217), (5, b' Name:', 469)):
        for column in range(5 if field == 5 else 3):
            state = bytearray(256)
            state[0x60], state[0x92] = field, column
            state[0xa5:0xab], state[0xac:0xb2], state[0xe5:0xe7] = wide('Ito'), wide('Ken'), wide('K')
            cpu.mem_write(STATE, bytes(state))
            draws.clear()
            cursor.clear()
            machine.run(0x10c568, A0=STATE)
            check(draws == [(48, 20, label), (121, 20, wide('Ito')), (217, 20, wide('Ken')),
                            (377, 20, b'Nick:'), (469, 20, wide('K'))]
                  and cursor == [start + 24*column] and cpu.mem_read(STATE, 256) == state,
                  f"Wrong name field, cursor or text in setup ({field}, {column})")


def check_birthday_layout(preview, block):
    """Compare the setup overlay's actual text, hit areas and selection frames."""
    machine = Machine(preview)
    cpu = machine.cpu
    cpu.mem_write(0x100000, block)
    labels, areas, frames, tiles, cells = [], [], [], [], []

    def get(name):
        return cpu.reg_read(getattr(reg, 'UC_MIPS_REG_' + name)) & 0xffffffff

    def position():
        return struct.unpack('<ff', struct.pack('<II', get('F12'), get('F13')))

    def record(cpu, pc, *_):
        if pc == 0x10c530:
            text = bytes(cpu.mem_read(get('A2'), 8)).split(b'\0')[0].decode('cp932')
            labels.append((get('A0'), get('A1'), text))
        elif pc == 0x2ff1a8:
            areas.append((get('A1'), get('A2'), get('A3')))
        elif pc == 0x10c170:
            frames.append((*position(), 23 * get('A2')))
        elif pc == 0x10bcc8:
            tiles.append(int.from_bytes(cpu.mem_read(get('A0'), 2), 'little'))
        elif pc == 0x10c368:
            cells.append(position())

    # Isolate the two drawing loops in this private machine. Run the
    # cursor routine itself, capturing the sprite it asks the game to draw.
    for pc in (0x10c530, 0x2ff1a8, 0x10bcc8, 0x10c368, 0x2fed40, 0x2ff430,
               0x20a2a0, 0x2aecc0, 0x10c478, 0x103268, 0x2d5620):
        cpu.mem_write(pc, struct.pack('<II', 0x03e00008, 0))
    cpu.mem_write(0x103268+4, struct.pack('<I', 0x24020002))  # return a valid sign
    for pc in (0x10c530, 0x2ff1a8, 0x10c170, 0x10bcc8, 0x10c368):
        cpu.hook_add(uc.UC_HOOK_CODE, record, begin=pc, end=pc)
    # The name keyboard and confirmation buttons share the sprite selector.
    for mode, width in ((0, 1), (2, 1), (0, 3)):
        machine.run(0x10c170, A0=STATE, A1=mode, A2=width)
    check(tiles == [11, 11, 13], "Changed name or confirmation cursor")

    # The list starts in April. Its entries are months, blood types, days.
    for month, days in enumerate((30, 31, 30, 31, 31, 30, 31, 30, 31, 31, 28, 31)):
        for day in range(days):
            for rows in (labels, areas, frames, tiles, cells):
                rows.clear()
            cpu.mem_write(STATE, bytes(0x100))
            cpu.mem_write(STATE+0xf0, bytes([day % 4, month, day]))
            cpu.mem_write(STATE+0x62, bytes([11, 17+day]))
            machine.run(0x10efd8, A0=STATE)
            check(len(labels) == len(areas) == 16+days, "Wrong birthday grid length")
            for (x, y, text), area in zip(labels, areas):
                pad = len(text) - len(text.lstrip())
                check(area == (x+23*pad, y, 23*len(text.strip())), f"Wrong hit area for {text}")
            expected = [areas[i] for i in (month, 12+day%4, 16+day)]
            check(frames == expected, "Birthday highlights disagree with hit areas")
            check(tiles == [{23: 11, 46: 29, 69: 30}[w] for x, y, w in expected],
                  "Wrong birthday outline sprite")
            machine.run(0x10c990, A0=STATE)
            check(sorted(cells) == [(x, 20) for x in (144, 168, 192, 240, 264, 302, 326, 350, 515, 539)],
                  "Birthday readout cells are misaligned")


def graduation_results():
    """Test inputs for the game's script interpreter. These need not be achievable saves."""
    activities = (51, 52, 53, 54, 55, 58, 60, 61, 65, 56, 63, 59, 57, 62, 64,
                  101, 102, 103, 104, 105, 107, 108, 109, 110, 111, 112, 113, 255)
    careers = ((120, 121, 122, 1, 2, 3, 4, 5, 6, 125, 123, 124, 255),
               (134, 133, 132, 56, 1, 2, 4, 5, 130, 131, 255),
               (143, 141, 124, 142, 140, 2, 3, 5, 6, 255),
               (153, 154, 150, 122, 151, 152, 155, 2, 3, 5, 6, 255),
               (162, 163, 161, 164, 2, 3, 5, 6, 160, 255),
               (172, 170, 174, 161, 1, 2, 3, 4, 5, 6, 171, 173, 175, 255),
               (107, 181, 182, 2, 3, 5, 6, 255),
               (190, 65, 191, 161, 1, 4, 194, 193, 192, 255))

    for i, activity in enumerate(activities):
        for grade in range(7):
            for won in (0, 1):
                for partner in (0, 1+i%8):
                    yield 0, {0x141: activity, 0x142: grade, 0x143: partner,
                              0x144: 1+grade%3, 0xd8: won, 0x25: 2}
    for job in (1, 2, 3, 4, 5, 6, 58, 60, 61, 65, 56, 63, 59, 57, 62, 64,
                101, 102, 104, 105, 107, 108, 110, 109, 255):
        yield 0, {0x141: 58, 0x142: 6, 0x143: 1, 0x144: job, 0xd8: 1, 0x25: 2}
    for stat in range(6):
        for grade in (6, 4, 0, 1):
            yield 0, {0x141: 255, 0x142: grade, 0x143: 1, 0x144: 1, 0xd8: 1, 0x25: stat}
    for girl, options in enumerate(careers, 1):
        for job in options:
            for selected, partner in ((girl, girl), (girl, 0), (0, 0)):
                for bonus in (0, 1):
                    for same in ((0, 1) if partner else (0,)):
                        yield girl, {0x15b: job, 0x13b: selected, 0x143: partner,
                                     0x15c: same, 1: bonus, 0xdf: bonus}


class Machine:
    def __init__(self, iso):
        self.cpu = cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_MIPS64 | uc.UC_MODE_LITTLE_ENDIAN)
        self.checked_lists = set()
        self.checked_titles = set()
        cpu.ctl_set_cpu_model(reg.UC_CPU_MIPS64_MIPS64R2_GENERIC)
        cpu.mem_map(0, 32 << 20)
        for offset, address, size in ((0x43e700, 0x1d5000, 0x2970),
                                      (0x140, 0x1d8000, 0x140b00),
                                      (0x140c80, 0x318b80, 0x2e5250),
                                      (0x425f00, 0x5fde00, 0x18580)):
            iso.seek(story.ELF + offset)
            cpu.mem_write(address, iso.read(size))
        status = reg.UC_MIPS_REG_CP0_STATUS
        cpu.reg_write(status, cpu.reg_read(status) | 0x20000000)

    def run(self, pc, end=0x1d7e00, *, stop_before=None, **registers):
        for name, value in registers.items():
            self.cpu.reg_write(getattr(reg, 'UC_MIPS_REG_' + name), value)
        self.cpu.reg_write(reg.UC_MIPS_REG_RA, end)
        self.cpu.reg_write(reg.UC_MIPS_REG_SP, 0x1f00000)
        if stop_before is not None:
            hook = self.cpu.hook_add(uc.UC_HOOK_CODE, lambda cpu, *_: cpu.emu_stop(),
                                     begin=stop_before, end=stop_before)
        try:
            self.cpu.emu_start(pc, end, count=64_000_000 if pc == 0x1e93d0 else 2_000_000)
        finally:
            if stop_before is not None:
                self.cpu.hook_del(hook)
        check(self.cpu.reg_read(reg.UC_MIPS_REG_PC) == (stop_before or end),
              f"Timeout at {pc:x}")
        return self.cpu.reg_read(reg.UC_MIPS_REG_V0)

    def caption_state(self, *, verify=False):
        # The dialogue box clips its text to a much smaller rectangle.
        # A caption needs the whole screen only until it has printed.
        for address, data in ((0x5f4dc0, struct.pack('<4H', 28, 628, 144, 216)),
                              (0x907050, bytes(range(24)))):
            if verify:
                check(self.cpu.mem_read(address, len(data)) == data,
                      f"Caption changed shared text settings at {address:#x}")
            else:
                self.cpu.mem_write(address, data)

    @staticmethod
    def caption_ink(cpu):
        check(cpu.mem_read(0x5f4dc0, 8) == struct.pack('<4H', 0, 639, 0, 223)
              and cpu.mem_read(0x90705c, 8) == struct.pack('<ff', 1, 1), "Caption bounds")
        # Model the color/style side effects of the glyph routine we stub.
        cpu.mem_write(0x907054, b'\x80'*5)
        cpu.mem_write(0x907064, b'\0')

    def check_letters(self, original):
        """Use all 94 original lookup codes, including both planes of each tile."""
        base = 0x5480f0
        length = 416 * 47
        original.seek(story.ELF + base - 0x1d7f00 - 416)
        before = original.read(length + 832)
        after = self.cpu.mem_read(base - 416, length + 832)
        check(before[:416] == after[:416] and before[-416:] == after[-416:],
              "Changed either tile next to the English font")
        check(hashlib.sha256(after[416:-416]).hexdigest() ==
              '10e383b951761c11c29100e0cdca173696777cab248d4ab528ca056933bd2473',
              "English letter shapes changed")
        for slot in range(94):
            code = 33 + slot
            address = self.run(0x2fe5c8, A0=0xed9f + slot)
            plane = self.cpu.mem_read(0x907050, 1)[0] & 1
            check((address, plane) == (base + 416 * (slot // 2), slot % 2),
                  f"Wrong PS2 font lookup for {code}")
            offset = address - base + 416
            def unpack(data):
                return [(byte >> (shift + 2 * plane)) & 3
                        for byte in data[offset:offset+416] for shift in (0, 4)]
            old, new = unpack(before), unpack(after)
            if code in (92, 96, 123, 124, 125, 126):
                check(new == old, f"Changed original character {code}")
            else:
                check(new != old and {1, 3} <= set(new), f"Missing character {code}")
                check(all(i % 32 < 14 and 3 <= i // 32 < 25
                          for i, pixel in enumerate(new) if pixel), f"Letter overflow {code}")
        self.check_spacing()
        return 88

    def check_spacing(self):
        """Capture draw positions from the game, including counted strings."""
        def bits(value):
            return struct.unpack('<I', struct.pack('<f', value))[0]

        cases = (('Oh...?', -1, (0, 1, 2, 2.625, 3.25, 4.25)),
                 ('. .', -1, (0, 2)), ('...!', -1, (0, .625, 1.25, 2.25)),
                 ('A. B.', -1, (0, 1, 3, 4)), ('10.5', -1, (0, 1, 2, 3)),
                 ('星...A', -1, (0, 2, 2.625, 3.25, 4.25)),
                 ('..', 2, (0, .625)), ('A.', 2, (0, 1)), ('.', 1, (0,)))
        cpu = self.cpu
        positions = []

        def draw(cpu, *_):
            positions.append(cpu.reg_read(reg.UC_MIPS_REG_F12) & 0xffffffff)

        # Stub only the final upload to the graphics processor in this
        # private machine. Keep the actual lookup and pen movement.
        call = 0x2fe758
        original = bytes(cpu.mem_read(call, 8))
        cpu.mem_write(call, struct.pack('<II', 0x03e00008, 0))
        hook = cpu.hook_add(uc.UC_HOOK_CODE, draw, begin=call, end=call)
        try:
            for factor in (.5, 1, 1.25):
                cpu.mem_write(0x90705c, struct.pack('<f', factor))
                for line, count, offsets in cases:
                    raw = line.encode('cp932') + (b'\0' if count < 0 else b'')
                    # A read past the given count must fault, even if the
                    # last letter is the first period of a longer string.
                    start = (32 << 20) - len(raw)
                    cpu.mem_write(start, raw)
                    positions.clear()
                    self.run(0x2fea48, stop_before=0x2feba0, A0=0, A1=start,
                             A2=count & 0xffffffff, F12=bits(20), F13=bits(9))
                    check(positions == [bits(20 + x * 11.5 * factor) for x in offsets],
                          f"Incorrect dot spacing in {line!r} at scale {factor}")
        finally:
            cpu.hook_del(hook)
            cpu.mem_write(call, original)

    def check_messages(self):
        """Read back the actual text, pointer and length used by the centered window."""
        cpu = self.cpu
        addr = 0x90bfc8
        original = bytes(cpu.mem_read(addr, 192))
        scratch = bytes(cpu.mem_read(0x39d820, 104))
        guard = bytes(cpu.mem_read(0x39d81c, 4)), bytes(cpu.mem_read(0x39d888, 320))

        def render(raw, expected=None):
            data = raw.ljust(192, b'\0')
            cpu.mem_write(addr, data)
            count = self.run(0x30fedc, stop_before=0x30fee4)
            ptr = self.run(0x30ffb4, stop_before=0x30ffbc)
            if expected is None:
                check(ptr == addr and count == len(raw), "Lost native notification fallback")
            else:
                check(count == len(expected) <= 46 and ptr in (0x39d828, 0x39d858)
                      and cpu.mem_read(ptr, count+1) == expected.encode('ascii')+b'\0',
                      f"Wrong notification text or size for {expected}")
            check(cpu.mem_read(addr, 192) == data, "Changed the name or the event's message")
            check(cpu.mem_read(0x39d81c, 4) == guard[0] and cpu.mem_read(0x39d888, 320) == guard[1],
                  "Overflow while preparing a notification")

        forms = {s+t for s in (*lexicon.FAMILY[:8], *lexicon.GIVEN[:8])
                 for t in ('-san', '', '-chan')} | set(lexicon.NICKNAMES)
        try:
            for name in sorted(forms):
                render(wide(name+': Birthday  '), f"You learned {name}'s birthday!")
                render(wide(name+': Blood type'), f"You learned {name}'s blood type!")
                render(wide(name+': Club     '), f"You learned which club {name} is in!")
                render(wide(name+': Saved!   '), f"You got {name}'s number!")
            for label in ('Girls: Grades', 'Aizawa: Birthday cake!', 'X'*46,
                          'A'*16+': Saved!', 'Got Cake Rain!', "Shinjo's research"):
                render(wide(label), label)
            for topic in topics.LABELS.values():
                render(wide('+  '+topic+' (topic)'), 'New topic: '+topic)
            for site in gameweb.SITES:
                render(wide('['+site+'] new site!'), 'New site: '+site)
            for spot in places.MAP:
                render(wide('Spot: '+spot+' found!'), 'New spot: '+spot)
            for similar in ('Spot: Tea', '+  Debating', '[] new site!', '[X] old site!',
                            'Something found!', '+  (topic)', 'Spot:  found!'):
                render(wide(similar), similar)
            render(wide('+  '+'A'*35+' (topic)'), 'New topic: '+'A'*35)
            render(wide('Music box    '), 'Music box')
            render(b'')
            render(wide('  '))
            render(wide('X'*47))
            render('一郎'.encode('cp932')+wide(': Saved!'))
            render(wide('Ken')+'一'.encode('cp932'))
        finally:
            cpu.mem_write(addr, original)
            cpu.mem_write(0x39d820, scratch)
        return 4*len(forms)

    def check_schoolhall(self):
        """Exercise both calendar paths, speeches and overheard voices."""
        self.scalar_strings()
        cpu = self.cpu
        full_space = b'\x81\x40'
        for name in (*dialogue.SPEAKERS, 'Girl', 'Boy', 'AJ', 'K', '伊藤', '星', 'さき'):
            japanese = not name.isascii()
            if japanese:
                raw = name.encode('cp932')
            elif name in ('AJ', 'K'):
                raw = wide(name)
            else:
                raw = dialogue.speaker(name)
            cpu.mem_write(SCRIPT, raw + bytes(8))
            cpu.mem_write(0xae77d0, bytes(0xe30))
            self.run(0x256bbc, stop_before=0x256c48, S0=SCRIPT)
            rendered = bytes(cpu.mem_read(0x876a20, 16)).split(b'\0')[0]
            expect = full_space+raw+full_space if japanese and len(raw) == 2 else raw
            check(rendered == expect and cpu.mem_read(0xae85db, 1)[0] ==
                  (0x58 if japanese and len(raw) == 4 else 0), f"Speaker spacing for {name}")

        panels, lines = [], []

        def observe(cpu, pc, *_):
            args = [cpu.reg_read(r) & 0xffffffff for r in (
                reg.UC_MIPS_REG_A0, reg.UC_MIPS_REG_A1, reg.UC_MIPS_REG_A2,
                reg.UC_MIPS_REG_A3, reg.UC_MIPS_REG_T0, reg.UC_MIPS_REG_T1)]
            if pc == 0x212960:
                panels.append(args)
                return
            self.caption_ink(cpu)
            layer, x, y, pos, limit, _ = args
            check(layer == 44 and limit == 0xffffffff and
                  (0x39d1e0 <= pos < 0x39d820 or 0x42aca0 <= pos < 0x42b2fc),
                  "Invalid calendar caption pointer")
            raw = bytes(cpu.mem_read(pos, 46)).split(b'\0')[0]
            check(raw[:2] == b'\x13\x07', "Ceremony font")
            lines.append((x, y, raw[2:].decode('ascii')))

        def frame(voice, text='', mode=0, pc=0x27ced0):
            panels.clear()
            lines.clear()
            self.caption_state()
            cpu.mem_write(0x876aac, struct.pack('<I', voice))
            cpu.mem_write(STATE+0x61, bytes([mode]))
            result = self.run(pc, stop_before=0x27d120, S2=STATE, S4=INPUT, V0=0)
            self.caption_state(verify=True)
            check(result == 3 and cpu.reg_read(reg.UC_MIPS_REG_V1) == mode and
                  cpu.reg_read(reg.UC_MIPS_REG_S2) == STATE and
                  cpu.reg_read(reg.UC_MIPS_REG_S4) == INPUT and
                  cpu.reg_read(reg.UC_MIPS_REG_SP) == 0x1f00000, "Calendar update")
            x = 320-6*len(text)
            panel = [x-10, 126, 660-x*2, 18, 0x571c1014, 43]
            check(panels == ([panel] if text else []) and
                  lines == ([(x, 128, text)] if text else []), f"School caption: {text!r}")

        hooks = []
        for pc in (0x212960, 0x2febe0):
            cpu.mem_write(pc, struct.pack('<II', 0x03e00008, 0))
            hooks.append(cpu.hook_add(uc.UC_HOOK_CODE, observe, begin=pc, end=pc))
        try:
            for day, mode, slide, y, expect in (
                    (7, 0, 0, 12, 50), (8, 0, 0, 50, 12), (372, 0, 0, 12, 12),
                    (7, 1, 0, 12, 12), (7, 3, 0, 12, 12), (7, 0, 1, 12, 12),
                    (8, 0, 0, 49, 49)):
                cpu.mem_write(0x93bd78, struct.pack('<H', day))
                cpu.mem_write(STATE+0x61, bytes([mode, slide]))
                cpu.mem_write(INPUT, struct.pack('<hhf', 0, 12, y))
                for pc in (0x27cfb0, 0x27d0d4):
                    self.run(pc, stop_before=0x242610, V1=INPUT, S2=STATE)
                    check(cpu.reg_read(reg.UC_MIPS_REG_S1) ==
                          (50 if day == 7 and not mode else 12), "Date slide target")
                frame(0, mode=mode, pc=0x27d118 if slide else 0x27ced0)
                check(cpu.mem_read(INPUT+4, 4) == struct.pack('<f', expect), "Date placement")
            count = 0
            for voice, track in zip((0xa10012, 0xa1002a), schoolhall.tracks()):
                frame(voice, mode=1)
                for end, (text,) in track:
                    frame(voice, text)
                    cpu.mem_write(0x39d1c8, struct.pack('<I', end*6-1))
                    frame(voice, text, pc=0x27d118)
                    count += 1
                frame(voice)
                frame(voice)
                frame(0)
                frame(voice, track[0][1][0])
                frame(voice+1)
                frame(voice, track[0][1][0])
            # Use the exact cue bytes and speaker slots from the Japanese
            # scripts. Exercise both the wait and dot selectors. Reach the
            # original sound function with its original arguments and
            # return address. The ordinary uses of four of these clips
            # have no wait or dots and must not receive a second subtitle.
            examples = (
                (2, 0x11148d), (11, 0xa10004), (2, 0x11058a), (11, 0xa10006),
                (2, 0x110584), (11, 0xa10007), (11, 0xa10008), (2, 0x11059b),
                (11, 0xa10009), (2, 0x11059c), (2, 0x111843), (3, 0x21102e),
                (4, 0x3111fb), (4, 0x311826), (7, 0x610462),
            )

            def play(slot, number, suffix, muted=False):
                cue = (bytes.fromhex('701b2000000020') + bytes([slot+60, 0, 0, 34])
                       + struct.pack('<IB', number, 0) + suffix)
                cpu.mem_write(SCRIPT+1, cue)
                cpu.mem_write(STATE, struct.pack('<I', SCRIPT+17))
                cpu.mem_write(0x876a80, bytes(48))
                cpu.mem_write(0x945ffe+slot, bytes([int(not muted)]))
                if muted:
                    self.run(0x2553c0, stop_before=0x297e10,
                             FP=SCRIPT+1, S2=STATE, S3=slot, S5=number)
                else:
                    self.run(0x2553c0, stop_before=0x2553d4,
                             FP=SCRIPT+1, S2=STATE, S3=slot, S5=number)
                    self.run(0x255484, stop_before=0x257380,
                             FP=SCRIPT+1, S2=STATE, S3=slot, S5=number)
                check(cpu.reg_read(reg.UC_MIPS_REG_A0) == slot and
                      cpu.reg_read(reg.UC_MIPS_REG_A1) == (60 if muted else number) and
                      cpu.reg_read(reg.UC_MIPS_REG_RA) == (0x2554a0 if muted else 0x255490) and
                      cpu.reg_read(reg.UC_MIPS_REG_FP) == SCRIPT+1 and
                      cpu.mem_read(0x876a80, 48) == bytes(48) and
                      cpu.mem_read(SCRIPT+1, len(cue)) == cue,
                      "Overheard voice call")
                if not muted:
                    cpu.mem_write(0x876a80+slot*4, struct.pack('<I', number))
                return number if slot == 11 and not muted else 0

            offscreen = schoolhall.overheard()
            check(len(offscreen) == len(examples), "Overheard voice count")
            for i, ((slot, number), track) in enumerate(zip(examples, offscreen)):
                suffix = b'\xa7 \x0f' if 1 <= i <= 9 else b'\x0f\x1b '
                for muted in (False, True):
                    active = play(slot, number, suffix, muted)
                    for end, (text,) in track:
                        frame(active, text)
                        cpu.mem_write(0x39d1c8, struct.pack('<I', end*6-1))
                        frame(active, text, pc=0x27d118)
                    frame(active)
                    frame(active)
                    frame(play(slot, number, b'\xd4\x80', muted))
                    frame(play(slot, number, suffix, muted), track[0][1][0])
                    if not muted:
                        cpu.mem_write(0x876a80, bytes(48))
                        frame(0)
                    frame(play(slot+1 if slot < 11 else 1, number, suffix, muted))
                    frame(play(slot, number+0x400, suffix, muted))
                count += len(track)
            frame(0)
        finally:
            for hook in hooks:
                cpu.hook_del(hook)
        return count

    def check_cinema(self, original, preview):
        """Play the first and last tick of every legend and interview cue.

        Stub the MPEG decoder, rectangle submission and glyph submission
        only. Keep the in-game selection, timing, placement and font setup.
        """
        for stream in (original, preview):
            stream.seek(3900715008)
        before, after = (stream.read(260*2048) for stream in (original, preview))
        check(story.checksum(after[:-4]) == after[-4:], "Title subtitle checksum")
        check(before[0x6ceb0:0x6ced4] == after[0x6ceb0:0x6ced4]
              == struct.pack('<9I', 0, *range(0xb10000, 0xb10008))
              and before[0x6cc60:0x6cc84] == after[0x6cc60:0x6cc84],
              "Changed legend voices or animation times")
        check(before[0x74d40:0x74e20] == after[0x74d40:0x74e20], "Changed interview files")
        cpu = self.cpu
        cpu.mem_write(0x100000, after)
        for pc in (0x121358, 0x212960, 0x2febe0):
            cpu.mem_write(pc, struct.pack('<II', 0x03e00008, 0x02e01021 if pc == 0x121358 else 0))
        panels, text = [], []

        def observe(cpu, pc, *_):
            args = [cpu.reg_read(r) & 0xffffffff for r in (
                reg.UC_MIPS_REG_A0, reg.UC_MIPS_REG_A1, reg.UC_MIPS_REG_A2,
                reg.UC_MIPS_REG_A3, reg.UC_MIPS_REG_T0, reg.UC_MIPS_REG_T1)]
            if pc == 0x212960:
                panels.append(args)
                return
            self.caption_ink(cpu)
            layer, x, y, pos, limit, _ = args
            check(layer == 44 and limit == 0xffffffff and 0x127b60 <= pos < 0x1631ee,
                  "Invalid movie text pointer")
            raw = bytes(cpu.mem_read(pos, 46)).split(b'\0')[0]
            check(raw[:2] == b'\x13\x07' and 1 <= len(raw[2:]) <= 42, "Movie text format")
            text.append((x, y, raw[2:].decode('ascii')))

        def frame(i, t, lines, mode=3, result=0, decoder=INPUT):
            panels.clear()
            text.clear()
            self.caption_state()
            if i < 8:
                cpu.mem_write(0x16aa6c, bytes([i+1]))
                cpu.mem_write(STATE+0xb8, struct.pack('<h', t+60))
                got = self.run(0x118c70, end=0x118c78, S0=SCRIPT, S2=STATE)
                check(got == (t+60 < 181), "Changed opening transition")
            else:
                cpu.mem_write(0x17cf40, struct.pack('<IB', i-8, mode))
                cpu.mem_write(0x17cf64, struct.pack('<I', decoder))
                cpu.mem_write(INPUT+4, struct.pack('<I', t//2))
                got = self.run(0x1112a4, end=0x1112ac, S0=SCRIPT, S2=STATE, S7=result)
                check(got == result, "Changed video playback result")
            self.caption_state(verify=True)
            check(cpu.reg_read(reg.UC_MIPS_REG_S0) == SCRIPT and
                  cpu.reg_read(reg.UC_MIPS_REG_S2) == STATE and
                  cpu.reg_read(reg.UC_MIPS_REG_SP) == 0x1f00000, "Movie call frame")
            check(panels == ([[38, 180, 564, 34, 0x641c1014, 43]] if lines else []),
                  "Wrong movie caption background")
            check(text == [(320-6*len(row), y, row) for y, row in
                           zip((198,) if len(lines) == 1 else (182, 198), lines)],
                  f"Movie {i} frame {t}: wrong captions {text}")

        hooks = [cpu.hook_add(uc.UC_HOOK_CODE, observe, begin=pc, end=pc)
                 for pc in (0x212960, 0x2febe0)]
        try:
            frame(-1, 300, [])
            frame(0, -1, [])
            frame(17, 300, [])
            frame(8, 300, [], decoder=0)
            frame(8, 300, [], result=1)
            for state in (0, 1, 2, 4):
                frame(8, 300, [], mode=state)
            count = 0
            for i, track in enumerate(cinema.tracks()):
                t = 0
                for end, lines in track:
                    frame(i, t, lines)
                    t = end*6
                    frame(i, t-(1 if i < 8 else 2), lines)
                    count += bool(lines)
                frame(i, t, [])
                frame(i, 0, track[0][1])
        finally:
            for hook in hooks:
                cpu.hook_del(hook)
        return count

    def check_planetarium(self, original, preview):
        # Use a private CPU for this test. Only replace the final camera
        # update and glyph submission. Run the real cue loop and font setup.
        address, length = 3898759168, 81*2048
        original.seek(address)
        preview.seek(address)
        before, data = original.read(length), preview.read(length)
        check(story.checksum(data[:-4]) == data[-4:], "Planetarium checksum")
        targets = (0x3d5c, 0x4c24, 0x5d6c, 0x6fdc, 0x4298, 0x528c, 0x634c, 0x757c)
        fixed = bytearray(data[:0x19000])
        for pos in (0xa4, 0x468, *targets):
            fixed[pos:pos+4] = before[pos:pos+4]
        moved = 0
        for pos in range(0, 0x7ec0, 4):
            word = struct.unpack_from('<I', before, pos)[0]
            if word & 0xffe0ffff in (0x3c000012, 0x3c000013):
                check(struct.unpack_from('<I', data, pos)[0] == word+1, 'Star workspace address')
                fixed[pos] -= 1
                moved += 1
        check(moved == 24 and fixed == before[:len(fixed)], 'Unrelated planetarium change')
        cpu = self.cpu
        cpu.mem_write(0x100000, data)
        cpu.mem_write(0x128800, b'\x5a'*0x10010)
        self.run(0x1000a4, stop_before=0x1e7c78, A0=0, A1=0x910000)
        check(cpu.reg_read(reg.UC_MIPS_REG_A1) == 0x90e710
              and cpu.mem_read(0x128800, 0x7e0) == b'\x5a'*0x7e0
              and cpu.mem_read(0x128fe0, 0xf820) == bytes(0xf820)
              and cpu.mem_read(0x138800, 16) == b'\x5a'*16, 'Planetarium init')
        for pc in (0x1011b8, 0x2febe0):
            cpu.mem_write(pc, struct.pack('<II', 0x03e00008, 0))
        rendered = []

        def draw(cpu, *_):
            self.caption_ink(cpu)
            layer, x, y, pos, limit = (cpu.reg_read(r) & 0xffffffff for r in (
                reg.UC_MIPS_REG_A0, reg.UC_MIPS_REG_A1, reg.UC_MIPS_REG_A2,
                reg.UC_MIPS_REG_A3, reg.UC_MIPS_REG_T0))
            check(layer == 44 and limit == 0xffffffff and 0x119300 <= pos < 0x1287fc,
                  'Invalid subtitle draw')
            line = bytes(cpu.mem_read(pos, 46)).split(b'\0')[0]
            check(line[:2] == b'\x13\x07' and 1 <= len(line[2:]) <= 42, 'Subtitle ink')
            rendered.append((x, y, line[2:].decode('ascii')))

        def tick(expected):
            rendered.clear()
            self.caption_state()
            self.run(0x100468, 0x100470, S0=55, S1=STATE)
            self.caption_state(verify=True)
            check(cpu.reg_read(reg.UC_MIPS_REG_S0) == 55 and
                  cpu.reg_read(reg.UC_MIPS_REG_S1) == STATE and
                  cpu.reg_read(reg.UC_MIPS_REG_SP) == 0x1f00000, 'Planetarium call frame')
            check(rendered == [(320-6*len(text), y, text)
                               for y, text in zip((193,) if len(expected) == 1 else (177, 193),
                                                  expected)], f'Wrong subtitle {rendered}')

        hook = cpu.hook_add(uc.UC_HOOK_CODE, draw, begin=0x2febe0, end=0x2febe0)
        try:
            tick([])
            tracks = captions.read_cues('planetarium.csv', captions.SHOWS, captions.DURATIONS)
            for call, voice, cues in zip(targets, (0, 1, 2, 3, 201, 202, 203, 204), tracks):
                self.run(0x100000 + call, stop_before=0x1efd50, A0=0xa10000)
                check(cpu.reg_read(reg.UC_MIPS_REG_A0) == 0xa10000 + voice
                      and cpu.reg_read(reg.UC_MIPS_REG_RA) == 0x100008 + call,
                      'Changed planetarium narration')
                for end, lines in cues:
                    tick(lines)
                    cpu.mem_write(0x119004, struct.pack('<I', end*6-1))
                    tick(lines)
                tick([])
                tick([])
                # Replay the same talk, then skip it with the game button.
                self.run(0x100000 + call, stop_before=0x1efd50, A0=0xa10000)
                tick(cues[0][1])
                cpu.mem_write(0x90d75c, b'\0\x08')
                self.run(0x100040, A0=STATE, A1=4)
                tick([])
                cpu.mem_write(STATE+0x28, bytes(2))
                tick([])
        finally:
            cpu.hook_del(hook)
        return sum(map(len, tracks))

    def check_menus(self, original, preview):
        for base, streams in TEXTURES:
            for start, size in streams:
                preview.seek(base+start)
                data = preview.read(size)
                expected = atp.decode(b'ATP\0\0\x20\0\0' + data, 8192)
                self.cpu.mem_write(INPUT, data)
                length = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
                check(length == 8192 and self.cpu.mem_read(SCRIPT, length) == expected,
                      f"Game could not unpack texture at {base+start}")
                original.seek(base+start+size)
                gap = -(start+size) % 16
                check(original.read(gap) == preview.read(gap),
                      f"Changed padding after texture at {base+start}")
        # Only Saturday's foreground RGB should differ in the HUD palettes.
        for disc in (original, preview):
            disc.seek(2626048 + 0x1ad0)
        palettes = bytearray(original.read(13*64))
        palettes[2*64+60:2*64+63] = bytes.fromhex('50c0d4')
        check(preview.read(len(palettes)) == palettes, "Unexpected date palette")
        self.check_activity_labels()
        self.check_event_labels()
        self.check_calendar_names(original)
        preview.seek(3891685376)
        block = preview.read(217*2048)
        check(story.checksum(block[:-4]) == block[-4:], "Outfit overlay checksum")
        for pos, word in ((0x36b58, 'None'), (0x36b68, 'Off')):
            check(block[pos:pos+16] == wide(word).ljust(16, b'\0'), "Wrong equipment option")

    def check_activity_labels(self):
        # Read both icon lists. Skip the draw call between measuring the
        # string and sizing the box, which preserves s0 and s3.
        cpu = self.cpu
        for table, count in ((0x426a28, 10), (0x426ad0, 9)):
            for i in range(count):
                addr, = struct.unpack('<I', cpu.mem_read(table + 12*i, 4))
                label = menu.COMMANDS[addr].encode('ascii')
                check(cpu.mem_read(addr, len(label)+1) == label + b'\0',
                      f"Bad activity name at {addr:x}")
                for scale in (0.5, 1.0):
                    cpu.mem_write(STATE+16, struct.pack('<f', scale))
                    self.run(0x25a080, stop_before=0x25a090, V0=len(label))
                    width = self.run(0x25a0b4, stop_before=0x25a140, S2=STATE)
                    expected = round(len(label) * 12 * 0.8 * scale) - 4
                    check(width == expected, f"Wrong box width for {label!r} at {scale}")

    def check_event_labels(self):
        self.scalar_strings()
        for i, name in enumerate(lexicon.GIVEN, 1):
            for index, event in ((1, ' (date)'), (2, "'s birthday")):
                self.cpu.mem_write(STATE, b'\x55'*24)
                self.run(0x297040, stop_before=0x297058, V0=i, A1=STATE, S3=0x4db3d0 + index*8)
                expected = (name + event).encode('ascii') + b'\0'
                check(self.cpu.reg_read(reg.UC_MIPS_REG_S2) == STATE
                      and len(expected) <= 20
                      and self.cpu.mem_read(STATE, 24) == expected.ljust(24, b'\x55'),
                      f"Bad calendar event for {name}")

    def check_calendar_names(self, original):
        # The date table spans April 2002 to March 2005. Read the ID
        # from the Japanese disc and let the game look up each name.
        self.scalar_strings()
        cpu = self.cpu

        def read(address, size):
            original.seek(382*2048 + address - 0x1d7f00)
            return original.read(size)

        def copy(ptr, label, row):
            raw = label.encode('ascii') + b'\0'
            check(0 < len(raw) <= 20 and cpu.mem_read(ptr, len(raw)) == raw,
                  f'Unexpected calendar text for {label}')
            # Exercise all three alignments in the 21-byte list.
            start = STATE + (row % 3)*21
            cpu.mem_write(STATE-4, b'\x55'*72)
            self.run(0x2af36c, A0=start, A1=ptr)
            i = start - STATE + 4
            check(cpu.mem_read(STATE-4, 72) == b'\x55'*i + raw.ljust(72-i, b'\x55'),
                  f'Calendar copy outside row for {label}')

        days = read(0x413858, 1096*4)
        check(cpu.mem_read(0x413858, len(days)) == days, 'Calendar dates changed')
        # Run the entire date formatter, including weekday and holiday lookup.
        # The S sprites are separate even though the letters look identical.
        codes = {' ': 32, '/': 96, **{str(i): 84+i for i in range(10)}}
        cpu.mem_write(STATE+0x5c, struct.pack('<I', INPUT))
        for day, (word,) in enumerate(struct.iter_unpack('<I', days)):
            date = datetime.date(2002, 4, 1) + datetime.timedelta(days=day)
            text = f'{date.year}  {date.month:2}/{date.day:2} '
            weekday = date.isoweekday() % 7
            palette = 2 if weekday == 6 else (word >> 6) & 1
            cpu.mem_write(INPUT, struct.pack('<H', day))
            cpu.mem_write(STATE+0x74, b' '*12)
            cpu.mem_write(STATE+0x81, b'\xff')
            cpu.mem_write(STATE+0xc1, b'\xff')
            self.run(0x27b550, 0x27b74c, S1=STATE)
            check(cpu.mem_read(STATE+0x74, 12) == bytes(codes[c] for c in text)
                  and cpu.mem_read(STATE+0x81, 1)[0] == 0x62 + weekday
                  and cpu.mem_read(STATE+0xc1, 1)[0] == palette,
                  f'Invalid date display or weekday color for {date}')
        names = struct.unpack('<18I', read(0x413810, 72))
        holidays = 0
        for day, (word,) in enumerate(struct.iter_unpack('<I', days)):
            index = (word >> 11) & 127
            ptr = self.run(0x230de8, A0=day)
            if index == 0:
                check(ptr == 0, f'Unexpected holiday on day {day}')
                continue
            check(1 <= index <= 17 and 0x601e48 <= ptr < 0x601f48,
                  f'Bad holiday pointer on day {day}')
            copy(ptr, menu.COMMANDS[names[index]], holidays)
            holidays += 1
        check(holidays == 53, 'Wrong number of calendar holidays')
        for i in range(44):
            address = 0x4db3e8 + 8*i
            entry = read(address, 8)
            code, ptr = struct.unpack('<II', cpu.mem_read(address, 8))
            oldcode, old = struct.unpack('<II', entry)
            check(code == oldcode and 0x607908 <= ptr < 0x607b00,
                  f'Changed schedule event {i}')
            copy(ptr, menu.COMMANDS[old], i)

    def check_posters(self, original, preview):
        locations = ((0, 13), (13, 12), (25, 9), (34, 11), (45, 13),
                     (58, 11), (69, 10), (79, 12), (91, 12), (103, 13))
        for sector, count in locations:
            offset = 3062593536 + 2048*sector
            original.seek(offset)
            preview.seek(offset)
            before = original.read(count*2048)
            after = preview.read(count*2048)
            check((before == after) == (sector == 69), f"Wrong poster changed at {sector}")
            check(before[:1120] == after[:1120] and story.checksum(after[:-4]) == after[-4:],
                  f"Invalid poster palette or checksum at {sector}")
            raw = atp.decode(b'ATP\0\0\xa5\0\0' + after[1120:], 42240)
            self.cpu.mem_write(INPUT, after[1120:])
            length = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
            check(length == 42240 and self.cpu.mem_read(SCRIPT, length) == raw,
                  f"Game could not unpack poster at {sector}")

    def check_instructions(self, original, preview):
        # Independent disc locations, stream limits and controller diagram
        # rectangles. Only lettering changes, using the original palette.
        for sector, count, size, rect in (
                (1051, 34, 66568, (25, 248, 236, 369)),
                (3284, 35, 69029, (25, 263, 230, 373)),
                (4136, 29, 57674, (175, 247, 378, 372)),
                (5232, 30, 58991, (20, 187, 231, 306)),
                (6426, 31, 61305, (33, 240, 238, 371))):
            offset = 3096131584 + sector*2048
            original.seek(offset)
            preview.seek(offset)
            old, new = (f.read(count*2048) for f in (original, preview))
            check(old[:1120] == new[:1120] and old[1120+size:-4] == new[1120+size:-4]
                  and story.checksum(new[:-4]) == new[-4:], f"Bad card metadata at {sector}")
            a, b = (atp.decode(b'ATP\0\0\0\3\0' + d[1120:1120+size], 196608) for d in (old, new))
            left, top, right, bottom = rect
            check(a != b and all(a[y*512+left:y*512+right] == b[y*512+left:y*512+right]
                                 for y in range(top, bottom)), f"Controller changed at {sector}")
            self.cpu.mem_write(INPUT, new[1120:1120+size])
            self.cpu.mem_write(SCRIPT+196608, b'\xa5'*16)
            length = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
            check(length == 196608 and self.cpu.mem_read(SCRIPT, length+16) == b+b'\xa5'*16,
                  f"Game could not unpack instruction card at {sector}")

    def check_scores(self, original, preview):
        # Independent sector list and permitted pixel rectangles. This
        # protects e.g. the medal numbers, timer and the ninth player name.
        place = [(0, 0, 120, 120)]
        ranks = [(0, 120, 360, 240)] + [(i*120+85, 8, i*120+119, 44) for i in range(4)]
        for sector, count, rects in (
                (950, 2, place), (992, 5, ranks), (3262, 2, place), (3264, 5, ranks),
                (1006, 13, [(132, 64, 256, 138), (21, 138, 256, 256), (16, 201, 21, 226)]),
                (1028, 13, [(0, 64, 145, 138), (0, 138, 235, 256), (235, 201, 240, 226)]),
                (1019, 9, [(21, 0, 256, 74)]),
                (1041, 10, [(0, 0, 235, 74), (57, 102, 209, 144)]),
                (3256, 3, [(12, 20, 202, 208)]), (3259, 3, [(5, 20, 235, 208)]),
                (3270, 4, [(32, 174, 232, 256)]),
                (3274, 6, [(30, 32, 235, 108), (36, 178, 232, 256)]),
                (3280, 4, [(7, 38, 242, 105), (10, 126, 245, 204)]),
                (4093, 22, [(0, 0, 512, 170), (0, 170, 342, 255)]),
                (5200, 9, [(8, 2, 182, 196)]), (5224, 4, [(15, 0, 245, 256)]),
                (6457, 27, [(423, 0, 453, 60), (0, 464, 512, 512)])):
            offset = 3096131584 + sector*2048
            original.seek(offset)
            preview.seek(offset)
            old, new = (f.read(count*2048) for f in (original, preview))
            check(old[:608] == new[:608] and story.checksum(new[:-4]) == new[-4:],
                  f"Minigame palette changed at {sector}")
            w, h = struct.unpack_from('<HH', old, 604)
            header = struct.pack('<4sI', b'ATP\0', w*h)
            a, b = (atp.decode(header+d[608:-4], w*h) for d in (old, new))
            expected = bytearray(a)
            if sector in (992, 3264):
                for row in range(120):
                    for column in range(4):
                        start = row*w+column*120
                        check(not any(a[start:start+12]), "Cropped medal number")
                        expected[start:start+120] = a[start+12:start+120]+bytes(12)
            for x, y, right, bottom in rects:
                for row in range(y, bottom):
                    at = row*w
                    expected[at+x:at+right] = b[at+x:at+right]
            check(a != b and b == expected, f"Unexpected score pixels at {sector}")
            self.cpu.mem_write(INPUT, new[608:-4])
            self.cpu.mem_write(SCRIPT+w*h, b'\xa5'*16)
            length = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
            check(length == w*h and self.cpu.mem_read(SCRIPT, length+16) == b+b'\xa5'*16,
                  f"Game could not unpack minigame sheet at {sector}")

    def check_arcade(self, original, preview):
        # Exercise the actual PS2 decoder on both palette sizes. Check
        # independently that the character portraits, numbers, controllers,
        # arrows, animations and other sprites keep their original pixels.
        portraits = [(142, 12, 198, 172), (285, 6, 333, 182),
                     (7, 333, 119, 366), (10, 391, 120, 405)]
        charms = [(341, 9, 456, 63), (148, 180, 186, 228),
                  (436, 208, 474, 256), (474, 208, 512, 256)]
        for sector, count, start, size, rects in (
                (6484, 61, 608, 123145, portraits),
                (6545, 32, 608, 63611, charms),
                (6577, 43, 608, 87007, [(46, 207, 106, 219), (24, 226, 89, 247)]),
                (7173, 30, 608, 59857, [(58, 259, 135, 275), (31, 283, 109, 310)]),
                (7203, 38, 608, 76569, [(0, 464, 510, 512), (320, 276, 353, 320),
                                         (353, 276, 494, 320)]),
                (7241, 61, 608, 123137, portraits),
                (7302, 32, 608, 63611, charms),
                (7124, 7, 608, 12306, [(52, 0, 298, 50)]),
                (7131, 28, 608, 55206, [(0, 0, 504, 112), (364, 256, 512, 404)]),
                (7159, 14, 608, 27215, [(0, 432, 108, 460), (0, 460, 86, 488),
                                       (108, 432, 412, 474)]),
                (8108, 24, 608, 46691, [(0, 0, 246, 76)]),
                (8132, 18, 608, 35495, [(108, 115, 512, 295), (368, 396, 512, 511)]),
                (8150, 18, 608, 34415, [(0, 0, 400, 50), (312, 234, 465, 319),
                                         (296, 325, 490, 413)]),
                (9641, 8, 608, 15438, [(0, 0, 256, 91), (0, 100, 124, 158),
                                       (0, 196, 225, 224)]),
                (10571, 29, 1120, 57525, [(0, 0, 408, 92), (0, 92, 441, 118),
                                          (409, 30, 503, 81), (0, 118, 460, 246)]),
                (10600, 81, 608, 163725, [(0, 0, 512, 210), (0, 210, 332, 274),
                                          (0, 274, 512, 432), (0, 432, 200, 507),
                                          (200, 432, 400, 512)]),
                (10681, 30, 608, 60629, [(268, 0, 508, 28), (268, 28, 324, 55),
                                         (268, 116, 466, 172)]),
                (10711, 53, 608, 106329, [(0, 88, 362, 134), (0, 134, 270, 180),
                                          (270, 134, 358, 160), (0, 180, 244, 226),
                                          (0, 226, 206, 272), (0, 272, 200, 328),
                                          (374, 30, 458, 121), (345, 299, 503, 345)]),
                (10764, 45, 1120, 90741, [(307, 128, 474, 300), (416, 315, 446, 375),
                                          (306, 382, 511, 479)]),
                (11505, 50, 608, 100544, [(0, 240, 480, 490), (79, 173, 146, 212),
                                           (269, 173, 336, 212)])):
            for iso in (original, preview):
                iso.seek(3096131584 + 2048*sector)
            old, new = (f.read(2048*count) for f in (original, preview))
            end = start+size
            check(new[:start] == old[:start] and new[end:-4] == old[end:-4] and
                  story.checksum(new[:-4]) == new[-4:], f"Bad minigame header or padding at {sector}")
            w, h = struct.unpack_from('<HH', old, start-4)
            header = struct.pack('<4sI', b'ATP\0', w*h)
            src, dst = (atp.decode(header+data[start:end], w*h) for data in (old, new))
            expected = bytearray(src)
            for x, y, r, b in rects:
                changed = False
                for row in range(y, b):
                    left, right = row*w+x, row*w+r
                    changed |= src[left:right] != dst[left:right]
                    expected[left:right] = dst[left:right]
                check(changed, f"Missing minigame label at {sector}/{x},{y}")
            check(expected == dst, f"Minigame sprite overwritten at {sector}")
            self.cpu.mem_write(INPUT, new[start:end])
            self.cpu.mem_write(SCRIPT+w*h, b'!'*16)
            check(self.run(0x1e93d0, A0=INPUT, A1=SCRIPT) == w*h and
                  self.cpu.mem_read(SCRIPT, w*h+16) == dst+b'!'*16,
                  f"Minigame texture {sector} did not unpack safely")

    def check_signs(self, original, preview):
        # Each 128-pixel strip has its own compressed stream.
        # Two panoramas have eight or ten strips instead of five.
        sizes = ((1930, 79), (2009, 79), (2088, 88), (2176, 79), (2255, 79),
                 (2334, 88), (2422, 77), (2499, 80), (2579, 80), (2659, 89),
                 (2748, 80), (2828, 80), (39997, 78), (40075, 81),
                 (40374, 80), (40454, 78), (3667, 95), (4096, 95),
                 (11413, 92), (11505, 91), (11596, 90), (11686, 91),
                 (33483, 84), (33567, 84), (33651, 91), (33742, 84),
                 (33826, 85), (33911, 89), (34000, 90), (34090, 83),
                 (34173, 82), (34255, 88), (34343, 91), (34434, 88),
                 (34522, 81), (34603, 82), (46759, 63), (46822, 65),
                 (46887, 74), (61146, 67), (71916, 23))
        papers = {
            46759: ((214, 72, 429, 135), (220, 145, 424, 218)),
            46822: ((206, 54, 415, 83),),
            46887: ((216, 72, 428, 110), (220, 110, 425, 264),
                    (311, 267, 344, 286), (229, 309, 419, 324)),
            61146: ((149, 49, 328, 70), (210, 73, 465, 94),
                    (165, 111, 461, 372)),
            71916: ((120, 220, 493, 299),),
        }
        # The rectangular limits of the lettering are independent of the renderer.
        more = {}
        more[406] = (111, ((67, 58, 584, 381),))
        more[9753] = (82, ((29, 136, 77, 170), (269, 119, 371, 168), (377, 86, 489, 155)))
        more[9835] = (84, ((84, 108, 100, 195), (130, 115, 162, 200), (427, 120, 465, 211), (483, 148, 558, 166), (575, 152, 640, 174)))
        more[10242] = (84, ((235, 72, 423, 129),))
        for key, size in ((15870, 77), (15947, 78), (16025, 76), (16101, 78), (16179, 74), (16253, 78), (16331, 74)):
            more[key] = (size, ((53, 87, 194, 114),))
        for key, size in ((17303, 84), (17387, 84)):
            more[key] = (size, ((50, 79, 135, 157), (267, 88, 478, 144), (278, 149, 313, 170), (501, 119, 546, 158)))
        for key, size in ((19594, 73), (19667, 90), (19757, 72), (19829, 89), (19918, 74)):
            more[key] = (size, ((140, 17, 264, 99),))
        more[21746] = (70, ((317, 152, 462, 235),))
        for key, size in ((26713, 74), (26787, 75)):
            more[key] = (size, ((190, 190, 400, 295),))
        for key, size in ((30728, 81), (30809, 80), (30889, 80), (30969, 79)):
            more[key] = (size, ((280, 66, 346, 101),))
        for key, size in ((32975, 74), (33049, 74), (33123, 73), (33196, 73), (33269, 73), (33342, 70)):
            more[key] = (size, ((154, 102, 184, 147), (194, 94, 227, 145), (431, 25, 523, 112)))
        for key, size in ((35419, 77), (35496, 76)):
            more[key] = (size, ((98, 107, 242, 161),))
        for key, size in ((35649, 76), (35725, 76), (35801, 76), (35877, 76), (35953, 75)):
            more[key] = (size, ((17, 140, 34, 268), (414, 85, 472, 101), (463, 193, 609, 276), (461, 336, 530, 383), (530, 354, 581, 389)))
        for key, size in ((40532, 75), (40607, 76), (40683, 80), (40763, 78), (40841, 77), (40918, 76)):
            more[key] = (size, ((459, 146, 638, 206),))
        for key, size in ((42564, 82), (42646, 76), (42722, 91), (42813, 75), (42888, 91), (42979, 75), (43054, 78), (43132, 75)):
            more[key] = (size, ((508, 189, 591, 211),))
        for key, size in ((49770, 69), (49839, 66), (49905, 68), (49973, 69)):
            more[key] = (size, ((77, 118, 233, 191), (296, 127, 371, 246)))
        for key, size in ((50042, 75), (50117, 71), (50188, 70), (50258, 71)):
            more[key] = (size, ((0, 132, 226, 178), (4, 186, 222, 210), (94, 232, 220, 260)))
        for key, size in ((50831, 57), (50888, 56), (57356, 61), (64637, 62)):
            more[key] = (size, ((554, 235, 597, 255),))
        more[55958] = (80, ((482, 50, 579, 109),))
        more[56797] = (70, ((163, 58, 417, 94),))
        more[61470] = (87, ((90, 0, 184, 352), (333, 0, 362, 158), (184, 267, 325, 289)))
        more[62057] = (60, ((42, 0, 136, 352), (285, 0, 314, 158), (136, 267, 277, 289)))
        more[63876] = (67, ((0, 58, 155, 111), (549, 62, 640, 110)))
        more[68032] = (75, ((75, 130, 132, 353), (305, 200, 340, 325)))
        more[68107] = (76, ((534, 138, 590, 359),))
        for key, size in ((68183, 67), (68250, 73), (68323, 73)):
            more[key] = (size, ((519, 114, 640, 448),))
        more[68750] = (68, ((68, 32, 418, 70),))
        more[68818] = (101, ((527, 0, 630, 111), (716, 34, 1060, 69)))
        for key, size in ((68919, 77), (68996, 75)):
            more[key] = (size, ((145, 90, 261, 110), (322, 70, 371, 90), (376, 22, 443, 44)))
        for key, size in ((25187, 78), (25265, 78), (25343, 81), (25424, 81), (25505, 80), (25585, 80)):
            more[key] = (size, ((35, 178, 108, 198), (35, 204, 108, 222)))
        for key, size in ((26563, 75), (26638, 75)):
            more[key] = (size, ((178, 211, 457, 292),))
        for key, size in ((3762, 81), (3843, 80)):
            more[key] = (size, ((439, 102, 595, 138),))
        more[10168] = (74, ((280, 406, 381, 418),))
        for key, size in ((19992, 68), (20060, 77), (20137, 68)):
            more[key] = (size, ((245, 0, 522, 43),))
        for key, size in ((27588, 83), (27671, 86), (27757, 85)):
            more[key] = (size, ((485, 11, 526, 24), (500, 45, 562, 69)))
        for key, size in ((16811, 87), (16898, 87), (16985, 86), (17071, 86)):
            more[key] = (size, ((497, 52, 552, 74),))
        more[40156] = (80, ((551, 95, 593, 125),))
        more[55633] = (75, ((488, 0, 514, 64),))
        for key, size in ((17471, 88), (17559, 87), (17646, 87), (17733, 87),
                          (17820, 91), (17911, 92), (18003, 83), (18086, 84),
                          (18170, 87), (18257, 83), (18340, 83), (18423, 87)):
            more[key] = (size, ((17, 1, 34, 79), (535, 81, 640, 112)))
        for key, size in ((41963, 97), (42060, 81), (42142, 97), (42239, 88), (42327, 87)):
            more[key] = (size, ((82, 145, 139, 163),))
        for key, size in ((36324, 76), (36400, 77), (36477, 88)):
            more[key] = (size, ((552, 217, 592, 231),))
        for key, size in ((36691, 76), (36767, 83), (36850, 67)):
            more[key] = (size, ((175, 215, 198, 229),))
        for key, size in ((37691, 75), (37766, 85), (37851, 78)):
            more[key] = (size, ((89, 216, 114, 226),))
        for key, size in ((38224, 88), (38312, 85), (38397, 77), (38474, 89)):
            more[key] = (size, ((105, 112, 146, 282),))
        for key, size in ((38701, 66), (38767, 81)):
            more[key] = (size, ((43, 179, 125, 188),))
        for key, size in ((38986, 83), (39069, 82), (39151, 81)):
            more[key] = (size, ((62, 208, 99, 224),))
        for key, size in ((39371, 74), (39445, 91)):
            more[key] = (size, ((57, 177, 98, 192),))
        for key, size in ((48203, 76), (48279, 76), (48355, 75), (48430, 74)):
            more[key] = (size, ((339, 104, 426, 138),))
        for key, size in ((23348, 87), (23435, 89), (23524, 86), (23610, 90), (23700, 87)):
            more[key] = (size, ((0, 34, 38, 85), (0, 179, 21, 189)))
        for key, size in ((28022, 84), (28106, 84), (28190, 82), (28272, 82), (28354, 83),
                          (28437, 83), (28520, 82), (28602, 82), (28684, 82), (28766, 81),
                          (28847, 84), (28931, 81), (29012, 82), (29094, 82)):
            more[key] = (size, ((129, 45, 183, 85),))
        for key, size in ((9048, 85),):
            more[key] = (size, ((86, 110, 100, 197), (135, 160, 155, 221)))
        for key, size in ((9133, 80),):
            more[key] = (size, ((44, 110, 58, 197),))
        for key, size in ((9582, 85), (9667, 86)):
            more[key] = (size, ((44, 117, 57, 192), (128, 110, 153, 200), (421, 122, 456, 207), (479, 146, 540, 166), (579, 146, 627, 163)))
        for key, size in ((10003, 80),):
            more[key] = (size, ((44, 110, 58, 197),))
        for key, size in ((10326, 70), (10396, 72), (10468, 71), (10539, 72)):
            more[key] = (size, ((383, 89, 568, 120),))
        for key, size in ((16405, 84), (16489, 83)):
            more[key] = (size, ((96, 0, 132, 125), (153, 116, 294, 140), (453, 0, 473, 125)))
        for key, size in ((16572, 84),):
            more[key] = (size, ((153, 116, 294, 140),))
        for key, size in ((43207, 84),):
            more[key] = (size, ((514, 191, 582, 208),))
        for key, size in ((56604, 80),):
            more[key] = (size, ((68, 0, 357, 33),))
        for key, size in ((56940, 79),):
            more[key] = (size, ((498, 101, 532, 250),))
        for key, size in ((58315, 74),):
            more[key] = (size, ((553, 217, 592, 231),))
        for key, size in ((62722, 72),):
            more[key] = (size, ((89, 216, 114, 226),))
        for key, size in ((63057, 74),):
            more[key] = (size, ((514, 191, 582, 208),))
        for key, size in ((65572, 77),):
            more[key] = (size, ((43, 179, 125, 188),))
        for key, size in ((67003, 73),):
            more[key] = (size, ((62, 208, 99, 223),))
        for key, size in ((40994, 61), (41114, 62)):
            more[key] = (size, ((465, 130, 485, 200),))
        more[41055] = (59, ((199, 0, 306, 17),))
        digest = hashlib.sha256()
        extra_hash = hashlib.sha256()
        for s, count in (*sizes, *((n, m) for n, (m, _) in more.items())):
            strips, table, first = {61470: (8, 1220, 1328), 68818: (10, 1252, 1376)}.get(
                s, (5, 1172, 1232))
            width = 128*strips
            for f in (original, preview):
                f.seek((1811738+s)*2048)
            before, after = [f.read(count*2048) for f in (original, preview)]
            check(before[:first] == after[:first] and story.checksum(after[:-4]) == after[-4:],
                  f"Changed background header, palette or bad checksum at {s}")
            starts = [struct.unpack_from('<I', before, table+12*i)[0] for i in range(strips)]
            starts.append(len(before)-4)
            check(starts[0] == first and all(a < b for a, b in zip(starts, starts[1:])),
                  f"Invalid background directory at {s}")
            if s in more:
                rects = more[s][1]
            elif s in papers:
                rects = papers[s]
            elif 33483 <= s <= 34603:
                rects = ((284, 42, 495, 101), (248, 127, 273, 146), (362, 134, 387, 153))
            elif 11413 <= s <= 11686:
                rects = ((415, 76, 462, 107),)
            elif s in (3667, 4096):
                rects = ((499, 202, 584, 226),)
            elif s in (39997, 40075):
                rects = ((171, 112, 313, 170),)
                if s == 40075:
                    rects += ((29, 1, 53, 24), (59, 1, 83, 24))
            elif s in (40374, 40454):
                rects = ((459, 146, 638, 206),)
            elif s in (2088, 2334, 2659):
                rects = ((87, 81, 254, 161),)
            else:
                rects = ((98, 81, 265, 161),)
            output = bytearray(width*448)
            altered = False
            for i, (a, b) in enumerate(zip(starts, starts[1:])):
                header = struct.pack('<4sI', b'ATP\0', 57344)
                old, new = [atp.decode(header+d[a:b], 57344) for d in (before, after)]
                if old != new:
                    altered = True
                    self.cpu.mem_write(INPUT, after[a:b])
                    self.cpu.mem_write(SCRIPT+57344, b'\xa5'*16)
                    length = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
                    check(length == 57344 and self.cpu.mem_read(SCRIPT, 57360) == new+b'\xa5'*16
                          and self.cpu.reg_read(reg.UC_MIPS_REG_A0) <= INPUT+b-a,
                          f"Game failed to unpack sign at {s}/{i}")
                else:
                    check(before[a:b] == after[a:b], f"Repacked unchanged sign strip at {s}/{i}")
                expected = bytearray(old)
                for left, top, right, bottom in rects:
                    low, high = max(0, left-128*i), min(128, right-128*i)
                    if low >= high:
                        continue
                    for y in range(top, bottom):
                        span = slice(y*128+low, y*128+high)
                        expected[span] = new[span]
                check(expected == new, f"Changed image outside sign at {s}/{i}")
                if s == 46887 and i == 3:
                    for y in range(232, 245):
                        label = slice(y*128+4, y*128+38)
                        check(old[label] == new[label], "Changed the invitation's room name")
                if i in (1, 2) and s in (33911, 34000, 34255, 34434):
                    for y, left, right in ((141, 250, 260), (142, 248, 265), (143, 248, 268),
                                           (144, 248, 271), (145, 248, 271)):
                        row = y*128
                        mask = slice(row+max(0, left-i*128), row+min(128, right-i*128))
                        check(old[mask] == new[mask], f"Paint on umbrella at {s}/{i}")
                for y in range(448):
                    x = y*width+i*128
                    output[x:x+128] = new[y*128:y*128+128]
            check(altered, f"Missing translation of sign at {s}")
            (extra_hash if s in more else digest).update(output)
        check(digest.hexdigest() == 'cb76505cbfdc48388d9ef59f4f289f0a00ca1eaa0758fdf724ef3a5efcbe7f89',
              "Unexpected sign or foreground detail")
        check(extra_hash.hexdigest() == '1f0ca8f148a42adbdb0cd9d3587d2032b7976132aa2656b5a5345f93ce8f0256',
              "Unexpected lettering or foreground in the extended set")

    def check_placards(self, original, preview):
        # The two copies have different model IDs and identical paper.
        # Take the texture positions from the model, independent of the writer.
        faces = []
        for address in (3710273536, 3710334976):
            for f in (original, preview):
                f.seek(address)
            old, new = (f.read(30720) for f in (original, preview))
            check(story.checksum(new[:-4]) == new[-4:] and new[:8] == old[:8],
                  f"Bad speech model block {address}")
            before, after = [atp.decode(data[:-4], 88560) for data in (old, new)]
            self.cpu.mem_write(INPUT, new[8:-4])
            self.cpu.mem_write(SCRIPT+88560, b'\xa5'*16)
            size = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
            check(size == 88560 and self.cpu.mem_read(SCRIPT, 88576) == after+b'\xa5'*16,
                  f"Game could not unpack podium {address}")
            meta = struct.pack('<4HII', 64, 128, 8, 0, 8192, 8208)
            positions = [m.start()+24 for m in re.finditer(re.escape(meta), before)]
            check(len(positions) == 6, f"Expected six podium signs {address}")
            expected = bytearray(before)
            boards = []
            for start in positions:
                pixels = after[start:start+8192]
                check(before[start:start+8192] != pixels and pixels.count(0) < 8000,
                      f"Missing speech lettering {address}/{start}")
                check(not any(pixels[:256]+pixels[-256:]+pixels[::64]+pixels[63::64]),
                      f"Speech title touches edge {address}/{start}")
                colours = before[start+8224:start+9248]
                for i in set(pixels):
                    bank = (i & 0xe7) + (i & 8)*2 + (i & 16)//2
                    check(colours[4*bank+3] == 128, f"Invisible speech ink at {start}")
                expected[start:start+8192] = pixels
                boards.append(pixels)
            check(before[14112:22304] == before[positions[0]:positions[0]+8192]
                  and after[14112:22304] == boards[0], f"Missing frame title {address}")
            expected[14112:22304] = boards[0]
            check(expected == after and len(set(boards)) == 6,
                  f"Speech model or palette changed {address}")
            faces.append(boards)
        check(faces[0] == faces[1], "Inconsistent speech sign copies")

    def check_models(self, original, preview):
        """Unpack whole models in the game. Allow edits to visible pixels only."""
        seen = 0
        for sector, (count, _, textures) in models.SOURCES.items():
            address = (1511783+sector)*2048
            for f in (original, preview):
                f.seek(address)
            old, new = (f.read(2048*count) for f in (original, preview))
            check(new[:8] == old[:8] and story.checksum(new[:-4]) == new[-4:],
                  f"Invalid 3D model at {sector}")
            before, after = (atp.decode(b[:-4], 0x200000) for b in (old, new))
            # The largest model exceeds the space between INPUT and SCRIPT.
            dest = 0x1400000
            length = len(before)
            self.cpu.mem_write(INPUT, new[8:-4])
            self.cpu.mem_write(dest+length, b'\xa5'*16)
            size = self.run(0x1e93d0, A0=INPUT, A1=dest)
            check(size == length and self.cpu.mem_read(dest, length+16) == after+b'\xa5'*16,
                  f"Game could not unpack model {sector}")
            restored = bytearray(after)
            for start, table, w, h, label in textures:
                pixels, = struct.unpack_from('<I', before, start-16)
                stride, tail = divmod(pixels, h)
                check(w <= stride <= w+7 and tail == 0 and before[start:start+pixels] !=
                      after[start:start+pixels], f"Missing {label} in model {sector}")
                # Read all ink indices from the edited part of the texture.
                # Padding, palettes, shared images and vertex data must match.
                used = set()
                for y in range(h):
                    p = start+y*stride
                    used.update(after[p:p+w])
                    restored[p:p+w] = before[p:p+w]
                check(used <= set(before[start:start+pixels]), f"New ink on {label} at {sector}")
                for i in used:
                    k = (i & 0xe7) + 2*(i & 8) + (i & 16)//2
                    check(before[table+4*k+3] == 128, f"Invisible ink on {label} at {sector}")
                if label.startswith('back '):
                    y = next(i for i in range(20, 28) if len(set(
                        before[start+i*w:start+(i+1)*w])) > 1)
                    p = start+y*w
                    check(before[p:start+pixels] == after[p:start+pixels],
                          f"Changed jersey number at {sector}")
                seen += 1
            check(restored == before, f"Changed geometry, palette or padding in model {sector}")
        check(seen == 210 and len(models.SOURCES) == 162, "Incomplete 3D lettering")
        return seen

    def check_legend(self, original, preview):
        # Both logo animations sample this page in three horizontal bands.
        # Verify the surrounding logo, palette and trailing alignment bytes.
        for disc in (original, preview):
            disc.seek(3900715008+0x29c20)
        logo, translated = (disc.read(0x6d00) for disc in (original, preview))
        check(logo[:0x5dd0] == translated[:0x5dd0] and logo[-12:] == translated[-12:],
              "Changed title logo outside the subtitle")
        stream = translated[0x5dd0:-12]
        self.cpu.mem_write(INPUT, stream)
        self.cpu.mem_write(SCRIPT+16384, b'!'*16)
        length = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
        page = self.cpu.mem_read(SCRIPT, 16384)
        check(length == 16384 and self.cpu.mem_read(SCRIPT+16384, 16) == b'!'*16 and
              hashlib.sha256(page).hexdigest() ==
              'cbc684ad6dfd1cccbdc4eef52684c6810bcb444a766ddffb098a29ff231bfa0b',
              "Title subtitle did not unpack correctly")
        for disc in (original, preview):
            disc.seek(3899779072)
        old, new = (disc.read(388*2048) for disc in (original, preview))
        check(story.checksum(new[:-4]) == new[-4:], "Legend checksum")
        # These are the four decompressed pages, including transparent
        # margins. The two final lines share one of them.
        expected = (
            '05530281ab9b3094c9de3844a7f2682524c918b7ed227d713a0bd0ba4abd977f',
            'd19e0151e43d07cb20b01b2700bb8f9f934c21a1de0dbacf4dc8cc7cff7faf66',
            '365b5405d2ff10adbbb9c41c20b4420c54852b2b5b810b7266f982708d6b597f',
            '5b4629911dacc16c070b5397af91b4a6d7e49189178a168ca16141caf9f9b368',
        )
        base = 3899779072+0x172a0
        spans = dict(TEXTURES)[base]
        p = 0x17420
        last = p+64
        check(old[:p+4] == new[:p+4] and old[p+3:last:4] == new[p+3:last:4] and
              hashlib.sha256(new[p:last]).hexdigest() ==
              'c72455576cc10a337281c6dc8d9d4f0c817ff9286e95e7e99413b6e748ae36cd',
              "Wrong legend colour or altered transparency")
        check(len(spans) == len(expected), "Missing legend texture")
        for (start, length), digest in zip(spans, expected):
            pos = 0x172a0+start
            check(old[last:pos] == new[last:pos], f"Changed legend sprite or padding at {pos}")
            last = pos+length
            raw = atp.decode(b'ATP\0\0\x20\0\0'+new[pos:last], 8192)
            check(hashlib.sha256(raw).hexdigest() == digest, f"Wrong legend artwork at {pos}")
        check(old[last:-4] == new[last:-4], "Changed script after the legend")

    def check_exhibitions(self, original, preview):
        # Anchor the exact list of editable spans separately from the CSV.
        # Everything between them includes timing, voice and branch commands.
        layouts = (
            (0, 45, 'a178af9caba96dfc942ad07536bb42e72c0a7447f17e196eb731a0e1b8b69c63'),
            (45, 79, 'e81bc87ad2590e7afba0b8fdc833e90053b21e6fcf2e962f27fd440820f834eb'),
            (124, 11, 'b6c4556272fbd9b7b3687457055c3d1b888664bb6d5cca25abee973d13c0e8dd'),
            (135, 13, '64eba1c50ba8d6f4a332b656d2c19feefe18c13744ec6dea74428740afadc3ee'),
        )
        groups = exhibitions.read()
        for sector, count, digest in layouts:
            for disc in (original, preview):
                disc.seek(3890696192 + sector*2048)
            old, new = (disc.read(count*2048) for disc in (original, preview))
            check(story.checksum(new[:-4]) == new[-4:], f"Festival checksum {sector}")
            entries = groups[sector]
            spans = ','.join(f'{x.kind}/{x.start}/{x.size}' for x in entries)
            check(hashlib.sha256(spans.encode()).hexdigest() == digest,
                  f"Festival text positions in {sector}")
            last = 0
            for item in entries:
                p = item.start
                check(old[last:p] == new[last:p], f"Changed command before {sector}/{p}")
                last = item.end
                raw = new[p:last]
                check(old[p:last] != raw, f"Unchanged festival line {sector}/{p}")
                if item.kind == 'essay':
                    # Check each line separately. The two continuous readings
                    # are longer than a dialogue box. Keep CR padding intact.
                    lines = item.text.split('\n')
                    parts = raw.split(b'\r', len(lines)-1)
                    check(len(parts) == len(lines), f"Lost line break in {sector}/{p}")
                    for part, line in zip(parts, lines):
                        self.check_line(part, line, sector, p)
                else:
                    self.check_line(raw, item.text, sector, p)
            check(old[last:-4] == new[last:-4], f"Changed tail in {sector}")
            if sector == 124:
                check(new[0x40bb:0x40c0] == bytes.fromhex('0b 1b 21 3e 00'),
                      "Rika's name command changed")
                by_pos = {x.start: x for x in entries}
                for name in (*lexicon.NICKNAMES[8:16], 'Kawai-chan', 'Rika-san'):
                    text = by_pos[0x4098].text+name+by_pos[0x40c0].text
                    check(max(map(len, text.split('\n'))) <= 36, "Rika's name overruns a line")
                    expanded = new[0x4098:0x40bb]+lexicon.encode(name)+new[0x40c0:0x40ce]
                    self.check_line(expanded, text, sector, 0x4098)

    def check_ceremony(self, original, preview):
        """Preserve the gym and the speaker pixel for pixel outside the sign."""
        for disc in (original, preview):
            disc.seek(3854106624)
        old, new = (disc.read(141*2048) for disc in (original, preview))
        check(story.checksum(new[:-4]) == new[-4:], "Gym checksum")
        size = 256*448
        header = struct.pack('<4sI', b'ATP\0', size)
        last = 0
        strips = []
        for i, (pos, length) in enumerate(((60976, 54827), (115808, 55138), (170960, 57762)), 1):
            check(old[last:pos] == new[last:pos], f"Gym header or padding before strip {i}")
            last = pos+length
            src, dst = (atp.decode(header+d[pos:last], size) for d in (old, new))
            self.cpu.mem_write(INPUT, new[pos:last])
            self.cpu.mem_write(SCRIPT+size, b'!'*16)
            check(self.run(0x1e93d0, A0=INPUT, A1=SCRIPT) == size and
                  self.cpu.mem_read(SCRIPT, size+16) == dst+b'!'*16, f"Gym texture {i}")
            a, b = max(0, 409-256*i), min(256, 860-256*i)
            expected = bytearray(src)
            for row in range(16, 74):
                p = row*256
                expected[p+a:p+b] = dst[p+a:p+b]
            check(src != dst and dst == expected, f"Changed pixels outside sign on strip {i}")
            strips.append(dst)
        check(old[last:-4] == new[last:-4], "Changed right side of gym")
        sign = b''.join(b''.join(s[p:p+256] for s in strips)[144:606]
                        for p in range(0, 82*256, 256))
        check(hashlib.sha256(sign).hexdigest() ==
              '01e5a6cc3c0dda0fb2379eb3b451275a31f971db03d3d17c0de8597b65b51f59',
              "Unexpected entrance sign")

    def check_postcards(self, original, preview):
        original.seek(3898750976)
        preview.seek(3898750976)
        old, new = original.read(8192), preview.read(8192)
        check(story.checksum(new[:-4]) == new[-4:], "New Year overlay checksum")
        restored = bytearray(new[:-4])
        header = bytes.fromhex('09 1b 21 48 00 7d 04 81 75')
        starts = [m.end() for m in re.finditer(re.escape(header), old)]
        check(len(starts) == 30, "Expected three sets of ten cards")
        for i, p in enumerate(starts):
            check(new[p-2:p] == dialogue.COLON, "Missing postcard speaker")
            restored[p-2:p] = old[p-2:p]
            # Execute the actual name hook before each piece, including
            # the five cards that repeat the name in the reaction.
            j = i % 10
            self.cpu.mem_write(0x93804d+j, bytes([16 if j < 8 else 0]))
            name = lexicon.NICKNAMES[8*j] if j < 8 else lexicon.FAMILY[j]
            buf, expected = b'', ''
            while True:
                check(old[p:p+5] == bytes([11, 27, 33, 61+j, 0]), "Wrong card sender")
                self.cpu.mem_write(SCRIPT, new[p:p+80])
                self.cpu.mem_write(STATE, struct.pack('<I', SCRIPT+1))
                ptr = self.run(0x256e48, 0x256e64, A0=61+j, S2=STATE)
                buf += bytes(self.cpu.mem_read(ptr, 16)).split(b'\0')[0]
                p += 5
                end = story.TEXT.match(old, p).end()
                buf += new[p:end]
                expected += name + school.REACTIONS[p][1]
                restored[p:end] = old[p:end]
                p = end
                if old[p] == 16:
                    break
            self.check_line(buf, expected, 'card', i)
        check(restored == old[:-4], "Postcard instructions changed")
        self.cpu.mem_write(0x93804d, bytes(10))

    def check_year_pictures(self, original, preview):
        # Every boundary, including the five already in English. Read the
        # strip locations from the original texture table, not the patcher.
        sectors = (6340, 6351, 6366, 6381, 6395, 6409, 6419, 6446, 6472, 6495,
                   6506, 6513, 6519, 6544, 6554, 6567, 6577, 6608, 6633, 6646,
                   6655, 6662, 6670, 6674, 6681, 6709, 6723, 6730, 6761, 6783, 6792)
        digest = hashlib.sha256()
        for sector, end in zip(sectors, sectors[1:]):
            for f in (original, preview):
                f.seek(3062593536 + 2048*sector)
            old, new = (f.read((end-sector)*2048) for f in (original, preview))
            if sector in {6351, 6381, 6519, 6670, 6674}:
                check(old == new, f"Existing English card changed at {sector}")
                continue
            check(story.checksum(new[:-4]) == new[-4:], f"Card checksum at {sector}")
            table, = struct.unpack_from('<I', old, 12)
            count, = struct.unpack_from('<I', old, table)
            width = 320 if count == 1 else 207 if sector == 6472 else 228
            restored = bytearray(new[:-4])
            planes = []
            for i in range(count):
                start, _, _, w, h = struct.unpack_from('<I4H', old, table+4+12*i)
                header = struct.pack('<4sI', b'ATP\0', w*h)
                a = atp.decode(header+old[start:], w*h)
                # Find the end of the input stream without assuming the
                # original compressor filled the entire aligned slot.
                low, high = start, len(old)-4
                while high-low > 1:
                    mid = (low + high)//2
                    try:
                        atp.decode(header+old[start:mid], w*h)
                    except ValueError:
                        low = mid
                    else:
                        high = mid
                b = atp.decode(header+new[start:high], w*h)
                if i:
                    check(all(a[y*w+width-w:(y+1)*w] == b[y*w+width-w:(y+1)*w]
                              for y in range(h)), f"Changed unused columns at {sector}")
                self.cpu.mem_write(INPUT, new[start:high])
                self.cpu.mem_write(SCRIPT+w*h, b'\x5a'*16)
                length = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
                check(length == w*h and self.cpu.mem_read(SCRIPT, length+16) == b+b'\x5a'*16,
                      f"Game could not unpack New Year's card at {sector}/{i}")
                restored[start:high] = old[start:high]
                planes.append(b)
            check(restored == old[:-4], f"Changed card palette or padding at {sector}")
            for y in range(h):
                digest.update(b''.join(tile[y*w:(y+1)*w] for tile in planes)[:width])
        check(digest.hexdigest() == '209f50bb886e41263004d68403adc5c6bc8d00555cfff56350ef56af6737f58e',
              "New Year's cards do not match the reviewed lettering")

    def check_inventory(self, original):
        original.seek(382*2048 + 0x4bf538 - 0x1d7f00)
        before = original.read(234*28)
        table = bytearray(self.cpu.mem_read(0x4bf538, 234*28))
        check(len(inventory.ITEMS) == 232, "Item count changed")
        for i, (name, note) in enumerate(inventory.ITEMS, 1):
            a, b = struct.unpack_from('<II', table, 28*i)
            for address in (a, b):
                check(0x604b20 <= address < 0x606b38 and address % 2 == 0,
                      f"Item {i} points outside the inventory")
                size = self.run(0x256618, A0=address)
                check(size and address+size < 0x606b38 and
                      self.cpu.mem_read(address+size, 1) == b'\0', f"Unterminated item {i}")
                raw = bytes(self.cpu.mem_read(address, size))
                if address == a:
                    check(raw == wide(name) and self.print_lines(raw) == [name.encode(), b'', b''],
                          f"Wrong item name at {i}")
                else:
                    self.check_line(raw, note, 'item', i)
            check((a == b) == (note is None), f"Lost description for item {i}")
            table[28*i:28*i+8] = before[28*i:28*i+8]
        check(table == before, "Changed item flags, gift values or empty records")

    def check_fieldday(self, preview, *, dash_captions=False):
        """Run the announcer and starter through all three event overlays."""
        cpu = self.cpu
        preview.seek(3890696192+2082*2048)
        cpu.mem_write(0x100000, preview.read(26*2048))
        panels, lines = [], []

        def observe(cpu, pc, *_):
            args = [cpu.reg_read(r) & 0xffffffff for r in (
                reg.UC_MIPS_REG_A0, reg.UC_MIPS_REG_A1, reg.UC_MIPS_REG_A2,
                reg.UC_MIPS_REG_A3, reg.UC_MIPS_REG_T0, reg.UC_MIPS_REG_T1)]
            if pc == 0x212960:
                panels.append(args)
                return
            self.caption_ink(cpu)
            layer, x, y, pos, limit, _ = args
            check(layer == 44 and limit == 0xffffffff and 0x10cd70 <= pos < 0x10cffc,
                  "Sports Day caption pointer")
            raw = bytes(cpu.mem_read(pos, 46)).split(b'\0')[0]
            check(raw[:2] == b'\x13\x07', "Sports Day caption ink")
            lines.append((x, y, raw[2:].decode('ascii')))

        def start(site, voice, *, tail=0):
            self.run(0x110000+site, stop_before=0x1efd50, A0=voice)
            check((cpu.reg_read(reg.UC_MIPS_REG_A0) & 0xffffffff) == voice and
                  cpu.reg_read(reg.UC_MIPS_REG_RA) == (0x1d7e00 if tail else 0x110008+site) and
                  cpu.reg_read(reg.UC_MIPS_REG_SP) == 0x1f00000+tail, "Sports Day sound call")

        def frame(text=''):
            panels.clear()
            lines.clear()
            self.caption_state()
            self.run(0x110000+tick, stop_before=0x1025a8, A0=0)
            self.caption_state(verify=True)
            check(cpu.reg_read(reg.UC_MIPS_REG_A0) == 47 and
                  cpu.reg_read(reg.UC_MIPS_REG_RA) == 0x110008+tick and
                  cpu.reg_read(reg.UC_MIPS_REG_SP) == 0x1f00000, "Changed fade or stack")
            x = 320 - len(text)*6
            panel = [x-10, 5, 660-2*x, 17, 0x641c1014, 43]
            check(panels == ([panel] if text else []) and lines == ([(x, 7, text)] if text else []),
                  f"Wrong Sports Day caption {text!r}")

        def play(site, voice, track, *, tail=0):
            start(site, voice, tail=tail)
            for end, (text,) in track:
                frame(text)
                cpu.mem_write(0x10cd44, struct.pack('<I', end*6-1))
                frame(text)
            frame()
            frame()

        hooks = []
        for pc in (0x212960, 0x2febe0):
            cpu.mem_write(pc, struct.pack('<II', 0x03e00008, 0))
            hooks.append(cpu.hook_add(uc.UC_HOOK_CODE, observe, begin=pc, end=pc))
        try:
            marks, ready, *tracks = fieldday.tracks()
            for i, (sector, tick, announce, skip, stop, call) in enumerate((
                    (2108, 0x3554, 0x3768, 0x3644, 0x3800, 0x41b0),
                    (2336, 0x411c, 0x4340, 0x420c, 0x43d8, 0x4b90),
                    (2644, 0x131c, 0x0d10, 0x0bfc, 0x0dc8, 0x1554))):
                preview.seek(3890696192+sector*2048)
                cpu.mem_write(0x110000, preview.read(0x5000))
                cpu.ctl_remove_cache(0x110000, 0x115000)
                frame()
                if sector == 2108 and not dash_captions:
                    # The PS2 build plays the original sounds without a caption panel.
                    for site, sound in ((announce, 0xa1011c), (skip, 0x1516),
                                        (stop, 0xffffffff), (0x3c88, 0xffffffff),
                                        (0x3f18, 0xa10118), (call, 0xa10119)):
                        start(site, sound)
                        frame()
                    start(0x4774, 0xa10118, tail=48)
                    frame()
                    continue
                play(announce, 0xa1011c+i, tracks[i])
                for address, sound in ((skip, 0x1516), (stop, 0xffffffff)):
                    start(announce, 0xa1011c+i)
                    frame(tracks[i][0][1][0])
                    start(address, sound)
                    frame()
                if not i:
                    play(0x3f18, 0xa10118, marks)
                    play(0x4774, 0xa10118, marks, tail=48)
                if i == 1:
                    play(0x49c8, 0xa10118, marks, tail=32)
                play(call, 0xa10119, ready)
        finally:
            for h in hooks:
                cpu.hook_del(h)

    def check_cheers(self, original, preview, *, dash_captions=False):
        """Exercise each ID from the retail reaction lists, including repeats."""
        cpu = self.cpu
        preview.seek(3890696192+2082*2048)
        cpu.mem_write(0x100000, preview.read(26*2048))
        clips = minivoices.lines()
        seen = set()
        audio_only = set()
        panels, lines, draws = [], [], []

        def observe(cpu, pc, *_):
            args = [cpu.reg_read(r) & 0xffffffff for r in (
                reg.UC_MIPS_REG_A0, reg.UC_MIPS_REG_A1, reg.UC_MIPS_REG_A2,
                reg.UC_MIPS_REG_A3, reg.UC_MIPS_REG_T0, reg.UC_MIPS_REG_T1)]
            if pc == 0x112a50:
                draws.append(args[:2])
                return
            if pc == 0x212960:
                panels.append(args)
                return
            self.caption_ink(cpu)
            layer, x, y, pos, limit, _ = args
            check(layer == 44 and limit == 0xffffffff, 'Minigame subtitle layer')
            raw = bytes(cpu.mem_read(pos, 42)).split(b'\0')[0]
            check(raw[:2] == b'\x13\x07' and any(lo <= pos < pos+len(raw) <= hi
                  for _, _, lo, hi in minivoices.BANKS), 'Minigame subtitle pointer')
            lines.append((x, y, raw[2:].decode('ascii')))

        def frame(text=''):
            panels.clear()
            lines.clear()
            draws.clear()
            self.caption_state()
            fade = sector in fieldday.EVENTS or sector == 3797
            pc = 0x110000+frames[sector]
            if fade:
                self.run(pc, stop_before=0x1025a8)
                check(cpu.reg_read(reg.UC_MIPS_REG_A0) == 47 and
                      cpu.reg_read(reg.UC_MIPS_REG_RA) == pc+8, "Changed Sports Day fade")
                stack = 0
            else:
                self.run(pc, V0=197, V1=312, A0=78, A1=43)
                check(cpu.reg_read(reg.UC_MIPS_REG_V0) == 197 and
                      cpu.reg_read(reg.UC_MIPS_REG_V1) == 312, "Changed game result")
                stack = {2859: 48, 3457: 80}.get(sector, 16)
            check(cpu.reg_read(reg.UC_MIPS_REG_SP) == 0x1f00000+stack and
                  draws == ([[78, 43]] if sector == 2859 else []), "Minigame call frame")
            self.caption_state(verify=True)
            x = 320-len(text)*6
            expected = [x-10, 5, 660-2*x, 17, 0x641c1014, 43]
            check(panels == ([expected] if text else []) and
                  lines == ([(x, 7, text)] if text else []), f"Wrong minigame subtitle {text!r}")

        def choose(site, sound, fixed=False):
            start = 0x110000+site
            tail = site in (0x6954, 0x657c, 0x1758, 0xa5cc, 0x21dcc)
            self.run(start-4 if fixed else start, stop_before=0x1efd50,
                     A0=0 if fixed else sound)
            check(cpu.reg_read(reg.UC_MIPS_REG_A0) == sound and
                  cpu.reg_read(reg.UC_MIPS_REG_RA) == (0x1d7e00 if tail else start+8) and
                  cpu.reg_read(reg.UC_MIPS_REG_SP) == 0x1f00000+(16 if tail else 0),
                  f"Minigame audio {sector}/{site:x}/{sound:x}")

        def verify(sound):
            if sector == 2108 and not dash_captions:
                audio_only.add(sound)
                frame()
                return
            seen.add(sound)
            ticks, text = clips[sound]
            frame(text)
            cpu.mem_write(0x10cd44, struct.pack('<I', ticks-1))
            frame(text)
            frame()

        frames = {2108: 0x3554, 2336: 0x411c, 2644: 0x131c, 2525: 0xa4,
                  2859: 0x1e04, 3093: 0x98, 3364: 0x104, 3457: 0x280, 3797: 0x760}
        # First key, cast members, row length in words, number of effects,
        # and one or more callers. Tug-of-war stores its win/loss IDs last.
        tables = {
            2108: (0xba80, 10, 4, 0, (0x6954,)),
            2336: (0xa970, 10, 6, 4, (0x657c,)),
            2525: (0x8d78, 8, 3, 0, (0x1a90, 0x1ae4)),
            2644: (0xa5c0, 10, 5, 0, (0x5680, 0x56a8, 0x56d0)),
            3364: (0xc070, 8, 9, 2, (0x1758,)),
            3457: (0x176a0, 8, 3, 0, (0xa5cc,)),
        }
        fixed = {2336: ((0x327c, 0x51142e), (0x339c, 0x51142f),
                        (0x3854, 0x2115d8), (0x395c, 0x2115d9)),
                 2859: ((0x1c44, 0x118aa),), 3093: ((0xbf00, 0x118aa),)}
        hooks = [cpu.hook_add(uc.UC_HOOK_CODE, observe, begin=pc, end=pc)
                 for pc in (0x212960, 0x2febe0, 0x112a50)]
        try:
            for sector in frames:
                preview.seek(3890696192+sector*2048)
                cpu.mem_write(0x110000, preview.read(0x24000 if sector == 3797 else 0x18000))
                for pc in (0x212960, 0x2febe0, 0x112a50):
                    cpu.mem_write(pc, struct.pack('<II', 0x03e00008, 0))
                cpu.ctl_remove_cache(0x110000, 0x134000)
                frame()
                for site, sound in fixed.get(sector, ()):
                    choose(site, sound, True)
                    verify(sound)
                if sector == 3797:
                    original.seek(3890696192+3797*2048+0x246bc)
                    for _ in range(10):
                        for sound in struct.unpack('<5I', original.read(20)):
                            choose(0x21dcc, sound)
                            if sound in clips:
                                verify(sound)
                            else:
                                frame()
                    continue
                if sector not in tables:
                    continue
                offset, cast, width, skip, callers = tables[sector]
                original.seek(3890696192+sector*2048+offset)
                for _ in range(cast):
                    row = struct.unpack(f'<{width}I', original.read(width*4))
                    for col, sound in enumerate(row):
                        if col < skip:
                            choose(callers[0], sound)
                            if sector == 2336:
                                verify(0x6200+col)
                            else:
                                frame()
                            continue
                        sites = callers if sector != 2644 else (callers[max(0, col-2)],)
                        for site in sites:
                            choose(site, sound)
                            choose(site, 0x4014)
                            verify(sound)
                choose(callers[0], 0x110001)
                frame()
            check(seen | audio_only == clips.keys(), 'Minigame voice list changed')
            return len(seen)
        finally:
            for hook in hooks:
                cpu.hook_del(hook)

    def check_activities(self, original, preview, *, dash_captions=False):
        # Read pointer lists from the overlays. Bowling shares one line
        # between the timing prompts and the pillow tutorial has pauses.
        tables = {3093: (0xe4e8, 11, 4), 3364: (0xc6e0, 24, 8),
                  3457: (0x17bf8, 15, 4), 3797: (0x2436c, 21, 4)}
        for sector, (n, _) in activities.SOURCES.items():
            for f in (original, preview):
                f.seek(3890696192 + sector*2048)
            old, new = (f.read(2048*n) for f in (original, preview))
            check(new[-4:] == story.checksum(new[:-4]), f"Activity checksum {sector}")
            restored = bytearray(new[:-4])
            texts = (activities.DIRECT | activities.SCRIPT).get(sector, {})
            if sector in tables:
                start, count, step = tables[sector]
                pointers = [struct.unpack_from('<I', new, start+i*step)[0]
                            for i in range(count)]
                check(set(a-0x110000 for a in pointers if a) == set(texts),
                      f"Instruction pointers {sector}")
            if sector == 3093:
                self.cpu.mem_write(0x110000, new)
            for offset, text in texts.items():
                end = (old.index(0, offset)+8) & ~7
                raw = new[offset:new.index(0, offset, end)]
                if sector in activities.SCRIPT:
                    self.check_line(raw, text, sector, offset)
                else:
                    check(raw == text.encode('ascii'), f"Activity {sector}/{offset}")
                if sector == 3093:
                    # Exercise the game's LF-based word wrapper. Start
                    # just after the vectorized memory clear.
                    self.cpu.mem_write(STATE, bytes(0x580))
                    self.cpu.mem_write(STATE+0x280, raw+b'\0')
                    self.cpu.mem_write(STATE+0x510, struct.pack('<I', 32))
                    self.run(0x11917c, 0x1192b0, S0=STATE, S1=200)
                    rows = [bytes(self.cpu.mem_read(STATE+80*i, 80)).split(b'\0')[0]
                            for i in range(8)]
                    check(b'\n'.join(filter(None, rows)) == raw, f"Frog instructions {offset}")
                restored[offset:end] = old[offset:end]
            if sector == 3797:
                check(old[0x25a80:0x25aa0].rstrip(b'\0').decode('cp932') ==
                      'モード選べー、、、うにゅう。' and
                      new[0x25a80:0x25aa0] == b"Pick a mode... *yawn*".ljust(32, b'\0'),
                      "Wrong pillow fight mode prompt")
                restored[0x25a80:0x25aa0] = old[0x25a80:0x25aa0]
                for base, x in ((0x22b20, 160), (0x23f58, 145), (0x240e0, 145)):
                    for i, dx in enumerate((0, 62, 130, 236, 322)):
                        pos = base + 24*i
                        check(struct.unpack_from('<II', new, pos) == (x+dx, 60),
                              f"Wrong Pillow Fight position {pos:x}")
                        restored[pos:pos+4] = old[pos:pos+4]
            if sector in (2859, 3093):
                start = 0xe890 if sector == 2859 else 0xe5c8
                for i, item in enumerate((*range(186, 192), *range(211, 226))):
                    p = start+32*i
                    label = wide(inventory.ITEMS[item-1][0])
                    check(new[p:p+32] == label.ljust(32, b'\0'), f"Prize {i} in {sector}")
                    restored[p:p+32] = old[p:p+32]
            if sector == 2108 and not dash_captions:
                # After restoring the prompt, the whole dash overlay must match Japan.
                check(restored == old[:-4], "Changed 100 m dash code on PS2")
                continue
            if sector == 2082:
                check(not any(old[0xcb80:-4]), "Sports Day program storage")
                restored[0xcb80:] = old[0xcb80:-4]
            if sector in fieldday.EVENTS:
                frame, sites = fieldday.EVENTS[sector]
                for site in (frame, *(pc for pc, _ in sites)):
                    restored[site:site+4] = old[site:site+4]
            for site, delay in minivoices.CALLS.get(sector, ()):
                restored[site:site+4] = old[site:site+4]
            if sector in minivoices.FRAMES:
                site = minivoices.FRAMES[sector][0]
                restored[site:site+4] = old[site:site+4]
            check(restored == old[:-4], f"Non-text change in activity {sector}")

    def check_stars(self, original, preview):
        for f in (original, preview):
            f.seek(3890696192+5152*2048)
        old, new = (f.read(24576) for f in (original, preview))
        check(new[-4:] == story.checksum(new[:-4]), 'Horoscope checksum')
        restored = bytearray(new[:-4])
        self.cpu.mem_write(0x100000, new)
        for p in range(0x4410, 0x48a8, 4):
            ptr, = struct.unpack_from('<I', old, p)
            if (0x104a30 <= ptr < 0x1059f0 and ptr != 0x1057f8
                    and not 0x105858 <= ptr < 0x105958):
                offset, = struct.unpack_from('<I', new, p)
                check(0x104a30 <= offset < 0x1057f8, f'Horoscope pointer {p:x}')
                restored[p:p+4] = old[p:p+4]
        restored[0x4a30:0x57f8] = old[0x4a30:0x57f8]
        prompts = exhibitions.read()[5152]
        layout = ','.join(f'{x.kind}/{x.start}/{x.size}' for x in prompts)
        check(hashlib.sha256(layout.encode()).hexdigest() ==
              '293afbc518fe4c0da071e838ee71ed1a9203ed456d57fc02540bb43ce1711aa8',
              'Horoscope dialogue positions')
        for item in prompts:
            p, end = item.start, item.end
            self.check_line(new[p:end], item.text, 5152, p)
            restored[p:end] = old[p:end]
        for i in range(10):
            p = 0x3d93 + i*54
            check(new[p+2:p+7] == bytes([11, 27, 33, 0x3d+i, 0]), 'Horoscope name lookup')
            sample = lexicon.GIVEN[i]
            self.check_line(new[p:p+2]+lexicon.encode(sample)+new[p+7:p+27],
                            ': '+sample+prompts[2*i+1].text, 5152, p)
        check(restored == old[:-4], 'Horoscope logic, date fields or tables changed')
        # Run the game's typewriter on each result, testing each reveal step
        # as well as the finished text. The moving square uses a wide glyph.
        for i, lines in enumerate(stars.READINGS):
            padded = [s.encode()+b' '*(len(s) % 2) for s in lines]
            expected = b'\r'.join(padded)
            self.cpu.mem_write(STATE, bytes(0x80))
            self.cpu.mem_write(0x105cd8, b'\x55'*8)
            self.cpu.mem_write(STATE+0x68, struct.pack('<H', i))
            result = self.run(0x101948, A0=STATE)
            check(result == 1 and self.cpu.mem_read(0x105b98, 320) == expected.ljust(320, b'\0'),
                  f'Incorrect horoscope {i}')
            for n in range(1, sum(map(len, padded))//2+1):
                self.cpu.mem_write(STATE+0x64, struct.pack('<Ihh', 1, i, n))
                self.run(0x101948, A0=STATE)
                raw = bytes(self.cpu.mem_read(0x105b98, 320)).split(b'\0')[0]
                shown = raw.removesuffix(b'\x81\xa1')
                check(shown != raw and expected.startswith(shown.rstrip(b'\r'))
                      and len(shown.replace(b'\r', b'')) == 2*n,
                      f'Horoscope cursor at {i}/{n}')
            check(self.cpu.mem_read(0x105cd8, 8) == b'\x55'*8, f'Horoscope overflow {i}')

    def check_profiles(self):
        """Ask the retail card routine for each combination of unlocked facts."""
        cpu = self.cpu
        textures = bytes(cpu.mem_read(profiles.SHEET, 0x4517))
        # Reverse only the two runs of caption records beyond the ATP
        # end markers. The original artwork hash still covers every page.
        clean = bytearray(textures)
        for start, end in ((0x2fd0, 0x3680), (0x40a0, 0x4500)):
            clean[start:end] = bytes(end-start)
        check(hashlib.sha256(clean).hexdigest() ==
              '92b318a5ccc8b3e5e833f34e47fac26e13f0a3ba08a4275926ff9a33ad777dea',
              "Unexpected profile and Heart Chart artwork")
        sheet = menu.Sheet(textures, 0, profiles.BOUNDS)
        for page, (start, end) in profiles.BOUNDS.items():
            cpu.mem_write(INPUT, textures[start:end])
            length = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
            pixels = bytes(a | b << 4 for row in sheet.tiles[page]
                           for a, b in zip(row[::2], row[1::2]))
            check(length == len(pixels) and cpu.mem_read(SCRIPT, length) == pixels,
                  f"Game could not unpack profile texture {page}")


        def pointer(p):
            return struct.unpack('<I', cpu.mem_read(p, 4))[0]

        def field(p, color=0xc7):
            raw = bytes(cpu.mem_read(pointer(p), 48)).split(b'\0', 1)[0]
            check(raw[:4] == bytes([20, 19, color, 128]), f"Profile color at {p:x}")
            return raw[4:].decode('cp932').strip()

        # The hand and the names use the same source rows. Moving a
        # surname must not move the button or change the selected person.
        self.run(0x29c54c, 0x29c5f0, A0=STATE)
        for i, family in enumerate(lexicon.FAMILY):
            row = 0x8daa08+8*i
            old = bytes(cpu.mem_read(row, 8))
            x, y = (40 if i < 5 else 326), 126+39*(i % 5)
            check(old[:4] == struct.pack('<HH', x, y) and field(row+4, 0xd7) == family,
                  f"Wrong chart row for {family}")
            self.run(0x29c068, stop_before=0x2ff1a8, A0=1 << (i+1))
            check([cpu.reg_read(r) for r in (reg.UC_MIPS_REG_A0, reg.UC_MIPS_REG_A1,
                                             reg.UC_MIPS_REG_A2, reg.UC_MIPS_REG_A3)]
                  == [i+1, x, y//2, 272], f"Bad chart cursor for {family}")
            self.run(0x29de18, stop_before=0x2fec50, S5=row)
            check(cpu.reg_read(reg.UC_MIPS_REG_A1) == (40 if i < 5 else 366)
                  and cpu.reg_read(reg.UC_MIPS_REG_A2) == y//2
                  and cpu.mem_read(row, 8) == old, f"Bad chart label for {family}")

        dates = ((9, 11), (5, 11), (8, 14), (6, 8), (2, 6), (4, 18),
                 (12, 5), (10, 12), (1, 16), (11, 19))
        types = ('O', 'B', 'AB', 'A', 'A', 'A', 'B', 'O', 'AB', 'A')
        for i, (given, family) in enumerate(zip(lexicon.GIVEN, lexicon.FAMILY), 1):
            check(field(0x4f60e0+4*i, 0xd7) == family, f"Profile surname {i}")
            for n in range(4):
                club = (i+n) % 11
                cpu.mem_write(STATE, bytes(512))
                cpu.mem_write(STATE+0x90, struct.pack('<H', i))
                cpu.mem_write(0x939af8+736*i+0xfd, bytes([60 if n else 0]))
                cpu.mem_write(0x939af8+736*i+32, struct.pack('<h', club))
                cpu.mem_write(0x939abc+24*i, struct.pack('<4HI', 0, 0, 0, 0, n))
                self.run(0x29c798, A0=STATE)
                table = 0x8daa38+48*i
                check(field(table+4, 0xd7) == f'{given} {family}', f"Profile name {i}")
                values = [field(table+4+8*j) for j in range(1, 6)]
                notes = pointer(STATE+0xe0)
                if not n:
                    check(values == ['？']*5 and notes == 0x4f69d8,
                          f"Profile {i} revealed locked facts")
                else:
                    expected = [*map(str, dates[i-1]), profiles.SIGNS[i-1],
                                types[i-1], profiles.CLUBS[club]]
                    check(values == expected, f"Profile {i} has wrong values {values}")
                    check((field(notes), field(notes+4)) == profiles.NOTES[(n-1)*10+i-1],
                          f"Wrong note {n} for {family}")

    def check_exam_names(self):
        """Read both boards through the game's actual drawing and name paths."""
        cpu = self.cpu
        self.scalar_strings()
        data, panel, xy, rec = 0xa80000, 0xa80100, 0xa80200, 0xa80300
        cpu.mem_write(panel+0x60, struct.pack('<I', data))
        cpu.mem_write(data+0x9a, struct.pack('<h', 16))
        examples = [(i, b'', b'', f'{given} {family}'.encode())
                    for i, (given, family) in enumerate(zip(lexicon.GIVEN, lexicon.FAMILY), 1)]
        examples.extend(((0, wide('Ito'), wide('Ken'), b'Ken Ito'),
                         (0, wide('A'), wide('Z'), b'Z A'),
                         (0, wide('Ryo'), wide('Yu'), b'Yu Ryo')))
        # User-entered Japanese letters and names in both scripts.
        for surname, given in (('伊藤', '健'), ('イ', 'Ｋ'), ('Ｘ', 'けん')):
            family, name = surname.encode('cp932'), given.encode('cp932')
            examples.append((0, family, name, family+name))
        for i, family, given, expected in examples:
            cpu.mem_write(0x9322b8, family.ljust(7, b'\0')+given.ljust(7, b'\0'))
            row = struct.pack('<6h', i, 3, 1, 450, 2, 0) + (family+given).ljust(16, b'\0')
            cpu.mem_write(rec, row)
            for start, index, x, y, scale in ((0x2a1390, 32, 146, 106, .75),
                                               (0x2a0f94, 0, 120, 82, 1.1),
                                               (0x2a0f94, 1, 376, 82, 1.1)):
                cpu.mem_write(0x1f00000, b'\xff'*64)
                self.run(start, stop_before=0x2fec50, S2=panel, S3=rec if scale < 1 else index,
                         S4=index, S5=rec)
                ptr = cpu.reg_read(reg.UC_MIPS_REG_A3)
                check(cpu.mem_read(ptr, len(expected)+3) == b'\x13\x17'+expected+b'\0'
                      and cpu.mem_read(rec, len(row)) == row, f'Exam name {i} at {start:x}')
                check((cpu.reg_read(reg.UC_MIPS_REG_A1), cpu.reg_read(reg.UC_MIPS_REG_A2))
                      == (x, y), f'Exam entry position {i} at {start:x}')
                check(cpu.mem_read(0x90705c, 8) == struct.pack('<ff', scale, 1.2)
                      and cpu.mem_read(0x5f4dc0, 8) == struct.pack('<4H', 0, 639, 0, 223),
                      f'Exam type scale or clip for {i}')
                if scale < 1:
                    self.run(0x2a13f8, stop_before=0x2a1428, S1=xy, S2=panel, S4=index)
                    check(cpu.mem_read(xy, 8) == struct.pack('<ff', 300, 112)
                          and cpu.mem_read(0x90705c, 8) == struct.pack('<ff', 1, 1.2),
                          f'Exam total position or scale after {i}')

    def check_bios(self, original):
        """Step through the native selector and stop at each draw call."""
        cpu = self.cpu
        original.seek(story.ELF+0x526488-menu.BIAS)
        table = original.read(0x328)
        original.seek(story.ELF+0x6092e0-menu.BIAS)
        source = original.read(0x12c8)
        total = 0
        for i in range(12):
            # The last two share a slot. Its second field picks which card.
            cpu.mem_write(0x8dae50, struct.pack('<I', min(i, 10)))
            cpu.mem_write(0x8dae60, struct.pack('<H', 0 if i == 11 else 2))
            first = struct.unpack_from('<I', table, 0x2f8+4*i)[0]-0x526488
            for j, line in enumerate(bios.lines(i)):
                old = struct.unpack_from('<I', table, first+j*4)[0]-0x6092e0
                self.run(0x2ac0e4 if j else 0x2abf54,
                         stop_before=0x2fed08 if line else 0x2ac0f0, S2=300)
                check(cpu.reg_read(reg.UC_MIPS_REG_S0) == 0x526488+first+j*4,
                      f"Wrong bio record for {i}, line {j}")
                if line:
                    a = cpu.reg_read(reg.UC_MIPS_REG_A1)
                    check(0x6092e0 < a < 0x60a5a8 and cpu.mem_read(a-1, len(line)+2)
                          == source[old:old+1]+line.encode()+b'\0',
                          f"Incorrect character bio or type size for {i}, line {j}")
                    total += line != ' '
        check(total == 162, "Missing biography text")

    def scalar_strings(self):
        # Use scalar string instructions in this CPU model.
        for addr, inst in ((0x2aef70, 0xffb00000), (0x2aef80, 0xffbf0010),
                           (0x2af088, 0xdfbf0010), (0x2af08c, 0xdfb00000),
                           (0x2aef78, 0x24020001), (0x2af374, 0x24020001),
                           (0x2af480, 0x24020001), (0x2b5f04, 0x24020001)):
            self.cpu.mem_write(addr, struct.pack('<I', inst))

    def scalar_multiply(self, start, end):
        # The generic test CPU does not have the PS2's three-register MULT.
        for a in range(start, end, 4):
            word = int.from_bytes(self.cpu.mem_read(a, 4), 'little')
            if word & 0xfc0007ff == 0x18 and word & 0xf800:
                self.cpu.mem_write(a, struct.pack('<I', (word-0x18) | 0x70000002))

    def check_credits(self, original, preview):
        """Check every staff pointer and let the game hide every combination of names."""
        offset = story.DATA5+148*2048
        original.seek(offset)
        preview.seek(offset)
        before = original.read(335*2048)
        after = preview.read(len(before))
        remap = {}
        for row in range(0x7bf38, 0x7c8c8, 8):
            old = struct.unpack_from('<I', before, row+4)[0]
            new = struct.unpack_from('<I', after, row+4)[0]
            check(before[row:row+4:3] == after[row:row+4:3], f"Credit timing changed at {row:x}")
            if not old:
                check(before[row:row+8] == after[row:row+8], f"Lost a pause at {row:x}")
                continue
            check(0x18ae80 <= new < 0x18bf40 and remap.setdefault(old, new) == new,
                  f"Bad staff pointer at {row:x}")
            p = old-0x100000
            q = new-0x100000
            src = before[p:before.index(0, p, 0x8bf40)]
            dst = after[q:after.index(0, q, 0x8bf40)]
            if p in credits.LABELS:
                check(dst == credits.LABELS[p].encode('ascii'), f"Wrong staff label at {row:x}")
            else:
                check(src == dst, f"Name changed at {row:x}")
            cast = 0x7bf48 <= row < 0x7c010
            studio = 0x7c340 <= row <= 0x7c3e8 and before[row+2]
            song = row in (0x7c730, 0x7c738)
            if p not in credits.STAFF and not (cast or studio or song):
                check(before[row:row+4] == after[row:row+4], f"Staff layout changed at {row:x}")
        # Independent layout check. The name, letter size and x position
        # must stay consistent with the two-column scroll seen in Play!
        layout = bytes(x for i, x in enumerate(after[0x7bf38:0x7c8c8]) if i % 8 in (1, 2))
        check(hashlib.sha256(layout).hexdigest() ==
              "c89b5dc417d9ab1594201e4059f3993ea021c8443208e8159ae6446a445d894e",
              "Staff column layout changed")
        check(len(remap) == len(set(remap.values())) == 246, "Lost a staff name or role")
        check(after[0x7c8d0:0x7c8e0] == b'?????:'+bytes(10), "Wrong hidden cast label")
        check(before[0x7c8e0:0x80cd8] == after[0x7c8e0:0x80cd8] and
              before[0x80d00:0x82f40] == after[0x80d00:0x82f40], "Changed cast lookup or backers")
        check(after[0x80cd8:0x80d00] == b'------  To all our investors  ------'+bytes(4),
              "Wrong investor credit")
        check(before[0x8bf40:0x93930] == after[0x8bf40:0x93930], "Changed backer names or notices")
        self.cpu.mem_write(0x100000, after)
        for flags in range(256):
            expected = bytearray(after[0x7bf38:0x7c8f0])
            self.cpu.mem_write(0x17bf38, bytes(expected))
            self.cpu.mem_write(0x946017, bytes((flags >> i) & 1 for i in range(8)))
            for i, rank in enumerate((0, 2, 3, 1, 4, 5, 6, 7)):
                if not flags & (1 << i):
                    struct.pack_into('<I', expected, 0x14 + 16*rank, 0x17c8d0)
            self.run(0x1034c8)
            check(self.cpu.mem_read(0x17bf38, len(expected)) == expected,
                  f"Wrong cast visibility for mask {flags}")

    def check_cards(self, original, preview):
        """Exercise the startup, EVS and icon formatters without accessing a card."""
        cpu = self.cpu
        self.scalar_strings()
        self.scalar_multiply(0x1da700, 0x1db300)

        def string(addr):
            return bytes(cpu.mem_read(addr, 256)).split(b'\0', 1)[0]

        def print_at(start, end, expected, **regs):
            # Check both the terminator and the limits of the stack buffer.
            sp = 0x1f00000
            cpu.mem_write(sp, b'!'*257)
            self.run(start, stop_before=end, **regs)
            check(string(sp) == expected and cpu.mem_read(sp+256, 1) == b'!',
                  f"Unexpected result at {start:x} for {expected!r}")

        for disc in (original, preview):
            disc.seek(3894104064)
        before, after = (disc.read(8192) for disc in (original, preview))
        check(story.checksum(after[:-4]) == after[-4:], "Bad startup checksum")
        for a, b in ((0, 0x1768), (0x17d8, 0x1820), (0x1b80, 8188)):
            check(before[a:b] == after[a:b], f"Unexpected startup edit at {a:x}")
        cpu.mem_write(0x100000, after)
        for i, expected in enumerate(memorycard.BOOT):
            p = struct.unpack_from('<I', before, 0x1738+4*i)[0]
            check(string(p) == expected.encode(), f"Startup message {i}")
        check(string(0x101b28).strip() == b'No' and string(0x101b30).strip() == b'Yes',
              "Wrong startup buttons")
        system = b'System data needs at least 112 KB.\r'
        save = b'Game saves need at least 160 KB.\r'
        for mask, request in enumerate((b'', system+save, save, system)):
            cpu.mem_write(STATE+0x70, bytes([mask]))
            for warning in (range(1, 5) if mask else (5,)):
                expected = memorycard.BOOT[5+warning].encode()
                if mask:
                    expected += request+b'Start anyway?'
                print_at(0x1002fc, 0x1003e8, expected, S0=2, S1=STATE,
                         S2=2, S3=warning, S4=3)

        # A separate group of prompts is shared by the voice editor, Load
        # and Extras. The game can take the slot from either of two fields.
        for i, line in enumerate(memorycard.VOICE, 1):
            for slot in (1, 2):
                for first in (slot-1, 2):
                    cpu.mem_write(STATE+0x6b, bytes((first, slot-1, 0x80)))
                    label = f'Slot {slot}' if i <= 6 else ''
                    expected = b'\x13\x80\x80'+(label+line).encode()
                    print_at(0x311d80, 0x311de0 if i <= 6 else 0x311e20,
                             expected, S0=STATE, S1=i)
        check(string(0x60eac0) == wide('Tokimemo 3EVS'), "Bad EVS browser caption")
        for disc in (original, preview):
            disc.seek(3894112256)
        before, after = (disc.read(847872) for disc in (original, preview))
        check(before[0x6beb8:0x6bf14] == after[0x6beb8:0x6bf14], "EVS table moved")
        cpu.mem_write(0x100000, after)
        self.check_name_entry(before, after)
        self.check_breaks()
        for base, words in ((0x6bebc, lexicon.GIVEN[:8]), (0x6bee4, memorycard.EDITOR)):
            for i, word in enumerate(words):
                p = struct.unpack_from('<I', before, base+4*i)[0]
                check(string(p) == word.encode(), f"EVS label at {p:x}")
        for call in (0x10239c, 0x102afc):
            for n in range(1, 17):
                cpu.mem_write(STATE+0x8f, bytes([n-1]))
                print_at(call, call+0x20, wide(f'Tokimemo 3Save {n}'), S1=STATE)
        check(string(0x132068) == wide('Tokimemo 3System'), "Bad system browser caption")

    def check_name_entry(self, before, after):
        """Trace the ABC default, original kana lookup and English EVS labels."""
        cpu = self.cpu
        cpu.mem_write(STATE, b'!'*192)
        self.run(0x111808, stop_before=0x111824, S0=STATE, S1=STATE-32)
        want = bytearray(b'!'*192)
        want[0x94:0x96] = b'\x0c\0'
        want[0x98:0x9c] = b'\0\0\3\0'
        want[0xa4] = 0
        check(cpu.mem_read(STATE, 192) == want and
              cpu.reg_read(reg.UC_MIPS_REG_V1) == STATE+32, "Initial keyboard state")
        for lo, hi in ((0x4e3c8, 0x4e418), (0x76f50, 0x77088)):
            check(before[lo:hi] == after[lo:hi], "Changed a phonetic input table")

        # The low-level printer draws into graphics memory. Read its arguments
        # at the call boundary instead. A row runs only up to its first NUL.
        calls = []
        def observe(c, pc, size, user_data):
            buf = c.reg_read(reg.UC_MIPS_REG_A3)
            text = bytes(c.mem_read(buf, 8)).split(b'\0', 1)[0]
            count = c.reg_read(reg.UC_MIPS_REG_T0)
            check(c.reg_read(reg.UC_MIPS_REG_A0) == 28, "EVS text layer changed")
            calls.append((c.reg_read(reg.UC_MIPS_REG_A1), c.reg_read(reg.UC_MIPS_REG_A2),
                          count, text))
            c.reg_write(reg.UC_MIPS_REG_PC, c.reg_read(reg.UC_MIPS_REG_RA))

        hook = cpu.hook_add(uc.UC_HOOK_CODE, observe, begin=0x2fec50, end=0x2fec50)
        try:
            rows = ('A I U E O', 'Ka Ki Ku Ke Ko', 'Sa Shi Su Se So', 'Ta Chi Tsu Te To',
                    'Na Ni Nu Ne No', 'Ha Hi Fu He Ho', 'Ma Mi Mu Me Mo', 'Ya _ Yu _ Yo',
                    'Ra Ri Ru Re Ro', 'Wa N _ ー ～', 'Ga Gi Gu Ge Go', 'Za Ji Zu Ze Zo',
                    'Da Ji Zu De Do', 'Ba Bi Bu Be Bo', 'Pa Pi Pu Pe Po', 'a i u e o',
                    'x2 ya yu yo')
            self.run(0x114bcc, stop_before=0x114c74, S2=0, S3=0, S6=5, S7=0, FP=4)
            expected = []
            for i, row in enumerate(rows):
                for j, key in enumerate(row.split()):
                    text = ('　' if key == '_' else key).encode('cp932')
                    x = 53+138*(i//5)+23*j
                    expected.append((x+2*(text[0]<128 and len(text)<3), 131+14*(i%5),
                                     1 if text[0]>=128 else 3, text))
            check([(x, y, n, t.strip(b' ')) for x, y, n, t in calls] == expected,
                  "Incorrect EVS keyboard label or cursor placement")
            # Longest allowed field in this test includes small kana, a
            # geminate, a long vowel and a three-letter sound at the end.
            raw = 'いとうけんしゅっせーきし'.encode('cp932')
            cpu.mem_write(INPUT, raw+b'\0')
            for row in range(3):
                calls.clear()
                self.run(0x114a8c, stop_before=0x114b34, S0=INPUT, S1=row, S3=12, S4=12, S6=0x80)
                check(cpu.mem_read(INPUT, len(raw)+1) == raw + b'\0' and
                      cpu.reg_read(reg.UC_MIPS_REG_S0) == INPUT+len(raw), "Edited EVS reading")
                words = ('I To U Ke N Shi yu x2 Se ー Ki Shi').split()
                check(len(calls) == len(words), "Truncated voice entry")
                for j, (x, y, n, t) in enumerate(calls):
                    check(t[:3] == b'\x13\x80\x80' and
                          t[3:].strip(b' ') == words[j].encode('cp932') and y == 28 + 35*row,
                          f"EVS preview differs from key at {row}/{j}")
        finally:
            cpu.hook_del(hook)

    def check_breaks(self):
        cpu = self.cpu
        sp = 0x1f00000
        cpu.mem_write(STATE, bytes(192))
        cpu.mem_write(INPUT, struct.pack('<ff', 160., 54.))
        for slot, label in enumerate(('Spring break', 'Summer break', 'Winter break',
                                      'Makeup class', '    Camp')):
            for step in range(6):
                cpu.mem_write(sp, b'!'*24)
                cpu.mem_write(STATE+0x6c, bytes([slot]))
                cpu.mem_write(STATE+0x76, struct.pack('<H', step))
                self.run(0x27e778, stop_before=0x2fec50, S0=STATE, S1=INPUT, S2=STATE)
                data = bytes(cpu.mem_read(sp, 24))
                check(data.startswith(b'\x13\x80\0'+label.encode()+b'\0') and
                      data[16:] == b'!'*8 and cpu.reg_read(reg.UC_MIPS_REG_A3) == sp and
                      cpu.reg_read(reg.UC_MIPS_REG_T0) == 3*step and
                      cpu.reg_read(reg.UC_MIPS_REG_A1) == 85 and
                      cpu.reg_read(reg.UC_MIPS_REG_A2) == 44, f"Clipped banner at {slot}/{step}")

    def check_graduation(self, original, preview):
        """Trace both card dialogs up to the draw call. Do not access a real card."""
        offset = story.DATA5+148*2048
        original.seek(offset)
        preview.seek(offset)
        src = original.read(335*2048)
        dst = preview.read(len(src))
        cpu = self.cpu
        cpu.mem_write(0x100000, dst)
        self.scalar_strings()
        self.scalar_multiply(0x1da700, 0x1db300)  # decimal formatter for file 10
        # The field at +1 is a name shown by Extras. The flag at +0 and
        # the player's own name at +26 live outside its 25 bytes.
        for person, name in enumerate(lexicon.GIVEN[:8], 1):
            cpu.mem_write(0x94def0, b'!'*47)
            self.run(0x30d9b8, A0=person)
            expected = b'\x01'+wide('Grad '+name)+b'\0'
            check(cpu.mem_read(0x94def0, len(expected)) == expected and
                  cpu.mem_read(0x94df0a, 21) == b'!'*21, f"Bad graduation label for {person}")

        def printed():
            p = cpu.reg_read(reg.UC_MIPS_REG_A3)
            return bytes(cpu.mem_read(p, 128)).split(b'\0')[0]

        for i, line in enumerate(graduation.RECORDS, 1):
            numbered = i in (4, 5)
            for n in range(1, 11) if numbered else (1,):
                cpu.mem_write(STATE+0x67, bytes((n+15, 0, i)))
                self.run(0x107004, S1=STATE, stop_before=0x10707c if numbered else 0x1070a0)
                expected = {4: f'Save to file {n}?', 5: f'Overwrite file {n}?'}.get(i, line)
                check(printed() == expected.encode(), f"Graduation prompt {i}, file {n}")
        for i, line in enumerate(graduation.SYSTEM, 1):
            for slot in (1, 2):
                cpu.mem_write(STATE+0x6f, bytes((128, 0, slot-1, 0, i, 0)))
                self.run(0x108ee8, A0=STATE, stop_before=0x109000)
                label = f'Memory card slot {slot}' if line.startswith('\r') else ''
                check(printed() == b'\x13\x80\x80'+(label+line).encode(),
                      f"System prompt {i}, slot {slot}")
        for i, answer in enumerate((b' Yes', b'   No', b'Slot 1', b'   Slot 2'), 18):
            p = struct.unpack_from('<I', dst, 0x8ac58+4*i)[0]-0x100000
            check(dst[p:dst.index(0, p)] == answer, f"Wrong save button {i}")
        for p, expected in ((0x93c58, b'Tokimemo 3Grad File %d'), (0x93ca8, b'\x13\x03Damaged data'),
                            (0x941e0, wide('Tokimemo 3System'))):
            check(dst[p:dst.index(0, p)] == expected, f"Bad card caption at {p:x}")
        for begin, end in ((0x7068, 0x8240), (0x82f40, 0x83018), (0x8ac58, 0x8ae80),
                           (0x93c80, 0x93c98), (0x93cc0, 0x93d20), (0x94210, len(src)-4)):
            check(src[begin:end] == dst[begin:end], f"Unexpected save edit at {begin:x}")

    def check_outcomes(self, original, preview):
        """Exercise the ten career selectors, format the text, and trace the draw calls."""
        cpu = self.cpu
        original.seek(story.ELF+afterwords.BANK-menu.BIAS)
        source = original.read(afterwords.END-afterwords.BANK)
        words = afterwords.captions(afterwords.ROOT/'afterwords.csv', source)
        restored = cpu.mem_read(afterwords.BANK, len(source))
        for p, (size, text) in words.items():
            k = p-afterwords.BANK
            check(restored[k:k+size] == text.encode().ljust(size, b'\0'),
                  f"Wrong outcome text at {p:x}")
            restored[k:k+size] = source[k:k+size]
        check(restored == source, "Career weights or jump tables changed")
        preview.seek(story.DATA5+148*2048)
        block = preview.read(335*2048)
        check(story.checksum(block[:-4]) == block[-4:], "Bad credits checksum")
        cpu.mem_write(0x100000, block)
        self.scalar_strings()

        def call_name(i, flag, expected):
            out = 0x90c108 + (16 if i >= 8 else 0)
            cpu.mem_write(0x93804d+i, bytes([flag]))
            untouched = bytes(cpu.mem_read(0x90c107, 34))
            addr = self.run(0x316640 if i >= 8 else 0x3165e8, A0=i+1)
            result = bytearray(untouched)
            start = out-0x90c107
            result[start:start+len(expected)+1] = expected.encode()+b'\0'
            check(addr == out and cpu.mem_read(0x90c107, 34) == result,
                  f"Wrong name in the credits for {i+1}, form {flag}")
            return addr

        for i in range(10):
            for j, suffix in enumerate(lexicon.SUFFIX):
                cpu.mem_write(0x90c107, b'!'*34)
                call_name(i, j, lexicon.FAMILY[i]+(suffix if i < 8 else ''))
                call_name(i, j+8, lexicon.GIVEN[i]+suffix)
                if i < 8:
                    call_name(i, j+16, lexicon.NICKNAMES[i*8+j])
        for i in range(12):
            if i < 1 or i > 8:
                check(self.run(0x3165e8, A0=i) == 0, "Invalid female partner in credits")
            if i < 9 or i > 10:
                check(self.run(0x316640, A0=i) == 0, "Invalid male partner in credits")

        def contents(p):
            return bytes(cpu.mem_read(p, 16)).split(b'\0')[0].decode()

        def observe(c, *_):
            calls.append(tuple(c.reg_read(v) for v in
                               (reg.UC_MIPS_REG_A1, reg.UC_MIPS_REG_A2, reg.UC_MIPS_REG_A3)))

        def draw(c, *_):
            length = c.reg_read(reg.UC_MIPS_REG_A2)
            check(1 <= length <= 24, f"Incorrect credits line length {length}")
            expected = (40.0, 138.0+13*len(printed))
            xy = struct.pack('<II', c.reg_read(reg.UC_MIPS_REG_F12),
                             c.reg_read(reg.UC_MIPS_REG_F13))
            check(xy == struct.pack('<ff', *expected), "Unexpected outcome position")
            p = c.reg_read(reg.UC_MIPS_REG_A1)
            row = bytes(c.mem_read(p, 3+length))
            check(row[:3] == b'\x13\x80\x80', "Changed credit fade")
            printed.append(row[3:].decode())
            # Stop short of sending drawing commands to the graphics hardware.
            c.reg_write(reg.UC_MIPS_REG_PC, c.reg_read(reg.UC_MIPS_REG_RA))

        seen = set()
        selectors = (0x314ce8, 0x315050, 0x3152c8, 0x315510, 0x315730,
                     0x315980, 0x315a98, 0x315c88, 0x315d08, 0x315f70)
        h1 = cpu.hook_add(uc.UC_HOOK_CODE, observe, begin=0x2aecc0, end=0x2aecc0)
        h2 = cpu.hook_add(uc.UC_HOOK_CODE, draw, begin=0x2fed08, end=0x2fed08)
        try:
            for i, routine in enumerate(selectors):
                out = 0x19c830+i*256
                for paired in (False, True):
                    girl = i if i < 8 else 7
                    boy = i if i >= 8 else 8+i%2
                    a = call_name(girl, 19, lexicon.NICKNAMES[girl*8+3]) if i < 8 or paired else 0
                    b = call_name(boy, 0, lexicon.FAMILY[boy]) if i >= 8 or paired else 0
                    for job in range(75):
                        cpu.mem_write(out-1, b'!'*258)
                        calls = []
                        self.run(routine, A0=out, A1=job, A2=a, A3=b)
                        if not calls:
                            check(cpu.mem_read(out, 1) == b'\0', "Missing credit terminator")
                            continue
                        check(len(calls) == 1, "Multiple outcomes for one job")
                        addr, first, second = calls[0]
                        check(addr in words, f"Unexpected career phrase {addr:x}")
                        fmt = words[addr][1]
                        args = (first, second)[:fmt.count('%s')]
                        check(all(p and p in (a, b) for p in args), "Missing partner in a credit")
                        text = fmt % tuple(contents(p) for p in args)
                        check(cpu.mem_read(out-1, 258) == (b'!'+text.encode()+b'\0').ljust(258, b'!'),
                              f"Outcome overrun for character {i+1}, job {job}")
                        if addr in seen:
                            continue
                        seen.add(addr)
                        printed = []
                        self.run(0x1039c0, A0=i, A1=128)
                        check(printed == afterwords.rows(text) and len(printed) <= 6,
                              f"Bad word wrap at {addr:x}: {printed!r}")
        finally:
            cpu.hook_del(h1)
            cpu.hook_del(h2)
        check(seen == words.keys(), "One or more epilogue strings were unreachable")

    def check_reflections(self, original, preview):
        """Run both versions of the scroll from identical simulated graduation results."""
        cpu = self.cpu
        offset = story.DATA5+148*2048
        original.seek(offset)
        preview.seek(offset)
        src = original.read(335*2048)
        dst = preview.read(len(src))
        old, new = 0x1300000, 0x100000
        cpu.mem_write(old, src)
        cpu.mem_write(new, dst)
        entries = reflection.messages(src)
        track = {}
        tokens = {}
        edges = 0
        careers = set()
        ranges = zip(reflection.STARTS, reflection.STARTS[1:]+(reflection.END,))
        for start, stop in ranges:
            source = list(reflection.instructions(src, start, stop))
            target = iter(reflection.instructions(dst, start, stop))
            moved = {}
            refs = []
            for i, j, op, fixes in source:
                if op == 0:
                    check(not any(src[i:stop]), "Unexpected graduation padding")
                    break
                p, q, kind, rels = next(target)
                check(kind == op, f"Changed command at {i:x}")
                moved[i] = p
                track[old+i] = track[new+p] = i
                if op == 'text':
                    text = entries[i][1]
                    tokens[i] = text.replace('|', '\r')
                    check(dst[p:q] == reflection.encode(text), f"Wrong graduation text at {i:x}")
                    continue
                saved = bytearray(dst[p:q])
                if i == 0x8815a:
                    check(saved[5::5] == bytes((162, 163, 161, 2, 3, 5, 6, 160, 164, 255)),
                          "Incorrect career choices for Emi")
                    field, base = rels.pop(-2)
                    refs.append((0x8820c, base+struct.unpack_from('<i', dst, field)[0]))
                check(len(fixes) == len(rels), f"Changed branch count at {i:x}")
                for (f, b), (field, base) in zip(fixes, rels):
                    shift = 5 if i == 0x8815a and src[b] == 255 else 0
                    check((f-i+shift, b-i+shift) == (field-p, base-p), "Changed branch encoding")
                    before = b+struct.unpack_from('<i', src, f)[0]
                    after = base+struct.unpack_from('<i', dst, field)[0]
                    refs.append((before, after))
                    saved[field-p:field-p+4] = src[f:f+4]
                if i == 0x8815a:
                    del saved[-10:-5]
                if op == 0x7e and start != reflection.STARTS[0] and start not in careers:
                    careers.add(start)
                    girl = reflection.STARTS.index(start)-1
                    table = cpu.mem_read(0x516a70+64*girl, 64)
                    for row in range(0, 64, 16):
                        jobs = table[row+1:row+16].split(b'\0', 1)[0]
                        check(set(jobs) <= set(dst[p+5:q:5]), "Missing selectable career")
                check(src[i:j] == saved, f"Changed graduation condition or name at {i:x}")
                if op == 11:
                    tokens[i] = src[i+3]-61
                    if src[j] == 16:
                        u, v, extra, _ = next(target)
                        check(extra == 'text' and dst[u:v] == b'\xce\x02', "Missing name marker")
            check(all(moved[a] == b for a, b in refs), f"Wrong branch in scene {start:x}")
            edges += len(refs)
            check(all(op == 0 for _, _, op, _ in target), "Extra graduation commands")
        check(edges == 1061 and entries.keys() <= tokens.keys(), "Incomplete scroll")
        check(len(careers) == 8, "Missing career switches")
        check(dst[0x82ff0:0x83018] == src[0x82ff0:0x83018], "Moved script entry points")

        self.scalar_multiply(0x24e670, 0x257650)
        self.scalar_strings()
        cpu.mem_write(0x2adb94, struct.pack('<I', 0x24020001))
        # Omit vector graphics and sound initialization in the test CPU.
        for a in (0x24e8a4, 0x24ea18, 0x24ea24):
            cpu.mem_write(a, bytes(4))

        def simulate(c, *_):
            # Only supply the results of the stat queries. The two scripts
            # make all comparisons and substitutions themselves.
            query = c.reg_read(reg.UC_MIPS_REG_A0) & 0x7fff
            c.reg_write(reg.UC_MIPS_REG_V0, stats[query])
            c.reg_write(reg.UC_MIPS_REG_PC, c.reg_read(reg.UC_MIPS_REG_RA))

        def visit(c, *_):
            slot = c.reg_read(reg.UC_MIPS_REG_S2)
            p = int.from_bytes(c.mem_read(slot, 4), 'little')
            if p in track:
                visited.append(track[p])

        def play(base, start):
            visited.clear()
            cpu.mem_write(INPUT-1, b'!'*8194)
            check(self.run(0x24ee20, A0=base+start, A1=INPUT) == 1, "Incomplete scroll script")
            raw = cpu.mem_read(INPUT-1, 8194)
            check(raw[0] == raw[-1] == 33 and 0 in raw, "Unterminated intermediate scroll buffer")
            return visited.copy()

        def display(text):
            rows = [textwrap.fill(line, width=44, break_on_hyphens=False, break_long_words=False)
                    for line in text.split('\r')]
            result = '\r'.join(rows).replace('\n', '\r').encode('ascii')
            check(len(result) < 8192 and max(map(len, result.split(b'\r'))) <= 44, "Long scroll")
            cpu.mem_write(SCRIPT-1, b'!'*8194)
            self.run(0x108240, A0=SCRIPT, A1=INPUT)
            check(cpu.mem_read(SCRIPT-1, 8194) == (b'!'+result+b'\0').ljust(8194, b'!'),
                  f"Incorrect names, text or wrapping in {text!r}")
            check(self.run(0x1085d8, A0=SCRIPT) == result.count(b'\r'), "Scroll height mismatch")

        visited = []
        seen = set()
        query = cpu.hook_add(uc.UC_HOOK_CODE, simulate, begin=0x24eaa0, end=0x24eaa0)
        step = cpu.hook_add(uc.UC_HOOK_CODE, visit, begin=0x255940, end=0x255940)
        try:
            for index, (scene, stats) in enumerate(graduation_results()):
                flag = index % 24
                cpu.mem_write(0x93804d, bytes([flag])*8)
                start = reflection.STARTS[scene]
                path = play(old, start)
                if scene == 5 and stats[0x15b] == 164:
                    # The original skips these three blocks. Check the exact
                    # insertions and every other step against its execution.
                    for pos, added in ((0x8828f, [0x8820c, 0x88214, 0x8821c]),
                                       (0x886d7, [0x88630, 0x88632, 0x8864e]),
                                       (0x88750, [0x88740, 0x88742])):
                        at = path.index(pos)
                        path[at:at] = added
                check(play(new, start) == path, f"Changed ending path for case {index}")
                expected = []
                for address in path:
                    if address not in tokens:
                        continue
                    token = tokens[address]
                    if isinstance(token, int):
                        if flag >= 16:
                            token = lexicon.NICKNAMES[token*8+flag%8]
                        else:
                            names = lexicon.GIVEN if flag >= 8 else lexicon.FAMILY
                            token = names[token]+lexicon.SUFFIX[flag%8]
                    else:
                        seen.add(address)
                    expected.append(token)
                display(''.join(expected))
        finally:
            cpu.hook_del(query)
            cpu.hook_del(step)
        # One alternative for Mari has no matching selection in the original
        # switches. Exercise its printed text independently of the story.
        bypassed = {0x87923}
        check(seen == entries.keys()-bypassed and index+1 == 1537, "Lost graduation branches")
        for address in bypassed:
            cpu.mem_write(INPUT, reflection.encode(entries[address][1])+b'\0')
            display(tokens[address])

    def check_extras(self, original, preview):
        """Verify the track lookup and all non-title fields, including unlocks."""
        for f in (original, preview):
            f.seek(3900715008)
        before, after = (f.read(260*2048) for f in (original, preview))
        check(story.checksum(after[:-4]) == after[-4:], "Bad Extras checksum")
        cpu = self.cpu
        cpu.mem_write(0x100000, after)
        cpu.mem_write(STATE+0x8c, struct.pack('<IB', INPUT, 112))
        cpu.mem_write(INPUT, bytes(reversed(range(112))))
        for i, text in enumerate(extras.TRACKS):
            p = 0x3a2e0+16*i
            check(after[p+4:p+16] == before[p+4:p+16], f"Changed audio for cue {i}")
            dst = self.run(0x10d8a8, A0=STATE, A1=111-i)
            check(0x16dfd0 <= dst < 0x16e998 and
                  cpu.mem_read(dst, len(text)+1) == text.encode()+b'\0', f"Wrong song {i}")
        check(len(extras.TRACKS) == 112 and self.run(0x10d8a8, A0=STATE, A1=112) == 0,
              "Invalid Sound Mode list length")
        for p, rows in ((0x5c528, extras.VERSIONS), (0x63204, extras.MESSAGES)):
            for i, text in enumerate(rows):
                a = p+4*i
                dst = struct.unpack_from('<I', before, a)[0]
                check(before[a:a+4] == after[a:a+4] and
                      cpu.mem_read(dst, len(text)+1) == text.encode()+b'\0',
                      f"Incorrect Extras prompt {a:x}")
        for p, expected in ((0x6de50, b'\x13\x03Could not save\x13\x07 the title.'),
                            (0x6de70, b'Title saved.'), (0x6df48, b'Normal'),
                            (0x6de88, b'\x13\x03Saving the new title...\x13\x07\r'
                                       b'Do not insert or remove the memory card.'),
                            (0x6ec00, b' Yes'), (0x6ec08, b'   No'),
                            (0x6ec18, b'\x13\x80%cLoad EVS data?'),
                            (0x6ec40, b'\x13\x80%cUse a controller for minigames.\rA USB mouse will not work.'),
                            (0x6f0c8, b'Tokimemo 3Grad File %d'),
                            (0x6f148, b'No.%d%s'), (0x6f150, b'Move %d to %d%s'),
                            (0x6f160, b'Swap %d & %d%s'),
                            (0x6f1b8, b'\x13\x03Damaged data')):
            check(after[p:p+len(expected)+1] == expected+b'\0', f"Extras text at {p:x}")
        check(before[0x14db0:0x14db4] == b'\x62\xae\x07\x0c'
              and after[0x14db0:0x14db4] == bytes(4), "Numbered prompts must stay narrow")

        self.check_caption_timing(before, after)

    def check_caption_timing(self, before, after):
        """Feed the movie player each cue, stopping just before the draw."""
        timing = struct.pack('<12H', 600, 1170, 1740, 2010, 2280, 2600,
                             3140, 3500, 3800, 4220, 4680, 4860)
        check(before[0x6aa30:0x6aa48] == after[0x6aa30:0x6aa48] == timing,
              "Subtitle timing changed")
        check(after[0x6aa2c:0x6aa30] == bytes(4), "Extra subtitle pointer")
        cpu = self.cpu
        self.scalar_strings()
        for i, text in enumerate(extras.SUBTITLES):
            p = 0x6aa00+i*4
            addr = struct.unpack_from('<I', after, p)[0]
            check(0x16f370 <= addr < 0x16f510-len(text), f"Bad caption pointer {i}")
            cpu.mem_write(STATE+0x7c, struct.pack('<H', i))
            cpu.mem_write(0x1f00000, b'!'*65)
            self.run(0x11faac, stop_before=0x11fbfc, S1=STATE, S3=128, V0=i)
            buf = cpu.reg_read(reg.UC_MIPS_REG_A3)
            x = cpu.reg_read(reg.UC_MIPS_REG_A1)
            check(buf == 0x1f00000 and cpu.mem_read(buf, len(text)+4)
                  == b'\x13\x80 '+text.encode()+b'\0' and cpu.mem_read(buf+64, 1) == b'!',
                  f"Wrong movie caption {i}")
            check(x == 32+6*(48-len(text)) and x+12*len(text) <= 608,
                  f"Song line {i} extends outside the picture")

    def check_tournament(self, original, preview):
        """The main game, sport selector and opponent selector have separate lists."""
        cpu = self.cpu
        for i, text in enumerate(places.SCHOOLS):
            cpu.mem_write(0xabe708, bytes([i]))
            addr = self.run(0x2988c0)
            check(0x607b20 <= addr < 0x607c40-len(text) and
                  cpu.mem_read(addr, len(text)+1) == text.encode()+b'\0', f"Wrong opponent {i}")
        for disc in (original, preview):
            disc.seek(3890696192+5164*2048)
        old, new = (disc.read(17*2048) for disc in (original, preview))
        check(story.checksum(new[:-4]) == new[-4:], "Bad match checksum")
        for a, b in ((0, 0x7900), (0x7914, 0x7918), (0x795c, 0x7e68), (0x7fa0, len(old)-4)):
            check(old[a:b] == new[a:b], f"Unexpected match edit at {a:x}")
        cpu.mem_write(0x100000, new)
        for code, selector, labels in ((0x105810, 0x10742e, places.SPORTS),
                                        (0x1058e0, 0x10742c, places.SCHOOLS[1:])):
            for i, text in enumerate(labels):
                cpu.mem_write(selector, struct.pack('<H', i))
                self.run(code, stop_before=code+40)
                ptr = cpu.reg_read(reg.UC_MIPS_REG_A3)
                check(0x107e68 <= ptr < 0x107fa0-len(text) and
                      cpu.mem_read(ptr, len(text)+1) == text.encode()+b'\0',
                      f"Bad match label {i} at {code:x}")

    def check_secondary_cards(self, original, preview):
        cpu = self.cpu
        for i, (p, text) in enumerate(memorycard.NOTICES):
            self.run(0x313b20 + i*24, stop_before=0x30eac0)
            check(cpu.reg_read(reg.UC_MIPS_REG_A0) == p, f"Wrong card prompt pointer {i}")
            raw = bytes(cpu.mem_read(p, 40)).split(b'\0')[0]
            self.check_line(raw, text, 'card', p)
        for p, text in memorycard.STATUS + memorycard.DETAILS:
            check(cpu.mem_read(p, len(text)+1) == text.encode()+b'\0', f"Card status at {p:x}")
        for p, size in ((0x5feda0, 24), (0x60efc8, 32)):
            original.seek(382*2048+p-0x1d7f00)
            old = original.read(size)
            check(cpu.mem_read(p, size) == wide('Tokimemo 3')+old[20:], "Card serial changed")

    def check_hobbies(self, original, preview):
        for f in (original, preview):
            f.seek(3891685376)
        old, new = (f.read(217*2048) for f in (original, preview))
        for i, (jp, en) in enumerate((('詩集', 'poetry'), ('童話', 'a fairy tale'),
                                      ('推理小説', 'a mystery'), ('恋愛小説', 'a romance')), 33):
            for block, expected in ((old, (jp+'の自筆').encode('cp932')),
                                    (new, ('Write '+en).encode('ascii'))):
                p = struct.unpack_from('<I', block, 0x242c4 + i*12)[0] - 0x100000
                check(block[p:p+len(expected)+1] == expected+b'\0',
                      f"Wrong writing activity {i+1}")
        check(story.checksum(new[:-4]) == new[-4:], "Bad hobby checksum")
        for start, end, digest in (
                (0xa600, 0x10ca6, 'd8c14256e780e5bc17aeb75dcdba6c84d5a90c7f5b804d9bee24687ca7dc2bac'),
                (0x170e0, 0x2412f, '73be9d372537405569c389ba39902de2e9ada3f145d5d83dc08538c79d8cf565')):
            check(hashlib.sha256(new[start:end]).hexdigest() == digest, "Changed hobby or site tabs")
        restored = bytearray(new)

        def string(p, start, end):
            addr = struct.unpack_from('<I', new, p)[0] - 0x100000
            check(start <= addr < end, f"String out of bounds at {p:#x}")
            restored[p:p+4] = old[p:p+4]
            return new[addr:new.index(0, addr, end)]

        for i, label in enumerate(hobbies.CATEGORIES):
            check(string(0x24280+4*i, 0x28d68, 0x29b50) == label.encode(), f"Category {i}")
        for i in range(145):
            p = 0x242c0+12*i
            index, group = struct.unpack_from('<HH', old, p)
            first = sum(len(words) for words in hobbies.ACTIONS[:group])
            label = hobbies.ACTIONS[group][i-first]
            check(i+1 == index and string(p+4, 0x28d68, 0x29b50) == label.encode(),
                  f"Hobby action {i+1}")
        restored[0x28d68:0x29b50] = old[0x28d68:0x29b50]
        check(len(hobbies.LINES) == 142 and len(hobbies.NOTICES) == 16, "Hobby text count")
        self.cpu.mem_write(SCRIPT, new[0x29b50:0x312c0])
        for p, (size, label) in (hobbies.LINES | hobbies.NOTICES).items():
            raw = new[p:p+size]
            check(self.run(0x256618, A0=SCRIPT+p-0x29b50) == size,
                  f"Changed hobby message length at {p:#x}")
            if p in hobbies.NOTICES:
                self.check_title(raw, wide(label.ljust(size//2)))
            else:
                self.check_line(raw, label, 'hobby', p)
            restored[p:p+size] = old[p:p+size]
        check(restored[0x24130:0x312c0] == old[0x24130:0x312c0],
              "Hobby requirements, effects or commands changed")

        # Verify each clickable region and its two displayed lines, including
        # three repeated links. The line break in the article is LF, not CR.
        indices = iter(range(101))
        reused = {72: 27, 94: 51, 102: 60}
        for i in range(1, 105):
            index = reused[i] if i in reused else next(indices)
            p = 0x14a44 + (i-1)*24
            rows = string(p, 0x15518, 0x170c0).split(b'\n')
            check(len(rows) == 2, f"Watcher row count at link {i}")
            for raw, line in zip(rows, gameweb.STORIES[index].split('\n')):
                self.check_line(raw, line, 'Watcher', i)
        check(restored[0x10cb0:0x15518] == old[0x10cb0:0x15518], "Watcher link areas changed")

        # Use the title insertion commands themselves to fetch the topic
        # or bookmark for each possible ID. Check the combined message.
        original.seek(382*2048 + 0x4dc7e0 - 0x1d7f00)
        before = original.read(400)
        table = bytearray(self.cpu.mem_read(0x4dc7e0, 400))
        saved = bytes(self.cpu.mem_read(0x616448, 4))
        self.cpu.mem_write(0x616448, struct.pack('<I', STATE))
        try:
            for topic, count in ((False, 31), (True, 320)):
                p, q = (0x29d7c, 0x29d85) if topic else (0x29d3a, 0x29d3f)
                for i in range(1, count+1):
                    self.cpu.mem_write(STATE+0x28, struct.pack('<H', i))
                    self.run(0x242bd0 if topic else 0x242c10, stop_before=0x30eac0)
                    ptr = self.cpu.reg_read(reg.UC_MIPS_REG_A0)
                    name = bytes(self.cpu.mem_read(ptr, 48)).split(b'\0')[0]
                    if topic:
                        label = topics.LABELS[ptr]
                    else:
                        label = gameweb.SITES[i-1]
                        check(0x607c58 <= ptr < 0x607eb0 and name == wide(label), f"Bookmark {i}")
                        table[i*12+8:i*12+12] = before[i*12+8:i*12+12]
                    raw = new[p:q-3] + name + new[q:q+(16 if topic else 22)]
                    self.check_title(raw, wide(('+  '+label+' (topic)') if topic
                                               else ('['+label+'] new site!')))
        finally:
            self.cpu.mem_write(0x616448, saved)
        check(table == before, "Changed bookmark IDs, links or sentinels")

    def check_web(self, original, preview):
        # Read page boundaries from the disc's directories, including the
        # three-strip bookmark wallpaper and the already-English shoe shop.
        entries = {}
        for start, end in ((0x199008, 0x19a748), (0x19b360, 0x1b2468), (0x41d4c0, 0x422870)):
            original.seek(382*2048 + start)
            for value, n, _ in struct.iter_unpack('<IHH', original.read(end-start)):
                if 0x0500315a <= value <= 0x05003fef:
                    sector = value & 0xffffff
                    check(entries.setdefault(sector, n) == n, "Inconsistent website size")
        check(len(entries) == 130 and entries.keys() == webart.PAGES.keys() | {12814},
              "Wrong website list")
        digest = hashlib.sha256()
        for s, n in sorted(entries.items()):
            for f in (original, preview):
                f.seek(3062593536 + 2048*s)
            old, new = (f.read(n*2048) for f in (original, preview))
            if s in (12723, 12814):
                check(old == new, f"English page or wallpaper changed at {s}")
                continue
            check(new != old and story.checksum(new[:-4]) == new[-4:], f"Bad website {s}")
            check(old[:1172] == new[:1172], f"Changed palette or sprites at {s}")
            pictures = []
            starts = list(range(1172, 1232, 12))
            offsets = [struct.unpack_from('<I', new, p)[0] for p in starts]
            check(offsets[0] == 1232 and all(p % 16 == 0 for p in offsets), f"Alignment at {s}")
            for j, p in enumerate(starts):
                check(new[p+4:p+12] == old[p+4:p+12] == struct.pack('<4H', 1, 1, 128, 320),
                      f"Wrong web strip metadata at {s}/{j}")
                source, = struct.unpack_from('<I', old, p)
                self.cpu.mem_write(INPUT, old[source:-4])
                check(self.run(0x1e93d0, A0=INPUT, A1=SCRIPT) == 40960,
                      f"Bad original strip {s}/{j}")
                consumed = self.cpu.reg_read(reg.UC_MIPS_REG_A0)-INPUT
                check(consumed == webart.PAGES[s][1][j], f"Incorrect original length at {s}/{j}")
                original_tile = self.cpu.mem_read(SCRIPT, 40960)
                end = offsets[j+1] if j < 4 else source+consumed
                check(1232 <= offsets[j] < end < len(new)-3, f"Overlapping web strips at {s}/{j}")
                raw = new[offsets[j]:end]
                tile = atp.decode(struct.pack('<4sI', b'ATP\0', 40960) + raw, 40960)
                self.cpu.mem_write(INPUT, raw)
                self.cpu.mem_write(SCRIPT+40960, b'\x5a'*16)
                length = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
                check(length == 40960 and self.cpu.mem_read(SCRIPT, length+16) == tile+b'\x5a'*16
                      and self.cpu.reg_read(reg.UC_MIPS_REG_A0) <= INPUT+len(raw),
                      f"The game failed to unpack web strip {s}/{j}")
                if j == 4:
                    check(new[end:-4] == old[end:-4], f"Changed bytes after website {s}")
                    check(all(tile[k+64:k+128] == original_tile[k+64:k+128]
                              for k in range(0, 40960, 128)), f"Changed hidden web column at {s}")
                pictures.append(tile)
            for k in range(0, 40960, 128):
                digest.update(b''.join(tile[k:k+128] for tile in pictures)[:576])
        check(digest.hexdigest() == '7e33fe16b97e59905949576fab85c54ede65a82cc10945876366e2bedc52e452',
              "The English website lettering changed")

    def check_school(self, original):
        self.check_exhibits()
        self.check_classroom()
        self.check_inventory(original)
        # Verify that the name and number commands, jumps, conditionals and
        # option IDs in the embedded script are identical to the original.
        self.run(0x25730c, stop_before=0x30eac0)
        prompt = self.cpu.reg_read(reg.UC_MIPS_REG_A0)
        check(prompt == 0x4267c0, "Topic prompt address changed")
        raw = bytes(self.cpu.mem_read(prompt, 24))
        check(raw[22:] == b'\0\0', "Unterminated topic prompt")
        self.check_line(raw[:22], ": (What should I say?)", 'topic', prompt)
        base, end = 0x4c3fb8, 0x4c8040
        # The Smart Ball selector is stored separately. Check the intervening
        # commands and the terminators along with the whole school script.
        def read(start, stop):
            original.seek(382*2048 + start - 0x1d7f00)
            return original.read(stop-start), bytearray(self.cpu.mem_read(start, stop-start))

        before, after = read(base, end)
        ball = 0x4d33f8
        old_ball, new_ball = read(ball, 0x4d3518)
        slots = {**school.LINES, **school.OPTIONS, **{a: (14, None) for a in school.PLACES},
                 **school.EXTRA_LINES, **school.EXTRA_OPTIONS}
        for address, (size, text) in slots.items():
            src, dst, origin = ((old_ball, new_ball, ball) if address >= ball
                                else (before, after, base))
            start = address-origin
            raw = bytes(dst[start:start+size])
            check(self.run(0x256618, A0=address) == size, f"Wrong length at {address:x}")
            if address in school.EXTRA_OPTIONS:
                check(not dst[start+size], "Unterminated resident option")
            elif address in school.LINES or address in school.EXTRA_LINES:
                self.check_line(raw, text, 'school', address)
            elif text:
                check(raw.decode('cp932').rstrip('　') == story.lettering(text).decode('cp932'),
                      f"Wrong menu text at {address:x}")
            else:
                check(raw == b'\x81\x78' + b'\x81\x40'*6, "Invalid meeting point")
            dst[start:start+size] = src[start:start+size]
        # The planner puts a map label between two parts of the player's
        # thought. Test each assembled line, including the return before it.
        for address in (0x4c5279, 0x4c5532, 0x4c561b, 0x4c57fc):
            first = bytes(self.cpu.mem_read(address, 12))
            last = bytes(self.cpu.mem_read(address+17, 12))
            for i, name in enumerate(places.MAP):
                self.check_line(first+wide(name)+last, ": (Okay!\n"+name+", here I come!)",
                                'planner', i)
        first = bytes(self.cpu.mem_read(0x4c5f52, 2))
        last = bytes(self.cpu.mem_read(0x4c5f59, 18))
        for i, name in enumerate((*lexicon.FAMILY[:8], *lexicon.GIVEN[:8], *lexicon.NICKNAMES)):
            self.check_line(first+lexicon.line(name)+last,
                            ": (I'll wait for "+name+".)", 'lockers', i)
        # Restore only the quote pairs. The command, number, conditions,
        # NUL and all nine selection IDs must still match the retail disc.
        for i in range(8):
            p = 0x4c5d97+25*i-base
            check(after[p:p+2] == after[p+7:p+9] == b'\xce\x02',
                  f"Classroom menu markers at {i}")
            after[p:p+2] = before[p:p+2]
            after[p+7:p+9] = before[p+7:p+9]
        check(after == before and new_ball == old_ball, "Embedded script control bytes changed")
        self.check_resident_choices(original)
        for address, branch, labels, targets in (
                (0x4c4983, 0x24, ['Attend', 'Quit'], [0x35, 0x4c]),
                (0x4c4a31, 0x3a, ['Use item', "Don't use"], [0x4b, 0x5a])):
            self.cpu.mem_write(SCRIPT, bytes(self.cpu.mem_read(address, 128)))
            self.choices(0, branch, labels, targets)

    def check_resident_choices(self, original):
        """Exercise every visibility mask and every target in the nine extra menus."""
        cpu = self.cpu
        saved = bytes(cpu.mem_read(0x616448, 4))
        menus = ((0x4c64e8, 0x4c6535, 3, 0), (0x4c65a2, 0x4c6637, 9, 0),
                 (0x4c7276, 0x4c7315, 5, 4), (0x4c7558, 0x4c762b, 7, 6),
                 (0x4c788e, 0x4c78db, 3, 2), (0x4c7a92, 0x4c7adf, 3, 2),
                 (0x4c7c9a, 0x4c7ce7, 3, 2), (0x4c7efb, 0x4c7f28, 3, 0),
                 (0x4d3481, 0x4d34d8, 3, 0))
        left = set(school.EXTRA_OPTIONS)
        try:
            cpu.mem_write(0x616448, struct.pack('<I', INPUT))
            for pc, branch, n, gated in menus:
                rows = sorted(a for a in left if pc < a < branch)
                left.difference_update(rows)
                check(len(rows) == n, f"Lost option in resident menu {pc:x}")
                for flags in range(1 << gated):
                    cpu.mem_write(INPUT+0x28, struct.pack('<I', flags << 1))
                    cpu.mem_write(STATE, struct.pack('<I', pc+1)+bytes(0x10c0))
                    self.run(0x252188, 0x252320, S2=STATE)
                    check(cpu.mem_read(STATE, 4) == struct.pack('<I', branch),
                          f"Wrong resume address in resident menu {pc:x}")
                    ids = bytes(i+1 if i >= gated or flags & (1 << i) else 0 for i in range(n))
                    check(cpu.mem_read(STATE+0x1058, n) == ids and
                          int.from_bytes(cpu.mem_read(STATE+0x10c2, 2), 'little') == n-ids.count(0),
                          f"Wrong option IDs in resident menu {pc:x} for flags {flags}")
                    for i, row in enumerate(rows):
                        label = bytes(cpu.mem_read(STATE+24+128*i, 128)).split(b'\0')[0]
                        check(label == (wide(school.EXTRA_OPTIONS[row][1]) if ids[i] else b''),
                              f"Wrong label at {row:x} for flags {flags}")
                table = branch + (7 if cpu.mem_read(branch, 1) == b'\x0e' else 0)
                check(cpu.mem_read(table, 5) == b'\x06\x1b\x21\x01\0', "Missing response table")
                original.seek(382*2048 + table + 5 - 0x1d7f00)
                for i in range(n):
                    target = table + 5 + i*4 + struct.unpack('<i', original.read(4))[0]
                    dest = self.run(0x25169c, 0x2558e4, A3=table+5, S2=STATE, S4=i, S5=0)
                    check(target == dest, f"Wrong destination for {pc:x} option {i+1}")
            check(not left, "Unchecked resident options")
        finally:
            cpu.mem_write(0x616448, saved)

    def check_classroom(self):
        """The school day can offer any subset of eight classmates and Leave."""
        cpu = self.cpu
        saved = {p: bytes(cpu.mem_read(p, size)) for p, size in
                 ((0x616448, 4), (0x93804d, 8), (0x2af374, 4), (0x2af480, 4))}
        names = ('Makihara', 'Kawai', 'Oda', 'Aizawa', 'Tachibana',
                 'Shinjo', 'Watarai', 'Izumi')
        try:
            for pc in (0x2af374, 0x2af480):
                cpu.mem_write(pc, struct.pack('<I', 0x24020001))
            cpu.ctl_remove_cache(0x2af36c, 0x2af5b8)
            cpu.mem_write(0x616448, struct.pack('<I', INPUT))
            cpu.mem_write(0x93804d, bytes(8))
            for mask in range(256):
                cpu.mem_write(INPUT+0x64, struct.pack('<I', mask))
                cpu.mem_write(STATE, struct.pack('<I', 0x4c5d84)+bytes(0x10c0))
                self.run(0x252188, 0x252320, S2=STATE)
                check(cpu.mem_read(STATE, 4) == struct.pack('<I', 0x4c5e60),
                      f"Classroom branch table for mask {mask}")
                ids = bytes(i+1 if mask & 1 << i else 0 for i in range(8)) + b'\x09'
                check(cpu.mem_read(STATE+0x1058, 9) == ids, f"Classmate IDs for mask {mask}")
                for i, number in enumerate(ids):
                    label = bytes(cpu.mem_read(STATE+24+128*i, 128)).split(b'\0')[0]
                    expected = names[i]+'-san' if i < 8 else 'Leave '
                    check(label == (wide(expected) if number else b''),
                          f"Classroom label {i} for mask {mask}")
        finally:
            for p, data in saved.items():
                cpu.mem_write(p, data)
            cpu.ctl_remove_cache(0x2af36c, 0x2af5b8)

    def check_exhibits(self):
        """Run both the festival's four-club list builder and its menu parser."""
        cpu = self.cpu
        saved = {a: bytes(cpu.mem_read(a, 4)) for a in (0x2af374, 0x2af480, 0xadfa64)}
        try:
            for pc in (0x2af374, 0x2af480):  # Scalar strcpy and strlen.
                cpu.mem_write(pc, struct.pack('<I', 0x24020001))
            cpu.ctl_remove_cache(0x2af36c, 0x2af5b8)
            cpu.mem_write(0xadfa64, struct.pack('<I', INPUT))
            cpu.mem_write(INPUT-1, b'\xa5'*99)
            self.run(0x246f98, stop_before=0x24708c)
            cpu.mem_write(STATE, struct.pack('<I', INPUT+1))
            self.run(0x252188, 0x252320, S2=STATE)
            for i, (number, label) in enumerate(((2, 'Science'), (4, 'Drama'),
                                                  (3, 'Broadcasting'), (6, 'Astronomy'))):
                shown = bytes(cpu.mem_read(STATE+24+128*i, 128)).split(b'\0')[0]
                check(shown == wide(label) and cpu.mem_read(STATE+0x1058+i, 1) == bytes([number]),
                      f"Wrong school festival exhibit at {i}")
            p, = struct.unpack('<I', cpu.mem_read(STATE, 4))
            check(INPUT < p <= INPUT+82 and cpu.mem_read(p, 8) == bytes.fromhex('1b210e0a21010004')
                  and cpu.mem_read(INPUT-1, 1) == cpu.mem_read(p+8, 1) == b'\xa5',
                  "Exhibit menu overrun")
        finally:
            for a, data in saved.items():
                cpu.mem_write(a, data)
            cpu.ctl_remove_cache(0x2af36c, 0x2af5b8)

    def check_locations(self, original=None):
        def string(address):
            p, = struct.unpack('<I', self.cpu.mem_read(address, 4))
            if p:
                check(0x603af0 <= p < 0x6049a0, f"Invalid place pointer at {address:x}")
                return bytes(self.cpu.mem_read(p, 80)).split(b'\0')[0]

        for i in range(46):
            raw = string(0x47ca40 + 4*i)
            if raw:
                text = places.INVITATIONS[i] if i < len(places.MAP) else places.SPECIAL[i]
                self.check_line(raw, text, 'invitation', i)
                loc = self.run(0x273d88, A0=i*16)
                check(self.cpu.mem_read(loc, len(raw)+1) == raw+b'\0',
                      f"Wrong invitation for place {i}")
                prefix = lexicon.line(': Free on ')+lexicon.line('September ')+wide('30')+lexicon.encode('?\nHow about ')
                self.check_line(prefix+raw+lexicon.encode('?'),
                                f": Free on September 30?\nHow about {text}?", 'offer', i)
        for table, labels in ((0x47caf8, places.MAP), (0x4a5038, places.REGIONS)):
            for i, label in enumerate(labels):
                check(string(table + 4*i) == wide(label), f"Invalid map label for {label}")

        for address, text in ((0x47cdc0, b'Shin-Moegino Station'), (0x47d2f8, b'Mikinohara Zoo'),
                              (0x47d300, b'Dog & Cat Land'), (0x47d378, b'Christmas Party'),
                              (0x47d8c4, b'Candy Shop'), (0x47d8c0, b'Outside Candy Shop'),
                              (0x47d8c8, b'Outside Candy Shop')):
            check(string(address) == text, f"Wrong scene caption at {address:x}")

        if original is not None:
            # Most of the 872 words are scene data. Follow only the 213
            # pointers to place names. Three of them use the map font.
            original.seek(382*2048 + 0x47caf8 - 0x1d7f00)
            maps = struct.unpack('<33I', original.read(33*4))
            original.seek(382*2048 + 0x47cb80 - 0x1d7f00)
            data = original.read(872*4)
            before = struct.unpack('<872I', data)
            after = self.cpu.mem_read(0x47cb80, len(data))
            slots = sorted({a for a in before if 0x603f40 <= a < 0x604960})
            check(len(slots) == len(places.CAPTIONS) == 167, 'Wrong caption count')
            expected = {a: label.encode('ascii') for a, label in zip(slots, places.CAPTIONS)}
            expected.update((a, wide(label)) for a, label in zip(maps, places.MAP))
            found = 0
            for i, pointer in enumerate(before):
                offset = 4*i
                if pointer in expected:
                    check(string(0x47cb80 + offset) == expected[pointer],
                          f'Wrong location name at scene table index {i}')
                    found += 1
                else:
                    check(after[offset:offset+4] == data[offset:offset+4],
                          f'Unexpected scene edit at index {i}')
            check(found == 213, 'Wrong number of scene labels')

        # Run the original event command through its destination lookup.
        # Test every possible map ID, including concerts and faraway dates
        # for which the meeting spot is different from the destination.
        saved = bytes(self.cpu.mem_read(0x616448, 4))
        try:
            self.cpu.mem_write(0x616448, struct.pack('<I', STATE))
            ids = list(range(9)) + [0, 10, 0] + list(range(12, 20)) + [11]*5 + [0] + [9]*5 + [3, 0]
            for i, j in enumerate(ids):
                self.cpu.mem_write(STATE+40, struct.pack('<I', 84+16*i))
                ptr = self.run(0x244fe0, stop_before=0x245004)
                check(0x603af0 <= ptr < 0x604910, f"Invalid meeting point {i}")
                raw = bytes(self.cpu.mem_read(ptr, 64)).split(b'\0')[0]
                prefix = lexicon.encode(": Let's meet on ")+lexicon.line('September ')+wide('30')+lexicon.encode('\nat ')
                self.check_line(prefix+raw+lexicon.encode('.\nSee you there!'),
                                f": Let's meet on September 30\nat {places.MEETING[j]}.\nSee you there!",
                                'meeting', i)
        finally:
            self.cpu.mem_write(0x616448, saved)

    def pointer(self):
        return int.from_bytes(self.cpu.mem_read(STATE, 4), 'little') - SCRIPT

    def check_topics(self):
        def z(addr, n):
            return bytes(self.cpu.mem_read(addr, n)).split(b'\0')[0]

        for i, label in enumerate(('Lit', 'Science', 'Arts', 'Sports', 'More', 'Done')):
            p, = struct.unpack('<I', self.cpu.mem_read(0x4f6c38 + 4*i, 4))
            check(z(p, 8) == label.encode('ascii'), f"Wrong category {i}")
        seen = set()
        for i in range(320):
            p, = struct.unpack('<I', self.cpu.mem_read(0x4f6c60 + 16*i, 4))
            label = topics.LABELS[p]
            seen.add(p)
            # Replicate how the game formats each selectable topic, adding
            # brackets to the packed label in a 48-byte slot.
            raw = z(0x6081a8, 8) + z(p, 44) + z(0x6081b0, 8)
            check(len(raw) < 48, f"Oversize packed topic {label}")
            self.cpu.mem_write(SCRIPT, raw + b'\0')
            self.cpu.mem_write(INPUT, b'\x55' * 50)
            n = self.run(0x2569a0, A0=SCRIPT, A1=INPUT+1)
            expected = b'\x81\x77' + wide(label) + b'\x81\x78'
            check(z(INPUT+1, 48) == expected and n == len(raw)
                  and self.cpu.mem_read(INPUT+49, 1) == b'\x55', f"Bad café topic {label}")
        check(len(seen) == 154, "Missing café labels")

    def check_columns(self):
        """Render the two and three column name grids into the game buffers."""
        cpu = self.cpu
        for i in range(8):
            forms = [s + suffix for s in (lexicon.FAMILY[i], lexicon.GIVEN[i])
                     for suffix in ('-san', '', '-chan')]
            for options in (forms + ['More'], list(lexicon.NICKNAMES[8*i:8*i+8]) + ['More']):
                for skip in range(-1, len(options)-1):
                    entries = [s for n, s in enumerate(options) if n != skip]
                    cols = (len(entries)+2)//3
                    width = 48 // cols
                    cpu.mem_write(0xae77d0, bytes(0xe30))
                    cpu.mem_write(0xae85e6, struct.pack('<HH', 4, 1))
                    rows = [b'', b'', b'']
                    for n, name in enumerate(entries):
                        col, row = divmod(n, 3)
                        x = col * width
                        check(len(name) < width and len(rows[row]) <= x,
                              f"Nickname overlap for {name}")
                        self.run(0x252648, 0x252650, A0=(x//2)<<16, A1=row, S7=cols)
                        buf = 0xae77d4 + 192*row
                        ptr, = struct.unpack('<I', cpu.mem_read(0xae8554, 4))
                        check(ptr == buf+x, f"Wrong position for {name}")
                        cpu.mem_write(SCRIPT, wide(name) + b'\0\x55')
                        self.run(0x252658, 0x30eac0, A0=SCRIPT-24, S7=cols)
                        cpu.mem_write(0xae8558, struct.pack('<I', SCRIPT))
                        self.run(0x30e6c0, 0x30e92c)
                        rows[row] = rows[row].ljust(x, b' ') + name.encode('ascii')
                        check(cpu.mem_read(buf, len(rows[row])+1) == rows[row]+b'\0'
                              and cpu.mem_read(SCRIPT+2*len(name), 2) == b'\0\x55',
                              f"Missing or clipped nickname {name}")
        for cols in (1, 2, 3):
            # Keep Japanese and icons intact. A single column passes its
            # two-byte cells unchanged to the normal dialogue printer.
            raw = '夏'.encode('cp932') + wide('ABC') + b'\xf0\x43\0'
            cpu.mem_write(SCRIPT, raw)
            self.run(0x252658, 0x30eac0, A0=SCRIPT-24, S7=cols)
            expected = raw if cols == 1 else raw[:2]+b'\xceA\xceB\xceC'+raw[-3:]
            check(cpu.mem_read(SCRIPT, len(raw)) == expected, "Incorrect menu cells")
            check(self.print_lines(expected[:-1])[0] == raw[:2]+b'ABC'+raw[-3:-1],
                  "Mixed menu text")
        for label in ('Off they go...', 'Watch your ears!', 'Simply beautiful',
                      'Makihara-san', 'Kawai-san', 'Leave'):
            raw = wide(label)
            cpu.mem_write(SCRIPT, raw+b'\0\x55')
            self.run(0x252658, 0x30eac0, A0=SCRIPT-24, S7=1)
            check(bytes(cpu.mem_read(SCRIPT, len(raw)+2)) == raw+b'\0\x55'
                  and self.print_lines(raw) == [label.encode(), b'', b''],
                  f"Single-column menu {label}")
        for x, width, item, grid in ((28, 192, 81, True), (28, 288, 86, True),
                                     (28, 576, 82, False), (28, 288, 80, False),
                                     (29, 192, 81, False), (28, 288, 90, False)):
            cpu.mem_write(0x907068, struct.pack('<HHHHB', x, 160, width, 16, item))
            self.run(0x20a340, stop_before=None if grid else 0x20a348)
            check(cpu.reg_read(reg.UC_MIPS_REG_SP) == 0x1f00000 - (0 if grid else 384),
                  "Cursor draw changed stack")

    def print_lines(self, raw, *, alternate=False):
        # Supply a fresh text box and let the PS2 printer fill its three
        # buffers in fast-forward mode. This checks glyphs, not pixel width.
        cpu = self.cpu
        cpu.mem_write(0xae77d0, bytes(0xe30))
        cpu.mem_write(0xae8554, struct.pack('<II', 0xae77d4, INPUT))
        cpu.mem_write(0xae85e6, struct.pack('<HH', 4, 1))
        if alternate:
            cpu.mem_write(0xae85dd, b'\x01')
        cpu.mem_write(INPUT, raw + bytes(6))
        self.run(0x30e6c0, 0x30e92c)
        lines = []
        for i in range(3):
            buf = bytes(cpu.mem_read(0xae77d4 + 192*i, 192))
            if i and buf.startswith(b'}'):
                buf = buf[2:]  # Original two-byte indentation command.
            lines.append(buf.split(b'\0')[0].rstrip(b' '))
        return lines

    def check_speakers(self):
        # Simulate a known character. Stop before the original formatting
        # call so the selected name pointer can be checked directly.
        names = ('Yukiko', 'Rika', 'Mari', 'Chitose', 'Emi', 'Serika',
                 'Kazumi', 'Hotaru', 'Masaki', 'Takuo')
        for i, name in enumerate(names, 1):
            self.cpu.mem_write(0x939bf0 + i*0x2e0, struct.pack('<Q', 1 << 41))
            for mark in (b'\x81\x75', b'\xad '):
                self.cpu.mem_write(STATE, struct.pack('<I', SCRIPT))
                self.cpu.mem_write(SCRIPT, b'\x7d\x04' + mark)
                self.run(0x256aa0, 0x256bbc, A0=0x48+i, S2=STATE)
                ptr = self.cpu.reg_read(reg.UC_MIPS_REG_S0)
                if mark == b'\xad ':
                    raw = bytes(self.cpu.mem_read(ptr, 16)).split(b'\0')[0]
                    check(self.print_lines(raw+mark)[0] == (name+':').encode(),
                          f"Wrong label or extra space before the colon for {name}")
                else:
                    check(ptr == 0x602df0 - i*8, f"Japanese speaker {i} changed")
        japanese = 'こんにちは、牧原さん。'.encode('cp932')
        check(self.print_lines(japanese)[0] == japanese, "Japanese printing changed")
        for i in range(1, 11):
            self.cpu.mem_write(0x939bf0 + i*0x2e0, bytes(8))
            for mode in (0, 31):
                self.cpu.mem_write(0x425560, bytes([mode]))
                for mark in (b'\x81\x75', dialogue.COLON):
                    self.cpu.mem_write(STATE, struct.pack('<I', SCRIPT))
                    self.cpu.mem_write(SCRIPT, b'\x7d\x04'+mark)
                    self.run(0x256aa0, stop_before=0x256bbc, A0=0x48+i, S2=STATE)
                    ptr = self.cpu.reg_read(reg.UC_MIPS_REG_S0)
                    if not mode:
                        check(ptr == 0x6031e0, "Unknown speaker was revealed")
                    elif mark == dialogue.COLON:
                        raw = bytes(self.cpu.mem_read(ptr, 8)).split(b'\0')[0]
                        self.check_line(raw, 'Girl' if i <= 8 else 'Boy', 'student', i)
                    else:
                        check(ptr == (0x6031f8 if i <= 8 else 0x6031f0),
                              "Japanese student label changed")
        self.cpu.mem_write(0x425560, b'\0')

    def check_optional_name(self):
        # Reproduce a greeting with an omitted player name. Let the PS2
        # remove the stranded punctuation while preserving the line break.
        cpu = self.cpu
        for suffix in (dialogue.encode(',\n'), dialogue.encode('.\n'), b'\x81\x41\r'):
            self.run(0x2575a0)
            cpu.mem_write(SCRIPT, dialogue.encode('Oh!') + b'\0')
            self.run(0x257688, A0=1, A1=SCRIPT, A2=0, A3=0)
            cpu.mem_write(INPUT, b'Ito\0')
            cpu.mem_write(SCRIPT, suffix + b'\x70\0')
            ptr = self.run(0x257688, A0=1, A1=INPUT, A2=1, A3=SCRIPT)
            check(cpu.mem_read(ptr, 1) == b'\0', "Expected a silent name")
            ptr = self.run(0x257688, A0=1, A1=SCRIPT, A2=0, A3=0)
            check(cpu.mem_read(ptr, 2) == b'\r\0', "Stray punctuation after silent name")
            self.run(0x2575a0)
            ptr = self.run(0x257688, A0=1, A1=SCRIPT, A2=0, A3=0)
            check(cpu.mem_read(ptr, len(suffix)) == suffix, "Ordinary punctuation lost")
        # A name can also be the whole greeting. The colon by itself
        # mustn't cause the silent-name filter to drop the only word.
        self.run(0x2575a0)
        cpu.mem_write(SCRIPT, dialogue.COLON + b'\0')
        self.run(0x257688, A0=1, A1=SCRIPT, A2=0, A3=0)
        name = wide('Ito') + lexicon.line('-kun') + b'\0'
        cpu.mem_write(INPUT, name)
        cpu.mem_write(SCRIPT, lexicon.line('.') + b'\x10\x0e\0')
        ptr = self.run(0x257688, A0=1, A1=INPUT, A2=1, A3=SCRIPT)
        check(cpu.mem_read(ptr, len(name)) == name, "Name-only greeting lost")

        for final in (b'\xce!', dialogue.encode('!'), lexicon.line('...')+b'\xce\x02',
                      dialogue.encode('...'), b'\x81\x49'):
            self.run(0x2575a0)
            cpu.mem_write(SCRIPT, dialogue.COLON+b'\0')
            self.run(0x257688, A0=1, A1=SCRIPT, A2=0, A3=0)
            cpu.mem_write(INPUT, name)
            cpu.mem_write(SCRIPT, final+b'\x10\x0e\0')
            ptr = self.run(0x257688, A0=1, A1=INPUT, A2=1, A3=SCRIPT)
            check(cpu.mem_read(ptr, len(name)) == name, 'Name-only call lost')
            end = self.run(0x257688, A0=1, A1=SCRIPT, A2=0, A3=0)
            check(cpu.mem_read(end, len(final)+1) == final+b'\0', 'Name-only punctuation lost')

        # Check unaligned and aligned destinations and both punctuation
        # paths, including cases where the name was the whole first token.
        for i, prefix in enumerate(lexicon.STARTS, 1):
            raw = bytes([0xdf, i])
            for before in ('', 'X, ', 'Ka, ', 'Hi! '):
                first = prefix[0].lower() if before.endswith(', ') else prefix[0].upper()
                data = (lexicon.encode(before) if before else b'') + raw
                self.check_line(data, before+first+prefix[1:], 'initial', i)
            # The second and third lines begin with an indent. A comma
            # can precede or follow it, or disappear with a silent name.
            for pad in ('', 'Well.\n'):
                for start, expected, present in (
                    ('Yeah.\n', 'Yeah.\n', False),
                    ('Yeah.\nIto-kun, ', 'Yeah.\nIto-kun, ', True),
                    ('Yeah. Ito-kun, \n', 'Yeah. Ito-kun,\n', True),
                ):
                    initial = prefix[0].lower() if present else prefix[0].upper()
                    self.check_line(lexicon.encode(pad+start)+raw, pad+expected+initial+prefix[1:],
                                    'indented initial', i)
        for code in (0x3b, 0x7f, 0xff):
            raw = bytes((0xdf, code))
            check(self.print_lines(raw)[0] == raw, "Unexpected reply code accepted")

    def check_names(self):
        cpu = self.cpu
        saved = {p: bytes(cpu.mem_read(p, n)) for p, n in
                 ((0x876a2f, 18), (0x612ad7, 42), (0x93804d, 10))}
        # Exercise both name hooks with every family, given and nickname
        # form. The boys have no nicknames or suffix on the family name.
        for i in range(10):
            for flags in range(24 if i < 8 else 16):
                cpu.mem_write(0x93804d+i, bytes([flags]))
                if flags >= 16:
                    name = lexicon.NICKNAMES[8*i+flags-16]
                else:
                    name = (lexicon.GIVEN if flags & 8 else lexicon.FAMILY)[i]
                    if i < 8 or flags & 8:
                        name += lexicon.SUFFIX[flags % 8]
                command = bytes([11, 27, 33, 61+i, 0])
                for suffix in (lexicon.line('!'), b'\x81\x46'):
                    cpu.mem_write(SCRIPT, command + suffix + b'\0')
                    cpu.mem_write(STATE, struct.pack('<I', SCRIPT+1))
                    for addr, length in ((0x876a30, 16), (0x612ad8, 40)):
                        cpu.mem_write(addr-1, b'\x55' * (length+2))
                    p = self.run(0x256e48, 0x256e64, A0=61+i, S2=STATE)
                    if suffix == b'\x81\x46':
                        check(p == 0x612ad8 and cpu.mem_read(p, 2*len(name)+1) == wide(name)+b'\0',
                              f"Bad name in confirmation for {name}")
                    else:
                        encoded = bytes(cpu.mem_read(p, 16)).split(b'\0')[0]
                        check(p == 0x876a30, f"Wrong scratch address for {name}")
                        self.check_line(encoded+suffix, name+'!', 'name', flags)
                        # The friend giving advice about a rumor uses a
                        # variable plus 60, instead of a constant index.
                        expression = bytes.fromhex('0b 1b 21 02 01 21 3c 00')
                        cpu.mem_write(SCRIPT, expression + suffix + b'\0')
                        p = self.run(0x256e48, 0x256e64, A0=61+i, S2=STATE)
                        check(p == 0x876a30 and cpu.mem_read(p, len(encoded)+1) == encoded+b'\0',
                              f"Bad calculated name for {name}")
                        # A spoken name may end a line or be followed by
                        # a question icon. Use both real script patterns.
                        for prefix, following in ((b'\xce\x03\r', b'\r'+suffix),
                                                  (dialogue.COLON, b'\xf0\x40\x10\x0e'),
                                                  (b'\xce\x02', b'\xf0\x40\r'+suffix)):
                            cpu.mem_write(SCRIPT-len(prefix)-1,
                                          prefix + command + following + b'\0')
                            cpu.mem_write(STATE, struct.pack('<I', SCRIPT))
                            p = self.run(0x256e48, 0x256e64, A0=61+i, S2=STATE)
                            check(p == 0x876a30 and cpu.mem_read(p, len(encoded)+1) == encoded+b'\0',
                                  f"Name before a break or icon for {name}")
                        cpu.mem_write(STATE, struct.pack('<I', SCRIPT+1))
                        cpu.mem_write(SCRIPT, command + suffix + b'\0')
                        # An unaligned output selects the game's scalar
                        # strlen path, avoiding PS2-only vector instructions.
                        n = self.run(0x2569a0, A0=SCRIPT, A1=INPUT+1)
                        raw = bytes(cpu.mem_read(INPUT+1, 80)).split(b'\0')[0]
                        check(raw == wide(name+'!') and n == len(command+suffix),
                              f"Bad menu name for {name}")
                        if i < 8:
                            # Read the actual classroom option, including
                            # both silent markers around the name command.
                            address = 0x4c5d97+25*i
                            cpu.mem_write(INPUT, b'\x55'*66)
                            size = self.run(0x2569a0, A0=address, A1=INPUT+1)
                            label = bytes(cpu.mem_read(INPUT+1, 64)).split(b'\0')[0]
                            check(size == 9 and label == wide(name)
                                  and cpu.mem_read(INPUT+65, 1) == b'\x55',
                                  f"Incorrect classroom name {i}/{flags}")
                            reply = command + b'\xce\x1f' + lexicon.line('And you?')
                            cpu.mem_write(SCRIPT, reply + b'\0')
                            n = self.run(0x2569a0, A0=SCRIPT, A1=INPUT+1)
                            raw = bytes(cpu.mem_read(INPUT+1, 80)).split(b'\0')[0]
                            check(n == len(reply) and raw == wide('And you?'),
                                  f"Bad direct address for {name}")
                    for addr in (0x876a2f, 0x876a40, 0x612ad7, 0x612b00):
                        check(cpu.mem_read(addr, 1) == b'\x55', f"Name overrun for {name}")
            cpu.mem_write(0x93804d+i, b'\0')
        # A Japanese phrase on the next line, or a Japanese speaker
        # marker before an icon, must still reach the game's lookup.
        for following in (b'\r\x81\x42', b'\xf0\x40\x10\x0e'):
            cpu.mem_write(SCRIPT-2, b'\x81\x75\x0b\x1b\x21\x3d\x00' + following)
            cpu.mem_write(STATE, struct.pack('<I', SCRIPT+1))
            self.run(0x256e48, 0x256e20, A0=61, S2=STATE)
        for addr, raw in saved.items():
            cpu.mem_write(addr, raw)

    def check_phrases(self):
        # Address each token directly, including those the encoder can
        # represent just as cheaply as pairs of individual letters.
        bank = lexicon.dictionary()[0]
        pos = 0
        while pos < len(bank):
            if bank[pos]:
                text = bank[pos:bank.index(0, pos)].decode('ascii')
                token = (0xcf00+pos//2).to_bytes(2, 'big')
                check(0 not in token, "NUL in English token")
                self.check_line(token, text, 'word', pos)
                pos += len(text)+1
                pos += pos % 2
            else:
                pos += 2
        for char in range(32, 123):
            self.check_line(bytes([0xce, char]), chr(char), 'single', char)
            self.check_line(wide(chr(char)), chr(char), 'wide', char)
        mixed = wide('Ito') + lexicon.encode('-kun.') + 'こんにちは'.encode('cp932')
        check(self.print_lines(mixed)[0] == b'Ito-kun.' + 'こんにちは'.encode('cp932'),
              "Mixed Japanese and English printing")
        self.check_line(wide('Hilltop Park') + lexicon.encode('. See you there!'),
                        'Hilltop Park. See you there!', 'place', 0)
        original = '今日は体育祭'.encode('cp932') + b'\xf0\x43'
        self.check_title(original, original)

    def check_title(self, raw, expected):
        """Pass a pair at a time to the game's centered message buffer."""
        if (raw, expected) in self.checked_titles:
            return
        cpu = self.cpu
        # Use 64-bit register saves and the scalar strcat and strcpy
        # branches. The PS2's 128-bit registers are absent in Unicorn.
        changes = {0x2aef70: 0xffb00000, 0x2aef80: 0xffbf0010, 0x2af088: 0xdfbf0010,
                   0x2af08c: 0xdfb00000, 0x2aef78: 0x24020001, 0x2af374: 0x24020001}
        # 0x30f2b0 clears 192 bytes. Include both guards even for a
        # 31-character topic (62 data bytes plus the terminator).
        base, capacity = 0x90bfc8, 192
        check(len(raw) % 2 == 0 and len(raw) < capacity and len(expected) < capacity,
              "Centered message too long or misaligned")
        saved = {a: bytes(cpu.mem_read(a, 4)) for a in changes}
        saved[base-1] = bytes(cpu.mem_read(base-1, capacity+2))
        try:
            for a, inst in changes.items():
                cpu.mem_write(a, struct.pack('<I', inst))
            cpu.ctl_remove_cache(0x2aef6c, 0x2af47c)
            cpu.mem_write(base-1, b'\x55\0'+b'\x55'*capacity)
            for pos in range(0, len(raw), 2):
                addr = INPUT + pos % 3
                cpu.mem_write(addr, raw[pos:pos+2]+b'\x81\x48')
                self.run(0x30f2d8, A0=addr)
            check(cpu.mem_read(base-1, capacity+2) ==
                  b'\x55'+expected+b'\0'+b'\x55'*(capacity-len(expected)),
                  f"Incorrect centered text {expected!r}")
        finally:
            for a, data in saved.items():
                cpu.mem_write(a, data)
            cpu.ctl_remove_cache(0x2aef6c, 0x2af47c)
        self.checked_titles.add((raw, expected))

    def check_player_names(self, *, first_name_left=False):
        """Call the game's address routine with the same EVS order on both builds."""
        self.scalar_strings()
        cpu = self.cpu
        left, right = ('Ken', 'Ito') if first_name_left else ('Ito', 'Ken')
        for addr, value in ((0x9322b8, left), (0x9322bf, right), (0x9322c6, 'K')):
            cpu.mem_write(addr, wide(value)+b'\0')
        surname, given, nick = wide('Ito'), wide('Ken'), wide('K')
        kun, san = lexicon.line('-kun'), lexicon.line('-san')
        silent = '………'.encode('cp932')
        # Some characters switch to the nickname before the final stage.
        forms = (
            (silent, surname+kun, surname+kun, nick, nick),
            (silent, given+kun, nick, nick, nick),
            (silent, surname+kun, surname+kun, nick, nick),
            (surname, surname, surname, nick, nick),
            (surname+san, surname+san, surname+san, given+san, nick),
            (surname, surname, surname, nick, nick),
            (silent, given+kun, given+kun, nick, nick),
            (silent, surname+kun, surname+kun, given+kun, nick),
        )
        levels = ((0, 0), (20, 20), (20, 90), (90, 90), (190, 190))
        for index, row in enumerate(forms):
            offset = 0x2e0*index
            for stage, (friendship, affection) in enumerate(levels):
                cpu.mem_write(0x939de4+offset, struct.pack('<II', friendship, affection))
                cpu.mem_write(0x939ed4+offset, bytes([64 if stage == 0 else 0]))
                ptr = self.run(0x256ee0, A0=0, A1=index+1)
                expected = row[stage]+b'\0'
                check(cpu.mem_read(ptr, len(expected)) == expected,
                      f"Wrong form of address for character {index+1}, stage {stage}")

    def check_diaries(self, original, preview, *, first_name_left=False):
        """Run the disc's page reader and line counter on each English entry.

        Use a separate CPU for this overlay. Its working state, player names
        and simulated relationship are specific to the Extras menu.
        """
        for disc in (original, preview):
            disc.seek(story.DATA5 + 700*2048)
        old = original.read(324*2048)
        new = preview.read(len(old))
        check(story.checksum(new[:-4]) == new[-4:], "Bad diary checksum")
        # Emi's header shares one of its textures with the scrolling
        # seasonal background. Its 64-by-64 swatch must not change.
        tiles = [menu.unpack(d[0xf8d0+0x40e0:0xf8d0+0x48e2]) for d in (old, new)]
        check(all(a[64:] == b[64:] for a, b in zip(tiles[0][:64], tiles[1][:64])),
              "Changed the backdrop on diary pages")
        cpu = self.cpu
        cpu.mem_write(0x100000, new)
        # As in check_title, keep the scalar string routines in Unicorn.
        for addr, instruction in (
                (0x2aef70, 0xffb00000), (0x2aef80, 0xffbf0010),
                (0x2af088, 0xdfbf0010), (0x2af08c, 0xdfb00000),
                (0x2aef78, 0x24020001), (0x2af374, 0x24020001),
                (0x2af480, 0x24020001)):
            cpu.mem_write(addr, struct.pack('<I', instruction))
        cpu.mem_write(0x616448, struct.pack('<I', STATE+0x3000))
        # First-contact forms. The chosen player names and alias come
        # from save data. The two special Mari mentions use her own name.
        forms = ('Ito-kun', 'Ken-kun', 'Ito-kun', 'Ito',
                 'Ito-san', 'Ito', 'Ken-kun', 'Ito-kun')
        left, right = ('Ken', 'Ito') if first_name_left else ('Ito', 'Ken')
        for addr, value in ((0x9322b8, left), (0x9322bf, right),
                            (0x9322c6, 'K')):
            cpu.mem_write(addr, wide(value)+b'\0')
        cpu.mem_write(0x938049, b'\x01\x02')
        # The picker saves its brackets. Test the translated maximum and
        # both 20-byte handles from a Japanese save, read from the disc.
        size, limit = story.directory(original)[642]
        mail = atp.decode(story.read_block(original, 642, size), limit)
        handles = [(wide('Moonbeam'), 'Moonbeam'), (b'\x81w'+wide('NyanToro')+b'\x81x', '『NyanToro』')]
        for start in (797, 820):
            raw = mail[start:start+20]
            handles.append((raw, raw.decode('cp932')))
        labels, targets, count = {}, {}, 0
        for n, (who, base, size) in enumerate(monologues.BOOKS):
            directory = 0x1efb0+12*n
            check(old[directory:directory+12] == new[directory:directory+12],
                  f"Changed diary directory for {who}")
            start = struct.unpack_from('<I', new, directory+4)[0] - 0x100000
            before = monologues.table(old, base, size)
            after = monologues.table(new, base, size)
            limit = before[-1][1]
            check(before[-1] == after[-1] and old[limit:limit+14] == new[limit:limit+14]
                  and [i for i, _ in before] == [i for i, _ in after],
                  f"Changed diary IDs or exit for {who}")
            for pos in range(start, start+12*before[-2][0], 12):
                check(old[pos:pos+8] == new[pos:pos+8], f"Changed heading ID for {who}")
                src, dst = (struct.unpack_from('<I', block, pos+8)[0] - 0x100000
                            for block in (old, new))
                labels[src] = old[src:old.index(0, src)]
                targets[pos] = (src, dst)
            original_pages = {i: old[a:b] for (i, a), (_, b) in zip(before, before[1:])}
            english = monologues.load(monologues.ROOT/(who+'.csv'), 'id', original_pages)
            cpu.mem_write(0x426600, bytes([n+1, 0]))
            for (i, a), (_, b) in zip(after, after[1:]):
                key = f"{who}/{i}"
                # The last entry can have padding before the fixed exit.
                # Locate the jump by its destination, not its position
                # relative to the next page or a zero inside a name.
                last = len(new[a:b].rstrip(b'\0'))+a
                exits = [end for end in range(last+1, min(last+4, b)+1)
                         if new[end-7:end-5] == b'\x02\x22'
                         and end-6+int.from_bytes(new[end-5:end-1], 'little') == limit+14]
                check(len(exits) == 1 and (b == limit or exits[0] == b),
                      f"Wrong page exit for {key}")
                lines = monologues.wrap(english[i])
                expected = '\r'.join(lines)
                pattern = ('Dance Dance Revolution' if n == 3 and i in (43, 45)
                           else 'Dance Dance Ravolution')
                for tag, value in (
                        ('{name}', forms[n]), ('{name:hide}', ''),
                        ('{mail:hide}', ''), ('{mari}', 'Oda-san'), ('{family}', left),
                        ('{given}', right), ('{dance}', pattern)):
                    expected = expected.replace(tag, value)
                for index in range(5):
                    expected = expected.replace(f'{{icon{index}}}', chr(0xe000+index))
                expected = expected.replace('{note}', '♪')
                for raw, name in (handles if '{mail}' in expected else handles[:1]):
                    cpu.mem_write(0x939c07, raw+b'\0')
                    shown = expected.replace('{mail}', name).encode('cp932')
                    check(max(map(len, shown.split(b'\r'))) <= 44, f"Wide row for {key}")
                    cpu.mem_write(STATE-1, b'\x55'+bytes(4096)+b'\x55')
                    cpu.mem_write(STATE+0x20b4, b'\xff'*4)
                    self.run(0x10174c, 0x1017fc, S0=0x100000+a, S1=STATE, S2=STATE+0x2000)
                    check(cpu.mem_read(STATE, len(shown)+1) == shown+b'\0',
                          f"Incorrect displayed text for {key}")
                    check(cpu.mem_read(STATE+0x20b4, 4) == struct.pack('<HH', 0, len(lines)),
                          f"Wrong line count for {key}")
                    check(cpu.mem_read(0x938049, 2) == b'\x01\x02'
                          and cpu.mem_read(STATE-1, 1) == cpu.mem_read(STATE+4096, 1) == b'\x55',
                          f"Changed suffix flags or buffer overrun for {key}")
                count += 1
        translated = monologues.load(monologues.ROOT/'titles.csv', 'offset', labels)
        for pos, (src, dst) in targets.items():
            check(monologues.LABELS <= dst < monologues.PROGRAM
                  and new[dst:new.index(0, dst)] == translated[src].encode('ascii'),
                  f"Incorrect diary title at {pos:x}")
        check((count, len(targets), len(labels)) == (1620, 1627, 311),
              "Wrong number of diary pages or titles")

    def check_line(self, raw, text, sector, start):
        # Substitute two test values for the command pair. Keep the actual
        # separator from the script and check it in the PS2 output buffer.
        if text == '/':
            check(self.print_lines(wide('5')+raw+wide('20'))[0] == b'5/20',
                  f"Spaced date at {sector}/{start}")
        expected = text.replace('…', '...').encode('ascii')
        if story.FULL_NAME in text:
            family = '林'.encode('cp932')
            given = '春'.encode('cp932')
            check(raw.count(story.FAMILY) == raw.count(story.GIVEN) == 1, "Missing player name")
            raw = raw.replace(story.FAMILY, family).replace(story.GIVEN, given)
            before, after = expected.split(story.FULL_NAME.encode())
            # Only the first two opening scripts use fixed two-letter
            # pairs. Later introductions support a single final letter.
            if sector in (1506, 13304):
                before += b' ' * (len(before.split(b'\n')[-1]) % 2)
            expected = before + family + b' ' + given + after
        lines = [line.rstrip(b' ') for line in expected.split(b'\n')]
        actual = self.print_lines(raw)
        check(actual == lines + [b''] * (3 - len(lines)), f"Printed text differs at {sector}/{start}")

    def dispatch_jump(self, offset):
        self.cpu.mem_write(STATE, struct.pack('<I', SCRIPT + offset + 1))
        self.run(0x2513b0, 0x255a30, FP=SCRIPT + offset, S2=STATE)
        return self.pointer()

    def choices(self, start, branch, labels, targets, *, table=None):
        # Run the game's menu parser up to the display call. The first and
        # second menus use different opcodes but share this parser.
        self.cpu.mem_write(STATE, struct.pack('<I', SCRIPT + start + 1))
        self.run(0x252188, 0x252320, S2=STATE)
        check(self.pointer() == branch, "Menu did not reach the choice branch")
        for index, (label, target) in enumerate(zip(labels, targets)):
            buf = self.cpu.mem_read(STATE + 0x18 + 128 * index, 128)
            text = bytes(buf).split(b'\0')[0].decode('cp932').rstrip('　')
            check(text == story.lettering(label).decode('cp932'), f"Choice {index} changed")
            # Supply the zero-based menu result after the variable lookup.
            base = (branch if table is None else table) + 5
            dest = self.run(0x25169c, 0x2558e4, A3=SCRIPT + base, S2=STATE, S4=index, S5=0)
            check(dest - SCRIPT == target, f"Choice {index} went to {dest - SCRIPT}")

    def walk_choices(self, sector, before, script, entries):
        # Find both choices from the original option numbers. The date
        # confirmation closes a calendar overlay before the branch table.
        items = dict(entries)
        menus = 0
        named = []
        for pos, label in entries:
            raw = story.TEXT.match(before, pos)
            if not raw[0].endswith(b'\x81\x78'):
                continue
            if not raw[0].startswith(b'\x81\x77'):
                cmd = b'\x0b\x1b\x21' + bytes((61 + story.WALKS.index(sector)//3, 0))
                check(before[pos-7:pos] == b'\x81\x77'+cmd and
                      script[pos-7:pos+2] == b'\xce\x02'+cmd+b'\xce\x1f',
                      f"Changed walk option name at {sector}/{pos}")
                named.append(chapters.Entry(pos-7, len(raw[0])+7, '', 'direct', label))
                continue
            if raw[0] == '『そのまま帰る』'.encode('cp932'):
                named.append(chapters.Entry(pos, len(raw[0]), '', 'choice', label))
                continue
            start = pos - 7
            if before[start] != 0x1c or before[pos-2:pos] != b'\1\0':
                continue
            check(before[raw.end():raw.end()+3] == b'\0\2\0', "Missing second choice")
            second = raw.end() + 3
            branch = start + struct.unpack_from('<I', before, start+1)[0]
            table = branch + (62 if before[branch:branch+3] == b'\x07\x64\x80' else 0)
            check(before[table:table+5] == b'\x06\x1b\x21\1\0', "Missing walk branch")
            targets = [pos + struct.unpack_from('<i', before, pos)[0]
                       for pos in (table+5, table+9)]
            self.choices(start, branch, [label, items[second]], targets, table=table)
            menus += 1
        index = story.WALKS.index(sector)
        expected = (4, 5, 5, 5, 5, 4, 6, 5)[index//3] - (index % 3 == 1)
        # One menu offers the phone number only if the player does not
        # already know it. Run the menu builder in both save states.
        check(menus == expected and self.chapter_choices(sector, before, script, named) == (2, 5),
              f"Walk menu count changed at {sector}")

    def nickname_list(self, script, start, branch, labels):
        """Run the list builder with every relationship value, once per unique list."""
        key = script[start+5:branch]
        if key in self.checked_lists:
            return
        self.checked_lists.add(key)
        cpu = self.cpu
        people = []
        for i in range(8):
            forms = [name+suffix for name in (lexicon.FAMILY[i], lexicon.GIVEN[i])
                     for suffix in ('-san', '', '-chan')]
            nicks = list(lexicon.NICKNAMES[8*i:8*i+8])
            if labels == list(map(wide, (forms if len(labels) == 7 else nicks) + ['More'])):
                people.append(i)
        check(len(people) == 1, "Unexpected nickname sequence")
        i, = people
        check(max(map(len, labels)) < 32, "Name would overwrite comparison buffer")
        # Select the game's scalar strcmp, strcpy and strlen paths even on
        # aligned buffers. Unicorn lacks the R5900 multimedia instructions.
        selectors = (0x2af22c, 0x2af374, 0x2af480)
        addresses = (*selectors, 0x616448, 0xadff10, 0xadfa64, 0x93804d+i)
        saved = {a: bytes(cpu.mem_read(a, 4)) for a in addresses}
        try:
            for pc in selectors:
                cpu.mem_write(pc, struct.pack('<I', 0x24020001))
            cpu.ctl_remove_cache(0x2af228, 0x2af5b8)
            for p, value in ((0x616448, STATE), (STATE+8, i+1),
                             (0xadff10, SCRIPT+start-8), (0xadfa64, INPUT)):
                cpu.mem_write(p, struct.pack('<I', value))
            options = []
            p = start+5
            for _ in labels:
                end = script.index(0, p+2)+1
                options.append(script[p:end])
                p = end
            check(p+1 == branch, "Nickname record length changed")
            for flags in range(24):
                if flags >= 16:
                    current = lexicon.NICKNAMES[8*i+flags-16]
                else:
                    base = lexicon.GIVEN if flags & 8 else lexicon.FAMILY
                    current = base[i] + lexicon.SUFFIX[flags % 8]
                visible = [(n, label) for n, label in enumerate(labels) if label != wide(current)]
                expected = (b'\x1c' + bytes(4) + b''.join(options[n] for n, _ in visible)
                            + bytes.fromhex('00 1b 21 0e 0a 21 01 00 04'))
                cpu.mem_write(0x93804d+i, bytes([flags]))
                cpu.mem_write(INPUT-1, b'\x55' * (len(expected)+2))
                self.run(0x249d58, stop_before=0x249f20)
                check(cpu.mem_read(INPUT-1, len(expected)+2) == b'\x55'+expected+b'\x55',
                      f"Wrong list when currently using {current}")
                state = STATE + 0x2000
                cpu.mem_write(state, struct.pack('<I', INPUT+1))
                self.run(0x252188, 0x252320, S2=state)
                for row, (n, label) in enumerate(visible):
                    buf = bytes(cpu.mem_read(state+0x18+128*row, 128)).split(b'\0')[0]
                    check(buf == label and cpu.mem_read(state+0x1058+row, 1) == bytes([n+1]),
                          f"Wrong displayed choice for {current}, row {row}")
        finally:
            for p, data in saved.items():
                cpu.mem_write(p, data)
            cpu.ctl_remove_cache(0x2af228, 0x2af5b8)

    def guest_list(self, script, start, branch, labels, white_day, shrine, ride=False):
        """Vary the guest flags, or the pair who came to the amusement park."""
        key = script[start-11:branch]
        if key in self.checked_lists:
            return
        cpu = self.cpu
        if shrine or ride:
            pc, end = (0x2456d8, 0x245894) if ride else (0x248ca8, 0x248e50)
            flags = [] if ride else [0x939ed5+i*0x2e0 for i in range(8)]
            tail = bytes.fromhex('1b 21 02 0a 21 01 01 20 01 00 00 00')
            cancel = None
        elif white_day:
            pc, end = 0x246ad8, 0x246c70
            flags = range(0x939aca, 0x939ad2)
            tail = bytes.fromhex('1b 21 2d 0a 21 01 00')
            cancel = 'No one'
        else:
            pc, end = 0x246358, 0x2464d4
            flags = [0x939ed5+i*0x2e0 for i in range(8)]
            tail = b''
            cancel = 'Go alone'
        if ride:
            check(labels == [wide('With '+name+'-san') for name in lexicon.FAMILY[:8]],
                  "Unexpected ride partners")
        elif shrine:
            check(labels == [wide(name+'-san') for name in lexicon.FAMILY[:8]],
                  "Unexpected shrine wish names")
        else:
            check(len(labels) == 9 and labels[-1] == wide(cancel), "Missing last guest option")
        parts = [(a, 1) for a in flags]
        parts += [(a, 4) for a in (0xadff10, 0xadfa64, 0x2af480)]
        if ride:
            parts.extend(((0x616448, 4), (STATE+12, 8)))
        saved = {a: bytes(cpu.mem_read(a, n)) for a, n in parts}
        try:
            cpu.mem_write(0xadff10, struct.pack('<I', SCRIPT+start-8))
            cpu.mem_write(0xadfa64, struct.pack('<I', INPUT))
            cpu.mem_write(0x2af480, struct.pack('<I', 0x24020001))  # scalar strlen
            cpu.ctl_remove_cache(0x2af480, 0x2af5b8)
            for mask in range(256):
                if ride:
                    guests = [i+1 for i in range(8) if mask >> i & 1]
                    if len(guests) != 2:
                        continue
                    cpu.mem_write(0x616448, struct.pack('<I', STATE))
                    cpu.mem_write(STATE+12, struct.pack('<II', *reversed(guests)))
                for i, p in enumerate(flags):
                    # A love wish needs both relationship bits. Vary the
                    # unavailable entries through the other combinations.
                    active = mask >> i & 1
                    value = (3 if active else mask % 3) if shrine else active
                    cpu.mem_write(p, bytes([value]))
                entries = [(i+1, s) for i, s in enumerate(labels) if i == 8 or mask >> i & 1]
                expected = (b'\x1c'+bytes(4) +
                            b''.join(bytes([n, 0])+label+b'\0' for n, label in entries)
                            + bytes.fromhex('00 1b 21 0e 0a 21 01 00') + tail + b'\x04')
                cpu.mem_write(INPUT-1, b'\x55'*322)
                self.run(pc, stop_before=end)
                check(cpu.mem_read(INPUT, len(expected)) == expected and
                      cpu.mem_read(INPUT-1, 1) == cpu.mem_read(INPUT+320, 1) == b'\x55',
                      f"Guest list changed at {pc:x} for mask {mask}")
                cpu.mem_write(STATE, struct.pack('<I', INPUT+1))
                self.run(0x252188, 0x252320, S2=STATE)
                for row, (n, label) in enumerate(entries):
                    buf = bytes(cpu.mem_read(STATE+0x18+128*row, 128)).split(b'\0')[0]
                    check(buf == label and cpu.mem_read(STATE+0x1058+row, 1) == bytes([n]),
                          f"Guest {n} displayed incorrectly at {pc:x} for mask {mask}")
        finally:
            for a, data in saved.items():
                cpu.mem_write(a, data)
            cpu.ctl_remove_cache(0x2af480, 0x2af5b8)
        self.checked_lists.add(key)

    def career_list(self, start, labels):
        """Only some of the 26 career options are copied to the live menu."""
        check(len(labels) == 26, "Missing career options")
        cpu = self.cpu
        clubs = [0x932327+8*i for i in range(10)]
        # Let the native eligibility check count ten points in each
        # selected hobby. The first two categories are flowers and fishing.
        hobbies = [0x93825e + i for i in (1, 13)]
        parts = [(p, 1) for p in clubs + hobbies]
        parts += [(p, 4) for p in (0xadff10, 0xadfa64, 0x2af480)]
        parts.append((0x22f3c0, 8))
        saved = {a: bytes(cpu.mem_read(a, n)) for a, n in parts}
        try:
            cpu.mem_write(0xadff10, struct.pack('<I', SCRIPT+start-8))
            cpu.mem_write(0xadfa64, struct.pack('<I', INPUT))
            cpu.mem_write(0x2af480, struct.pack('<I', 0x24020001))  # scalar strlen
            cpu.ctl_remove_cache(0x2af480, 0x2af5b8)
            # College, employment and refusal are unconditional. A club
            # option takes priority over a randomly selected hobby.
            cases = [(0, 0, 0, []), (0, 1, 0, [13]), (0, 3, 1, [14]),
                     (1023, 0, 0, list(range(3, 13)))]
            cases += [(1 << i, 3, 0, [i+3]) for i in range(10)]
            for mask, skills, draw, extra in cases:
                for value, fields, points in ((mask, clubs, 1), (skills, hobbies, 10)):
                    for i, p in enumerate(fields):
                        cpu.mem_write(p, bytes([(value >> i & 1) * points]))
                # Supply the random draw without executing the EE-only multiply.
                cpu.mem_write(0x22f3c0, struct.pack('<II', 0x03e00008, 0x24020000+draw))
                cpu.ctl_remove_cache(0x22f3c0, 0x22f420)
                ids = [1, 2, *extra, 26]
                expected = (b'\x1c'+bytes(4) +
                            b''.join(bytes([n, 0])+labels[n-1]+b'\0' for n in ids) +
                            bytes.fromhex('00 1b 21 0e 0a 21 01 00 04'))
                # The original longest club list uses 319 bytes.
                check(len(expected) <= 319, "Career list exceeds original scratch usage")
                cpu.mem_write(INPUT-1, b'\x55'*322)
                self.run(0x248520, stop_before=0x248804)
                check(cpu.mem_read(INPUT-1, len(expected)+2) == b'\x55'+expected+b'\x55',
                      f"Unexpected career list for {mask}/{skills}/{draw}")
                cpu.mem_write(STATE, struct.pack('<I', INPUT+1))
                self.run(0x252188, 0x252320, S2=STATE)
                for row, n in enumerate(ids):
                    buf = bytes(cpu.mem_read(STATE+0x18+128*row, 128)).split(b'\0')[0]
                    check(buf == labels[n-1] and cpu.mem_read(STATE+0x1058+row, 1) == bytes([n]),
                          f"Wrong career option {n}")
        finally:
            for p, data in saved.items():
                cpu.mem_write(p, data)
            cpu.ctl_remove_cache(0x2af480, 0x2af5b8)
            cpu.ctl_remove_cache(0x22f3c0, 0x22f420)

    def attraction_list(self, start, code, labels):
        """Let the six venue handlers build play menus, varying availability."""
        pc, end, count = {
            0x3a: (0x243ac0, 0x243c74, 3),  # shopping street
            0x3b: (0x243ca0, 0x243ef4, 5),  # department store
            0x3f: (0x243fb8, 0x244174, 3),  # electronics
            0x44: (0x244250, 0x244454, 3),  # pool
            0x4a: (0x2446b8, 0x244a90, 4 if len(labels) == 4 else 7),
            0x53: (0x244bd0, 0x244cf0, 2),  # arcade
        }[code]
        check(len(labels) == count, f"Unexpected attraction count at {start}")
        cpu = self.cpu
        # The results of the location, exhibition and schedule lookups
        # are inputs here. Run the actual filtering and copying code.
        queries = {0x3a: [0x274300], 0x3b: [0x230568], 0x3f: [0x274300],
                   0x44: [0x244220, 0x244238], 0x4a: [0x274838], 0x53: []}[code]
        fields = STATE+0x2000
        parts = [(p, 4) for p in (0xadff10, 0xadfa64, 0x616448, 0x2af480)]
        parts += [(q, 8) for q in queries]
        parts.append((fields, 0x90))
        saved = {p: bytes(cpu.mem_read(p, n)) for p, n in parts}

        def cases():
            if code in (0x3a, 0x3f):
                for locked in (0, 1):
                    for available in (0, 1):
                        flags = [not locked, True, available] if code == 0x3a else [
                            True, available, not locked]
                        yield locked, 0, available, [i+1 for i, v in enumerate(flags) if v]
            elif code == 0x3b:
                for show in (0, 3, 4, 5):
                    yield 0, 0, show, [1, 2] + {0: [], 3: [4], 4: [3], 5: [5]}[show]
            elif code == 0x44:
                for used in range(7):
                    yield 0, used, 0, [i+1 for i in range(3) if not used >> i & 1]
            elif code == 0x4a:
                for used in range(15):
                    rides = [i+1 for i, bit in enumerate((1, 2, 8, 4)) if not used & bit]
                    if count == 7:
                        rides = [i+1 for i in rides] if used else list(range(1, 8))
                    yield 0, used, 1, rides
            else:
                yield 0, 0, 0, [1, 2]

        try:
            for p, v in ((0xadff10, SCRIPT+start-8), (0xadfa64, INPUT),
                         (0x616448, fields), (0x2af480, 0x24020001)):
                cpu.mem_write(p, struct.pack('<I', v))
            cpu.ctl_remove_cache(0x2af480, 0x2af5b8)
            cpu.mem_write(fields, bytes(0x90))
            for locked, used, answer, ids in cases():
                for q in queries:
                    cpu.mem_write(q, struct.pack('<II', 0x03e00008, 0x24020000 + answer))
                    cpu.ctl_remove_cache(q, q+32)
                cpu.mem_write(fields+0x28, struct.pack('<II', locked, int(count == 4)))
                cpu.mem_write(fields+0x40, struct.pack('<I', used))
                expected = (b'\x1c'+bytes(4) +
                            b''.join(bytes([n, 0])+labels[n-1]+b'\0' for n in ids) +
                            bytes.fromhex('00 1b 21 0e 0a 21 01 00 04'))
                cpu.mem_write(INPUT-1, b'\x55'*(len(expected)+2))
                self.run(pc, stop_before=end)
                check(cpu.mem_read(INPUT-1, len(expected)+2) == b'\x55'+expected+b'\x55',
                      f"Incorrect venue choices at {start}: {ids}")
                cpu.mem_write(STATE, struct.pack('<I', INPUT+1))
                self.run(0x252188, 0x252320, S2=STATE)
                for row, n in enumerate(ids):
                    buf = bytes(cpu.mem_read(STATE+0x18+128*row, 128)).split(b'\0')[0]
                    check(buf == labels[n-1] and cpu.mem_read(STATE+0x1058+row, 1) == bytes([n]),
                          f"Wrong attraction {n} at {start}")
        finally:
            for p, data in saved.items():
                cpu.mem_write(p, data)
            for q in queries:
                cpu.ctl_remove_cache(q, q+32)
            cpu.ctl_remove_cache(0x2af480, 0x2af5b8)

    def alias_list(self, start, labels):
        """Build Hotaru's live handle list and store each possible selection."""
        check(len(labels) == 6 and all(4 < len(s) <= 20 for s in labels),
              "Bad email handle sizes")
        cpu = self.cpu
        dst = 0x939c07
        parts = [(p, 4) for p in (0x2af374, 0x2af480, 0xadff10, 0xadfa64, 0x616448)]
        parts.extend([(0x9322b8, 21), (0x821878, 24), (dst-1, 23)])
        saved = {p: bytes(cpu.mem_read(p, n)) for p, n in parts}
        try:
            for p, v in ((0xadff10, SCRIPT+start-8), (0xadfa64, INPUT), (0x616448, STATE),
                         (0x2af374, 0x24020001), (0x2af480, 0x24020001)):
                cpu.mem_write(p, struct.pack('<I', v))
            cpu.ctl_remove_cache(0x2af36c, 0x2af5b8)
            cpu.mem_write(0x9322b8, bytes(21))
            expected = (b'\x1c' + bytes(4) +
                        b''.join(bytes([i+1, 0])+s+b'\0' for i, s in enumerate(labels)) +
                        bytes.fromhex('00 1b 21 0e 0a 21 01 00 04'))
            cpu.mem_write(INPUT-1, b'\x55' * (len(expected)+2))
            self.run(0x249760, stop_before=0x249930)
            check(cpu.mem_read(INPUT-1, len(expected)+2) == b'\x55'+expected+b'\x55',
                  f"Wrong email handle list at {start}")
            cpu.mem_write(STATE, struct.pack('<I', INPUT+1))
            self.run(0x252188, 0x252320, S2=STATE)
            for i, label in enumerate(labels):
                buf = bytes(cpu.mem_read(STATE+0x18+128*i, 128)).split(b'\0')[0]
                check(buf == label, f"Wrong screen name at {start}, row {i}")
                if i == 5:  # Reroll the list
                    continue
                cpu.mem_write(STATE+0x28, struct.pack('<I', i))
                cpu.mem_write(dst-1, b'\x55'*23)
                self.run(0x249970)
                check(cpu.mem_read(dst-1, 23) == (b'\x55'+label+b'\0').ljust(23, b'\x55'),
                      f"Wrong stored screen name at {start}, row {i}")
        finally:
            for p, data in saved.items():
                cpu.mem_write(p, data)
            cpu.ctl_remove_cache(0x2af36c, 0x2af5b8)

    def chapter_choices(self, sector, before, script, records):
        # Read option order and the branch table from the unmodified
        # script. The game may shuffle these choices later for display.
        todo = {r.start: r for r in records if r.kind in ('choice', 'direct', 'lesson', 'alias')}
        total = menus = 0
        while todo:
            start = next(iter(todo)) - 7
            autumn = sector == 844 and start == 34441
            if autumn:
                # Rika's walk among the fallen leaves has four slots.
                # The first and last are alternatives for a single reply.
                start -= 9
            nickname = before[start-11:start] == bytes.fromhex('0751816f1b200300000222')
            festival = before[start-11:start] == bytes.fromhex('07ac806f1b200300000222')
            white_day = before[start-11:start] == bytes.fromhex('07b9806f1b200300000222')
            shrine = before[start-11:start] == bytes.fromhex('071d816f1b200300000222')
            career = before[start-11:start] == bytes.fromhex('070d816f1b200300000222')
            alias = before[start-11:start] == bytes.fromhex('073f816f1b200300000222')
            ride = before[start-11:start] == bytes.fromhex('0792806f1b200300000222')
            venue = re.fullmatch(rb'\x07[\x3a\x3b\x3f\x44\x4a\x53]\x80\x6f\x1b\x20\x03\0\0\x02\x22',
                                 before[start-11:start])
            indirect = nickname or festival or white_day or shrine or career or alias or ride or venue
            check(indirect or before[start] in (0x1c, 0x7f), f"Missing menu at {sector}/{start}")
            pos = start+5
            labels = []
            avoid = set()
            conditional = []
            while before[pos]:
                if before[pos] == 0x1d:
                    if autumn:
                        test = {0: '1b212300', 3: '1b07212300'}[len(labels)]
                    else:
                        # Omit "Ask for her number" if it's already known.
                        check(not conditional, "Too many phone conditions")
                        test = '1b21231820000000'
                    check(before.startswith(bytes.fromhex(test), pos+5), "Unknown conditional choice")
                    conditional.append(len(labels))
                    end = pos + struct.unpack_from('<I', before, pos+1)[0]
                    pos += 5+len(test)//2
                    check(todo[pos+2].end == end, "Conditional choice length changed")
                number = before[pos]
                item = todo.pop(pos+2)
                check(number == len(labels)+1 and before[item.end] == 0,
                      f"Bad option numbering at {sector}/{pos}")
                check(alias == (item.kind == 'alias'), f"Unexpected email picker at {sector}/{pos}")
                if alias:
                    labels.append(b'\x81\x77'+wide(item.text)+b'\x81\x78')
                    pos = item.end+1
                    continue
                if item.kind == 'lesson':
                    # Parser strips the expression operands but retains
                    # the two language switches and Japanese brackets.
                    width = (item.size-16)//2
                    labels.append(b'\x81\x77\x1a' + wide(item.text.ljust(width))
                                  + b'\x1a\x81\x78')
                    pos = item.end+1
                    continue
                commands = chapters.INSERT.findall(before[item.start:item.end])
                check(chapters.INSERT.findall(script[item.start:item.end]) == commands,
                      f"Choice commands changed at {sector}/{item.start}")
                if item.kind == 'direct':
                    check(not indirect and len(commands) == 1 and
                          script.startswith(commands[0] + b'\xce\x1f',
                                            item.start + (2 if sector in story.WALKS else 0)),
                          f"Bad direct reply at {sector}/{item.start}")
                    avoid.add((-24) % 16)
                    labels.append(wide(item.text))
                    pos = item.end+1
                    continue
                pieces = item.text.split('@')
                label = wide(pieces[0])
                for cmd, part in zip(commands, pieces[1:]):
                    if cmd[0] == 11:
                        # Avoid just the 16-byte aligned strlen path, which
                        # uses instructions specific to the PS2 processor.
                        avoid.add((-24-len(label)) % 16)
                        i = cmd[-2]-61
                        if i < 0:
                            # This old speech-contest test uses two name
                            # IDs from before the cast table. Compare the
                            # original expansion with the one in the menu.
                            check(sector == 13257 and i in (-2, -1), "Unexpected early name")
                            self.scalar_strings()
                            self.cpu.ctl_remove_cache(0x2aef6c, 0x2af5b8)
                            quote = b'\x81\x78'
                            self.cpu.mem_write(INPUT, cmd + quote + b'\0')
                            used = self.run(0x2569a0, A0=INPUT, A1=INPUT+129)
                            out = bytes(self.cpu.mem_read(INPUT+129, 128)).split(b'\0')[0]
                            check(used == len(cmd)+2 and out.endswith(quote), "Bad name expansion")
                            label += out[:-2]
                        else:
                            name = lexicon.FAMILY[i] + ('-san' if i < 8 else '')
                            label += wide(name)
                    elif cmd[0] == 0x1a:
                        label += b'\x1a'
                    else:
                        label += cmd
                    label += wide(part)
                labels.append(label)
                pos = item.end+1
            branch = pos+1
            table = branch + (62 if before[branch:branch+3] == b'\x07\x64\x80' else 0)
            # A few events change the scene after the player's answer
            # and before dispatching it. Check the entire intervening code.
            if (sector, branch) == (1047, 4075):
                table = branch+229
                check(hashlib.sha256(before[branch:table]).hexdigest() ==
                      'd0adb162aa91eee86a5f0601fcb81e9b91545bd16fc53b2cfee9c370531d586d',
                      "Unexpected scene change before Rika's response")
            elif sector == 1919 and branch in (9454, 21376):
                table = branch+22
                check(before[branch:table] ==
                      bytes.fromhex('5d1b213d001b201500001b22ffff0000001b20000800'),
                      "Unexpected scene change before Yukiko's response")
            check(script[branch:table] == before[branch:table],
                  f"Instructions after menu changed at {sector}/{branch}")
            if indirect:
                check(self.dispatch_jump(start-2) == branch, "Invalid dynamic list skip")
                check(before[table:table+9] == bytes.fromhex('7e1b21010120010000'),
                      "Missing dynamic list branch table")
                if alias:
                    self.alias_list(start, labels)
                elif venue:
                    self.attraction_list(start, before[start-10], labels)
                elif nickname:
                    self.nickname_list(script, start, branch, labels)
                elif festival or white_day or shrine or ride:
                    self.guest_list(script, start, branch, labels, white_day, shrine, ride)
                else:
                    self.career_list(start, labels)
            else:
                check(before[table:table+5] == b'\x06\x1b\x21\1\0',
                      f"Missing response table at {sector}/{table}")
            state = STATE + next(i for i in range(0, 16, 4) if i not in avoid)
            if autumn:
                check(conditional == [0, 3] and len(labels) == 4, "Rika's alternate labels changed")
            hidden_rows = (0, 3) if autumn else (conditional[0], None) if conditional else (None,)
            for hidden in hidden_rows:
                self.cpu.mem_write(state, struct.pack('<I', SCRIPT + start + 1))
                if conditional:
                    # Only substitute the result of the save-data lookup.
                    def supply_flag(cpu, *_):
                        cpu.reg_write(reg.UC_MIPS_REG_V0, int(cpu.reg_read(reg.UC_MIPS_REG_S5) != hidden))

                    handle = self.cpu.hook_add(uc.UC_HOOK_CODE, supply_flag,
                                               begin=0x252208, end=0x252208)
                    try:
                        self.cpu.ctl_remove_cache(0x252188, 0x252340)
                        self.run(0x252188, 0x252320, S2=state)
                    finally:
                        self.cpu.hook_del(handle)
                        self.cpu.ctl_remove_cache(0x252188, 0x252340)
                else:
                    self.run(0x252188, 0x252320, S2=state)
                p, = struct.unpack('<I', self.cpu.mem_read(state, 4))
                check(p == SCRIPT+branch, f"Menu overrun at {sector}/{start}")
                count = int.from_bytes(self.cpu.mem_read(state+0x10c2, 2), 'little')
                check(count == len(labels) - int(hidden is not None), "Wrong visible choice count")
                for i, expected in enumerate(labels):
                    buf = bytes(self.cpu.mem_read(state+0x18+128*i, 128)).split(b'\0')[0]
                    check(buf == (b'' if i == hidden else expected),
                          f"Menu text changed at {sector}/{start} option {i+1}")
                    n = 0 if i == hidden else i+1
                    check(self.cpu.mem_read(state+0x1058+i, 1) == bytes([n]),
                          f"Choice ID changed at {sector}/{start}")
            for i in range(len(labels)):
                if indirect:
                    base = table+9
                    offset = base + 5*i
                    check(before[offset] == i+1, "Dynamic menu option ID mismatch")
                    target = offset + struct.unpack_from('<i', before, offset+1)[0]
                    self.cpu.mem_write(state, struct.pack('<I', SCRIPT+base))
                    dest = self.run(0x252804, 0x2558e4, A0=255, S2=state, S4=i+1)
                else:
                    base = table+5
                    offset = base + 4*i
                    target = offset + struct.unpack_from('<i', before, offset)[0]
                    dest = self.run(0x25169c, 0x2558e4, A3=SCRIPT+base, S2=state, S4=i, S5=0)
                check(0 <= target < len(before) and dest-SCRIPT == target,
                      f"Wrong branch at {sector}/{start}, option {i+1}")
                total += 1
            menus += 1
        return menus, total

    def inline_names(self, sector, script):
        """Check the real language context of each fixed inline name."""
        base = 0x93804d
        saved = bytes(self.cpu.mem_read(base, 10))
        self.cpu.mem_write(base, bytes(10))
        for match in re.finditer(rb'\x0b\x1b\x21([\x3d-\x46])\x00', script):
            index = match[1][0] - 61
            name = lexicon.FAMILY[index]
            if index < 8:
                name += '-san'
            self.cpu.mem_write(STATE, struct.pack('<I', SCRIPT+match.start()+1))
            ptr = self.run(0x256e48, 0x256e64, A0=61+index, S2=STATE)
            tag = script[match.end():match.end()+2]
            if tag == b'\x81\x46':
                expected = wide(name)
            else:
                expected = lexicon.line(lexicon.FAMILY[index])
                if index < 8:
                    expected += lexicon.line('-san')
            check(self.cpu.mem_read(ptr, len(expected)+1) == expected+b'\0',
                  f"Wrong inline name at {sector}/{match.start()}")
        self.cpu.mem_write(base, saved)

    def check_addressed(self, sector, before, script, start, raw, text):
        # Include the actual translated punctuation by the name
        # and the actual reply body on both sides of the voice cue.
        split = int(before[start-17] == 13)
        punctuation = script[start-18-split:start-16]
        check(raw[0] == 0xdf and 1 <= raw[1] <= 58 and
              punctuation == b'\xa6\x20'+b'\r'*split and
              before[start-16:start] == script[start-16:start],
              f"Wrong spoken-name marker at {sector}/{start}")
        lead = 'Oh!\n' if split else ''
        self.check_line(lexicon.encode(lead)+raw if lead else raw,
                        lead+text, sector, start)
        name = wide('Ito')+lexicon.line('-kun')+punctuation
        reply = text[0].lower()+text[1:]
        self.check_line(name+raw, 'Ito-kun,'+('\n' if split else ' ')+reply, sector, start)

    @staticmethod
    def marked_names(sector, source, script):
        # Find the actual reserved word codes in the translated script.
        # Check the original name command and the two English fragments.
        items = chapters.index().get(sector, ())
        marks = {0xbb: '.', 0xbc: '!', 0xbd: '?', 0xbe: '...', 0xc0: '... ', 0xc3: '...!'}
        for i, right in enumerate(items):
            q = right.start
            if script[q] != 0xde or not 0xbb <= script[q+1] <= 0xc5:
                continue
            left = items[i-1]
            check(i and left.kind == right.kind == 'line' and left.text.endswith((', ', ',')) and
                  right.text.removesuffix('\n') == marks.get(script[q+1]) and
                  q-left.end in (5, 82, 113) and script[left.end:q] == source[left.end:q] and
                  source[q-5:q] in (b'\x08\x1b\x21\x3a\0', b'\x08\x1b\x21\x3c\0',
                                    b'\x08\x1b\x21\x48\0'),
                  f"Invalid comma before name at {sector}/{q}")
            yield left, right

    def chapter(self, sector, before, script, limit):
        entries = chapters.index()[sector]
        prefixes = {l.start: l.text.rstrip()[:-1] for l, _ in self.marked_names(sector, before, script)}
        restored = bytearray(script)
        for item in entries:
            start, end = item.start, item.end
            raw = script[start:end]
            if item.kind == 'full':
                family = raw.index(story.FAMILY)
                check(self.run(0x256618, A0=SCRIPT+start) == family,
                      f"Text before name changed at {sector}/{start}")
                check(raw[family:].startswith(story.FAMILY + b'\x81\x40' + story.GIVEN),
                      f"Name commands changed at {sector}/{start}")
                after = family + len(story.FAMILY + story.GIVEN) + 2
                check(self.run(0x256618, A0=SCRIPT+start+after) == len(raw)-after,
                      f"Text after name changed at {sector}/{start}")
                self.check_line(raw, item.text, sector, start)
            elif item.kind not in ('choice', 'direct', 'lesson', 'alias'):
                # Private icons and following JP pairs may be part of
                # the same scanner run. Count those in the original too.
                stop = end
                while stop < len(before) and (before[stop] >= 128 or before[stop] == 13):
                    stop += 1 if before[stop] == 13 else 2
                length = self.run(0x256618, A0=SCRIPT+start)
                check(length == stop-start, f"Text boundary changed at {sector}/{start}")
                if before[start-6:start] == bytes.fromhex('1a1b20010000'):
                    check(item.kind == 'spoken' and before[end:end+6] == bytes.fromhex('1a1b20000000')
                          and raw == wide(item.text.ljust(item.size//2))
                          and self.print_lines(raw, alternate=True)[0] == item.text.encode().rstrip(),
                          f"Missing special-font letters at {sector}/{start}")
                elif item.kind in ('notice', 'contact', 'banner', 'exchange'):
                    check(raw == wide(item.text.ljust(item.size//2)),
                          f"Wrong notice at {sector}/{start}")
                    self.check_title(raw, raw)
                elif item.kind == 'title':
                    self.check_title(raw, wide(item.text))
                elif item.kind == 'addressed':
                    self.check_addressed(sector, before, script, start, raw, item.text)
                else:
                    # Emi also says "good morning" after a greeting.
                    # A fresh speaker tag plus voice cue needs a capital
                    # even when another copy follows a name or a comma.
                    if item.kind == 'line' and start >= 25 and re.fullmatch(
                            rb'\x09\x1b\x21[\x49-\x52]\0\x7d\x04\x81\x75'
                            rb'\x70\x1b\x20\0\0\0\x20.\0\0\x22.{4}\0',
                            before[start-25:start], re.S):
                        check(not re.match('[a-z]', item.text),
                              f"Lowercase opening at {sector}/{start}")
                    self.check_line(raw, prefixes.get(start, item.text), sector, start)
            restored[start:end] = before[start:end]
        if sector == 1724:
            # Only the spacing operand immediately before each 生徒 label may change.
            prefix = bytes.fromhex('5f1b200b0000') + '生徒'.encode('cp932')
            labels = [m.start() for m in re.finditer(re.escape(prefix), before)]
            check(len(labels) == 5, "Missing Christmas host labels")
            for pos in labels:
                check(script[pos+3] == 0, f"Christmas host spacing at {pos}")
                restored[pos+3] = before[pos+3]
        menus, total = self.chapter_choices(sector, before, script, entries)
        base = story.preview_text(before, sector, limit) if sector in story.SCENES else before
        if restored != base:
            for start, end in chapters.skipped_questions(before):
                check(self.dispatch_jump(start-7) == end+1, f"Label reached at {sector}/{start}")
                check(restored[start:end] == b'\x81\x40' * ((end-start)//2),
                      f"Unexpected label at {sector}/{start}")
                restored[start:end] = before[start:end]
        check(restored == base, f"Non-text bytes changed at {sector}")
        print(f"Sector {sector} passed {len(entries)} entries, {menus} menus and {total} replies.")

    def verify(self, sector, before, packed, limit, audit=None):
        script = atp.decode(packed, limit)
        expected = story.translate(before, sector, limit)
        if script != expected and sector in chapters.index():
            expected = chapters.compact(before, expected)
        check(script == expected, "Unexpected script bytes")
        check(len(packed) - 8 <= SCRIPT - INPUT - 16 and len(script) <= STATE - SCRIPT - 16,
              "Script too large for test buffers")
        self.cpu.mem_write(INPUT, packed[8:])
        guard = b'\xa5' * 16
        borders = (SCRIPT-16, SCRIPT+len(script), 0x1f00000-2064-16, 0x1f00000)
        for address in borders:
            self.cpu.mem_write(address, guard)
        size = self.run(0x1e93d0, A0=INPUT, A1=SCRIPT)
        check(size == len(script) and self.cpu.mem_read(SCRIPT, size) == script,
              "Game decompressor disagreed with Python")
        check(self.cpu.reg_read(reg.UC_MIPS_REG_SP) == 0x1f00000
              and all(self.cpu.mem_read(a, 16) == guard for a in borders),
              f"Decompressor overwrote buffer or stack at sector {sector}")
        if audit is not None:
            audit.script(sector, before, script)
        if sector in chapters.index() or sector in story.WALKS:
            self.inline_names(sector, script)
        if sector in chapters.index():
            self.chapter(sector, before, script, limit)
            if sector not in story.SCENES:
                return
        count = jumps = notices = 0
        entries = list(story.translations(sector))
        for start, text in entries:
            end, expected = story.span(before, sector, start, text)
            at = start
            if script[start] == 2:
                at = self.dispatch_jump(start)
                length = self.run(0x256618, A0=SCRIPT + at)
                check(at >= len(before) and length == len(expected) and script[at+length] == 2
                      and self.dispatch_jump(at + length) == end, f"Bad return at {start}")
                jumps += 2
            elif story.FULL_NAME not in text:
                length = self.run(0x256618, A0=SCRIPT + start)
                old_end = end
                # Names and private icons can extend a single printed run.
                while old_end < len(before) and (before[old_end] >= 128 or before[old_end] == 13):
                    old_end += 1 if before[old_end] == 13 else 2
                check(length == old_end - start, f"Wrong text length at {start}")
            check(script[at:at+len(expected)] == expected, f"Wrong English at {start}")
            if sector in story.WALKS and before[start-11:start-5] == b'\x5f\x1b\x20\xfd\xff\0':
                check(script[start:end].decode('cp932').rstrip('　') == '：　Ｓａｖｅｄ！',
                      f"Phone notice at {sector}/{start} must use full-width lettering")
                notices += 1
            elif script[at] == 0xdf:
                check(start == at, "A reply moved away from its name")
                self.check_addressed(sector, before, script, start, script[at:end], text)
            elif not story.is_choice(sector, start, before[start:end]):
                self.check_line(script[at:at+len(expected)] if at != start else script[start:end],
                                text, sector, start)
            count += 1
        headers = list(story.SPEAKER.finditer(before, 0, end))
        if sector in story.CLUBS or sector in story.WALKS:
            if sector in story.WALKS:
                check(notices == 8, f"Missing phone notices at {sector}")
                expected_headers = WALK_HEADERS[story.WALKS.index(sector)]
                self.walk_choices(sector, before, script, entries)
            else:
                expected_headers = CLUB_HEADERS[sector-1113]
            restored = bytearray(script)
            for pos, _ in entries:
                stop = story.TEXT.match(before, pos).end()
                restored[pos:stop] = before[pos:stop]
                if (sector in story.WALKS and before[pos:stop].endswith(b'\x81\x78')
                        and not before.startswith(b'\x81\x77', pos)):
                    restored[pos-7:pos-5] = before[pos-7:pos-5]
            for header in headers:
                restored[header.start():header.end()] = header.group()
            check(not jumps and restored == before, f"Changed script commands at {sector}")
        else:
            expected_headers = 22 if sector in story.DATES else 66
        check(len(headers) == expected_headers, "Unexpected speaker count")
        for header in headers:
            check(script[header.start():header.end()] == header.group()[:-2] + dialogue.COLON,
                  f"Wrong speaker marker in sector {sector}")
        print(f"Sector {sector}: {count} spans and {jumps} jumps passed.")
        if sector in story.DATES:
            shift = 65 if sector == 44 else 0
            self.choices(2131 + shift, 2189 + shift, ['Says who!', "No, it's fine."],
                         [2206 + shift, 2262 + shift])
            self.choices(3367 + shift, 3428 + shift, ['My bad.', 'So sorry', 'Mercy!'],
                         [3449 + shift, 3538 + shift, 3627 + shift])


class ScriptAudit:
    """Look for overlooked Japanese in the original event text.

    A choice can have a second list of Japanese labels used internally.
    Prove that the game skips them or reads an automatic result. Verify
    every destination and protect the small set of numbers that happen
    to resemble Shift JIS characters independently of the CSV files.
    """

    def __init__(self, preview):
        self.game = Machine(preview)
        self.work = 0x880000
        cpu = self.game.cpu
        cpu.mem_write(0x616448, struct.pack('<I', self.work))
        cpu.mem_write(0x1f00068, struct.pack('<I', 0x7b))
        cpu.mem_write(0xabe6f0, bytes(4))
        self.heard = self.ordinary = 0
        self.scripts = self.skips = self.tables = self.labels = 0
        self.spoken = self.notices = self.dates = self.finals = 0

        def capture_item(cpu, *_):
            self.item_source = cpu.reg_read(reg.UC_MIPS_REG_A0)
        cpu.hook_add(uc.UC_HOOK_CODE, capture_item, begin=0x30eac0, end=0x30eac0)
        self.operands = []

    def offscreen(self, sector, before, after):
        """Check the real actor, audio and suffix at every reused recording."""
        sites = {0x11148d, 0xa10004, 0x11058a, 0xa10006, 0x110584, 0xa10007,
                 0xa10008, 0x11059b, 0xa10009, 0x11059c, 0x111843, 0x21102e,
                 0x3111fb, 0x311826, 0x610462}
        cpu = self.game.cpu
        for match in re.finditer(rb'\x70\x1b\x20.{7}\x22(.{4})\0', before, re.S):
            voice = int.from_bytes(match[1], 'little')
            if voice not in sites:
                continue
            p = match.start()
            place = sector, p
            expected = place in {
                (926, 40878), (926, 40975), (926, 41063), (926, 41151),
                (926, 44135), (926, 44263), (926, 47688), (926, 47792),
                (926, 47856), (926, 47936), (1527, 202), (1528, 202),
                (1529, 202), (1529, 240), (1532, 221)}
            ordinary = place in {(1684, 17856), (2168, 8332), (1193, 62396),
                                 (1193, 194793), (13478, 24164)}
            check(expected != ordinary and before[p:p+16] == after[p:p+16],
                  f"Unexpected voice command at {sector}/{p}")
            slot = after[p+7]-60
            for entry, stop in ((0x255484, 0x257380), (0x255498, 0x297e10)):
                self.game.run(entry, stop_before=stop, FP=SCRIPT+p, S2=STATE,
                              S3=slot, A0=slot, S5=voice)
                code = struct.unpack('<I', cpu.mem_read(0x39d1d4, 4))[0]
                check(bool(code) == expected and (not code or
                      cpu.mem_read(code, 4) == match[1]), f"Overheard line at {sector}/{p}")
            self.heard += expected
            self.ordinary += ordinary

    def final_names(self, sector, source, script):
        """Run each final name through the original voice filter and text queue."""
        cpu = self.game.cpu
        slot = 26
        dest = 0x908248 + slot*384
        name = INPUT+0x300
        for left, right in self.game.marked_names(sector, source, script):
            end = SCRIPT+right.start
            positions = (SCRIPT+left.start, name, end)
            after = ''
            # A further voice cue can continue on the same line. A
            # period on its own used to supply an automatic space.
            if right.text in ('.', '!', '?') and script[right.end] == 0x70:
                next_line = next(row for row in chapters.index()[sector]
                                 if row.start >= right.end)
                check(next_line.start == right.end+16 and
                      next_line.text.startswith((' ', '\n')),
                      f"No space after the name at {sector}/{right.start}")
                after = next_line.text
                positions += (SCRIPT+next_line.start,)
            capacity = (len(positions)+1)*384
            # Also exercise appending to a pending line in the original
            # buffer. The name should get its comma in either queue mode.
            for speak in (False, True):
                for append in (False, True):
                    cpu.mem_write(name, wide('Ito') + lexicon.line('-kun') + bytes(384))
                    cpu.mem_write(0x90d756, bytes([speak]))
                    cpu.mem_write(STATE, struct.pack('<I', end))
                    cpu.mem_write(0xabe760, struct.pack('<I', dest if append else 0))
                    cpu.mem_write(0x5fa970, bytes([slot]))
                    cpu.mem_write(dest-1, b'!'+bytes(capacity)+b'!')
                    cpu.mem_write(0xae860a, bytes(2))
                    cpu.mem_write(0xae8558, bytes(128))
                    self.game.run(0x2575a0)
                    for pos in positions:
                        ptr = self.game.run(0x257688, A0=1, A1=pos, A2=int(pos == name),
                                            A3=end if pos == name else pos)
                        if pos == name:
                            check(bool(cpu.mem_read(ptr, 1)[0]) == speak,
                                  f"Name filter at {sector}/{right.start}")
                            if speak:
                                self.game.run(0x251868, 0x251870, S0=ptr, S2=STATE)
                        else:
                            self.game.run(0x30eac0, A0=ptr)
                    cpu.mem_write(0xabe760, bytes(4))
                    cpu.mem_write(0x90d756, b'\0')
                    count = 0 if append else len(positions)+(1 if speak else -1)
                    check(cpu.mem_read(dest-1, 1) == cpu.mem_read(dest+capacity, 1) == b'!' and
                          self.game.pointer() == right.start and cpu.mem_read(0x5fa970, 1)[0] == slot+count and
                          cpu.mem_read(0xae8558, count*4) == b''.join(
                              struct.pack('<I', dest+384*i) for i in range(count)),
                          f"Player name queue at {sector}/{right.start}")
                    raw = b''.join(bytes(cpu.mem_read(dest+384*i, 384)).split(b'\0')[0]
                                   for i in range(count or 1))
                    address = ', Ito-kun' if speak else ''
                    self.game.check_line(raw, left.text.rstrip()[:-1]+address+right.text+after,
                                         sector, right.start)
            self.finals += 1

    def invitation_dates(self, sector, source, script):
        """Run both numbers of each spoken date through the original queue."""
        cpu = self.game.cpu
        n = rb'\x0c\x1b\x21([\x17-\x1a])\0\x1b\x20\0\0\0'
        dates = list(re.finditer(n + rb'\x8c\x8e' + n, source))
        check(script.count(b'\xce/\x0c') == len(dates), f"Unexpected month marker in {sector}")
        if not dates:
            return
        months = ('January February March April May June July August September '
                  'October November December').split()

        def queue(start):
            cpu.mem_write(STATE, struct.pack('<I', SCRIPT+start+1))
            cpu.mem_write(0x5fa970, b'\x1f')
            cpu.mem_write(0xae860a, b'\1\0')
            cpu.mem_write(0xae8558, bytes(128))
            cpu.mem_write(0xabe760, bytes(4))
            ptr = 0x90b0c8
            cpu.mem_write(ptr-1, b'!'+bytes(384)+b'!')
            self.game.run(0x251cf8, 0x2558ec, S2=STATE)
            check(cpu.mem_read(0xae8558, 4) == struct.pack('<I', ptr) and
                  cpu.mem_read(ptr-1, 1) == cpu.mem_read(ptr+384, 1) == b'!',
                  f"Date queue at {sector}/{start}")
            cpu.mem_write(0xae860a, bytes(2))
            return self.game.pointer(), bytes(cpu.mem_read(ptr, 48)).split(b'\0')[0]

        for pair in dates:
            p = pair.start()
            index = pair[1][0]
            check((index, pair[2][0]) in ((23, 24), (25, 26)) and
                  script[p:p+22] == pair[0][:10] + b'\xce/' + pair[0][12:],
                  f"Changed date operands at {sector}/{p}")
            address = self.work+4*index
            if not self.dates:
                for value in (0, 13):
                    cpu.mem_write(address, struct.pack('<I', value))
                    check(queue(p) == (p+10, wide(str(value))), 'Unexpected month conversion')
            # The game wraps a date in one of five phrases. Include the
            # actual script bytes on each side of both numbers, with a
            # full ten-letter surname. The intervening 10-byte instruction
            # loads the month. A reminder must fit in the same speech box.
            left = p-10
            right = p+22
            if source[left-2:left] == b'\x81\x69':
                n, m, lead, tail = 2, 30, ': (', '.\nBetter not forget.)'
            elif source[left-2:left] == b'\x81\x75':
                if script[left-2:left] == dialogue.COLON:
                    n, m, lead, tail = 2, 5, ': ', '...\nHow about '
                else:
                    n, m, lead, tail = 2, 5, ': Free on ', '?\nHow about '
            elif source[left-10:left-8] == b'\x81\x75':
                n, m, lead, tail = 10, 5, ": Let's meet on ", '\nat '
            else:
                check(source[left-31:left-29] == b'\x81\x75', f"Date prefix at {sector}/{p}")
                n, m, lead, tail = 31, 5, ": It's fine. So, ", '\nat '
            prefix = dialogue.speaker('Washington') + script[left-n:left]
            suffix = script[right:right+m]
            for value, month in enumerate(months, 1):
                day = (1, 29, 2, 10, 23, 30, 4, 17, 30, 31, 8, 31)[value-1]
                cpu.mem_write(address, struct.pack('<II', value, day))
                next_number, text = queue(p)
                check(next_number == p+12, f"Missing day at {sector}/{p}")
                end, digits = queue(next_number)
                check(end == p+22 and digits == wide(str(day)), f"Day changed at {sector}/{p}")
                self.game.check_line(prefix+text+digits+suffix,
                                     f'Washington{lead}{month} {day}{tail}', sector, p)
            self.dates += 1

    def item_commands(self, sector, source, script):
        """Run original 0x800c dispatch with the final PC and actual string fragments."""
        cpu = self.game.cpu
        spoken = {1148: (108, 411), 1720: (247, 523), 1724: (62186, 62462)}
        notices = {(1720, 557), (1724, 62496)}
        for match in re.finditer(b'\x07\x0c\x80', source):
            p = match.start()
            speech = p in spoken.get(sector, ())
            check(script[p:p+3] == match[0], f"Moved item command at {sector}/{p}")
            if speech:
                self.spoken += 1
                entries = chapters.index()[sector]
                pre, = (entry for entry in entries if entry.end == p-7)
                post, = (entry for entry in entries if entry.start == p+3)
            else:
                self.notices += 1
            full = speech or (sector, p) in notices
            cases = [(n, False) for n in (range(234) if full else (29,))]
            if full:
                cases.extend((n, True) for n in (0, 29, 182, 233))
            for n, formatted in cases:
                cpu.mem_write(STATE, struct.pack('<I', SCRIPT+p+1))
                cpu.mem_write(self.work+40, struct.pack('<I', n))
                # Exercise both output paths and the final slot of the
                # 32-entry ring. A busy printer prevents a display redraw.
                # An unaligned string uses the native scalar length loop.
                dest = INPUT+0x2001 if formatted else 0x90b0c8
                cpu.mem_write(0x5fa970, b'\x1f')
                cpu.mem_write(0xae860a, b'\1\0')
                cpu.mem_write(0xae8558, bytes(128))
                cpu.mem_write(0xabe760, struct.pack('<I', dest if formatted else 0))
                cpu.mem_write(dest-1, b'!'+bytes(384)+b'!')
                self.item_source = None
                self.game.run(0x251740, 0x2558e8, S2=STATE)
                q = self.item_source
                check(self.game.pointer() == p+3 and q, f"Wrong item return at {sector}/{p}")
                queued = bytes(cpu.mem_read(dest, 64)).split(b'\0')[0]
                check(cpu.mem_read(dest-1, 1) == cpu.mem_read(dest+384, 1) == b'!' and
                      cpu.mem_read(0x5fa970, 1)[0] == (31 if formatted else 0) and
                      cpu.mem_read(0xae8558, 4) == struct.pack('<I', 0 if formatted else dest),
                      f"Item queue at {sector}/{p}")
                cpu.mem_write(0xabe760, bytes(4))
                cpu.mem_write(0xae860a, bytes(2))
                if speech and not formatted and 0 < n < 233:
                    text = inventory.SPOKEN[n-1]
                    raw = queued
                    check(raw == lexicon.encode(text) and 0x4d85d0 <= q < 0x4d9e75,
                          f"Spoken item {n} at {sector}/{p}")
                    line = pre.text+text+post.text
                    check(max(map(len, line.split('\n'))) <= 36, f"Long gift text {n}")
                    self.game.check_line(script[pre.start:p-7]+raw+script[p+3:post.end],
                                         line, sector, p)
                else:
                    ptr, = struct.unpack('<I', cpu.mem_read(0x4bf538+n*28, 4))
                    check(q == ptr and queued == bytes(cpu.mem_read(ptr, 64)).split(b'\0')[0],
                          f"Changed item notice {n} at {sector}/{p}")

    def automatic(self, sector, start, branch):
        # Run the original menu parser through its implicit selection.
        # State 8 consumes a saved answer, with no player input.
        cpu = self.game.cpu
        cpu.mem_write(STATE, struct.pack('<I', SCRIPT+start+1))
        self.game.run(0x252188, stop_before=0x252320, S2=STATE)
        check(self.game.pointer() == branch and cpu.mem_read(STATE+0x10c4, 2) == b'\x08\0',
              f"Internal menu opened at {sector}/{start}")
        cpu.mem_write(self.work+56, struct.pack('<I', 0x328))
        cpu.mem_write(self.work+4, struct.pack('<I', 0x7123))
        self.game.run(0x2526dc, 0x2558e8, S2=STATE)
        check(cpu.mem_read(STATE+0x10c4, 2) == b'\1\0' and
              cpu.mem_read(self.work+4, 4) == struct.pack('<I', 0x328),
              f"Internal menu ignored its saved answer at {sector}/{start}")

    def script(self, sector, before, after):
        self.scripts += 1
        self.game.cpu.mem_write(SCRIPT, after)
        self.offscreen(sector, before, after)
        self.item_commands(sector, before, after)
        self.invitation_dates(sector, before, after)
        self.final_names(sector, before, after)
        left = bytearray(before)
        for entry in chapters.index().get(sector, ()):
            left[entry.start:entry.end] = bytes(entry.size)
        if sector in story.SCENES:
            for start, text in story.translations(sector):
                end, _ = story.span(before, sector, start, text)
                left[start:end] = bytes(end-start)
        for start, end in chapters.skipped_questions(before):
            check(self.game.dispatch_jump(start-7) == end+1,
                  f"Skipped label reached at {sector}/{start}")
            left[start:end] = bytes(end-start)
            self.skips += 1
        marker = b'\x7e\x1b\x21\x01\x01\x20\x01\0\0'
        for match in re.finditer(rb'\x7b(.{4})', before, re.S):
            start = match.start()
            branch = start+int.from_bytes(match[1], 'little')
            if not start+5 <= branch < len(before) or before[branch-1:branch+1] != b'\0\x7e':
                continue
            check(before.startswith(marker, branch), f"Unexpected branch at {sector}/{start}")
            self.automatic(sector, start, branch)
            pos = start+5
            ids = []
            while pos < branch-1:
                ids.append(before[pos])
                pos = before.index(0, pos+2, branch)+1
            head = branch+len(marker)
            end = head+5*(len(ids)+1)
            check(pos == branch-1 and bytes(ids+[255]) == before[head:end:5] and
                  after[start:end] == before[start:end], f"Changed automatic menu at {sector}/{start}")
            for p in range(head, end, 5):
                target = p+struct.unpack_from('<i', before, p+1)[0]
                check(0 <= target < len(before), f"Invalid target at {sector}/{p}")
            left[start:end] = bytes(end-start)
            self.tables += 1
            self.labels += len(ids)

        for match in story.TEXT.finditer(left):
            try:
                value = match[0].decode('cp932')
            except UnicodeDecodeError:
                continue
            if re.search(r'[ぁ-ゖァ-ヺ㐀-鿿]', value):
                start, end = match.span()
                check(before[start:end] == after[start:end],
                      f"Unaccounted edit at {sector}/{start}")
                self.operands.append(struct.pack('<III', sector, start, end)+match[0])

    def finish(self):
        check((self.scripts, self.skips, self.tables, self.labels) ==
              (944, 22907, 22647, 70245), "Event script or internal menu count changed")
        check((self.heard, self.ordinary) == (15, 5), "Overheard recording count changed")
        check(self.finals == 207, "Sentence-final player name count changed")
        check(self.dates == 379, "Invitation date count changed")
        check((self.spoken, self.notices) == (6, 829), "Item insertion count changed")
        # These are command operands in the Japanese source (positions,
        # timing, conditions, event numbers and offsets). Include addresses
        # to detect even a single omitted one-character line.
        digest = hashlib.sha256(b''.join(sorted(self.operands))).hexdigest()
        check(len(self.operands) == 5293 and digest ==
              '84323e5b339fa5e008dd78353b7ff6f13379c6ae1b09466f68a1dd948c80b0da',
              "Unaccounted Japanese or changed command data in event scripts")
        print(f"Checked {self.scripts} scripts, {self.skips} skipped labels and "
              f"{self.tables} automatic replies with {self.labels} internal labels.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('preview', type=Path)
    parser.add_argument('--play', action='store_true', help='verify Play! input and dash captions')
    parser.add_argument('--first-name-left', action='store_true',
                        help='verify the optional build for reversed written names')
    args = parser.parse_args()
    with args.original.open('rb') as original, args.preview.open('rb') as preview:
        check(story.sha256(original) == story.SHA256, "Wrong disc")
        check_setup(preview)
        preview.seek(0)
        print("Setup prompts, buttons and profile data passed.")
        # Compute the expected digest from the unchanged portions of the
        # original and the exact replacements, independently of the output.
        digest = hashlib.sha256()
        patches = story.replacements(original, play=args.play, first_name_left=args.first_name_left)
        original.seek(0)
        for offset, block in sorted(patches.items()):
            while original.tell() < offset:
                chunk = original.read(min(4 << 20, offset - original.tell()))
                check(chunk, "Truncated original")
                digest.update(chunk)
            digest.update(block)
            original.seek(len(block), 1)
        while chunk := original.read(4 << 20):
            digest.update(chunk)
        check(story.sha256(preview) == digest.hexdigest(), "Preview size or bytes changed")
        machine = Machine(preview)
        preview.seek(story.ELF+52+5*32)
        check(struct.unpack('<8I', preview.read(32)) ==
              (1, 0x43e700, 0x1d5000, 0x1d5000, 0x2970, 0x2970, 5, 128),
              "Wrong disc mapping for the English routines")
        for disc in (original, preview):
            disc.seek(story.ELF+0x441070)
        check(original.read(0x5b0) == preview.read(0x5b0), "Changed ELF section names or headers")
        # Check the pressure-mode entry call and delay slots, as well as the
        # only instruction disabled by the optional Play! compatibility fix.
        original.seek(0xc41a0)
        expected = bytearray(original.read(52))
        if args.play:
            expected[40:44] = bytes(4)
        check(machine.cpu.mem_read(0x1dd060, 52) == expected, "Unexpected controller mode code")
        print(f"{Machine(preview).check_letters(original)} letters and all six preserved symbols passed.")
        cues = Machine(preview).check_planetarium(original, preview)
        print(f"All {cues} captions in four short and four full planetarium shows passed.")
        cues = Machine(preview).check_cinema(original, preview)
        print(f"All {cues} captions for eight opening narrations and nine recordings passed.")
        cues = Machine(preview).check_schoolhall()
        print(f"Speaker spacing, the calendar and all {cues} ceremony and overheard captions passed.")
        print(f"{machine.check_messages()} address book messages, hobby notices and fallback passed.")
        machine.check_menus(original, preview)
        machine.check_posters(original, preview)
        machine.check_instructions(original, preview)
        machine.check_scores(original, preview)
        machine.check_arcade(original, preview)
        print("All 20 minigame and prize texture sheets passed.")
        machine.check_ceremony(original, preview)
        print("All three entrance ceremony textures and unchanged gym pixels passed.")
        machine.check_legend(original, preview)
        machine.check_placards(original, preview)
        n = Machine(preview).check_models(original, preview)
        print(f"All {n} 3D labels, original colour tables and surrounding models passed.")
        machine.check_signs(original, preview)
        machine.check_exhibitions(original, preview)
        print("Title subtitle, legend palette, four legend textures and 117 festival spans passed.")
        print("Six podium titles in both models and 225 illustrated backgrounds passed.")
        print(f"{sum(len(t) for _, t in TEXTURES)} menu textures, padding, the date display, "
              "10 posters and 35 minigame sheets passed.")
        machine.check_profiles()
        Machine(preview).check_exam_names()
        print("Names on both exam boards passed for 10 classmates and six player names.")
        print("All 10 profiles, hidden facts, club names and 30 unlocked notes passed.")
        bonus = Machine(preview)
        bonus.check_bios(original)
        bonus.check_extras(original, preview)
        print("12 character cards, 112 track lookups and graduation record prompts passed.")
        Machine(preview).check_credits(original, preview)
        print("All 246 staff entries and 256 cast visibility combinations passed.")
        Machine(preview).check_cards(original, preview)
        Machine(preview).check_secondary_cards(original, preview)
        Machine(preview).check_tournament(original, preview)
        print("All 11 song captions, both team lists and secondary card prompts passed.")
        print("Startup warnings, 17 EVS card prompts, 12 editor prompts and 16 save titles passed.")
        Machine(preview).check_graduation(original, preview)
        print("Eight record titles, 10 file numbers and all 30 save messages passed.")
        Machine(preview).check_outcomes(original, preview)
        print("All 143 post-graduation outcomes and 224 forms of address passed.")
        Machine(preview).check_reflections(original, preview)
        print("Graduation scroll passed 1,061 branch targets and 1,537 simulated results.")
        Machine(preview).check_player_names(first_name_left=args.first_name_left)
        print("Player names, suffixes and nicknames passed for eight characters at five stages.")
        Machine(preview).check_diaries(original, preview, first_name_left=args.first_name_left)
        print("The page reader and line counter passed all 1,620 entries and 311 titles.")
        Machine(preview).check_fieldday(preview, dash_captions=args.play)
        print("Sports Day announcements, starter, skips and restarts passed.")
        count = Machine(preview).check_cheers(original, preview, dash_captions=args.play)
        print(f"{count} minigame voice captions, timers and sound calls passed.")
        machine.check_activities(original, preview, dash_captions=args.play)
        print("Four minigame tutorials, three prompts and both 21-prize lists passed.")
        machine.check_stars(original, preview)
        print("The game printed 34 dialogue spans, 10 sample names and 17 horoscopes with cursor.")
        machine.check_hobbies(original, preview)
        print("145 activities, 158 messages, 104 event listings and 31 website names passed.")
        machine.check_web(original, preview)
        print("All 640 graphic strips on 128 translated PC pages passed.")
        machine.check_school(original)
        machine.check_postcards(original, preview)
        machine.check_year_pictures(original, preview)
        print("All 30 New Year's cards, reactions and their name commands passed.")
        machine.check_locations(original)
        machine.check_topics()
        machine.check_columns()
        print("6 café categories and all 320 topic references passed.")
        print("School scripts, club and item menu destinations passed.")
        machine.check_speakers()
        machine.check_optional_name()
        machine.check_phrases()
        machine.check_names()
        print("English speaker lookup, optional names and Japanese dialogue passed.")
        entries = story.directory(original)
        audit = ScriptAudit(preview)
        for sector in story.sectors():
            size, limit = entries[sector]
            original_bytes = story.read_block(original, sector, size)
            packed = story.read_block(preview, sector, size)
            if sector in story.UNPACKED:
                machine.cpu.mem_write(SCRIPT, packed)
                machine.chapter(sector, original_bytes, packed, limit)
                audit.script(sector, original_bytes, packed)
            else:
                before = atp.decode(original_bytes, limit)
                machine.verify(sector, before, packed, limit, audit)
        audit.finish()
        print(f"Both menus and all five branch destinations passed in {len(story.DATES)} scripts.")
        print(f"Static choices and both invitations passed in {len(story.WALKS)} walks.")


if __name__ == '__main__':
    main()
