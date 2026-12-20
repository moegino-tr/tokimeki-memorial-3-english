"""Disc-free checks for the startup, EVS and memory card changes."""
import hashlib
import struct
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

import memorycard
import menu
import newyear
import options
import scenery


def sheet(*pages):
    return SimpleNamespace(tiles={n: [bytearray(128) for _ in range(128)] for n in pages})


class CardTest(unittest.TestCase):
    def test_write_preserves_controls_and_bounds(self):
        value = b'\x13\x03%c%s\x13\x07%d'
        data = bytearray(b'A'+value.ljust(24, b'\0')+b'B')
        old = bytes(data)
        for bad in (b'', b'\0', b'\x13\x03%s%c\x13\x07%d', value+b' '*15,
                    value+b'\0', value[2:], value.replace(b'\x07', b'\x08')):
            with self.assertRaises(ValueError):
                memorycard.put(data, 1, 25, bad)
            self.assertEqual(data, old)
        for a, b in ((1, 26), (1, 27), (-1, 25), (25, 25), (1, 10)):
            with self.assertRaises(ValueError):
                memorycard.put(data, a, b, value)
        result = b'\x13\x03%cName %s\x13\x07 %d'
        memorycard.put(data, 1, 25, result)
        self.assertEqual(data, b'A'+result.ljust(24, b'\0')+b'B')

    def test_auxiliary_screen(self):
        self.assertEqual(len(memorycard.NOTICES), 11)
        self.assertEqual([s for _, s in memorycard.NOTICES[-3:]],
                         ['Save?  Yes / No', 'Format card?  Yes / No', 'Load?  Yes / No'])
        self.assertEqual(memorycard.DETAILS[-1][1].count('%X'), 6)
        self.assertEqual(len(memorycard.STATUS), 16)
        data = bytearray(b'%X/%X/%X\0\0\0\0')
        with self.assertRaises(ValueError):
            memorycard.put(data, 0, len(data), '%X/%X')

    def test_reversed_table(self):
        src = b'<'+b'abc\0'*2+b'>'
        def put(addresses, words):
            data = bytearray(src)
            memorycard.labels(data, addresses, 100, 1, 9, words, 2)
            return data
        self.assertEqual(put((105, 101), ('x\ry', 'ok')), b'<ok\0\0x\ry\0>')
        for p, w in (((105,), ('x',)), ((105, 101), ('x',)),
                     ((105, 101), ('x', 'abc')), ((105, 102), ('x', 'y')),
                     ((105, 105), ('x', 'y')), ((105, 100), ('x', 'y')),
                     ((109, 101), ('x', 'y'))):
            with self.assertRaises(ValueError):
                put(p, w)

    def test_prompt_limits(self):
        self.assertEqual((len(memorycard.BOOT), len(memorycard.EDITOR), len(memorycard.VOICE)),
                         (11, 12, 17))
        for i, word in enumerate(memorycard.VOICE):
            text = ('Slot 2' if i < 6 else '')+word
            self.assertLessEqual(len(text.split('\r')), 4)
            self.assertLessEqual(max(map(len, text.split('\r'))), 25)
        self.assertIn('1381 KB', memorycard.VOICE[5])
        self.assertIn('All data will be lost.', memorycard.VOICE[4])
        for words in (memorycard.VOICE, memorycard.EDITOR, memorycard.BOOT):
            for line in words:
                self.assertTrue(line.isascii() and '\0' not in line and '\n' not in line)

    def test_wrong_source_rejected(self):
        with self.assertRaises(ValueError):
            memorycard.boot(bytearray(8192))
        with self.assertRaises(ValueError):
            memorycard.setup(bytearray(414*2048), None)
        with self.assertRaises(ValueError):
            memorycard.voice(bytearray(1424), bytes(72), None)
        memorycard.verify(b'card', hashlib.sha256(b'card').hexdigest())

    def test_file_columns(self):
        data = bytearray(0x31000)
        for i, x in enumerate((47, 47, 143, 143)):
            struct.pack_into('<3h', data, 0x2d258+16*i, 92, 24 if i == 0 else 25, x)
        bad = data.copy()
        bad[0x2d28c] = 0
        with self.assertRaisesRegex(ValueError, 'Data Select background'):
            menu.file_columns(bad)
        menu.file_columns(data)
        self.assertEqual(struct.unpack_from('<h14xh14xh14xh', data, 0x2d25c),
                         (43, 43, 147, 147))
        self.assertEqual(struct.unpack_from('<f8xf8xf8xf', data, 0x30d04),
                         (89, 193, 89, 193))
        self.assertEqual(struct.unpack_from('<f4xf4xf4xf4xf', data, 0x30f38),
                         (89, 89, 193, 89, 193))

    def test_file_labels_centered(self):
        s = sheet(3, 5)
        menu.files(s)
        for i, width in enumerate((46, 46, 46, 58, 34)):  # SAVE, COPY, LOAD, CLEAR, NEW
            band = s.tiles[3][i*25:i*25+24]
            ink = [x for row in band for x, pixel in enumerate(row) if pixel == 1]
            self.assertEqual((min(ink), max(ink)), (66-width//2, 65+width//2))

    def test_file_cursor(self):
        s = sheet(3, 5)
        for row in s.tiles[5][73:87]:
            row[54:101] = bytes(range(1, 48))
        menu.files(s)
        for row in s.tiles[5][73:87]:
            self.assertEqual(row[54:73], bytes(19))
            self.assertEqual(row[73:120], bytes(range(1, 48)))
            self.assertEqual(len(row), 128)
        s = sheet(2, 4, 5)
        s.strip = Mock()
        options.evs(s)
        s.strip.assert_called_once_with(37, 1, 0, 108, 74, 12, 1, 31, 4, first=1)
        self.assertFalse(any(any(row[:27]) for row in s.tiles[2][:14]))
        self.assertTrue(any(9 in row for row in s.tiles[2][:14]))

    def test_ceremony_sign(self):
        header = struct.pack('<4I', 16, 104, 128, 1168).ljust(144, b'\0')
        data = header+b''.join(struct.pack('<4B', i, i, i, 128) for i in range(256))
        pal = tuple(scenery.palette(data))
        self.assertEqual((pal[8][0], pal[16][0], pal[24][0]), (16, 8, 24))
        w = 3*256
        before = bytearray(b'\xff'*(w*80))
        for y in range(30, 60):
            before[y*w+210:y*w+490] = bytes(280)
        page = newyear.Card(bytes(before), w, 80, pal)
        scenery.letter(page)
        self.assertEqual(len(before), len(page.buf))
        edited = [divmod(i, w) for i, pair in enumerate(zip(before, page.buf))
                  if pair[0] != pair[1]]
        self.assertTrue(edited)
        self.assertTrue(all(16 <= y < 74 and 153 <= x < 604 for y, x in edited))


if __name__ == '__main__':
    unittest.main()
