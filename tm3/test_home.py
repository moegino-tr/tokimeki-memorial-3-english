"""Disc-free checks for the school profiles, hobby scripts and the PC."""
import random
import struct
import unittest
from unittest.mock import patch

import activities
import atp
import dialogue
import gameweb
import hobbies
import inventory
import lexicon
import options
import profiles
import stars
import story
import watcher
import webart


class HomeTest(unittest.TestCase):
    def test_greedy_streams(self):
        rng = random.Random(65080)
        noise = bytes(rng.randrange(256) for _ in range(4200))
        for data in (b'', b'Q', b'aa', b'ab'*350, b'\0'*4098,
                     bytes(range(256))*5, noise, noise+noise[105:361],
                     noise[:256]+noise[:2], noise[:257]+noise[:2]):
            packed = atp.encode(data, quick=True)
            self.assertEqual(atp.decode(packed, len(data)), data)
            self.assertFalse(packed[8:].startswith(atp.EXTENDED) and data)
            with self.assertRaises(ValueError):
                atp.decode(packed[:-1], len(data))

    def test_hobby_order(self):
        self.assertEqual(tuple(map(len, hobbies.ACTIONS)),
                         (12, 4, 9, 12, 17, 13, 17, 2, 2, 20, 5, 31, 1))
        self.assertEqual(len(hobbies.CATEGORIES), len(hobbies.TABS))
        self.assertEqual(len(hobbies.TABS), 13)
        words = [w for group in hobbies.ACTIONS for w in group]
        self.assertEqual(len(words), 145)
        self.assertEqual(words[0], 'Get a gardening guide')
        self.assertEqual(words[-1], 'Surf the web')
        self.assertEqual(words[33:37], ['Write poetry', 'Write a fairy tale',
                                        'Write a mystery', 'Write a romance'])
        self.assertEqual(hobbies.SUBJECTS, lexicon.FAMILY[:8])
        words.extend(hobbies.CATEGORIES)
        self.assertLessEqual(sum(len(w.encode('ascii'))+1 for w in words),
                             hobbies.LAST-hobbies.FIRST)
        self.assertTrue(all(1 <= len(w) <= 32 for w in words))
        with self.assertRaisesRegex(ValueError, "Unexpected hobby table"):
            hobbies.notebook(bytearray(hobbies.LAST))

    def test_cd_names(self):
        # The inventory starts with idols. The hobby notebook and the
        # result scripts put classical music first.
        catalog = hobbies.ACTIONS[11]
        for i, address in enumerate((0x30026, 0x3046e, 0x3092e)):
            for j, (item, offset) in enumerate(((143, 0), (145, 0x70), (147, 0xd8),
                                                  (139, 0x140), (141, 0x1a8))):
                name = inventory.ITEMS[item-1+10*i][0]
                self.assertEqual(catalog[1+10*i+j], 'Buy '+name)
                self.assertEqual(catalog[6+10*i+j], 'Listen to '+name)
                self.assertEqual(hobbies.LINES[address+offset][1],
                                 ': I played all of '+name+'!')

    def test_unlock_messages(self):
        self.assertEqual((len(hobbies.LINES), len(hobbies.NOTICES)), (142, 16))
        end = hobbies.LAST
        for p, (size, label) in sorted((hobbies.LINES | hobbies.NOTICES).items()):
            self.assertGreaterEqual(p, end)
            end = p+size
            if p in hobbies.NOTICES:
                self.assertLessEqual(2*len(label), size)
            else:
                data = lexicon.encode(label)
                self.assertLessEqual(len(data), size)
                self.assertEqual(len(data+dialogue.padding(size-len(data))), size)
        self.assertLessEqual(end, 0x312c0)

    def test_articles(self):
        self.assertEqual(len(gameweb.SITES), 31)
        self.assertEqual(len(gameweb.HEADERS), 35)
        self.assertEqual(gameweb.SITES[7], 'Moon Drops')
        self.assertEqual(len(gameweb.STORIES), 101)
        self.assertEqual(len(watcher.ISSUES), 12)
        self.assertTrue(set(watcher.ISSUES) <= webart.PAGES.keys())
        self.assertTrue(all(len(story.lettering(w)) <= 20 for w in gameweb.SITES))
        total = 0
        for text in gameweb.STORIES:
            raw = gameweb.article(text)
            self.assertEqual(raw.count(b'\n'), 1)
            self.assertNotIn(b'\r', raw)
            self.assertNotIn(b'\0', raw)
            self.assertLessEqual(max(map(len, text.splitlines())), 36)
            total += len(raw)+1
        self.assertLessEqual(total, 0x1ba8)
        with self.assertRaises(ValueError):
            gameweb.article("A single line.")
        with patch.object(lexicon, 'encode', return_value=b'\xd0\x0a'):
            self.assertEqual(gameweb.article("One\nTwo"),
                             dialogue.encode("One")+b'\n'+dialogue.encode("Two"))

    def test_profile_tables(self):
        pool, refs = profiles.notes()
        self.assertEqual(len(pool), 0x840)
        self.assertEqual(len(profiles.NOTES), 30)

        def read(data, i):
            pos = struct.unpack_from('<I', data, i*4)[0]-0x4f6198
            self.assertTrue(44 <= pos < len(pool))
            return pool[pos:pool.index(0, pos)]

        for i, (given, family) in enumerate(zip(lexicon.GIVEN, lexicon.FAMILY), 1):
            label = read(pool, i)
            self.assertEqual(label[:4], profiles.BLACK)
            self.assertEqual(label[4:].strip().decode(), f'{given} {family}')
        for i, line in enumerate(word for pair in profiles.NOTES for word in pair):
            self.assertEqual(read(refs, i), profiles.BLUE+line.encode('ascii'))
        with patch.object(profiles, 'NOTES', (('Too long'*6, 'Two'),)):
            with self.assertRaises(ValueError):
                profiles.notes()

    def test_exam_board(self):
        pool, refs = profiles.notes()
        # Every string ends before the scoreboard code in the same block.
        code = 0x4f6920-0x4f6198
        addresses = struct.unpack_from('<10I', pool, 4)+struct.unpack('<60I', refs)
        for address in addresses:
            start = address-0x4f6198
            self.assertTrue(44 <= start < code)
            self.assertIn(0, pool[start:code])
        self.assertEqual(len(pool)-code, 184)
        for pc in (0x2a0fa8, 0x2a13a4):
            self.assertEqual(profiles.BOARD_EDITS[pc], (0x0c0abcdb, 0x0c13da48))
        with patch.object(profiles, 'NAMES_ON_BOARD', profiles.NAMES_ON_BOARD+(0,)):
            with self.assertRaises(ValueError):
                profiles.notes()

    def test_profile_dates(self):
        tile = [bytearray([5])*128 for y in range(128)]
        profiles.date_stamps(tile)
        # The small digits live directly beside these signs.
        ink = []
        for x, y in ((104, 64), (112, 64), (112, 32), (120, 32), (120, 64)):
            cell = [row[x:x+8] for row in tile[y+12:y+32]]
            ink.append([(i, j) for j, row in enumerate(cell)
                        for i, pixel in enumerate(row) if pixel == 2])
        self.assertTrue(ink[0] and ink[2] and ink[4])
        self.assertEqual(ink[0], ink[1])
        self.assertEqual(ink[3], [])
        self.assertLess(ink[0][-1][0], ink[0][0][0])
        self.assertEqual(sum(row.count(5) for row in tile), 128*128-5*8*20)

    def test_option_slots(self):
        self.assertEqual(len(options.TABS), 10)
        self.assertEqual(len(options.CAPTIONS), 35)
        self.assertEqual(sum(len(s[-1]) for s in options.SHEETS), 9)
        with self.assertRaises(ValueError):
            options.setup(bytearray(414*2048))
        for start, value in options.CAPTIONS.items():
            self.assertEqual(start % 8, 0)
            self.assertNotIn('\0', value)
            self.assertTrue(value.isascii())

    def test_minigames(self):
        self.assertEqual(tuple(map(len, (activities.FROGS, activities.BOWLING,
                                         activities.MAZE, activities.PILLOWS))),
                         (11, 22, 15, 14))
        self.assertEqual(len(activities.PRIZES), 21)
        for item in activities.PRIZES:
            self.assertLess(len(story.lettering(inventory.ITEMS[item-1][0])), 32)
        for sector, (size, _) in activities.SOURCES.items():
            data = bytearray(size*2048)
            offsets = sorted((activities.DIRECT | activities.SCRIPT).get(sector, {}))
            for i, offset in enumerate(offsets):
                end = offsets[i+1] if i+1 < len(offsets) else offset+64
                data[offset:end-1] = b'?'*(end-offset-1)
            if sector == 3797:
                data[0x25a80] = 63
                with self.assertRaisesRegex(ValueError, 'Pillow Fight'):
                    activities.pillow_title(data)
                for start, x in ((0x22b20, 140), (0x23f58, 125), (0x240e0, 125)):
                    for j, dx in enumerate((0, 80, 160, 250, 360)):
                        struct.pack_into('<2I', data, start+24*j, x+dx, 60)
            if sector in activities.PRIZE_TABLES:
                start = activities.PRIZE_TABLES[sector]
                for i in range(21):
                    data[start+i*32] = 63
            activities.fill(data, sector, story.lettering)
            self.assertEqual(len(data), size*2048)
            if sector == 3797:
                self.assertEqual(data[0x25a80:0x25aa0], b"Pick a mode... *yawn*".ljust(32, b'\0'))
                for start, offset in ((0x22b20, 15), (0x23f58, 0), (0x240e0, 0)):
                    xy = [struct.unpack_from('<II', data, start+24*j) for j in range(5)]
                    self.assertEqual(xy, [(x+offset, 60) for x in (145, 207, 275, 381, 467)])
        for value in (b'', b'too long', b'a\0b'):
            with self.assertRaises(ValueError):
                activities.put(bytearray(b'A'+bytes(7)), 0, value)
        with self.assertRaises(ValueError):
            activities.put(bytearray(b'abc\0def\0'), 0, b'hello')

    def test_horoscopes(self):
        pointers, pool = stars.records()
        self.assertEqual(len(pool), 0x57f8-0x4a30)
        self.assertEqual(len(stars.READINGS), 17)
        self.assertEqual(sum(map(len, stars.READINGS)), 136)
        self.assertEqual(len(pointers), 136+22+9)
        for p, a in pointers.items():
            i = a-0x104a30
            self.assertTrue(0 <= i < len(pool))
            value = pool[i:pool.index(0, i)]
            self.assertTrue(value)
            if p < 0x4698:
                self.assertLessEqual(len(value), 32)
                self.assertEqual(len(value) % 2, 0)
        with patch.object(stars, 'READINGS', stars.READINGS[:-1]):
            with self.assertRaisesRegex(ValueError, 'Missing horoscope'):
                stars.records()
        with patch.object(stars, 'READINGS', (('x'*33,)*9, *stars.READINGS[1:])):
            with self.assertRaisesRegex(ValueError, 'Long horoscope'):
                stars.records()


class WebTest(unittest.TestCase):
    @staticmethod
    def page():
        # Nonzero gaps, a recognizable last half-strip, and enough extra
        # space to exercise both ways that the patch can store the new art.
        raw = [bytes([i])*webart.SIZE for i in range(4)]
        raw.append((b'\4'*64+b'\xe1'*64)*320)
        pictures = [atp.encode(t, quick=True)[8:] for t in raw]
        sizes = tuple(len(p)+32 for p in pictures)
        data = bytearray(b'\x6a'*(4*2048))
        struct.pack_into('<4I', data, 8, 128, 1168, 1, 24)
        struct.pack_into('<I', data, 1168, 5)
        offset = 1232
        for i, (p, n) in enumerate(zip(pictures, sizes)):
            struct.pack_into('<I4H', data, 1172+12*i, offset, 1, 1, 128, 320)
            data[offset:offset+n] = p.ljust(n, b'\0')
            offset += (n+15) & ~15
        data[-4:] = story.checksum(data[:-4])
        return data, sizes

    def test_viewport(self):
        data, sizes = self.page()
        with patch.dict(webart.PAGES, {0: (4, sizes)}):
            def paint(_, page):
                self.assertEqual(page.sample(575, 319), 4)
                page.fill((512, 0, 576, 320), 2)
                with self.assertRaises(ValueError):
                    page.fill((574, 0, 577, 1), 0)

            new = list(webart.render(0, data, paint))
            output = webart.repack(0, data, new, story.checksum)
            pos, n = list(webart.strips(0, output))[-1]
            tile = atp.decode(webart.HEADER+output[pos:pos+n], webart.SIZE)
            self.assertEqual(tile, (b'\2'*64+b'\xe1'*64)*320)
            self.assertEqual(output[:pos], data[:pos])
            self.assertEqual(output[pos+n:-4], data[pos+n:-4])
            self.assertEqual(output[-4:], story.checksum(output[:-4]))
            with self.assertRaisesRegex(ValueError, 'Invalid web artwork'):
                list(webart.render(0, data, lambda _, p: None))
            with self.assertRaisesRegex(ValueError, 'Invalid web artwork'):
                list(webart.render(0, data, lambda _, p: p.fill((0, 0, 1, 1), 225)))

    def test_borrow_space(self):
        data, sizes = self.page()
        with patch.dict(webart.PAGES, {0: (4, sizes)}):
            slots = list(webart.strips(0, data))
            end = sum(slots[-1])
            codes = [data[p:p+n-32] for p, n in slots]
            codes[0] += b'\0'*64
            result = webart.repack(0, data, codes, story.checksum)
            self.assertEqual(result[:1172], data[:1172])
            self.assertEqual(result[end:-4], data[end:-4])
            self.assertEqual(result[-4:], story.checksum(result[:-4]))
            for i, code in enumerate(codes):
                offset, = struct.unpack_from('<I', result, 1172+12*i)
                self.assertEqual(offset % 16, 0)
                self.assertEqual(result[offset:offset+len(code)], code)
                self.assertLessEqual(offset+len(code), end)
            self.assertNotEqual(struct.unpack_from('<I', result, 1184)[0], slots[1][0])
            with self.assertRaises(ValueError):
                webart.repack(0, data, codes[:-1], story.checksum)
            with self.assertRaises(ValueError):
                webart.repack(0, data, [bytes(2000)]*5, story.checksum)
            data[1172] ^= 16
            with self.assertRaises(ValueError):
                list(webart.strips(0, data))

    def test_web_directory(self):
        self.assertEqual(len(webart.PAGES), 129)
        end = 0
        for sector, (count, lengths) in sorted(webart.PAGES.items()):
            self.assertLessEqual(end, sector)
            end = sector+count
            self.assertEqual(len(lengths), 5)
            used = 1232 + sum((n+15) & ~15 for n in lengths[:-1]) + lengths[-1]
            self.assertLessEqual(used, 2048*count-4)
