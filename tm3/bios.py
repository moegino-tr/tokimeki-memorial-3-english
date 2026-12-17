"""Full character cards, separate from the notes in System -> Profiles."""
import hashlib
import struct

import lexicon
import menu


DIRECTORY, INDEX, TABLE_END = 0x526488, 0x526780, 0x5267b0
BANK, END = 0x6092e0, 0x60a5a8
TABLE_HASH = '4f8c1ec8eb8e36a5b367e721e39234fa276e3a97eb7c56a9f4f974cc0764f619'
BANK_HASH = '5f4f031a2ef38b5571b07c5a64c7f7a66a823079f8c94fd767a166b99a1ea245'
NAMES = tuple(f'{a} {b}' for a, b in zip(lexicon.GIVEN, lexicon.FAMILY))+(
    '??? Mori', 'Prototype Two',
)
FACTS = (
    ('Sep 11, 1986', 'Virgo', 'O', 158, 'Baking', 'Cake'),
    ('May 11, 1986', 'Taurus', 'B', 155, 'Taking things apart', 'Potato chips'),
    ('Aug 14, 1986', 'Leo', 'AB', 168, 'Acting', 'Fine ice cream'),
    ('Jun 8, 1986', 'Gemini', 'A', 161, 'Talking', 'Fast food'),
    ('Feb 6, 1987', 'Aquarius', 'A', 162, 'Martial arts', 'Soft yatsuhashi'),
    ('Apr 18, 1986', 'Aries', 'A', 164, "Cat's cradle/exorcism", 'Black coffee'),
    ('Dec 5, 1986', 'Sagittarius', 'B', 152, 'Odd jobs', 'Rice, fried chicken'),
    ('Oct 12, 1986', 'Libra', 'O', 160, 'Piano', 'Darjeeling tea'),
    ('Jan 16, 1987', 'Capricorn', 'AB', 180, 'Sparkling', 'Pasta'),
    ('Nov 19, 1986', 'Scorpio', 'A', 175, 'Instant focus', 'Doughnuts'),
    ('???', '?', '?', '???', '???', '???'),
)
# Preserve each card's vertical spacing and the smaller type used on
# specific rows. The game changes the scaling one line at a time.
STORIES = (
    (
        "A kind, rather shy girl. All",
        "through grade school and junior",
        "high, hardly anyone noticed her.",
        "It took nerve to try a new",
        "look. Now she's popular, and",
        "all the attention has her a",
        "little bewildered. Boys and",
        "girls alike love her kindness.",
        "Chitose is her closest friend.",
    ), (
        "This maverick inventor has total",
        "faith in science. She builds",
        "machines big and small, for",
        "land, sea and air. With the most",
        "innocent smile, she'll sweetly",
        "ask you for the impossible.",
        "She means well, but the havoc",
        "she wreaks! There seems to be",
        "a purpose behind it all, though.",
    ), (
        "Her mother is a stage actress,",
        "her father a film director.",
        "A born star, she's the dream",
        "girl of every boy at school.",
        "She went against her parents'",
        "wishes to attend Moegino High.",
        "Is that haughty streak of hers",
        "a sign of her resolve to trust",
        "herself and go her own way?",
    ), (
        "Full of life, with a Kansai",
        "accent to match. She can set",
        "up a joke or deliver the",
        "punch line. She follows every",
        "teen craze, and nobody beats",
        "her at finding out the latest",
        "news in class. English is a",
        "passion of hers. She hopes",
        "to study it abroad someday.",
    ), (
        "A traditional Japanese beauty",
        "with a love of her culture and",
        "martial arts. Always smiling,",
        "gentle, quiet and composed,",
        "she can be quite girlish, too.",
        "Her grandfather got her into",
        "aikido as a child. She's adept",
        "at any Japanese martial art.",
    ), (
        "A mysterious loner who comes",
        "and goes like a ghost. Cool",
        "and a little blunt, she keeps",
        "you guessing. Something dark",
        "looms behind her actions...",
    ), (
        "The queen of part-time jobs!",
        "So much energy in such a tiny",
        "frame. She laughs in the face",
        "of hardship. Her grades are",
        "average, but on the job she's",
        "a pro. From the cash register",
        "to cleaning, laundry, cooking,",
        "sewing, babysitting and even",
        "papering umbrellas. What next?",
    ), (
        "The sheltered daughter of a CEO.",
        "She excels at everything from",
        "sports to schoolwork to art.",
        "An accomplished pianist, she's",
        "often heard playing in the",
        "music room. There's a sadness",
        "in her eyes, as though she'd",
        "been hurt badly long ago...",
    ), (
        "Tall, handsome and good at",
        "every sport. Girls adore him.",
        "His digs at the other boys",
        "leave him few male friends.",
        "He has absolute faith in",
        "himself. A touch of vanity, too.",
    ), (
        "A well-off doctor's son and",
        "keen photographer with some",
        "dubious talents, like 'instant",
        "focus.' Easy to talk to, he's",
        "quite a hit with the girls.",
    ), (
        "We know this younger student's",
        "last name. That's all. Is her",
        "hair bow really the ribbon",
        "from her uniform? Who knows?",
    ), (
        "To try copying a personality,",
        "Rika built your robot double.",
        "One extra wrinkle by the eyes.",
    ),
)


def lines(number):
    yield NAMES[number].center(20).rstrip()
    if number < len(FACTS):
        birth, sign, blood, height, talent, likes = FACTS[number]
        yield 'Born   '+birth
        yield 'Sign   '+sign
        yield 'Blood  '+blood
        yield f'Height {height} cm'
        yield 'Skill  '+talent
        yield 'Likes  '+likes
        yield ' '
    yield from STORIES[number]
    yield ''


def replacements(iso, elf):
    def read(first, last, digest):
        iso.seek(elf+first-menu.BIAS)
        data = iso.read(last-first)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'Unknown character bios at {first:x}')
        return bytearray(data)

    table = read(DIRECTORY, TABLE_END, TABLE_HASH)
    source = read(BANK, END, BANK_HASH)
    pool, words = bytearray(), {}
    for i, name in enumerate(NAMES):
        start = struct.unpack_from('<I', table, INDEX-DIRECTORY+4*i)[0]
        for n, text in enumerate(lines(i)):
            p = start-DIRECTORY+4*n
            address = struct.unpack_from('<I', table, p)[0]
            style = chr(source[address-BANK])
            expected = '9' if not text else '0' if not n else '8' if text == ' ' else (
                '1' if i < len(FACTS) and n < 7 else '234')
            if style not in expected or len(text) > {'0': 20, '1': 28, '4': 30, '3': 32}.get(style, 31):
                raise ValueError(f'Check {name}, line {n} ({style}): {text!r}')
            key = (style, text)
            if key not in words:
                words[key] = BANK+len(pool)
                pool.extend((style+text).encode('ascii')+b'\0')
            struct.pack_into('<I', table, p, words[key])
    if len(pool) > END-BANK:
        raise ValueError('The character bios will not fit')
    return {elf+DIRECTORY-menu.BIAS: table, elf+BANK-menu.BIAS: pool.ljust(END-BANK, b'\0')}
