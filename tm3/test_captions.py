import csv
import hashlib
import io
import struct
import unittest
from unittest.mock import patch

import activities
import captions
import cinema
import fieldday
import schoolhall
import minivoices
import story


class CaptionTest(unittest.TestCase):
    def test_minigame_captions(self):
        clips = minivoices.lines()
        self.assertEqual(len(clips), 192)
        self.assertEqual(clips[0x118aa][1], 'I want that hamster!')
        self.assertEqual(clips[0x6201], (28, 'One!'))
        self.assertEqual(clips[0x6202], (28, 'Two!'))
        self.assertNotIn(0x4dc1, clips)
        self.assertEqual(clips[0x4dac], (60, 'Have at you!'))
        self.assertEqual(clips[0x9047][1], "I'm done for...")
        data = minivoices.pack(clips)
        p = 0x4bbab0
        for sound in sorted(clips):
            row = data.pop(p)
            self.assertTrue(any(lo <= p < p+len(row) <= hi
                                for _, _, lo, hi in minivoices.BANKS))
            frames, text = clips[sound]
            actual, duration, x, y, line, link, terminator = struct.unpack_from('<IHBBIII', row)
            self.assertEqual((actual, duration, x, y, line, terminator),
                             (sound, frames, 160-3*len(text), 0, p+20, 0))
            self.assertEqual(row[20:].rstrip(b'\0'), b'\x13\x07'+text.encode('ascii'))
            p = link
        self.assertEqual((p, data), (0, {}))
        with patch.object(minivoices, 'BANKS', minivoices.BANKS[:1]), self.assertRaises(ValueError):
            minivoices.pack(clips)

    def test_invalid_minigame_captions(self):
        header = 'event,voice,until,caption\n'
        for row in ('dash,A6210,1.4,Hi', 'dash,A6210,1.5,  Hello', 'dash,A6208,2.0,café',
                    'dash,A10,1.5,Hey!', 'air hockey,A1234,2.5,'+'a'*25,
                    'dash,A1234,1.5,'+'b'*29, 'dash,A1234,3.6,'+'c'*39):
            with patch('pathlib.Path.open', return_value=io.StringIO(header+row)):
                with self.assertRaisesRegex(ValueError, 'Invalid minigame'):
                    minivoices.lines()
        for sector in (*minivoices.CALLS, *minivoices.FRAMES):
            with self.assertRaises(ValueError):
                minivoices.install(bytearray(0x24000), sector)

    def test_notification_fields(self):
        data = schoolhall.notices()
        self.assertEqual(data[:104], bytes(104))
        self.assertEqual(len(data), 424)
        for j, parts in enumerate(schoolhall.LEARNED):
            for k, item in enumerate(struct.unpack_from('<16s32s32s', data, 104+80*j)):
                self.assertEqual(item[:item.index(0)].decode('ascii'), parts[k])
        first, *rest = schoolhall.LEARNED
        for bad in (first[:2]+('X'*29,), ('a', 'b', ''), ('a', 'b', 'c\nd'),
                    ('a'*16, 'b', 'c'), ('a', 'b', 'café')):
            with patch.object(schoolhall, 'LEARNED', (bad, *rest)), self.assertRaises(ValueError):
                schoolhall.notices()

    def test_discovery_fields(self):
        data = schoolhall.discoveries()
        self.assertEqual(len(data), 96)
        for left, right, start, end, label in struct.iter_unpack('<BB6s12s12s', data):
            self.assertEqual(left, len(start.rstrip(b'\0')))
            self.assertEqual(right, len(end.rstrip(b'\0')))
            self.assertEqual(end[-1], 0)
            self.assertEqual(label[-1], 0)
            self.assertTrue(label.rstrip(b'\0').endswith(b': '))

    def test_field_day(self):
        groups = fieldday.tracks()
        self.assertEqual(tuple(map(len, groups)), (1, 1, 3, 3, 3))
        data = bytearray(26*2048)
        data[-4:] = b'tail'
        fieldday.install(data, 2082)
        self.assertFalse(any(data[:0xcb80]))
        self.assertEqual(data[-4:], b'tail')
        pointers = struct.unpack_from('<7I', data, 0xcd48)
        self.assertEqual(pointers[2:4], (0, 0))
        for i, group in zip((0, 1, 4, 5, 6), groups):
            off = pointers[i]-0x100000
            for j, (time, lines) in enumerate(group):
                ticks, _, _, pos, empty, _ = struct.unpack_from('<HBBIII', data, off+16*j)
                self.assertEqual(ticks, time*6)
                self.assertEqual(empty, 0)
                start = pos-0x100000+2
                self.assertEqual(data[start:data.index(0, start)].decode('ascii'), lines[0])
        with self.assertRaises(ValueError):
            fieldday.install(data, 2082)
        with self.assertRaises(ValueError):
            fieldday.install(data, 2644)

    def test_field_day_calls(self):
        for sector, (frame, voices) in fieldday.EVENTS.items():
            with self.subTest(sector=sector):
                data = bytearray(0x5000)
                struct.pack_into('<II', data, frame, 0x0c04096a, 0x2404002f)
                for off, delay in voices:
                    op = 0x08000000 if off in (0x4774, 0x49c8) else 0x0c000000
                    struct.pack_into('<II', data, off, op | (0x1efd50 >> 2), delay)
                fieldday.install(data, sector)
                self.assertEqual(struct.unpack_from('<II', data, frame), (0x0c043334, 0x2404002f))
                for off, delay in voices:
                    op = 0x08000000 if off in (0x4774, 0x49c8) else 0x0c000000
                    self.assertEqual(struct.unpack_from('<II', data, off), (op | 0x432e0, delay))

    def test_dash_keeps_retail_calls_on_ps2(self):
        # A synthetic dash overlay with the original call and delay instructions.
        sector = 2108
        size = activities.SOURCES[sector][0]
        source = bytearray(size * story.SECTOR)
        source[0x17e08:0x17e28] = b'Original 100 m dash prompt'.ljust(32, b'\0')
        frame, voices = fieldday.EVENTS[sector]
        struct.pack_into('<II', source, frame, 0x0c04096a, 0x2404002f)
        for site, delay in (*voices, *minivoices.CALLS[sector]):
            call = 0x0807bf54 if site in (0x4774, 0x6954) else 0x0c07bf54
            struct.pack_into('<II', source, site, call, delay)
        source[-4:] = story.checksum(source[:-4])
        iso = io.BytesIO()
        pos = sector * story.SECTOR
        iso.seek(pos)
        iso.write(source)
        sources = {sector: (size, hashlib.sha256(source).hexdigest())}
        with patch.object(activities, 'SOURCES', sources):
            args = (iso, 0, story.checksum, story.lettering)
            console = activities.replacements(*args)[pos]
            play = activities.replacements(*args, dash_captions=True)[pos]

        expected = source.copy()
        expected[0x17e08:0x17e28] = b'Press Circle.'.ljust(32, b'\0')
        expected[-4:] = story.checksum(expected[:-4])
        self.assertEqual(console, expected)
        self.assertEqual(play[-4:], story.checksum(play[:-4]))
        changed = {p for p in range(0, len(play)-4, 4) if play[p:p+4] != console[p:p+4]}
        self.assertEqual(changed, {0x3554, 0x3644, 0x3768, 0x3800, 0x3c88, 0x3f18,
                                   0x41b0, 0x4774, 0x6954})

    def test_tracks(self):
        shows = captions.read_cues('planetarium.csv', captions.SHOWS, captions.DURATIONS)
        voices = cinema.tracks()
        school = schoolhall.tracks()
        self.assertEqual(tuple(map(len, (shows, voices, school))), (8, 17, 2))
        self.assertEqual(sum(map(len, shows)), 205)
        self.assertEqual(sum(bool(lines) for talk in voices for _, lines in talk), 235)
        self.assertEqual(sum(not lines for talk in voices for _, lines in talk), 10)
        self.assertEqual(tuple(map(len, school)), (22, 12))
        offscreen = schoolhall.overheard()
        self.assertEqual(len(offscreen), 15)
        self.assertEqual(sum(map(len, offscreen)), 16)
        self.assertEqual(len(offscreen[4]), 2)
        for group in (shows, voices, school, offscreen):
            for track in group:
                self.assertTrue(track[-1][1])
                self.assertTrue(all(0 < t*6 < 65536 for t, _ in track))

    def test_table_and_ink(self):
        # An empty cue draws nothing. A one-line cue hugs the lower edge.
        # A two-line cue stores the bottom line first.
        groups = [[(9, []), (40, ['Hi', 'there!'])], [(20, ['A'])]]
        heads, raw = captions.pack(groups, 0x10000)
        self.assertEqual(heads, [0x10000, 0x10020])
        self.assertEqual(struct.unpack_from('<HBBIII', raw), (54, 0, 0, 0, 0, 1))
        self.assertEqual(struct.unpack_from('<HBBIII', raw, 16),
                         (240, 142, 154, 0x10030, 0x10039, 0))
        self.assertEqual(struct.unpack_from('<HBBIII', raw, 32),
                         (120, 157, 0, 0x1003e, 0, 0))
        self.assertEqual(raw[48:], b'\x13\x07there!\0\x13\x07Hi\0\x13\x07A\0')

    def parse(self, rows, *, pauses=False, length=40):
        content = io.StringIO()
        writer = csv.writer(content)
        writer.writerow(('version', 'season', 'until', 'caption'))
        for t, text in rows:
            writer.writerow(('show', 'spring', t, text))
        content.seek(0)
        with patch('pathlib.Path.open', return_value=content):
            return captions.read_cues('sample.csv', [('show', 'spring')], [length], pauses=pauses)

    def test_allowed_timing(self):
        self.assertEqual(self.parse([('0.5', '[pause]'), ('3.5', 'Stars\nabove')], pauses=True),
                         ([(5, []), (35, ['Stars', 'above'])],))

    def test_reject_bad_timing(self):
        for rows in ([], [('4', 'bad time')], [('3.4', 'too short')], [('4.1', 'too long')],
                     [('0.4', '[pause]'), ('4.0', 'start')],
                     [('2.0', 'Hi'), ('2.0', 'Again'), ('4.0', 'end')],
                     [('1.0', '[pause]'), ('2.0', '[pause]'), ('4.0', 'start')],
                     [('3.0', 'Hi'), ('4.0', '[pause]')],
                     [('2.0', 'Hi'), ('4.0', 'x'*39)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.parse(rows, pauses=True)

    def test_reject_bad_text(self):
        for text in ('', ' x', 'x ', ' x ', 'x\n', '\nx', 'a\nb\nc', 'x'*43, 'a\0b', 'a\tb',
                     'あ', '[pause]'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.parse([('4.0', text)])
        with patch.object(captions, 'read_cues', return_value=([(25, ['top', 'bottom'])],)):
            with self.assertRaisesRegex(ValueError, 'single line'):
                schoolhall.tracks()


if __name__ == '__main__':
    unittest.main()
