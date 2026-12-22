"""Controller option, scene lettering and reserved name fields, without a disc."""
import io
import struct
import unittest
from pathlib import Path
from unittest.mock import patch

import dialogue
import chapters
import lexicon
import newyear
import notices
import placards
import school
import sceneart
import scenery
import signs
import story
import models


class SignTest(unittest.TestCase):
    def test_model_indexes(self):
        self.assertEqual(len(models.SOURCES), 162)
        jobs = [i for count, digest, specs in models.SOURCES.values() for i in specs]
        self.assertEqual(len(jobs), 210)
        for pos, palette, w, h, name in jobs:
            self.assertLessEqual(pos+((w+7) & ~7)*h, palette-32)
            self.assertEqual((pos | palette) & 15, 0)
        with self.assertRaises(ValueError):
            models.replacements(io.BytesIO(), 0, story.checksum)

    def test_shirt_names(self):
        # Check the printed surname as a whole. Some are split across
        # two independent textures and two names begin with "Shi".
        counts = {}
        for _, _, specs in models.SOURCES.values():
            name = ''.join(label.split()[1] for _, _, _, _, label in specs
                           if label.startswith(('left ', 'right ', 'chest ')))
            if name:
                counts[name] = counts.get(name, 0)+1
        self.assertEqual(counts, {
            'Aizawa': 2, 'Tachibana': 2, 'Izumi': 2, 'Watarai': 2, 'Oda': 2,
            'Shiratori': 2, 'Kawai': 2, 'Shinjo': 8, 'Yabe': 2, 'Makihara': 2,
        })

    def test_model_padding(self):
        data = bytearray(5600)
        # A 53 by 77 note, backed by 56 pixels on every row.
        pos, table = 48, 4400
        spec = pos, table, 53, 77, 'agenda'
        struct.pack_into('<I6H4I', data, pos-32, 191, 0, 0, 53, 77, 8, 0,
                         4312, 4328, 0, 0x99000000)
        struct.pack_into('<I6H4I', data, table-32, 191, 0, 0, 0, 0, 0, 0,
                         1024, 1040, 0, 0x99000000)
        data[table:table+8] = bytes((0, 0, 0, 128, 245, 245, 244, 128))
        for y in range(77):
            a = pos+y*56
            data[a:a+56] = b'\1'*53+b'\xb5'*3
        data[pos+22*56+10] = 0
        old = bytes(data)
        models.paint(data, spec)
        self.assertNotEqual(old, data)
        for y in range(77):
            a = pos+y*56
            data[a:a+53] = old[a:a+53]
        self.assertEqual(old, data)
        for index in (pos-24, pos-16, table-32, table+3):
            damaged = bytearray(old)
            damaged[index] ^= 1
            with self.assertRaises(ValueError):
                models.paint(damaged, spec)

    def test_jersey_numbers(self):
        original = b'\1'*(56*3) + bytes(56*15) + b'\2'*(56*38)
        for _, _, specs in models.SOURCES.values():
            for _, _, w, h, label in specs:
                if not label.startswith('back '):
                    continue
                p = newyear.Card(original, w, h, [(235, 235, 235), (110, 30, 30), (30, 30, 130)])
                models.uniform(p, *label.split())
                self.assertEqual(p.buf[w*20:], original[w*20:])

    def test_classroom_spacing(self):
        self.assertEqual(school.CLASSMATES, tuple(0x4c5d97+25*i for i in range(8)))
        self.assertEqual(dialogue.padding(2), b'\xce\x02')
        self.assertLessEqual(len(lexicon.payload()), lexicon.SIZE)

    def test_board_titles(self):
        self.assertEqual(tuple(' '.join(s for s, y, h in lines) for lines in placards.TITLES),
                         ('Speech Contest', 'Granny and Me', 'My Research', 'My Dream',
                          'My Club and I', 'Looking Back'))
        raw = bytearray(placards.RAW)
        for start in placards.FACES:
            struct.pack_into('<4HI', raw, start-24, 64, 128, 8, 0, 8192)
            palette = start+8192+32
            raw[palette:palette+8] = bytes((244, 244, 233, 128, 0, 0, 0, 128))
        raw[0x7760:0x7b60] = raw[0xa000:0xa400]
        old = bytes(raw)
        placards.paint(raw)
        self.assertEqual(raw[0x3720:0x5720], raw[0x7fe0:0x9fe0])
        raw[0x3720:0x5720] = old[0x3720:0x5720]
        for start in placards.FACES:
            face = raw[start:start+8192]
            self.assertEqual(set(face), {0, 1})
            self.assertGreater(face.count(1), 120)
            self.assertEqual(face[:512]+face[-512:], bytes(1024))
            raw[start:start+8192] = old[start:start+8192]
        self.assertEqual(raw, old)

    def test_invalid_artwork(self):
        for writer in (signs.replacements, placards.replacements):
            with self.assertRaises(ValueError):
                writer(io.BytesIO(), story.checksum)
        with self.assertRaises(ValueError):
            placards.paint(bytearray(placards.RAW))
        with self.assertRaises(ValueError):
            signs.strips(bytes(4096))

    def test_artwork_edges(self):
        self.assertEqual(signs.edge(((2, 5), (6, 9)), 4), 7)
        with self.assertRaises(ValueError):
            signs.edge(((2, 5), (6, 9)), 12)
        self.assertEqual(len(signs.SOURCES), 16)
        self.assertTrue(set(signs.RAIN+signs.NIGHT) <= signs.SOURCES.keys())

    def test_new_backgrounds(self):
        self.assertEqual(len(notices.SOURCES), 25)
        self.assertFalse(signs.SOURCES.keys() & notices.SOURCES.keys())
        self.assertLess(set(notices.UMBRELLA), set(notices.RAIN))
        self.assertLess(set(notices.RAIN), notices.SOURCES.keys())
        # Skip real artwork and try one example of each layout on blank
        # paper. A marker at the edge must survive all the lettering.
        colors = [(i, i, i) for i in range(256)]
        raw = bytes(range(256))+b'\xff'*(640*448-256)
        for sector in (3667, 11413, 33483, 33911, 46759, 46822, 46887, 61146, 71916):
            with self.subTest(sector=sector):
                page = newyear.Card(raw, 640, 448, colors)
                notices.translate(page, sector)
                self.assertEqual(len(page.buf), len(raw))
                self.assertEqual(page.buf[:640], raw[:640])
                self.assertNotEqual(page.buf, raw)
                if sector == 33911:
                    i = 144*640+248
                    self.assertEqual(page.buf[i:i+23], raw[i:i+23])

    def test_extra_signs(self):
        groups = sceneart.BACKGROUNDS
        self.assertEqual(len(groups), 184)
        self.assertFalse(groups.keys() & (signs.SOURCES.keys() | notices.SOURCES.keys()))
        self.assertEqual(len({i for i, size, sha in groups.values()}), 184)
        for sector, (i, size, sha) in groups.items():
            self.assertGreater(size, 1)
            self.assertRegex(sha, r'^[a-f0-9]{64}$')
            if i not in (7, 45, 110, 111, 116, 117, 118, 119, 121, 123, 124, 125,
                         128, 196, 203, 204, 205, 208, 214, 216, 220, 226, 240, 244,
                         245, 246, 247, 267, 287, 291, 309, 313, 325, 327, 338, 344,
                         357, 380, 407, 436, 440, 448, 450, 453, 455, 466, 468, 473,
                         475, 479, 480, 483, 484, 488, 489, 499, 505, 508, 509, 510, 511,
                         525, 526,
                         528, 529, 534, 540, 606, 609, 629, 633, 644, 707, 711, 719,
                         721, 723, 741, 793, 799, 802, 806, 820, 843, 861, 879, 880,
                         881, 887, 888, 889):
                continue
            with self.subTest(sector=sector):
                width = {793: 1024, 888: 1280}.get(i, 640)
                colors = [(j, j, j) for j in range(256)]
                raw = bytes(range(256)) + b'\xbc' * (width*448-256)
                card = newyear.Card(raw, width, 448, colors)
                sceneart.plan(card, i)
                self.assertEqual(len(card.buf), len(raw))
                self.assertNotEqual(card.buf, raw)
                self.assertEqual(card.buf[:48], raw[:48])
                if i == 110:
                    for y in range(211, 219):
                        a = 640*y+137
                        self.assertEqual(raw[a:a+9], card.buf[a:a+9])
                if i in (466, 467, 468, 802):
                    for y in range(216, 226):
                        a = 640*y+114
                        self.assertEqual(raw[a:a+5], card.buf[a:a+5])
                if i == 629:
                    self.assertEqual(card.buf[157*640+203], raw[157*640+203])
                if i == 633:
                    self.assertEqual(card.buf[160*640+42], raw[160*640+42])
                if i == 888:
                    self.assertNotEqual(card.buf[40*1280:60*1280], raw[40*1280:60*1280])
        with self.assertRaises(ValueError):
            sceneart.plan(None, -1)

    def test_panorama_layouts(self):
        for count, directory, first in ((5, 1168, 1232), (8, 1216, 1328), (10, 1248, 1376)):
            data = bytearray(4096)
            struct.pack_into('<4I', data, 0, 16, directory-1064, directory-1040, directory)
            for i in range(256):
                struct.pack_into('<4B', data, directory-1024+4*i, i, 1, 2, 128)
            colors = tuple(scenery.palette(data))
            self.assertEqual(colors[8], (16, 1, 2))
            self.assertEqual(colors[255], (255, 1, 2))
            struct.pack_into('<I', data, directory, count)
            positions = [first+128*i for i in range(count)]
            for i, start in enumerate(positions):
                struct.pack_into('<I4H', data, directory+4+12*i, start, 1, 1, 128, 448)
            self.assertEqual(signs.strips(data), positions+[4092])
            data[directory] += 1
            with self.assertRaisesRegex(ValueError, 'strip count'):
                signs.strips(data)
            data[directory] -= 1
            data[directory+4] += 1
            with self.assertRaisesRegex(ValueError, 'positions'):
                signs.strips(data)

    def test_letter_matches_all_quotations(self):
        digest = 'c1df0c0ad30087980faf002dab9f823a417eddc6b2b2c051070182797c8eb48a'
        quotes = [r.text for rows in chapters.index().values() for r in rows if r.digest == digest]
        lines = ["I'll be waiting for you", "on Legend Hill this evening."]
        self.assertEqual(quotes, [': ("'+'\n'.join(lines)+'"\n...Huh?)']*9)
        with patch.object(newyear.Card, 'pen') as pen:
            notices.legend(newyear.Card(bytes(640*448), 640, 448, [(255, 255, 255)]))
            self.assertEqual([call.args[0] for call in pen.call_args_list], lines)

    def test_controller_site_is_guarded(self):
        with self.assertRaisesRegex(ValueError, 'controller mode'):
            story.play_controller(io.BytesIO(bytes(804000)))

    def test_build_modes(self):
        original = io.BytesIO(b'aaaaaaaa')
        def emit(iso, *, play, first_name_left):
            patches = {2: b'bbbb'} if play else {}
            if first_name_left:
                patches[6] = b'cc'
            return patches
        import tempfile
        with tempfile.TemporaryDirectory() as temp, patch.object(story, 'replacements', emit):
            for options, expected in (
                    ({}, b'aaaaaaaa'), ({'play': True}, b'aabbbbaa'),
                    ({'first_name_left': True}, b'aaaaaacc'),
                    ({'play': True, 'first_name_left': True}, b'aabbbbcc')):
                output = Path(temp)/expected.decode()
                original.seek(0)
                with patch('builtins.print'):
                    story.build(original, output, **options)
                self.assertEqual(output.read_bytes(), expected)
                self.assertEqual(original.getvalue(), b'aaaaaaaa')
