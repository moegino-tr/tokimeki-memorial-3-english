import csv
import hashlib
import io
import random
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import atp
import arcade
import cardtype
import chapters
import dialogue
import inventory
import latin
import lettering
import lexicon
import menu
import minigames
import newyear
import options
import places
import posters
import review
import school
import story
import topics


class StoryTest(unittest.TestCase):
    def test_reversed_written_names(self):
        # The slots alternate between a name and its suffix. Neither
        # nicknames nor the unused last slot of row four should move.
        surname, given, nick, silent = 0x9322b8, 0x9322bf, 0x9322c6, 0x603250
        names = [silent, surname, surname, nick, nick,
                 silent, given, nick, nick, nick,
                 silent, surname, surname, nick, nick,
                 surname, surname, surname, nick, 0,
                 surname, surname, surname, given, nick,
                 surname, surname, surname, nick, nick,
                 silent, given, given, nick, nick,
                 silent, surname, surname, given, nick]
        table = b''.join(struct.pack('<II', name, i) for i, name in enumerate(names))
        start = 0x30d708
        source = io.BytesIO(bytes(start)+table)
        patches = lexicon.first_name_left(source, story.ELF)
        self.assertEqual(len(patches), 20)
        for i, name in enumerate(names):
            target = {surname: given, given: surname}.get(name)
            expected = struct.pack('<I', target) if target else None
            self.assertEqual(patches.get(start+8*i), expected)
        source.seek(start)
        self.assertEqual(source.read(), table)
        source.truncate(start+len(table)-1)
        with self.assertRaisesRegex(ValueError, 'index 39'):
            lexicon.first_name_left(source, story.ELF)
        source.seek(start+24)
        source.write(bytes(4))
        with self.assertRaisesRegex(ValueError, 'index 3'):
            lexicon.first_name_left(source, story.ELF)

    def test_english_tiles(self):
        original = bytes([0x96]) * (47 * 416)
        strokes = cardtype.STROKES.copy()
        original_letters = {c: cardtype.letter(c) for c in strokes}
        packed = latin.pack(original)
        self.assertEqual(len(packed), len(original))
        self.assertEqual(cardtype.STROKES, strokes)
        self.assertEqual(len(latin.CHARS), 88)
        for char, shape in original_letters.items():
            self.assertEqual(cardtype.letter(char), shape)
        shapes = set()
        for i in range(94):
            c = chr(i + 33)
            start = (i // 2) * 416
            tile = bytes((v >> (2 * (i % 2))) & 0x33 for v in packed[start:start + 416])
            if c not in latin.CHARS:
                self.assertEqual(tile, bytes([0x12 if i % 2 == 0 else 0x21]) * 416)
                continue
            self.assertNotIn(tile, shapes, c)
            shapes.add(tile)
            ink = latin.glyph(c)
            for (x, y), shade in ink.items():
                self.assertEqual((tile[y * 16 + x // 2] >> (4 * (x % 2))) & 3, shade)
                if shade > 1:
                    self.assertTrue(all((x + u, y + v) in ink
                                        for u in (-1, 0, 1) for v in (-1, 0, 1)))
        self.assertEqual(len(shapes), 88)
        with self.assertRaisesRegex(ValueError, "Truncated"):
            latin.pack(packed[:-1])
        with self.assertRaisesRegex(ValueError, "Unexpected half-width font"):
            latin.replacements(io.BytesIO(), 0)

    def test_sound_labels(self):
        self.assertEqual(len(options.READINGS), 83)
        def label(char):
            return options.READINGS[int.from_bytes(char.encode('cp932'), 'big') - 0x829f]

        self.assertEqual(' '.join(map(label, 'いとうけんけい')), 'I To U Ke N Ke I')
        self.assertEqual(' '.join(map(label, 'さっか')), 'Sa x2 Ka')
        self.assertEqual(' '.join(map(label, 'ちゃしゅりょ')), 'Chi ya Shi yu Ri yo')
        with self.assertRaisesRegex(ValueError, 'EVS'):
            options.pronunciation(bytearray(414*2048-4))

    def test_calendar_event_slots(self):
        table = 0x4db3d8
        names = 0x607b00
        source = io.BytesIO()
        source.seek(table)
        source.write(bytes.fromhex('01015b00 087b6000 02013801 007b6000'))
        source.seek(names)
        source.write(bytes.fromhex('926190b693fa0000 82c68366815b8367 0000000000000000'))
        self.assertEqual(menu.event_labels(source, menu.BIAS),
                         {table+4: bytes.fromhex('107b6000'),
                          names: b"'s birthday" + bytes(5) + b' (date)\0'})
        for offset, error in ((table+4, 'pointers'), (names+23, 'labels')):
            source.seek(offset)
            source.write(b'!')
            with self.assertRaisesRegex(ValueError, error):
                menu.event_labels(source, menu.BIAS)

    def test_school_calendar(self):
        self.assertEqual(menu.COMMANDS[0x601eb0], "Emperor's Birthday")
        self.assertEqual(menu.COMMANDS[0x601ea8], "New Year's Day")
        self.assertEqual(menu.COMMANDS[0x607aa0], "New Year")
        self.assertEqual(menu.COMMANDS[0x607a98], "Graduation")
        self.assertEqual(menu.COMMANDS[0x601ee0], "Health & Sports Day")
        self.assertEqual(menu.COMMANDS[0x607990], "Sports Day")
        for (start, end), count in ((menu.HOLIDAYS, 17), (menu.SCHEDULE, 34)):
            words = [word for p, word in menu.COMMANDS.items() if start <= p < end]
            self.assertEqual(len(words), count)
            self.assertTrue(all(0 < len(word.encode('ascii')) <= 19 for word in words))
        with self.assertRaisesRegex(ValueError, "calendar data"):
            menu.calendar_names(io.BytesIO(), menu.BIAS)

    def test_activity_label_width(self):
        source = io.BytesIO()
        start = 0x25a084 - 0x1d7ec0
        step = 0x25a0f8 - 0x1d7ec0
        source.seek(start)
        source.write(bytes.fromhex('42801300'))
        source.seek(step)
        source.write(bytes.fromhex('c041013c'))
        self.assertEqual(menu.activity_labels(source, 0),
                         {start: bytes.fromhex('00801300'), step: bytes.fromhex('4041013c')})
        for offset in (start, step):
            damaged = io.BytesIO(source.getvalue())
            damaged.seek(offset)
            damaged.write(b'!')
            with self.assertRaisesRegex(ValueError, "activity label"):
                menu.activity_labels(damaged, 0)

    def test_break_labels(self):
        titles = [menu.COMMANDS[a] for a in range(0x604a30, 0x604a80, 16)]
        self.assertEqual([t.strip() for t in titles],
                         ['Camp', 'Makeup class', 'Winter break', 'Summer break', 'Spring break'])
        self.assertTrue(all(3 + len(t.encode('ascii')) + 1 <= 16 for t in titles))
        with self.assertRaisesRegex(ValueError, 'school break'):
            menu.break_label(bytes(80))

    def test_first_keyboard(self):
        pos = 0x11808
        src = bytearray([0x55])*(pos+40)
        src[pos:pos+28] = bytes.fromhex(
            '9a0000a6 40002326 0c000224 940002a6 2d202002 a40000a2 980000a6')
        old = src[:]
        options.alphabet(src)
        self.assertEqual(src[:pos], old[:pos])
        self.assertEqual(src[pos+28:], old[pos+28:])
        self.assertEqual(src[pos:pos+28], bytes.fromhex(
            '0300023c 980002ae 0c000224 940002a6 2d202002 a40000a2 40002326'))
        with self.assertRaisesRegex(ValueError, 'name entry'):
            options.alphabet(src)

    def test_card_letters(self):
        self.assertEqual(len(newyear.CARDS), 25)
        for ch in cardtype.STROKES:
            ink = cardtype.write(ch, 4, 5, 28, 16, contrast=0.35, tilt=0.1)
            self.assertTrue(ink)
            self.assertTrue(all(0 <= x < 36 and 0 <= y < 32 for x, y in ink))
            self.assertTrue(all(1 <= n <= 16 for n in ink.values()))
        self.assertGreater(max(y for x, y in cardtype.write('y', 4, 5, 28, 16)), 21)
        with self.assertRaises(ValueError):
            cardtype.write('   ', 0, 0, 10, 10)

    def test_card_paper(self):
        palette = tuple((i, i, i) for i in range(256))
        page = newyear.Card(bytes([4, 4, 0, 0, 8, 8]), 3, 2, palette)
        page.lift((0, 0, 3, 2), lambda r, g, b: not g, margin=0)
        self.assertEqual(page.buf, bytes([4, 4, 4, 8, 8, 8]))
        self.assertEqual(page.shade((10, 10, 10)), 8)
        with self.assertRaises(ValueError):
            page.stamp({(3, 0): 16}, 4)
        with self.assertRaises(ValueError):
            page.lift((0, 0, 3, 2), lambda *args: True)

    def test_portrait_alignment(self):
        data = bytearray(23*2048)
        struct.pack_into('<II', data, 8, 64, 592)
        struct.pack_into('<HH', data, 28, 128, 281)
        struct.pack_into('<H', data, 44, 79)
        struct.pack_into('<I', data, 592, 2)
        struct.pack_into('<I4H', data, 596, 640, 1, 1, 128, 281)
        struct.pack_into('<I4H', data, 608, 28832, 1, 1, 128, 281)
        self.assertEqual(list(newyear.strips(6472, data)),
                         [(640, 28179, 128, 281, 207), (28832, 17544, 128, 281, 207)])
        struct.pack_into('<I', data, 608, 28831)
        with self.assertRaises(ValueError):
            list(newyear.strips(6472, data))

    def test_lettering(self):
        self.assertEqual(lettering.measure('I', 2), lettering.width('I') * 2)
        self.assertLess(lettering.measure('ill', 2), lettering.measure('WWW', 2))
        self.assertEqual(max(y for _, y in lettering.pixels("g")), 17)
        buf = bytearray(64 * 24)
        lettering.draw(buf, 64, 0, 2, 64, "R1", 7, 9)
        self.assertEqual(set(buf), {0, 7, 9})
        self.assertEqual(len(buf), 64 * 24)
        for x, y, w in [(0, 2, 12), (60, 2, 64), (0, 10, 64), (0, 0, 64)]:
            with self.assertRaises(ValueError):
                lettering.draw(buf, 64, x, y, w, "R1", 7, 9)

    def test_zodiac_and_fortune(self):
        class Pages:
            tiles = {k: [bytearray([8]*128) for _ in range(128)] for k in (2, 3, 4, 33, 34)}
        pages = Pages()
        menu.zodiac(pages)
        self.assertEqual(len(set(menu.SIGNS)), 12)
        # Numbers and unused strips before and after the signs.
        self.assertEqual(pages.tiles[2][71], bytes([8])*128)
        self.assertEqual(pages.tiles[2][120], bytes([8])*128)
        self.assertEqual(pages.tiles[3][4][64:], pages.tiles[3][28][:64])
        self.assertEqual(pages.tiles[2][100][64:], pages.tiles[3][4][:64])
        self.assertEqual(pages.tiles[4][19][64:], pages.tiles[4][19][:64])
        menu.fortune(pages)
        self.assertEqual(pages.tiles[33][78], bytes([8])*128)
        self.assertEqual(pages.tiles[34][64], bytes([8])*128)
        self.assertEqual(pages.tiles[34][0][:55], bytes([8])*55)

    def test_arcade_sheets(self):
        self.assertEqual(len(arcade.SHEETS), 20)
        self.assertEqual({k for k, v in arcade.SHEETS.items() if v[2] == 1120}, {10571, 10764})
        for sector, (count, length, start, w, h, digest) in arcade.SHEETS.items():
            self.assertLessEqual(start+length, count*2048-4)
            self.assertEqual(len(bytes.fromhex(digest)), 32)
            with self.assertRaisesRegex(ValueError, 'dimensions'):
                arcade.draw(sector, bytes(start), bytes(w*h-1))
        # Check that the texture keeps its transparent margins even if
        # transparent black is nearer to the ink than the visible colours.
        page = arcade.Sheet(bytes([1, 2])*4096, 128, 64, [(0, 0, 0), (8, 8, 8), (254, 250, 250)])
        page.box(8, 4, 90, 28, 'Start', ink=(0x010101,), height=14)
        self.assertIn(1, page.buf[15*128+8:15*128+98])
        self.assertEqual(page.buf[4*128+8], 0)
        self.assertEqual(page.buf[32*128:], page.original[32*128:])
        with self.assertRaisesRegex(ValueError, 'rectangle'):
            page.box(126, 3, 5, 9, 'X', ink=(0xffaaaa,))

    def test_pillow_score_stamps_leave_the_player_labels_clear(self):
        black, white = (3, 3, 3), (255, 251, 247)
        page = arcade.Sheet(bytes([1, 2])*131072, 512, 512, [(0, 0, 0), black, white])
        arcade.pillows(page, 10711)
        for x, y, w, h, limit in ((374, 30, 84, 46, 27), (374, 76, 84, 45, 27),
                                  (345, 299, 158, 46, 34)):
            occupied = [k for k in range(h) if any(
                page.buf[(y+k)*512+x:(y+k)*512+x+w])]
            self.assertGreaterEqual(len(occupied), 14)
            self.assertLess(max(occupied), limit)
            self.assertGreater(min(occupied), 0)

    def test_instruction_panels(self):
        source = bytes([67]) * (512 * 384)
        self.assertEqual(set(minigames.CARDS), {1051, 3284, 4136, 5232, 6426})
        for sector, (_, _, rim, ink, top, bottom, _) in minigames.CARDS.items():
            data = minigames.translate(sector, source)
            self.assertEqual(len(data), len(source))
            self.assertIn(rim, data[:512*top])
            self.assertIn(ink, data[512*top:512*bottom])
            self.assertEqual(data[::512], source[::512])
            self.assertEqual(data[511::512], source[511::512])
            self.assertEqual(data[-512:], source[-512:])
        with self.assertRaises(ValueError):
            minigames.translate(1051, source[:-1])

    def test_tiled_instructions(self):
        original = bytes([67]) * (256*256)
        card = bytearray(512*512)
        for sector, x, y in ((1006, 0, 0), (1028, 256, 0),
                             (1019, 0, 256), (1041, 256, 256)):
            tile = minigames.labels(sector, original)
            self.assertEqual(len(tile), len(original))
            self.assertNotEqual(tile, original)
            for row in range(256):
                a = (row+y)*512+x
                card[a:a+256] = tile[row*256:(row+1)*256]
        for row in range(333, 448):
            a = row*512+80
            self.assertEqual(card[a:a+228], original[:228])
        self.assertIn(109, card[361*512:400*512])
        self.assertIn(137, card[75*512:125*512])
        for row in range(138, 330):
            self.assertNotIn(67, card[row*512+21:row*512+491])

    def test_introductions(self):
        pair = bytes.fromhex('09 1b 21 39 00 09 1b 21 3a 00')
        name = pair[:5] + b'\x81\x40' + pair[5:]
        text = ": I'm {family} {given}. Hi!"
        raw = chapters.replacement('full', text, 36)
        self.assertEqual(len(raw), 36)
        self.assertIn(name, raw)
        self.assertNotIn(pair, raw)
        for bad in (text.replace('} {', '}{'), text + text, '{family} {given}', 'Hi'):
            with self.assertRaises(ValueError):
                chapters.replacement('full', bad, 64)

    def test_email_suggestions(self):
        raw = chapters.replacement('alias', 'Ben', 8)
        self.assertEqual(raw, b'\x81\x77' + lexicon.encode('Ben') + b'\x81\x78')
        for bad in ('UnusuallyLong', ' Bob', '', 'A\nB'):
            with self.assertRaises(ValueError):
                chapters.replacement('alias', bad, 20)

    def test_english_quiz(self):
        start = bytes.fromhex('81 77 1a 1b 20 01 00 00')
        end = bytes.fromhex('1a 1b 20 00 00 00 81 78')
        data = chapters.replacement('lesson', "No, I haven't.", 44)
        self.assertEqual(data, start + 'Ｎｏ，　Ｉ　ｈａｖｅｎ’ｔ．'.encode('cp932') + end)
        self.assertTrue(chapters.LESSON.fullmatch(data))
        for size in (17, 42, 43):
            with self.assertRaises(ValueError):
                chapters.replacement('lesson', "No, I haven't.", size)

    def test_english_font_in_dialogue(self):
        raw = 'Ｃａｎ　Ｉ　ａｓｋ　ｙｏｕ　'.encode('cp932')
        start, end = bytes.fromhex('1a1b20010000'), bytes.fromhex('1a1b20000000')
        digest = hashlib.sha256(raw).hexdigest()
        text = 'Can I ask you'
        self.assertEqual(chapters.replacement('spoken', text, len(raw)), raw)
        for font, kind in ((start, 'spoken'), (start, 'line'), (end, 'spoken')):
            original = font + raw + end
            row = chapters.Entry(6, len(raw), digest, kind, text)
            with patch.object(chapters, 'index', return_value={338: [row]}):
                if font == start and kind == 'spoken':
                    self.assertEqual(chapters.apply(original, 338, original), original)
                else:
                    with self.assertRaises(ValueError):
                        chapters.apply(original, 338, original)

    def test_centered_title(self):
        size = 14  # 1665/183
        title = lexicon.encode('Sports Day')
        new = chapters.replacement('title', 'Sports Day', size)
        self.assertEqual(len(new), size)
        self.assertTrue(new.startswith(title))
        for text, size in [('A', 3), ('A'*23, 32), ('A\n', 6), ('', 8)]:
            with self.assertRaises(ValueError):
                chapters.replacement('title', text, size)

    def test_topics(self):
        self.assertEqual(len(topics.CATEGORY), 6)
        self.assertTrue(all(0 < len(t.encode('ascii')) < 8 for t in topics.CATEGORY))
        self.assertEqual(len(topics.LABELS), 154)
        addresses = sorted(topics.LABELS)
        self.assertEqual(addresses[0], 0x6081b8)
        for a, b in zip(addresses, addresses[1:] + [0x6091a8]):
            label = topics.LABELS[a]
            self.assertLessEqual(len(label), 20)
            self.assertNotIn('\n', label)
            self.assertLess(len(lexicon.encode(label)), b-a)
        # The candy shop owner. Yukiko also talks about her own grandma.
        self.assertEqual(topics.LABELS[0x608448], 'Granny')
        self.assertEqual(topics.LABELS[0x608b20], 'New nickname?')
        self.assertEqual(topics.LABELS[0x608b38], 'Your number?')

    def test_extended_streams(self):
        rng = random.Random(470)
        distant = bytes(rng.randrange(256) for _ in range(32767))
        for data in (b'', b'\0', b'\x7e'*514, b'ab'*523, bytes(range(256))*5,
                     b'\x9f\xa0\xff\x00'*9999, distant + distant[:520]):
            packed = atp.encode_extended(data)
            self.assertEqual(atp.decode(packed + b'\xff'*16, len(data)), data)
            if data:
                self.assertEqual(packed[8:12], atp.EXTENDED)
                self.assertEqual(packed[4:8], packed[12:16])
                with self.assertRaises(ValueError):
                    atp.decode(packed, len(data)-1)
        self.assertEqual(atp.encode_extended(b''), atp.encode(b''))

    def test_extended_malformed(self):
        data = b'abcde'*15
        p = atp.encode_extended(data)
        for i in range(len(p)):
            with self.assertRaises(ValueError):
                atp.decode(p[:i], len(data))
        for broken in (p[:12] + bytes(4) + p[16:], p[:16] + b'\xff'*32):
            with self.assertRaises(ValueError):
                atp.decode(broken, len(data))
        # Same payload but both lengths now stop in the middle of a copy.
        short = struct.pack('<I', len(data)-1)
        with self.assertRaises(ValueError):
            atp.decode(p[:4]+short+p[8:12]+short+p[16:], len(data))

    def test_greeting_after_speaker_or_name(self):
        rows = {entry.start: entry for entry in chapters.index()[13035]}
        voiced, standalone = rows[435], rows[487]
        self.assertEqual(voiced.digest, standalone.digest)
        self.assertEqual((voiced.kind, voiced.text), ('addressed', 'Good morning.'))
        self.assertEqual((standalone.kind, standalone.text), ('line', 'Good morning.'))
        self.assertEqual(chapters.replacement('addressed', voiced.text, voiced.size)[0], 0xdf)

    def test_christmas_host_spacing(self):
        rows = [r for r in chapters.index()[1724] if r.start in (3663, 3753, 3979, 4129, 4203)]
        self.assertEqual(len(rows), 5)
        source = bytearray(4250)
        original = bytes.fromhex('7d04 5f1b200b0000') + '生徒'.encode('cp932')
        suffix = bytes.fromhex('091b215300 5f1b20000000 8175')
        for row in rows:
            source[row.start-8:row.end+len(suffix)] = original + suffix
        with patch.object(chapters, 'index', return_value={1724: rows}):
            result = chapters.apply(source, 1724, source)
            expected = source.replace(original, bytes.fromhex('7d04 5f1b20000000') + lexicon.encode('Host'))
            self.assertEqual(result, expected)
            source[rows[-1].start-3] = 10
            with self.assertRaisesRegex(ValueError, 'Christmas host'):
                chapters.apply(source, 1724, source)

    def test_chapter_index(self):
        groups = chapters.index()
        self.assertTrue({1884, 836, 2230, 132, 13045, 12737, 13402, 485} <= groups.keys())
        self.assertEqual(len(story.sectors()), len(set(story.SCENES) | groups.keys()))
        self.assertEqual(len(story.sectors()), len(set(story.sectors())))
        for records in groups.values():
            self.assertTrue(all(a.end <= b.start for a, b in zip(records, records[1:])))
            for row in records:
                if row.kind == 'direct' or ('@' in row.text and row.kind == 'choice'):
                    continue  # Original name command needed, see check_story.py.
                data = chapters.replacement(row.kind, row.text, row.size)
                self.assertEqual(len(data), row.size)
                if row.kind == 'lesson':
                    self.assertRegex(data, chapters.LESSON)
                    data = data[len(chapters.LESSON_START):-len(chapters.LESSON_END)]
                if row.kind == 'full':
                    pair = chapters.FAMILY + b'\x81\x40' + chapters.GIVEN
                    self.assertEqual(data.count(pair), 1)
                    data = data.replace(pair, b'')
                self.assertNotIn(b'\0', data)

    def test_school_selectors(self):
        self.assertEqual(len(places.SCHOOLS), 18)
        self.assertEqual(places.SCHOOLS[0], 'Moegino High')
        self.assertEqual(places.SCHOOLS[-6:-1], ('Dai-Saitama High', 'Hyogo Tanbi Academy',
                                                 'Hyuga Haniwa High', 'Neo Miyagi Academy',
                                                 'Super Daimon High'))
        self.assertEqual(places.SPORTS, ('Baseball', 'Soccer', 'Track', 'Aikido', 'Tennis'))
        for words, size in ((places.SCHOOLS, 288), (places.SPORTS+places.SCHOOLS[1:], 312)):
            pointers, pool = places.team_table(words, 0x1000, 0x1000+size)
            self.assertEqual(len(pool), size)
            self.assertEqual(len(pointers), 4*len(words))
            for i, text in enumerate(words):
                p = struct.unpack_from('<I', pointers, i*4)[0]-0x1000
                self.assertEqual(pool[p:p+len(text)+1], text.encode()+b'\0')
        for values in (('a'*21,), ('',), ('\0',), ('abcd',)*8):
            with self.assertRaises(ValueError):
                places.team_table(values, 1, 30)

    def test_date_tables_cover_all_date_scripts(self):
        dates = set()
        for name in chapters.DATE_TABLES:
            with (chapters.ROOT/(name+'.csv')).open(encoding='utf-8', newline='') as fp:
                group = {int(loc.split('/')[0]) for row in csv.DictReader(fp)
                         for loc in row['locations'].split()}
            self.assertTrue(group, name)
            self.assertFalse(group & dates, name)
            dates.update(group)
        self.assertEqual(len(dates), 239)
        self.assertTrue(set(story.DATES) <= dates)
        self.assertEqual(len(set(story.sectors()) - set(story.UNPACKED) - {13312}), 919)

    def test_extra_scripts(self):
        groups = chapters.index()
        self.assertEqual(len(story.UNPACKED), 24)
        self.assertEqual(len(groups[13312]), 940)
        self.assertEqual(sum(row.kind == 'choice' for row in groups[13312]), 20)
        self.assertEqual(sum(len(groups[s]) for s in story.UNPACKED), 412)
        for sector in story.UNPACKED:
            end = (4 if sector in (13249, 13273) else 1)*story.SECTOR - 4
            self.assertLessEqual(groups[sector][-1].end, end)
            self.assertNotIn(sector, story.SCENES)

    def test_spoken_initials(self):
        self.assertEqual(len(lexicon.STARTS), 58)
        self.assertEqual(len(set(lexicon.STARTS)), 58)
        payload = lexicon.payload()
        for i, word in enumerate(lexicon.STARTS):
            token = lexicon.line(word)
            self.assertEqual(len(token), 2)
            self.assertNotIn(0, token)
            self.assertLess(token[0], 0xdf)
            offset = lexicon.INITIALS+2*i
            self.assertEqual(payload[offset:offset+2], token)
        for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            self.assertEqual(lexicon.addressed(letter, 2), bytes([0xdf, ord(letter)-64]))
        for bad in ('', 'hey', 'Hey!', 'Hi\nHi\nHi\nHi', '!'):
            with self.assertRaises(ValueError):
                lexicon.addressed(bad, 1)

    def test_spoken_context(self):
        addressed = [(sector, row) for sector, rows in chapters.index().items()
                     for row in rows if row.kind == 'addressed']
        self.assertEqual(len(addressed), 3598)
        self.assertEqual(len(set(s for s, row in addressed)), 442)
        for sector, row in addressed:
            self.assertNotRegex(row.text, r"^(?:I\b|Emi-san\b|Tachibana\b|Yukko\b|Halloween\b)")
        comma = bytes.fromhex('8141')
        text = '惜しかったね。'.encode('cp932')
        prefix = bytes.fromhex('081b213c00 8141 701b20000000 203d0000 22cf12010000')
        source = prefix + text
        rows = [chapters.Entry(5, 2, hashlib.sha256(comma).hexdigest(), 'line', ','),
                chapters.Entry(23, len(text), hashlib.sha256(text).hexdigest(),
                               'addressed', 'So close!')]
        with patch.object(chapters, 'index', return_value={1: rows}):
            result = chapters.apply(source, 1, source)
            self.assertEqual(result[5:7], b'\xa6\x20')
            self.assertEqual(result[7:23], source[7:23])
            self.assertEqual(result[23], 0xdf)
            for pos in (0, 3, 7, 14, 17, 22):
                bad = bytearray(source)
                bad[pos] ^= 0x80
                with self.assertRaisesRegex(ValueError, 'optional player'):
                    chapters.apply(bytes(bad), 1, bytes(bad))

    def test_early_walk_name(self):
        for cr in ('', '0d'):
            for variable in ('3b', '3e'):
                name = '081b213a00 8141 '
                cue = f'701b20000000 20{variable}0000 22cf12010000'
                source = bytes.fromhex(name + cr + cue)
                self.assertTrue(chapters.after_name(source, len(source)))
                for pos in (3, len(source)-9):
                    bad = bytearray(source)
                    bad[pos] = 0x39
                    self.assertFalse(chapters.after_name(bad, len(source)))

    def test_spoken_line_break(self):
        comma = bytes.fromhex('8141 0d')
        name = bytes.fromhex('081b214800')
        cue = bytes.fromhex('701b20000000 203d0000 22cf12010000')
        text = 'どこ見てるの？'.encode('cp932')
        source = name + comma + cue + text
        rows = [chapters.Entry(5, 3, hashlib.sha256(comma).hexdigest(), 'line', ',\n'),
                chapters.Entry(24, len(text), hashlib.sha256(text).hexdigest(),
                               'addressed', 'What are you looking at?')]
        with patch.object(chapters, 'index', return_value={1: rows}):
            result = chapters.apply(source, 1, source)
            self.assertEqual(result[:24], name + b'\xa6\x20\r' + cue)
            self.assertEqual(result[24], 0xdf)
            for pos in (0, 3, 4, 8, 14, 16, 18, 23):
                bad = bytearray(source)
                bad[pos] ^= 0x80
                with self.assertRaisesRegex(ValueError, 'optional player'):
                    chapters.apply(bytes(bad), 1, bytes(bad))

    def test_chapter_source(self):
        command = bytes.fromhex('0b 1b 21 44 00')
        old = '『'.encode('cp932') + command + 'の名前って？』'.encode('cp932')
        digest = hashlib.sha256(old).hexdigest()
        record = chapters.Entry(1, len(old), digest, 'choice', 'Ask @')
        source = b'\x01' + old + b'\x00\x06'
        with patch.object(chapters, 'index', return_value={1: [record]}):
            result = chapters.apply(source, 1, source)
            self.assertEqual(len(result), len(source))
            self.assertEqual(result[0], 1)
            self.assertEqual(result[-2:], source[-2:])
            self.assertEqual(chapters.INSERT.findall(result), [command])
            self.assertGreaterEqual(result[result.index(command)+len(command)], 0xa0)
            changed = source.replace(command, command[:3]+b'\x42\0')
            for before, base in ((changed, changed), (source, changed)):
                with self.assertRaises(ValueError):
                    chapters.apply(before, 1, base)
        for text in ('Ask', 'Ask @ and @', 'Ask about @', 'Ask @\nnow'):
            with self.assertRaises(ValueError):
                chapters.replacement('choice', text, len(old), (command,))
        with self.assertRaises(ValueError):
            chapters.replacement('choice', 'Ask', 9)

    def test_direct_address_keeps_original_name(self):
        command = bytes.fromhex('0b 1b 21 44 00')
        old = '『'.encode('cp932') + command + 'はどうですか？』'.encode('cp932')
        row = chapters.Entry(1, len(old), hashlib.sha256(old).hexdigest(), 'direct', 'And you?')
        source = b'\x01' + old + b'\x00\x06'
        with patch.object(chapters, 'index', return_value={1: [row]}):
            result = chapters.apply(source, 1, source)
        self.assertEqual(len(result), len(source))
        self.assertTrue(result.startswith(b'\x01'+command+b'\xce\x1f'+lexicon.line('And you?')))
        self.assertTrue(result.endswith(b'\x00\x06'))
        for commands in ((), (command, command), (b'\xf0\x40',),
                         (b'\x0b\x21\x44\0',), (b'\x0b\x1b\x21\x39\0',)):
            with self.assertRaises(ValueError):
                chapters.replacement('direct', 'And you?', 35, commands)
        for text, size in (('And @?', 35), ('And you?', 20), ('And you?', 7),
                           ('A'*25, 55), ('Who\nelse?', 35)):
            with self.assertRaises(ValueError):
                chapters.replacement('direct', text, size, (command,))

    def test_named_aside(self):
        row = next(e for e in chapters.index()[12645] if e.start == 11625)
        self.assertEqual(row.size, 40)
        data = chapters.aside(row.text, row.size)
        self.assertEqual(data[:2], b'\xad ')
        self.assertEqual(len(data), row.size)
        for invalid in ('(I did.)', ': I did.', ': (Unfinished'):
            with self.assertRaises(ValueError):
                chapters.aside(invalid, row.size)

    def test_breaks_across_dialogue_commands(self):
        clip = bytes.fromhex('70 1b 20 00 00 00 20 42 00 00 22 aa 0f 51 00 00')
        voiced = (b'\x78'+bytes.fromhex('1b 20 00 00 00')*6)*2
        voiced += bytes.fromhex('70 1b 20 00 00 00 1b 20 00 00 00 1b 21 42 00 08 1b 21 3c 00')
        for gap in (clip, voiced, bytes.fromhex('0b 1b 21 42 00'), b'\xf0\x40', b''):
            src = b'ab'+gap+b'cd'
            off = len(src)-2
            def page(last):
                return [(0, 2, 'Oh!\n'), (off, off+2, last)]
            with self.subTest(gap=gap.hex()):
                chapters.check_lines(src, 1, page('One\nTwo'))
                with self.assertRaisesRegex(ValueError, 'three lines at 1/0'):
                    chapters.check_lines(src, 1, page('One\nTwo\nThree'))
        chapters.check_lines(b'ab\x10\x0ecd', 1, [(0, 2, 'One\nTwo\nThree'),
                                                 (4, 6, 'Four\nFive\nSix')])

    def test_thoughts_across_names_and_icons(self):
        for gap in (bytes.fromhex('0b 1b 21 3d 00'), bytes.fromhex('f0 42'),
                    bytes.fromhex('0f 1b 20 3c 00 00')):
            src = b'ab'+gap+b'cd'
            first = (0, 2, ': (')
            last = (len(src)-2, len(src), ' and I had fun.)')
            chapters.check_lines(src, 1289, [first, last])
            with self.assertRaisesRegex(ValueError, 'Unclosed parenthesis'):
                chapters.check_lines(src, 1289, [first])
            with self.assertRaisesRegex(ValueError, 'Unexpected closing parenthesis'):
                chapters.check_lines(src, 1289, [last])
        with self.assertRaisesRegex(ValueError, 'Unclosed parenthesis'):
            chapters.check_lines(b'ab\x10\x0ecd', 1, [(0, 2, ': (Hey'), (4, 6, 'there!)')])

    def test_movie_choices_name_the_other_girl(self):
        # Chitose is talking about Mari's acting. Emi is talking about
        # inviting Serika. Converting either name to "you" changes the scene.
        for sector, offset, girl in ((176, 25217, 0x3f), (13084, 28333, 0x42)):
            with self.subTest(sector=sector):
                item, = (r for r in chapters.index()[sector] if r.start == offset)
                self.assertEqual(item.kind, 'choice')
                self.assertEqual(item.text.count('@'), 1)
                command = bytes((11, 27, 33, girl, 0))
                raw = chapters.replacement(item.kind, item.text, item.size, (command,))
                self.assertEqual(raw.count(command), 1)
                self.assertNotIn(chapters.DIRECT, raw)

    def test_arcade_choice_preserves_font_switches(self):
        start, end = chapters.LESSON_START[2:], chapters.LESSON_END[:-2]
        title = 'Ｄａｎｃｅ'.encode('cp932')
        label = chapters.replacement('choice', '@Dance@!', 32, (start, end))
        self.assertEqual(len(label), 32)
        self.assertTrue(label.startswith(start + title + end + lexicon.line('!')))
        for pair in ((end, start), (start, start), (start, chapters.GIVEN)):
            with self.assertRaises(ValueError):
                chapters.replacement('choice', '@Dance@!', 32, pair)

    def test_missing_choice_bracket_is_specific_to_rikas_reply(self):
        old = '『次は使い捨てカイロをもって来よう'.encode('cp932')
        item = next(e for e in chapters.index()[874] if e.start == 12573)
        self.assertEqual(item.digest, hashlib.sha256(old).hexdigest())
        source = bytes(item.start) + old + b'\0\x03'
        with patch.object(chapters, 'index', return_value={874: [item], 875: [item]}):
            result = chapters.apply(source, 874, source)
            self.assertEqual(len(result), len(source))
            self.assertEqual(result[item.end:], b'\0\x03')
            with self.assertRaisesRegex(ValueError, 'Bad menu'):
                chapters.apply(source, 875, source)

    def test_menu_punctuation_after_name(self):
        command = bytes.fromhex('0b 1b 21 3f 00')
        for mark in '.,':
            label = chapters.replacement('choice', 'Suits @' + mark, 35, (command,))
            prefix = lexicon.line('Suits ') + command + b'\xce' + mark.encode()
            self.assertEqual(label, prefix + dialogue.padding(35-len(prefix)))

    def test_exchange_keeps_calculated_item(self):
        prefix = bytes.fromhex('5f 1b 20 fd ff 00')
        lookup = bytes.fromhex('1b 21 0a 0a 21 35 00 07 0c 80')
        suffix = bytes.fromhex('5f 1b 20 fe ff 00')
        before = (prefix + '『'.encode('cp932') + lookup
                  + '』を手に入れた'.encode('cp932') + suffix)
        records = [
            chapters.Entry(pos, size, hashlib.sha256(before[pos:pos+size]).hexdigest(),
                           'exchange', text)
            for pos, size, text in ((6, 2, '['), (18, 14, '] added'))
        ]
        with patch.object(chapters, 'index', return_value={1720: records}):
            self.assertEqual(chapters.apply(before, 1720, before),
                             prefix + '［'.encode('cp932') + lookup
                             + '］　ａｄｄｅｄ'.encode('cp932') + suffix)
            for pos in (3, 13, 35):
                damaged = bytearray(before)
                damaged[pos] ^= 1
                with self.assertRaisesRegex(ValueError, 'gift exchange'):
                    chapters.apply(bytes(damaged), 1720, bytes(damaged))
        for text, size in (('[', 4), ('] lost', 14), ('] added', 12)):
            with self.assertRaises(ValueError):
                chapters.replacement('exchange', text, size)

    def test_shrine_choices(self):
        for sector in (1153, 1193, 1234):
            wishes = [row for row in chapters.index()[sector]
                      if row.kind == 'choice' and row.text == '@']
            self.assertEqual(len(wishes), 15*8)
            for i, row in enumerate(wishes):
                name = bytes((11, 33, 61+i%8, 0))
                data = chapters.replacement('choice', row.text, row.size, (name,))
                self.assertEqual(data, name + dialogue.padding(4))

    def test_skip_only_internal_question(self):
        question = 'どうする？'.encode('cp932')
        jump = story.jump(len(question)+8)
        original = jump + question + b'\0' + question
        self.assertEqual(chapters.compact(original, original),
                         jump + b'\x81\x40'*5 + b'\0' + question)
        for data in (original[1:], original[:-len(question)-1],
                     original.replace(jump, story.jump(17)), original.replace(b'\x81\x48', b'\x81\x49')):
            self.assertEqual(chapters.compact(data, data), data)
        with self.assertRaises(ValueError):
            chapters.compact(original, bytes(len(original)))

    def test_name_comma_goes_with_the_optional_name(self):
        name = bytes.fromhex('08 1b 21 3c 00')
        left = chapters.Entry(0, 6, '', 'line', 'Hey, ')
        for text, tag in (('.','bb'), ('!','bc'), ('?','bd'), ('...','be'),
                          ('... ','c0'), ('...!','c3')):
            right = chapters.Entry(11, 3, '', 'line', text+'\n')
            items = [left, right]
            source = bytes(6)+name+bytes(3)
            changes = chapters.final_names(source, items)
            self.assertEqual(changes[0], chapters.replacement('line', 'Hey', 6))
            self.assertEqual(changes[11], bytes.fromhex('de'+tag+'0d'))
            self.assertEqual(chapters.final_names(source.replace(name, bytes(5)), items), {})
            self.assertEqual(chapters.final_names(source, [left._replace(text='Hey! '), right]), {})
            self.assertEqual(chapters.final_names(source, [left, right._replace(text=',\n')]), {})
        with self.assertRaises(ValueError):
            lexicon.ending('!\n\n')

    def test_chii_and_saved_aliases(self):
        bank, names, _ = lexicon.dictionary()
        # Four email aliases in previous translations use
        # these dictionary tokens. Keep their meanings for older saves.
        for key, expected in ((0xcfbc, 'Chi'), (0xd057, 'Boss'),
                              (0xd02f, 'Big Sis'), (0xd607, 'and')):
            p = (key-0xcf00)*2
            self.assertEqual(bank[p:bank.index(0, p)].decode('ascii'), expected)
        for i, text in ((24, 'Chii'), (25, 'Chii-chan'), (29, 'Princess Chii')):
            self.assertEqual(lexicon.NICKNAMES[i], text)
            p = 2*(20+i)
            self.assertEqual(names[p:p+2], lexicon.encode(text))
        self.assertNotEqual(lexicon.encode('Chii'), bytes.fromhex('cfbc'))

    def test_english_dictionary(self):
        bank, names, _ = lexicon.dictionary()
        self.assertEqual(len(names), 184)
        self.assertLessEqual(len(bank), lexicon.NAMES)
        self.assertLessEqual(len(lexicon.payload()), lexicon.SIZE)
        self.assertEqual(lexicon.line('.'), dialogue.encode('.'))
        self.assertEqual(lexicon.line(','), dialogue.encode(','))
        self.assertEqual(lexicon.line('!'), b'\xce!')
        for text in (*lexicon.NICKNAMES, *lexicon.FAMILY, *lexicon.GIVEN, '-kun', '-san'):
            data = lexicon.encode(text)
            self.assertEqual(len(data), 2)
            self.assertNotIn(b'\x00', data)
        for text in ('', 'x\ny\nz\nw', 'X'*37, 'name\x00', 'x\ry'):
            with self.assertRaises(ValueError):
                lexicon.encode(text)
        self.assertEqual(len(places.MAP), 33)
        self.assertLessEqual(max(map(len, places.MAP)), 13)
        self.assertEqual(places.INVITATIONS[2], 'Riverside Park')

    def test_date_offers(self):
        self.assertEqual(places.MAP[12], 'Cinema')
        self.assertEqual(places.INVITATIONS[12], 'the movies')
        self.assertEqual(places.INVITATIONS[28], 'the mountains')
        self.assertEqual(places.SPECIAL[42], 'the video game expo')
        self.assertEqual(places.MEETING[12], 'the cinema')
        self.assertEqual(places.MEETING[9], 'the station')
        self.assertEqual(places.MEETING[11], 'the bus terminal')
        self.assertEqual(len(lexicon.encode(': Free on ')), 2)
        self.assertEqual(len(lexicon.encode('?\nHow about ')), 5)
        for label in (*places.INVITATIONS.values(), *places.SPECIAL.values()):
            self.assertLessEqual(len('How about '+label+'?'), 36)
        for label in places.MEETING:
            self.assertLessEqual(len(label+'. Sound good?'), 36)
        for early, offers, meetings in ((False, 16, 70), (True, 2, 7)):
            records = [r for j, rows in chapters.index().items() if (j == 13312) == early
                       for r in rows]
            self.assertEqual(sum(r.text == ': Free on ' for r in records), offers)
            self.assertEqual(sum(r.text == '?\nHow about ' for r in records), offers)
            self.assertEqual(sum(r.text == '\nat ' for r in records), meetings)

    def test_walk_locations(self):
        self.assertEqual(len(set(story.SCENES)), 77)
        entries = [(s, i, t) for s in story.WALKS for i, t in story.translations(s)]
        self.assertEqual(len(entries), 6524)
        self.assertEqual(len({(s, i) for s, i, _ in entries}), len(entries))
        for sector in story.WALKS:
            lines = [t for s, _, t in entries if s == sector]
            self.assertEqual(lines.count('Ask her out'), 2)
            self.assertEqual(lines.count('Ask for her number'), 1)
            self.assertEqual(lines.count('Go home'), 2)
            self.assertEqual(lines.count(': Saved!'), 8)
            self.assertEqual(lines.count('Sure!'), 1)
            self.assertEqual(lines.count("Sorry, I'm busy."), 1)
            kind = story.WALKS.index(sector) % 3
            answers = [line for line in lines if line in ('Walk together', 'Go alone', 'Decline')]
            self.assertEqual(answers, (['Walk together', 'Go alone'], [],
                                      ['Walk together', 'Decline'])[kind])
        with self.assertRaisesRegex(ValueError, 'Wrong walk text'):
            story.translate(bytes(4096), 1289, 4096)

    def test_walk_full_dialogue_in_tight_block(self):
        line = dialogue.encode('I hope we both come home with\nsome wonderful memories.')
        script = b''.join(line[:k]+bytes([k]) for k in range(32))
        size = len(atp.encode_extended(script)) + 4
        self.assertLess(size, len(atp.encode(script)) + 4)
        with patch.object(story, 'translate', return_value=script):
            sector = story.WALKS[-1]
            result, stream = story.pack_script(script, sector, size, len(script))
            self.assertEqual(result, script)
            self.assertEqual(atp.decode(stream, len(script)), script)
            with self.assertRaises(ValueError):
                story.pack_script(script, sector, size-1, len(script))

    def test_walk_name_choice(self):
        suffix = 'の電話番号を聞く』'.encode('cp932')
        for i, sector in enumerate(story.WALKS):
            prefix = bytes.fromhex('81 77 0b 1b 21') + bytes((0x3d + i//3, 0))
            src = prefix + suffix + b'\0\3\0'
            end, label = story.span(src, sector, len(prefix), 'Ask for her number')
            self.assertEqual(end, len(prefix + suffix))
            self.assertEqual(len(label), len(suffix))
            self.assertEqual(label[:2], b'\xce\x1f')
            entries = [(len(prefix), 'Ask for her number')]
            with patch.object(story, 'indexed_entries', return_value=entries):
                out = story.preview_text(src, sector, len(src))
                self.assertEqual(out, b'\xce\x02'+prefix[2:]+label+b'\0\3\0')
            with self.assertRaisesRegex(ValueError, 'Missing choice name'):
                story.span(bytes(7) + suffix, sector, 7, 'Ask for her number')

    def test_walk_saved_notice(self):
        opening = bytes.fromhex('5f 1b 20 fd ff 00 0b 1b 21 44 00')
        closing = bytes.fromhex('5f 1b 20 fe ff 00')
        source = opening + 'あ'.encode('cp932') * 10 + closing
        end, notice = story.span(source, 1289, len(opening), ': Saved!')
        self.assertEqual(source[end:], closing)
        self.assertEqual(notice.decode('cp932'), '：　Ｓａｖｅｄ！　　')
        with self.assertRaisesRegex(ValueError, 'Missing phone notice name'):
            story.span(b'\0' + source[1:], 1289, len(opening), ': Saved!')

    def test_spacing_before_name(self):
        source = '「やあ、'.encode('cp932')
        for text in (': Hey, ', ': (Is that ', ': Really?\n('):
            end, data = story.span(source, 1318, 0, text)
            self.assertEqual(end, len(source))
            self.assertEqual(data, lexicon.encode(text))
        self.assertEqual(story.span(source, 1318, 0, ',')[1], b'\xa6 ')

    def test_walk_capital_after_optional_name(self):
        name = bytes.fromhex('08 1b 21 3c 00')
        voice = bytes.fromhex('70 1b 20 00 00 00 20 40 00 00 22 23 0c 31 00 00')
        for line_end in ('', '\n'):
            before = name + b'\x81\x41' + line_end.replace('\n', '\r').encode() + voice
            body = 'どうしたの？'.encode('cp932')
            src = before + body
            rows = [(5, ',' + line_end), (len(before), "What's up?")]
            with patch.object(story, 'indexed_entries', return_value=rows):
                out = story.preview_text(src, 1318, len(src))
                self.assertEqual(out[:5], name)
                self.assertEqual(out[len(before)-16:len(before)], voice)
                self.assertEqual(out[len(before)], 0xdf)
                rows[0] = (5, '.' + line_end)
                with self.assertRaisesRegex(ValueError, 'Missing comma'):
                    story.preview_text(src, 1318, len(src))
            for proper in ('Mari says hi', 'I hope so.'):
                self.assertEqual(story.span(src, 1318, len(before), proper)[1],
                                 dialogue.encode(proper))

    def test_walk_speaker_and_boundaries(self):
        header = bytes.fromhex('09 1b 21 4f 00 7d 04 81 75')
        self.assertEqual(dialogue.SPEAKERS[6], 'Kazumi')
        for label in dialogue.SPEAKERS:
            raw = dialogue.speaker(label)
            self.assertEqual(len(raw), len(dialogue.encode(label)))
            if len(label) % 2:
                self.assertEqual(raw[-2:], bytes((0xce, ord(label[-1]))))
            else:
                self.assertEqual(raw, dialogue.encode(label))
        source = header + '元気？'.encode('cp932') + b'\x10\x0e'
        with patch.object(story, 'indexed_entries', return_value=[(len(header), 'Hey!')]):
            out = story.translate(source, 1318, len(source))
            self.assertEqual(out, header[:-2] + dialogue.COLON + dialogue.encode('Hey!')
                             + dialogue.padding(2) + b'\x10\x0e')
        with patch.object(story, 'indexed_entries', return_value=[(len(header), 'Long answer')]):
            with self.assertRaisesRegex(ValueError, 'Cannot redirect'):
                story.translate(source, 1318, 512)

    def test_club_locations(self):
        entries = [(s, i, t) for s in story.CLUBS for i, t in story.translations(s)]
        self.assertEqual(len(entries), 337)
        self.assertEqual(len({(s, i) for s, i, _ in entries}), len(entries))
        self.assertEqual({s for s, _, _ in entries}, set(range(1113, 1133)))
        for _, _, text in entries:
            dialogue.encode(text)
        with self.assertRaisesRegex(ValueError, 'Wrong club text'):
            story.translate(bytes(4096), 1113, 4096)

    def test_club_captions(self):
        for sector, _, width, _, captions in posters.POSTERS:
            raw = bytearray(240*176)
            for spec in captions:
                posters.caption(raw, width, spec)
            self.assertEqual(len(raw), 240*176)
            self.assertTrue(any(raw))
            self.assertNotEqual(sector, 69)
        with self.assertRaisesRegex(ValueError, 'Outside poster'):
            posters.caption(raw, 176, ('TEST', 100, 0, 77, 20, 3, 5, 7, 14))

    def test_item_actions(self):
        # Original sprites 7–10 mean Use and 15–18 mean Place.
        sheet = menu.Sheet(bytearray(16), 0, {})
        sheet.tiles[1] = [bytearray(128) for _ in range(128)]
        with patch.object(sheet, 'strip'):
            menu.inventory(sheet)
        for x, word in ((40, 'USE'), (2, 'PLACE')):
            self.assertEqual([row[x:x+36] for row in sheet.tiles[1][80:100]],
                             menu.label(word, 36, 20, 1, 15))

    def test_item_text(self):
        self.assertEqual(len(inventory.ITEMS), 232)
        old = bytes(range(28))*232
        records, pool = inventory.pack(old, story.lettering)
        self.assertEqual(len(pool), 0x2018)
        self.assertEqual(len(records), len(old))
        for i, (name, note) in enumerate(inventory.ITEMS):
            a, b = struct.unpack_from('<II', records, 28*i)
            self.assertEqual(records[28*i+8:28*i+28], bytes(range(8, 28)))
            self.assertTrue(name.isascii() and len(name) <= 16)
            self.assertEqual(a == b, note is None)
            for address in (a, b):
                self.assertTrue(0x604b20 <= address < 0x606b38 and address % 2 == 0)
                p = address - 0x604b20
                raw = pool[p:pool.index(0, p)]
                expected = story.lettering(name) if address == a else lexicon.encode(note)
                self.assertEqual(raw, expected)
        for i, label in ((1, 'Garden guide'), (13, 'Fishing guide'), (55, 'Makihara?'),
                         (64, 'Shinjo'), (66, 'Tachibana'), (129, 'Heartbreak Bot'),
                         (169, 'Tee'), (221, 'Hamster'), (232, 'Slacks')):
            self.assertEqual(inventory.ITEMS[i-1][0], label)
        with self.assertRaisesRegex(ValueError, 'inventory size'):
            inventory.pack(old[:-1], story.lettering)
        with patch.object(inventory, 'LAST', inventory.FIRST + 800):
            with self.assertRaisesRegex(ValueError, 'Item text needs'):
                inventory.pack(old, story.lettering)

    def test_spoken_items(self):
        bank = inventory.phrases()
        self.assertEqual(len(inventory.SPOKEN), 232)
        pointers = struct.unpack('<232H', bank[0x4d8400])
        for n, (ptr, text) in enumerate(zip(pointers, inventory.SPOKEN), 1):
            self.assertLessEqual(len(text), 27)
            addr = 0x4d0000 + ptr
            base, = (p for p, end in inventory.BANKS if p <= addr < end)
            actual = bank[base][addr-base:].split(b'\0')[0]
            self.assertEqual(actual, lexicon.encode(text), n)
        for n, label, phrase in ((5, 'Tulips', 'a bouquet of tulips'),
                                 (29, 'Felt wallet', 'a felt wallet'),
                                 (62, 'Aizawa', 'a portrait of Aizawa'),
                                 (97, 'Epic RPG', 'an epic RPG'),
                                 (182, 'Geta', 'a pair of geta'),
                                 (218, 'Tissues', 'a pack of tissues'),
                                 (232, 'Slacks', 'a pair of slacks')):
            self.assertEqual(inventory.ITEMS[n-1][0], label)
            self.assertEqual(inventory.SPOKEN[n-1], phrase)
        with patch.object(inventory, 'SPOKEN', inventory.SPOKEN[:-1]):
            with self.assertRaisesRegex(ValueError, 'count'):
                inventory.phrases()
        with patch.object(inventory, 'SPOKEN', ('x'*28,)*232):
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                inventory.phrases()

    def test_invitation_months(self):
        layout = inventory.invitation_dates()
        months = layout[0x4d9de0]
        self.assertEqual(len(months), 144)
        self.assertLessEqual(0x4d9d60 + len(layout[0x4d9d60]), 0x4d9de0)
        self.assertLessEqual(0x4d9de0 + len(months), 0x4d9e75)
        self.assertEqual(lexicon.line('/'), b'\xce/')
        for index, name in enumerate(inventory.MONTHS):
            block = months[12*index:12*(index+1)]
            self.assertEqual(block, lexicon.line(name+' ').ljust(12, b'\0'))
        with patch.object(inventory, 'MONTHS', inventory.MONTHS[:-1]):
            with self.assertRaisesRegex(ValueError, 'layout'):
                inventory.invitation_dates()

    def test_school_slots(self):
        self.assertEqual(len(school.LINES), 82)
        self.assertEqual(school.line_bytes(": (I'll wait for ", 2),
                         lexicon.line(": (I'll wait for "))
        for size, text in school.LINES.values():
            encoded = school.line_bytes(text, size)
            self.assertEqual(len(encoded + dialogue.padding(size-len(encoded))), size)
        for size, text in school.OPTIONS.values():
            self.assertLessEqual(len(story.lettering(text)), size)

    def test_resident_scripts(self):
        _, before, text = school.TOPIC
        self.assertEqual(len(before.encode('cp932')), len(dialogue.encode(text)))
        self.assertEqual(len(school.EXTRA_LINES), 19)
        self.assertEqual(len(school.EXTRA_OPTIONS), 39)
        stop = 0
        for address, (size, text) in sorted({**school.EXTRA_LINES, **school.EXTRA_OPTIONS}.items()):
            self.assertGreaterEqual(address, stop)
            stop = address + size
            if address in school.EXTRA_OPTIONS:
                data = chapters.replacement('choice', text, size)
                self.assertNotIn(b'\0', data)
            else:
                data = (dialogue.COLON + lexicon.encode(text[2:]) if text.startswith(': ')
                        else dialogue.encode(text))
                data += dialogue.padding(size-len(data))
            self.assertEqual(len(data), size)

    def test_menu_packing(self):
        # PS2 textures store the left pixel in the low nibble.
        tile = [bytearray(range(16))*8 for _ in range(128)]
        stream = menu.pack(tile, 8192)
        self.assertEqual(menu.unpack(stream), tile)
        self.assertEqual(atp.decode(b'ATP\0\0\x20\0\0'+stream, 8192)[:4],
                         bytes.fromhex('10 32 54 76'))
        with self.assertRaises(ValueError):
            menu.pack(tile, 4)
        with self.assertRaises(ValueError):
            menu.paste(tile, 100, 109, menu.label('WED', 30, 30))
        with self.assertRaises(ValueError):
            menu.label('STRESS', 30, 25)

    def test_birthday_selection(self):
        months = [menu.CELLS[0x3b94e0-8*i] for i in range(12)]
        self.assertEqual(months, 'Apr May Jun Jul Aug Sep Oct Nov Dec Jan Feb Mar'.split())
        for day in range(1, 32):
            text = menu.CELLS[0x3b95d8-8*(day-1)]
            self.assertEqual(text, str(day).rjust(2))
            self.assertEqual(len(text.lstrip()), 1 if day < 10 else 2)
        self.assertEqual([menu.CELLS[0x3b9480-8*i] for i in range(4)], ['A', 'B', 'O', 'AB'])
        with self.assertRaisesRegex(ValueError, 'birthday selection'):
            menu.birthday_layout(bytearray(414*2048))

    def test_profile_slots(self):
        for text in menu.CELLS.values():
            value = menu.string(b'123456\0\0', text, wide=True)
            self.assertEqual(len(value), 8)
            self.assertEqual(value.rstrip(b'\0'), story.lettering(text))
        self.assertEqual(menu.string(b'abcd\0\0\0\0', 'Science'), b'Science\0')
        for old, new in ((b'abcd\0\0\0\0', 'Too long'), (b'abcd\0\0\0x', 'A'),
                         (b'%s %s\0\0\0', '%s'), (b'\x13\x03OK\0\0\0\0', 'OK')):
            with self.assertRaises(ValueError):
                menu.string(old, new)
        with self.assertRaises(ValueError):
            menu.string(b'%d%s\0\0\0\0', '%s%d')

    def test_save_summary(self):
        # The right column is filled in separately at a fixed position.
        rows = [menu.PROFILE[i] for i in (0x374210, 0x374230, 0x374250, 0x374270)]
        lines = [fmt % (1, 1, 101) for fmt in rows]
        self.assertTrue(all(s.endswith(':101') and len(s) == len(lines[0]) for s in lines))
        club_field = lines[3][lines[0].index('HP'):lines[3].index(':')]
        self.assertTrue(club_field.isspace())
        for address, club in menu.PROFILE.items():
            if 0x373850 <= address <= 0x3738b8:
                self.assertLessEqual(len(club), len(club_field))

    def test_system_buttons(self):
        source = bytes([0x99])*24576
        buttons = menu.system_buttons(source)
        self.assertEqual(len(buttons), len(source))
        self.assertEqual(buttons[:52], source[:52])
        self.assertEqual(buttons[2*8192+29*64:], source[2*8192+29*64:])
        self.assertNotEqual(buttons[40*64:69*64], source[40*64:69*64])

    def test_sprite_strips(self):
        data = bytearray(80)
        struct.pack_into('<4I', data, 12, 32, 1, 40, 0)
        data[53:56] = b'\x04\x05\x06'
        data[69:72] = b'\x07\x08\x80'
        sheet = menu.Sheet(data, 0, {})
        sheet.strip(0, 2, 10, 20, 35, 24, 2, -18, 0)
        self.assertEqual(struct.unpack_from('<6hB', data, 40), (10, 20, 17, 24, -18, 0, 64))
        self.assertEqual(struct.unpack_from('<6hB', data, 56), (27, 20, 18, 24, -1, 0, 64))
        self.assertEqual(data[53:56]+data[69:72], b'\x04\x05\x06\x07\x08\x80')
        with self.assertRaises(ValueError):
            sheet.strip(0, 0, 10, 20, 35, 24, 1, 0, 0)

    def test_overlapping_regions(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(
                story, 'replacements', return_value={0: b'first', 4: b'second'}):
            output = Path(temp)/'new.iso'
            with self.assertRaisesRegex(ValueError, 'Overlapping'):
                story.build(io.BytesIO(bytes(20)), output)
            self.assertFalse(output.exists())

    def test_streams(self):
        block = random.Random(417).randbytes(256)
        for data in (b'', b'a' * 800, b'abc' * 120, block * 2, block + block[:5],
                     block + block[:17] + block[:18], b'01234567' * 71 + b'end'):
            self.assertEqual(atp.decode(atp.encode(data), len(data)), data)

    def test_long_copy_tie_break(self):
        # Keep the original shortest-first choice at the 256-byte limit
        # and when a longer, earlier match extends past an intervening run.
        for data, stream in (
                (b'*'*257, '0a2a0010ff0000'),
                (b'*'*258, '142a2a0010ff0000'),
                (b'abcd'*129, '50616263640040ff0040ff010000'),
                (b'a'*95 + b'b' + b'a'*225 + b'b' + b'a'*49, 'a26100105d6261001080020e20900000'),
                (b'a'*128 + b'b' + b'a'*128 + b'c', '926100107e6208107f63000000')):
            self.assertEqual(atp.encode(data)[8:], bytes.fromhex(stream))

    def test_known_streams(self):
        # Two literals then a short distance-2 copy of length 4. A long
        # zero word terminates the stream.
        self.assertEqual(atp.decode(b'ATP\0\6\0\0\0\x5cAB\2\0\0', 6), b'ABABAB')
        # One literal, then a long distance-1 extended copy of length 20.
        self.assertEqual(atp.decode(b'ATP\0\x15\0\0\0\x0aX\0\x10\x13\0\0', 21), b'X' * 21)

    def test_malformed(self):
        good = atp.encode(b'date')
        for data in (b'bad', good[:-1], good[:4] + b'\x09\0\0\0' + good[8:],
                     b'ATP\0\2\0\0\0\x03\x01', atp.encode(b'x' * 80)):
            with self.assertRaises(ValueError):
                atp.decode(data, 10)

    def test_control_bytes(self):
        for sector in (0, 1506, 13304):
            for start, text in story.translations(sector):
                if sector == 0 and start in story.CHOICES:
                    self.assertTrue(story.TEXT.fullmatch(story.lettering(text)))
                    continue
                for part in text.split(story.FULL_NAME):
                    for line in dialogue.encode(part).split(b'\r'):
                        self.assertEqual(len(line) % 2, 0)
                        self.assertTrue(all(0xa0 <= b <= 0xcd for b in line[::2]))
                        self.assertTrue(all(32 <= b & 127 <= 122 for b in line[1::2]))
        for invalid in ('a\0b', '\x1b', 'あ', '%s', '{name}', 'x'*22):
            with self.assertRaises(ValueError):
                story.lettering(invalid)
        for invalid in ('', 'a\0b', 'x\ry', '\x1b', 'あ', '{name}', 'x'*37, 'a\nb\nc\nd'):
            with self.assertRaises(ValueError):
                dialogue.encode(invalid)

    def test_packed_dialogue(self):
        self.assertEqual(dialogue.encode(': '), b'\xad ')
        self.assertEqual(dialogue.encode('AA\nB'), b'\xb0\xc1\r\xb1 ')
        self.assertEqual(dialogue.encode('…'), dialogue.encode('...'))
        self.assertEqual(dialogue.padding(0), b'')
        self.assertEqual(dialogue.padding(5), b'\xce\x03\r\xce\x02')
        for n in range(2, 100):
            self.assertEqual(len(dialogue.padding(n)), n)
        for n in (-1, 1):
            with self.assertRaises(ValueError):
                dialogue.padding(n)

    def test_speaker_scope(self):
        header = bytes.fromhex('09 1b 21 49 00 7d 04 81 75')
        src = header + 'こんにちは'.encode('cp932') + b'\x10' + header
        with patch.object(story, 'translations', return_value=[(len(header), 'Hello!')]):
            out = story.translate(src, 1506, len(src))
        self.assertEqual(out[:len(header)], header[:-2] + b'\xad ')
        self.assertEqual(out[-len(header):], header)

    def test_all_introductions(self):
        for sector in (1506, 13304):
            rows = [(i, t) for i, t in story.translations(sector) if story.FULL_NAME in t]
            self.assertEqual(len(rows), 6)
            for i, text in rows[1:]:
                prefix = 'あ'.encode('cp932') * 9 + b'\r'
                src = bytes(i) + prefix + story.FAMILY + story.GIVEN + prefix + b'\x10'
                end, result = story.span(src, sector, i, text)
                self.assertEqual(end, len(src)-1)
                self.assertEqual(len(result), end-i)
                self.assertIn(story.FAMILY + b'\x81\x40' + story.GIVEN, result)

    def test_relocation(self):
        src = b'\x04' + 'こんにちは'.encode('cp932') + b'\x10\x0e\0'
        with patch.object(story, 'translations', return_value=[(1, 'Hello there!')]):
            with self.assertRaises(ValueError):
                story.translate(src, 1506, len(src))
            new = story.translate(src, 1506, 100)
            self.assertEqual(new[11:len(src)], src[11:])
            self.assertEqual(1 + struct.unpack_from('<i', new, 3)[0], len(src))
            self.assertEqual(len(new) - 7 + struct.unpack_from('<i', new, len(new)-5)[0], 11)

    def test_keep_existing_output(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(story, 'replacements', return_value={}):
            path = Path(temp)/'original.iso'
            path.write_bytes(b'original')
            with path.open('rb') as stream, self.assertRaises(FileExistsError):
                story.build(stream, path)
            self.assertEqual(path.read_bytes(), b'original')

    def test_short_read_does_not_publish(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(story, 'replacements',
                                                               return_value={8: b'xyz'}):
            path = Path(temp)/'preview.iso'
            with self.assertRaisesRegex(ValueError, 'Short ISO read'):
                story.build(io.BytesIO(b'short'), path)
            self.assertEqual(list(path.parent.iterdir()), [])

    def test_unsupported_drive_fails_before_copy(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(story, 'write_preview') as write:
            path = Path(temp)/'preview.iso'
            with patch.object(story.os, 'link', side_effect=OSError('unsupported')):
                with self.assertRaisesRegex(OSError, 'hard link'):
                    story.build(io.BytesIO(b'original'), path)
            write.assert_not_called()
            self.assertEqual(list(path.parent.iterdir()), [])

    def test_names_are_commands(self):
        names = story.FAMILY + story.GIVEN
        source = bytes(353) + names + bytes(50)
        start, line = next(story.translations(1506))
        end, replacement = story.span(source, 1506, start, line)
        self.assertEqual(len(replacement), end - start)
        self.assertIn(story.FAMILY + b'\x81\x40' + story.GIVEN, replacement)
        with self.assertRaisesRegex(ValueError, 'name commands'):
            story.span(source, 1506, start, line.replace('{given}', 'Haru'))

    def test_block_checksum(self):
        # The checksum wraps at 32 bits and is stored little-endian.
        self.assertEqual(story.checksum(struct.pack('<II', 0xffffffff, 42)),
                         struct.pack('<I', 41))

    def test_prefix_and_name(self):
        buf = io.BytesIO()
        buf.seek(1570155)
        buf.write('わたし'.encode('cp932') + review.NAME)
        row = dict(id='DATA5.BIN#1570166', page='1570166', draft='{name} out.')
        review.verify_diary(buf, row, 1570166)
        buf.seek(1570155)
        buf.write(b'XX')
        with self.assertRaisesRegex(ValueError, 'opening'):
            review.verify_diary(buf, row, 1570166)
        buf.seek(1570161)
        buf.write(b'!')
        with self.assertRaisesRegex(ValueError, 'name command'):
            review.verify_diary(buf, row, 1570166)


if __name__ == '__main__':
    unittest.main()
