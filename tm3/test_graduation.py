"""Tests for the graduation text and script format that do not need an ISO."""
import collections
import csv
import hashlib
import itertools
import struct
import unittest

import afterwords
import credits
import extras
import graduation
import lexicon
import reflection


def unpack(data):
    """Independent reader for the subset of tokens emitted by the scroll."""
    bank = lexicon.dictionary()[0]
    result = bytearray()
    i = 0
    while i < len(data):
        a = data[i]
        if a == 13:
            result.append(ord('|'))
            i += 1
            continue
        b = data[i+1]
        i += 2
        if a >= 0xcf:
            p = 2*((a-0xcf)*256+b)
            result.extend(bank[p:bank.index(0, p)])
        elif a == 0xce:
            if b != 2:
                result.append(b)
        else:
            result.extend(((a-0x90)*2+(b >> 7), b & 127))
    return result.decode('ascii')


class Graduation(unittest.TestCase):
    def test_scroll(self):
        with reflection.PATH.open(encoding='utf8', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 449)
        self.assertEqual(len({t['source_sha256'] for t in rows}), 271)
        index = bytearray()
        end = 0
        for row in rows:
            p, size = int(row['offset'], 16), int(row['size'])
            self.assertGreaterEqual(p, end)
            end = p+size
            self.assertLessEqual(end, reflection.END)
            self.assertRegex(row['source_sha256'], '^[a-f0-9]{64}$')
            index.extend(struct.pack('<II', p, size))
            text = row['english']
            self.assertEqual(unpack(reflection.encode(text)), text)
        self.assertEqual(hashlib.sha256(index).hexdigest(), reflection.MAP_HASH)
        self.assertEqual(len(reflection.SCROLL)*4, 0x82f0-0x8240)

    def test_paragraphs(self):
        for text in ('', '|', '|||', 'x|||y', ' |a', 'b| ', 'a  b', '\n', 'é', 'X'*45):
            with self.assertRaises(ValueError, msg=text):
                reflection.encode(text)
        self.assertEqual(reflection.encode('.|'), b'\xce.\r')
        self.assertTrue(reflection.encode('|One more year').startswith(b'\xce\x02\r'))
        self.assertEqual(unpack(reflection.encode(' ')), ' ')

    def test_branches_across_shortened_text(self):
        # The two switch cases point forward. A conditional points backward
        # and a call jumps to a routine that returns just the girl's name.
        raw = (b'\x7e\x1b\x21\x0e\0' + struct.pack('<BiBi', 1, 10, 255, 19)
               + b'\x82\xa0'*7 + b'\x1e' + struct.pack('<i', -15)
               + b'\x03\x22' + struct.pack('<i', 8) + b'\0\x01'
               + b'\x0b\x1b\x21\x3d\0\x10' + b'\0'*8)
        out = reflection.compile_script(raw, 0, len(raw), {15: (14, 'Hi')})
        self.assertEqual(len(out), len(raw))
        self.assertEqual(5+struct.unpack_from('<i', out, 6)[0], 15)
        self.assertEqual(10+struct.unpack_from('<i', out, 11)[0], 17)
        self.assertEqual(18+struct.unpack_from('<i', out, 18)[0], 15)
        self.assertEqual(22+struct.unpack_from('<i', out, 24)[0], 30)
        self.assertEqual(out[30:38], b'\x0b\x1b\x21\x3d\0\xce\x02\x10')
        self.assertFalse(any(out[38:]))
        bad = bytearray(raw)
        bad[6] += 1
        with self.assertRaisesRegex(ValueError, 'middle'):
            reflection.compile_script(bad, 0, len(raw), {15: (14, 'Hi')})
        with self.assertRaisesRegex(ValueError, 'crosses'):
            reflection.compile_script(raw, 0, len(raw), {15: (12, 'Hi')})
        with self.assertRaisesRegex(ValueError, 'too big'):
            reflection.compile_script(raw, 0, len(raw), {15: (14, 'W'*44)})

    def test_reject_malformed_script(self):
        for data in (b'\x7e\x1b\x21\x0e\0', b'\x7d', b'\x0b\x1b\x21', b'\x03',
                     b'\x1e\x01', b'\x1b\x20\x01\0', b'\x82', b'\x09'):
            with self.assertRaises(ValueError, msg=data):
                list(reflection.instructions(data, 0, len(data)))
        with self.assertRaises(ValueError):
            reflection.localize(bytearray(reflection.END))

    def test_emi_dojo(self):
        # Shrink a synthetic text span between the switch and the missing
        # destination, so both the new and original offsets need relocation.
        start, dojo = 0x8815a, 0x8820c
        data = bytearray(start) + b'\x7e\x1b\x21\x0e\0'
        keys = (162, 163, 161, 2, 3, 5, 6, 160, 255)
        for i, key in enumerate(keys):
            data += struct.pack('<Bi', key, dojo+1+i-len(data))
        pos = len(data)
        data.extend(b'\x82\xa0'*8)
        data.extend(bytes(dojo-len(data)) + b'\x01'*10)
        out = reflection.compile_script(data, start, len(data), {pos: (16, 'Hi')})
        targets = {}
        for p in range(5, 55, 5):
            key, delta = struct.unpack_from('<Bi', out, p)
            targets[key] = p+delta
        expected = dojo-start+5-14
        self.assertEqual(targets.pop(164), expected)
        self.assertEqual(targets, {key: expected+1+i for i, key in enumerate(keys)})
        self.assertEqual(out[expected:expected+10], b'\x01'*10)

    def test_outcomes(self):
        with (afterwords.ROOT/'afterwords.csv').open(encoding='utf8', newline='') as f:
            rows = list(csv.DictReader(f))
        counts = collections.Counter()
        offsets = {0x610020}
        for row in rows:
            addr = int(row['offset'], 16)
            self.assertNotIn(addr, offsets)
            offsets.add(addr)
            self.assertRegex(row['source_sha256'], '^[a-f0-9]{64}$')
            text = row['english']
            n = text.count('%s')
            counts[n] += 1
            for names in itertools.product(afterwords.layouts(), repeat=n):
                full = text % names
                lines = afterwords.rows(full)
                self.assertEqual(' '.join(lines), full)
                self.assertLessEqual(len(lines), 6)
                self.assertLessEqual(max(map(len, lines)), 24)
        index = b''.join(struct.pack('<I', p) for p in sorted(offsets))
        self.assertEqual(hashlib.sha256(index).hexdigest(), afterwords.ADDRESS_HASH)
        self.assertEqual(counts, {0: 1, 1: 105, 2: 37})
        with self.assertRaises(ValueError):
            afterwords.rows('X'*25)

    def test_cast_and_records(self):
        self.assertEqual(len(credits.LABELS), 217)
        self.assertEqual(len(credits.STAFF), 122)
        self.assertEqual(credits.STAFF[0x8b3f0], 'Takanori Uehara')
        self.assertEqual(credits.STAFF[0x8bc30].strip(), 'Jiro Hakodate (Hironao Sato)')
        self.assertEqual(credits.STAFF[0x8bc08].strip(), 'Hideaki Sato -Aki3-')
        self.assertNotIn(0x8b578, credits.LABELS)
        self.assertNotIn(0x8b570, credits.LABELS)
        self.assertEqual(credits.staff_layout(0x7c4e0, 1, 0, 0), (4, 0))
        self.assertEqual(credits.staff_layout(0x7c4e8, 1, 160, 12), (4, 184))
        for p, name in ((0x8bd20, 'Brother Noppo'), (0x8bb18, 'DIGITAL SCAPE'),
                        (0x8b640, 'Atelier Musa'), (0x8b5d0, 'JIWOO ANIMATION'),
                        (0x8b4c0, 'Studio Giants'), (0x8b440, 'Studio Elle')):
            self.assertEqual(credits.LABELS[p], '  - '+name+' -')
            self.assertLessEqual(len(credits.LABELS[p])*12, 340)
        self.assertEqual(credits.LABELS[0x8af00], '  Monex, Inc.')
        self.assertEqual(credits.ORDER, (0, 3, 1, 2, 4, 5, 6, 7, 8, 9))
        for pos, i in enumerate(credits.ORDER):
            label = credits.LABELS[0x8bf20-32*pos]
            actor = credits.LABELS[0x8bf10-32*pos]
            self.assertEqual(label, lexicon.GIVEN[i]+' '+lexicon.FAMILY[i]+':')
            self.assertEqual(actor, extras.CAST[i])
            self.assertLessEqual(9*len(label), 156)
            self.assertLessEqual(168+10*len(actor), 340)
        self.assertEqual(len(graduation.RECORDS), 14)
        self.assertEqual(max(len(graduation.wide('Grad '+s)) for s in lexicon.GIVEN[:8]), 24)
        self.assertEqual(len(graduation.SYSTEM), 16)
        self.assertIn('86 KB', graduation.RECORDS[13])
        self.assertIn('112 KB', graduation.SYSTEM[5])
        self.assertEqual(tuple(t.strip() for t in graduation.ANSWERS),
                         ('Yes', 'No', 'Slot 1', 'Slot 2'))
        for words, width in ((graduation.RECORDS, 24), (graduation.SYSTEM, 42)):
            for label in words:
                self.assertLessEqual(max(map(len, label.split('\r'))), width)
        for edit in (graduation.localize, graduation.titles, credits.localize):
            with self.assertRaises(ValueError):
                edit(bytearray(335*2048))


if __name__ == '__main__':
    unittest.main()
