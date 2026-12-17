"""Test the festival tables and legend strips without the disc."""
import hashlib
import struct
import unittest
from unittest.mock import patch

import exhibitions as ex
import lexicon
import menu
import scenery
import stars


class FestivalTest(unittest.TestCase):
    def test_all_festival_spans(self):
        groups = ex.read()
        self.assertEqual({k: len(v) for k, v in groups.items()},
                         {0: 12, 45: 6, 124: 69, 135: 30, 5152: 34})
        for entries in groups.values():
            for item in entries:
                with self.subTest(position=item.start):
                    self.assertEqual(len(ex.encoded(item)), item.size)
                    self.assertLessEqual(max(map(len, item.text.split('\n'))), 36)
                    if item.kind != 'essay':
                        self.assertLessEqual(item.text.count('\n'), 2)
        self.assertEqual([x.speaker for x in groups[135] if x.kind == 'guest'],
                         ['A', 'B']*6)
        self.assertEqual([x.start for x in groups[124] if x.kind == 'essay'], [0x2fd2, 0x31f5])

    def test_live_name_width(self):
        events = ex.read()
        speeches = {x.start: x for x in events[124]}
        before, after = speeches[0x4098], speeches[0x40c0]
        self.assertEqual(after.start-before.end, 5)
        for name in lexicon.NICKNAMES[8:16]:
            text = before.text + name + after.text
            self.assertLessEqual(max(map(len, text.split('\n'))), 36)
        for name in lexicon.NICKNAMES:
            self.assertLessEqual(len(name + events[5152][1].text), 36)

    def test_name_slots_and_timing(self):
        # Simulate the game looking up a date's name between two spans.
        marker = b'\x81\x75'
        name = b'\x0b\x1b\x21\x3d\0'
        src = b'\x09\x1b\x21\x48\0\x7d\x04'+marker+name+b'\x82\xa0'*10+b'\x02\x22'
        a, b = ex.read()[5152][:2]
        a = a._replace(start=7, digest=hashlib.sha256(marker).hexdigest())
        b = b._replace(start=14, digest=hashlib.sha256(src[14:34]).hexdigest())
        output = ex.localize(src, [a, b], 5152)
        self.assertEqual(len(output), len(src))
        self.assertEqual(output[:7], src[:7])
        self.assertEqual(output[9:14], name)
        self.assertEqual(output[34:], src[34:])
        for bad in (a._replace(speaker='Rika'), a._replace(kind='line'),
                    a._replace(text='x '), a._replace(digest='f'*64)):
            with self.assertRaises(ValueError):
                ex.localize(src, [bad, b], 5152)
        with self.assertRaises(ValueError):
            ex.localize(src, [a, b._replace(speaker='Rika')], 5152)

    def test_reject_bad_contestant_and_essay(self):
        groups = ex.read()
        first = next(x for x in groups[135] if x.kind == 'guest')
        essay = next(x for x in groups[124] if x.kind == 'essay')
        for item in (first._replace(text='Player B'), first._replace(speaker='C'),
                     essay._replace(text='x'*37), essay._replace(text='First\n\nThird'),
                     essay._replace(size=5)):
            with self.assertRaises(ValueError):
                ex.encoded(item)

    def test_horoscope_text_survives_layout(self):
        pointers, _ = stars.records()
        buf = bytearray(12*2048)
        for p in pointers:
            struct.pack_into('<I', buf, p, 0x104a30)
        buf[0x3d93:0x3d99] = b'Player'
        before = bytes(buf[:0x4410])
        stars.layout(buf)
        self.assertEqual(buf[:0x4410], before)
        self.assertEqual(len(buf), 12*2048)
        struct.pack_into('<I', buf, next(iter(pointers)), 0)
        with self.assertRaises(ValueError):
            stars.layout(buf)


class LegendTest(unittest.TestCase):
    def test_subtitle(self):
        self.assertEqual(scenery.SUBTITLE, 'Where We Promised to Meet')
        page = scenery.subtitle_pixels()
        self.assertEqual(len(page), 128*128)
        self.assertEqual(page[120*128:], bytes(8*128))
        self.assertLessEqual(set(page), {0, *range(244, 252)})
        for row in (0, 40, 80):
            tile = page[row*128:(row+40)*128]
            self.assertEqual(tile[:128]+tile[-128:], bytes(256))
            self.assertGreater(tile.count(251), 350)

    def test_reject_changed_art(self):
        buf = bytearray(260*2048)
        with self.assertRaisesRegex(ValueError, "logo"):
            scenery.subtitle(buf, lambda data: bytes(4))
        with self.assertRaisesRegex(ValueError, "palette"):
            scenery.darken_verse(buf)
        self.assertFalse(any(buf))

    def test_strip_bounds_and_end_flag(self):
        sheet = menu.Sheet.__new__(menu.Sheet)
        sheet.base = 0
        sheet.data = bytearray(128)
        struct.pack_into('<I', sheet.data, 20, 32)
        for i in range(3):
            struct.pack_into('<6h4B', sheet.data, 32+i*16, 0, 40*i, 128, 40,
                             128*i-140, -20, 32, 0, 0, 128 if i == 2 else 0)
        self.assertEqual(list(scenery.verse_pieces(sheet, 0))[1], (1, 0, 40, 128, 40, -12, -20))
        for pos, val in ((32, 5), (47, 128), (44, 128), (79, 0)):
            old = sheet.data[pos]
            sheet.data[pos] = val
            with self.assertRaises(ValueError):
                list(scenery.verse_pieces(sheet, 0))
            sheet.data[pos] = old

    def test_letters_require_visible_pieces(self):
        sheet = menu.Sheet.__new__(menu.Sheet)
        sheet.tiles = {i: [bytearray(128) for _ in range(128)] for i in range(4)}
        with patch.object(scenery, 'verse_pieces', return_value=[]):
            with self.assertRaisesRegex(ValueError, 'Clipped'):
                scenery.letter_verse(sheet)


if __name__ == '__main__':
    unittest.main()
