"""The Astronomy Club's love horoscopes at the school festival."""
import struct

import lexicon

# The game selects one of seventeen readings by the two sun signs.
# It types two bytes at a time and counts returns separately. Keep each
# line at an even byte length so the blinking cursor stays on the text.
READINGS = (
    ("You two make", "a wonderful match!",
     "You both love to talk. You'll", "never run out of things to say.",
     "You'll be having far too much", "fun to get bored.",
     " ", "Even a stranger could see", "how good you look together."),
    ("You two make", "a wonderful match!",
     "It may be a quiet kind of", "happiness, but there's a lovely",
     "warmth to it. Take things one", "step at a time, and one day",
     "you could find yourselves", "walking down the aisle."),
    ("You two make", "a wonderful match!",
     "Right from the start, you hit", "it off so well it's uncanny.",
     "One of you starts a sentence,", "the other finishes it.",
     "At this rate, you might just", "get swept along all the way",
     "to the altar!"),
    ("You two make", "a promising match.",
     "You're full of energy. That", "bright, quick mind is just",
     "what catches your eye.",
     "Where one of you falls short,", "the other shines. That's where",
     "your luck in love begins."),
    ("You two make", "a promising match.",
     "That sunny, go-getter spirit", "goes well with your wit and",
     "easy way with people.",
     "Look forward to a bright,", "breezy romance."),
    ("You two make", "a promising match.",
     "You're both careful about", "giving your hearts away.",
     "It may take a little time,", "but once you find a way to",
     "take that first step, your", "love will grow steadily."),
    ("You're a fair match.",
     "You may find yourself drawn", "to that lively personality.",
     "Once you're together, though,", "you may both spend a lot of",
     "time worrying about why it's", "so hard. Try to understand",
     "each other and you have a shot."),
    ("You're a fair match.",
     "You've fallen for someone", "who's popular with everyone,",
     "boys and girls alike. That", "can give you plenty to fret",
     "about. But if you share the", "same values and goals,",
     "you two could do quite well."),
    ("You're a fair match.",
     "You like to make things happen.", "It's hard to count on someone",
     "who goes at their own pace.", "Or so it seems to you at times.",
     "Take the trouble to see why", "they do things their way and",
     "stand by them. You'll be fine."),
    ("You're a fair match.",
     "Deep down, you're very", "different people. That may",
     "be part of the attraction.",
     "Learn to cherish the qualities", "you see in each other that",
     "you lack yourselves, and this", "could last a long time."),
    ("The stars have", "a few doubts about this one.",
     "You're easygoing. At times", "you may feel you just can't",
     "keep up. If you're serious", "about being together, make",
     "time to sit down and talk."),
    ("The stars have", "a few doubts about this one.",
     "You're wary of smooth talkers", "and tend to keep your distance.",
     "What you may not realize is", "that they're often just as",
     "uneasy around you.",
     "Still, if you meet halfway,", "who knows? It might work..."),
    ("The stars have", "a few doubts about this one.",
     "Your personalities are likely", "to clash. All that caution,",
     "even over the little things,", "may get on your nerves.",
     "But if you can find it in", "your heart to accept it,",
     "you just might make it work."),
    ("The stars have", "a few doubts about this one.",
     "You wish they'd tell you how", "they really feel. Those who",
     "say the least often feel the", "most. Unless you can hear",
     "what goes unsaid, you may", "have a hard time together."),
    ("You're a poor match.",
     "Your personalities are poles", "apart. It'll take a great deal",
     "of effort to get along.",
     "Unless you're ready to give", "it everything you've got,",
     "it may be best to let go."),
    ("You're a poor match.",
     "What matters most to each of", "you is so different that you'll",
     "both have to keep making", "concessions. And if you can't,",
     "well... perhaps you'd be", "wiser to part ways."),
    ("You're a poor match.",
     "Something feels a little off.", "The closer you get, the more",
     "that small difference will", "grow, until it becomes a gulf",
     "between you. Some problems", "even your very best efforts",
     "can't solve."),
)

HEADINGS = (
    b"You and Me, Head over Heels\xf0@",
    b"\xf0ELove Horoscope\xf0D", b"Moegino High Astronomy Club",
    b"\x13\x03Your birthday", b"\x13\x03Their birthday",
    b"\x13\x03Enter the month and day.",
)


def records():
    start = 0x4a30
    pool = bytearray()
    pointers = {}
    directory = {}
    tables = (0x4410, 0x4438, 0x4460, 0x4488, 0x44b0, 0x44d0, 0x44f8, 0x4520,
              0x4548, 0x4570, 0x4598, 0x45b8, 0x45e0, 0x4608, 0x4630, 0x4650,
              0x4670)

    def add(p, value):
        if not value or b'\0' in value or p in pointers:
            raise ValueError(f'Bad horoscope text at {p:x}')
        if value not in directory:
            directory[value] = 0x100000+start+len(pool)
            pool.extend(value+b'\0')
        pointers[p] = directory[value]

    if len(READINGS) != len(tables):
        raise ValueError('Missing horoscope')
    for i, (base, lines) in enumerate(zip(tables, READINGS)):
        if not 7 <= len(lines) <= 9 or len(lines)*4+base >= (tables+(0x4698,))[i+1]:
            raise ValueError(f'Wrong number of rows for horoscope {i}')
        for j, line in enumerate(lines):
            if not line or len(line) > 32:
                raise ValueError(f'Long horoscope line: {line}')
            add(base+4*j, line.encode('ascii')+b' '*(len(line) % 2))
    for i, (given, family) in enumerate(zip(lexicon.GIVEN, lexicon.FAMILY)):
        full = f'{given} {family}'
        if len(full) > 16 or len(family) > 9:
            raise ValueError('Horoscope name too long')
        add(0x476c+4*i, full.encode('ascii')+b' '*(len(full) % 2))
        add(0x479c+4*i, family.encode('ascii'))
    add(0x4794, b'No Data ')
    add(0x47c4, b'Other')
    for i, text in enumerate((b'OK', b'Mo', b'Day', b'', *HEADINGS)):
        if text:
            add(0x4880+4*i, text)
    # The number tables between 5858 and 5958 remain in Japanese-style
    # full-width numerals. The empty name at 57f8 is also used by slot 0.
    if len(pool) > 0x57f8-start:
        raise ValueError(f'Horoscope bank needs {len(pool)} bytes')
    return pointers, pool.ljust(0x57f8-start, b'\0')


def layout(data):
    """Write the results into the verified Astronomy Club overlay."""
    pointers, pool = records()
    data[0x4a30:0x57f8] = pool
    for p, ptr in pointers.items():
        old, = struct.unpack_from('<I', data, p)
        if not 0x104a30 <= old < 0x1059f0:
            raise ValueError(f'Unexpected horoscope pointer at {p:x}')
        struct.pack_into('<I', data, p, ptr)
