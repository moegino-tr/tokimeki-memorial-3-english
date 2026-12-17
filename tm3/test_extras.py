"""Disc-free checks for Extras and the diary script format."""
import collections
import csv
import hashlib
import struct
import tempfile
import unittest
from pathlib import Path

import bios
import extras
import lexicon
import monologues as books


class Diaries(unittest.TestCase):
    @staticmethod
    def entries(name):
        with (books.ROOT/(name+'.csv')).open(encoding='utf8', newline='') as f:
            return list(csv.reader(f))

    def test_all_pages(self):
        missing = {'rika': {109, 123}, 'chitose': {181, 230}, 'hotaru': {37, 129, 130}}
        commands = collections.Counter()
        seen = 0
        for girl, _, count in books.BOOKS:
            rows = self.entries(girl)
            self.assertEqual(rows[0], ['id', 'source_sha256', 'english'])
            ids = [int(row[0]) for row in rows[1:]]
            self.assertEqual(len(ids), count)
            self.assertEqual(sorted(set(ids)), ids)
            self.assertEqual(set(range(1, ids[-1]+1))-set(ids), missing.get(girl, set()))
            for index, digest, text in rows[1:]:
                seen += 1
                self.assertRegex(digest, '^[a-f0-9]{64}$')
                lines = books.wrap(text)
                self.assertEqual(' '.join(lines), text)
                self.assertLessEqual(len(lines), 26)
                self.assertTrue(all(books.width(row) <= 44 for row in lines))
                tags = books.TOKEN.findall(text)
                for hide, tag in books.HIDDEN.items():
                    if hide in tags:
                        self.assertIn(tag, tags, (girl, index))
                commands.update(books.HIDDEN.get(t, t) for t in tags)
        self.assertEqual(seen, 1620)
        self.assertEqual(commands, {
            '{name}': 2384, '{mail}': 60, '{family}': 1, '{given}': 1,
            '{mari}': 2, '{dance}': 6, '{note}': 6, '{icon0}': 1, '{icon1}': 4,
            '{icon2}': 1, '{icon3}': 4, '{icon4}': 127,
        })

    def test_headings(self):
        rows = self.entries('titles')
        self.assertEqual(rows[0], ['offset', 'source_sha256', 'english'])
        self.assertEqual(len(rows), 312)
        self.assertEqual(len({int(row[0], 16) for row in rows[1:]}), 311)
        for offset, digest, caption in rows[1:]:
            self.assertTrue(books.LABELS <= int(offset, 16) < books.FIRST)
            self.assertRegex(digest, '^[a-f0-9]{64}$')
            self.assertRegex(caption, '^[ -z]{1,28}$')
        self.assertLessEqual(sum(len(t)+1 for _, _, t in rows[1:]), books.PROGRAM-books.LABELS)
        self.assertLessEqual(len(books.NARROW)*4, books.FIRST-books.PROGRAM)
        for i in range(8):
            title = lexicon.GIVEN[i]+' '+lexicon.FAMILY[i]
            art = books.banner(title, compact=i == 4)
            self.assertEqual(len(art), 112)
            self.assertEqual({len(row) for row in art[:56]}, {64 if i == 4 else 128})
            self.assertEqual({len(row) for row in art[56:]}, {128})

    def test_layout_and_commands(self):
        for text in ('', 'two  spaces', ' {mail}', 'Name\n', 'é', '{bogus}', 'a'*45):
            with self.assertRaises(ValueError):
                books.wrap(text)
        for text in (' '.join(['a'*40]*27), ' '.join(['{mail:hide}he']*60)):
            with self.assertRaisesRegex(ValueError, 'too long'):
                books.encode(text, books.COMMANDS['{mail}']*text.count('{mail:hide}'))
        name, mail = (books.COMMANDS[t] for t in ('{name}', '{mail}'))
        for text in ('{name} alone', '{mail} {name}', '{name} {mail} {mail}'):
            with self.assertRaisesRegex(ValueError, 'Expected'):
                books.encode(text, name+mail)
        self.assertEqual(books.encode('{name}.', name), name+b'\xce.')
        actual = books.encode('{name} says {name:hide}he knows.', name*2)
        self.assertIn(books.MUTE+name+books.MUTE, actual)
        self.assertEqual(books.width('{name:hide}he'), 2)
        self.assertEqual(books.width('{mail}-san'), 24)
        dance = books.COMMANDS['{dance}']+b'ABC'+books.DANCE_END
        self.assertEqual(books.encode('{dance}', dance), dance)

    def test_source_keys(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td)/'sample.csv'
            header = 'id,source_sha256,english\n'
            row = '1,'+hashlib.sha256(b'original').hexdigest()+',Hello\n'
            f.write_text(header+row)
            self.assertEqual(books.load(f, 'id', {1: b'original'}), {1: 'Hello'})
            with self.assertRaises(ValueError):
                books.load(f, 'id', {1: b'changed'})
            for body in ('', row+row, row.replace('Hello', ''), row.replace('Hello', 'A,B')):
                f.write_text(header+body)
                with self.assertRaises(ValueError):
                    books.load(f, 'id', {1: b'original'})

    def test_switch(self):
        # The table uses addresses relative to each selector,
        # skips ID two, and ends with a fixed default and end marker.
        data = bytearray(131)
        for slot, index in enumerate((1, 3, 255)):
            struct.pack_into('<BI', data, slot*5, index, 15+slot*45)
        data[115:] = b'End of scene\r\0!!'
        for p in (65, 115):
            data[p-9:p] = books.STOP+struct.pack('<BBIB', 2, 34, 129-(p-6), 0)
        copy = bytes(data)
        for wrong in ({1: 'A'}, {1: 'A', 2: 'B', 3: 'C'}):
            with self.assertRaisesRegex(ValueError, 'page IDs'):
                books.book(bytearray(copy), 'test', 0, 2, wrong)
        spare = books.book(data, 'test', 0, 2, {1: 'Here.', 3: 'There.'})
        self.assertGreater(spare, 0)
        starts = books.table(data, 0, 2)
        self.assertEqual([k for k, _ in starts], [1, 3, 255])
        self.assertEqual(starts[-1][1], 115)
        self.assertEqual(data[115:], copy[115:])
        for end in (starts[1][1], 115-spare):
            self.assertEqual(data[end-9:end-5], books.STOP+b'\x02\x22')
            self.assertEqual(struct.unpack_from('<I', data, end-5)[0]+end-6, 129)
        for pos in (5, 10, 127):
            bad = bytearray(copy)
            bad[pos] = 1
            with self.assertRaises(ValueError):
                books.table(bad, 0, 2)


class Extras(unittest.TestCase):
    def test_character_cards(self):
        lengths = (17, 17, 17, 17, 16, 13, 17, 16, 14, 13, 12, 4)
        self.assertEqual(len(bios.NAMES), 12)
        self.assertEqual(len(bios.FACTS), 11)
        for i, count in enumerate(lengths):
            text = list(bios.lines(i))
            self.assertEqual(len(text), count+1)
            self.assertEqual(text[-1], '')
            self.assertEqual(text[0].strip(), bios.NAMES[i])
            self.assertTrue(all(t.isascii() and len(t) <= 32 for t in text))
            if i < 11:
                self.assertEqual(text[7], ' ')
                self.assertTrue(all(len(t) <= 28 for t in text[1:7]))
            if i < 10:
                self.assertEqual(bios.NAMES[i], lexicon.GIVEN[i]+' '+lexicon.FAMILY[i])
                self.assertIn(str(bios.FACTS[i][3]), text[4])
        self.assertEqual(bios.NAMES[-2:], ('??? Mori', 'Prototype Two'))

    def test_sound_catalog(self):
        self.assertEqual(len(extras.TRACKS), 112)
        self.assertEqual(extras.TRACKS[:2], ('Title/Seven Rainbow', 'Name Entry'))
        self.assertEqual(extras.TRACKS[58], 'The Color of the Rose...')
        self.assertIn('Monster', extras.TRACKS[71])
        self.assertEqual(extras.TRACKS[80], 'Confession/Hero')
        self.assertEqual(extras.TRACKS[90], 'Minigames - Title / Partner')
        self.assertEqual(extras.TRACKS[-1], 'Pillow Fight - Loss')
        self.assertTrue(all(0 < len(t) <= 28 for t in extras.TRACKS))
        data = bytearray(extras.END+32)
        for i in range(112):
            struct.pack_into('<4I', data, extras.TUNES+16*i,
                             0x100000+extras.SONGS+5*i, i, 2*i, 3*i)
        old = bytes(data)
        extras.catalog(data)
        for i, title in enumerate(extras.TRACKS):
            a = extras.TUNES+i*16
            start = struct.unpack_from('<I', data, a)[0]-0x100000
            self.assertEqual(data[start:data.index(0, start)], title.encode())
            self.assertEqual(data[a+4:a+16], old[a+4:a+16])
        self.assertEqual(data[extras.END:], old[extras.END:])
        with self.assertRaises(ValueError):
            extras.catalog(bytearray(len(data)))

    def test_caption_limits(self):
        self.assertEqual(len(extras.SUBTITLES), 11)
        self.assertLessEqual(sum(len(s)+1 for s in extras.SUBTITLES), 0x1a0)
        for text in extras.SUBTITLES:
            self.assertTrue(text.isascii() and text.isprintable() and text == text.strip())
            self.assertTrue(0 < len(text) <= 48)
        with self.assertRaises(ValueError):
            extras.subtitles(bytearray(260*2048))

    def test_numbered_messages(self):
        for i, fmt in ((3, 'No.10%s'), (8, 'No.10%s'), (11, 'Move 10 to 10%s'),
                       (12, 'Swap 10 & 10%s'), (13, 'No.10%s')):
            msg = fmt % extras.MESSAGES[i-1]
            self.assertTrue(all(len(t) <= 24 for t in msg.split('\r')))
            self.assertIn('?', msg)
        self.assertIn('Overwrite', extras.MESSAGES[12])
        self.assertIn('86 KB', extras.MESSAGES[16])

    def test_strip_preserves_palette_and_end_flags(self):
        class Stub:
            base = 0
            data = bytearray(32)+bytearray([0]*13+[57, 0, 0]+[0]*13+[57, 0, 128])

            def word(self, offset):
                return 32
        sheet = Stub()
        extras.assign(sheet, 1, 0, 2, 10, 40, 184, 16, -92, -8, split=True, x=16)
        for i in range(2):
            self.assertEqual(struct.unpack_from('<6h4B', sheet.data, 32+16*i),
                             (16, 40+16*i, 92, 16, -92+92*i, -8, 64, 57, 0, 128*i))
        for page, y in ((7, 40), (10, 100)):
            with self.assertRaises(ValueError):
                extras.assign(sheet, 1, 0, 2, page, y, 184, 16, -92, -8, split=True)
