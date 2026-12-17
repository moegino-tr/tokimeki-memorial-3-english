"""Names and descriptions in Items, Outfit Check and hobby results.

Keep the game's inventory order. Index zero and the final empty record
share a blank outside the text area. Each real record is 28 bytes, with
two pointers followed by 20 bytes of gameplay data.
"""
import hashlib
import struct

import lexicon
import menu

BIAS = 0x1d7f00
TABLE, END = 0x4bf554, 0x4c0eb4
FIRST, LAST = 0x604b20, 0x606b38
MODELS = ('Yamato', 'Vic Viper', 'Chime', 'Bell', 'Buddy Bird', 'Pining Tank',
          'Bomb Bull', 'Crush Drill', 'Jilted Jet')
GAMES = ('Shooter', 'Fighter', 'Dating sim', 'Strategy', 'Epic RPG')
TIERS = ('Budget', 'Deluxe', 'Rare')
# The CD collection, the hobby screen and the portraits use different orders.
GENRES = ('Idol', 'Anime/game', 'Classical', 'Jazz', 'Rock')
PORTRAITS = ('Makihara', 'Kawai', 'Oda', 'Aizawa', 'Shinjo', 'Tachibana', 'Watarai', 'Izumi')

# A missing description means the Japanese game repeats the item's name.
# Descriptions can use the narrow dialogue font. The name has to work
# both as a wide label in the list and as a command in an event.
ITEMS = (
    ('Garden guide', 'A magazine for gardeners.'),
    ('Garden tools', 'A set of gardening tools.'),
    ('Roses', "She'll love these."),
    ('Mums', "She'll love these... maybe."),
    ('Tulips', "She'll love these."),
    ('Cactus', 'Tiny. Edible, too.'),
    ('Azalea', 'Some girls like these.'),
    ('Camellia', 'Some girls like these.'),
    ('Aloe', 'Good for cuts. Tasty, too.'),
    ('Coffee beans', 'Unroasted coffee beans. Yuck.'),
    ('Orchid', 'An expensive potted orchid.'),
    ('Mandrake', "I'm scared to pull it up."),
    ('Fishing guide', 'A magazine for anglers.'),
    ('Fishing gear', 'All the tackle I need.'),
    ('Bream print', 'A fine big red sea bream.'),
    ('Marlin print', 'That marlin was HUGE.'),
    ('Leaky kettle', "I caught it. It won't hold water."),
    ('Kettle print', 'Fine. I made a print of it.'),
    ('Shark print', 'I risked my life for this!'),
    ('Coelacanth print', 'Was I allowed to do that?'),
    ('Carp print', 'A magnificent carp.'),
    ('Bass print', 'Now THAT was a big black bass!'),
    ('Rubber boot', 'Fished it up. Still wearable.'),
    ('Boot print', 'A souvenir of my defeat.'),
    ('Sewing guide', 'A needlework magazine.'),
    ('Sewing kit', 'Everything I need to sew.'),
    ('Fashion mag', 'All the latest styles.'),
    ('Dust cloth', 'Sturdy and handy. I sewed it.'),
    ('Felt wallet', "Even a kid wouldn't use this."),
    ('Pillowcase', 'I sleep like a log.'),
    ('Knit gloves', 'Warm and made with love.'),
    ('Knit scarf', 'Warm and made with love.'),
    ('Knit sweater', 'Warm and made with love.'),
    ('Romance', 'A real tearjerker.'),
    ('Romance (read)', 'Finished it. Still sad.'),
    ('Mystery', 'A tough one to crack.'),
    ('Mystery (read)', 'Finished it. What a puzzle.'),
    ('Poetry', 'Right to the heart.'),
    ('Poetry (read)', 'I read every poem.'),
    ('Fairy tale', 'A penguin at the North Pole.'),
    ('Tale (read)', 'I finished the fairy tale.'),
    ('My poems', "I reread them. I could just die."),
    ('My fairy tale', "I'm proud of this one."),
    ('My mystery', "I'm proud of this one."),
    ('My romance', "I'm proud of this one."),
    ('Art guide', "A beginner's art magazine."),
    ('Art supplies', 'My set of art tools.'),
    ('Shiratori', 'A portrait. Hey, pretty good!'),
    ('Yabe', 'A portrait. Hey, pretty good!'),
    ('Harbor view', 'A day at the harbor.'),
    ('Mountain view', 'I can feel the mountain breeze.'),
    ('Sculpture', "It's... exploding."),
    ('Blue Sky', 'Blue Sky, White Clouds. Nice ink!'),
    ('Happy New Year', 'Nice brushwork!'),
    *(pair for name in PORTRAITS for pair in (
        (name + '?', f'It could be {name}... maybe.'),
        (name, f'A portrait of {name}. Nailed it!'))),
    ('Cookbook', 'A guide to cooking.'),
    ('Dessert guide', 'A guide to making sweets.'),
    ('Cookies', 'They look delicious!'),
    ('Burnt cookies', "That's... charcoal, right?"),
    ('Cake', 'It looks delicious!'),
    ('Burnt cake', 'Looks more like brown bread.'),
    ('Ice cream', 'It looks delicious!'),
    ('Icy mess', "That's just crushed ice."),
    ('Potato chips', 'They look delicious!'),
    ('Burnt chips', 'Like burnt rice crackers.'),
    ('Love bento', 'Packed with love.'),
    ('Bad bento', '...Is this edible?'),
    ('Tea blend', 'Black tea I blended myself.'),
    ('My coffee', None),
    ('Ultimate bento', None),
    ('Best ice cream', 'The ultimate ice cream!'),
    ('Game catalog', None),
    ('Game guide', None),
    *(pair for game in GAMES for pair in (
        (game, None), (game + ' (won)', 'I beat the game.'))),
    ('Shovel', None),
    ('Rusty headband', None),
    ('Beauty mark', 'An ancient fake. Goes under my eye.'),
    ('Killer koala', 'A clay koala doll.'),
    ('Koala hairdo', 'A statue of a woman with koala hair.'),
    ('Alien figure', 'An alien in ancient clay.'),
    ('Fossil tree', None),
    ('Rusty bell', None),
    ('Dino fossil', None),
    ('Pretty pebble', None),
    ('Fuzzball', 'It rolls along, all alone.'),
    ('Model guide', 'A guide to scale models.'),
    *(pair for model in MODELS for pair in (
        (model + ' kit', 'Ready to build.'),
        (model, 'Finished model.'))),
    ('Heartbreak Bot', 'Combine! Great Heartbreak Bot!'),
    ('Birdcage', 'Just the cage.'),
    ('Budgie', 'A cage and a baby budgie.'),
    ('Baby budgie', 'Cage, toys and a baby budgie.'),
    ('Adult budgie', 'Cage, toys and an adult budgie.'),
    ('Budgie pair', 'Cage, toys and a couple.'),
    ('New parents', 'Cage, toys, parents and a chick.'),
    ('Bird family', 'Cage, toys and a whole family.'),
    ('Big flock', 'Cage, toys and one big family.'),
    ('CD catalog', 'A magazine about CDs.'),
    *(pair for level, tier in enumerate(TIERS) for genre in GENRES
      for pair in (
          (f'{genre} Set {level+1}', f'{tier} CD collection.'),
          (f'{genre} {level+1} OK', f'Played this {tier.lower()} set to death.'))),
    ('Tee', None), ('Track jacket', None), ('Casual shirt', None),
    ('Chinos', None), ('Jeans', None), ('Sweats', None), ('Shorts', None),
    ('Sneakers', None), ('Loafers', None), ('Sandals', None), ('Cap', None),
    ('Straw hat', 'A big straw hat.'),
    ('Cleats', 'One pair for every sport!'),
    ('Geta', 'Wooden clogs for tough guys.'),
    ('Dress shirt', 'Fancy. One size fits all.'),
    ('Dress slacks', 'Fancy. One size fits all.'),
    ('Sweater', 'One size fits all.'),
    ('Bandana', None), ('Diamond studs', None), ('Pink lipstick', None),
    ('Red lipstick', None), ('Leather jacket', 'One size fits all.'),
    ('Plush dog', None), ('Cape', None), ('Black frames', None),
    ('Aloha shirt', None), ('Chemistry book', 'Physical chemistry.'),
    ('Lab coat', 'One size fits all.'), ('Beret', None),
    ('Pheromone scent', None), ('Briefs', 'Skin-tight.'),
    ('Lift boots', 'Make me look taller.'),
    ('Toy mallet', 'It squeaks on impact.'),
    ('Gag glasses', 'Mustache and bald cap included.'),
    ('Reversible cape', 'Wear it either way.'),
    ('Evil cape', 'Gives me that secret society look.'),
    ('Shades', None), ('Bald cap', None), ('Ninja kit', None),
    ('Growth kit', None), ('Sleep tutor', None),
    ('Old test', 'I got eight points on this?!'),
    ('Hot spring stay', 'Family only.'),
    ('Hawaii flights', 'Family only.'),
    ('Boy idol photo', None), ('Girl idol photo', None),
    ('Enka star (M)', 'Enka is all heart, they say.'),
    ('Enka star (F)', 'Enka is all heart, they say.'),
    ('Hacker photo', 'A legend. Looks like a hippie.'),
    ('Tissues', None), ('Toilet roll', None), ('Soap set', None),
    ('Hamster', 'Give to Makihara now or it runs off.'),
    ('CPU booster', 'Web pages load a little faster.'),
    ('Health charm', 'Bigger HP and PE gains.'),
    ('Study charm', 'Bigger Lit, Sci and Art gains.'),
    ('Luck charm', 'Meet more girls after school.'),
    ('White tee', None), ('Black tee', None), ('White shirt', None),
    ('Black shirt', None), ('Black chinos', None), ('Blazer', None), ('Slacks', None),
)


def pack(table, lettering):
    """Reuse the original pool, sharing identical strings and keeping pairs aligned."""
    if len(ITEMS) != 232 or len(table) != 28 * len(ITEMS):
        raise ValueError("Wrong inventory size")
    links = {}
    pool = bytearray()
    table = bytearray(table)

    def add(raw):
        if not raw or 0 in raw:
            raise ValueError("Empty or unterminated item")
        if raw not in links:
            links[raw] = FIRST + len(pool)
            pool.extend(raw + bytes(2 - len(raw) % 2))
        return links[raw]

    for i, (name, note) in enumerate(ITEMS):
        if len(name) > 16 or '\n' in name:
            raise ValueError(f"Invalid item name: {name}")
        p = add(lettering(name))
        q = add(lexicon.encode(note)) if note else p
        struct.pack_into('<II', table, 28*i, p, q)
    if len(pool) > LAST-FIRST:
        raise ValueError(f"Item text needs {len(pool)}/{LAST-FIRST} bytes")
    return bytes(table), bytes(pool).ljust(LAST-FIRST, b'\0')


def replacements(iso, elf, lettering):
    def read(start, end, digest):
        iso.seek(elf + start - BIAS)
        data = iso.read(end-start)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected inventory data at {start:#x}")
        return data

    table = read(TABLE, END, '364169e06c75e06933e5381f6e441b6dc1fc023d97ce9a23a5f5f86ddae884be')
    read(FIRST, LAST, '4759fa80fd6ac1faa7d0df29d6b489f7e5728d751c7a83169e829a5efed08661')
    records, text = pack(table, lettering)
    return {elf+TABLE-BIAS: records, elf+FIRST-BIAS: text}


# In the Christmas exchange and the TV shop the protagonist says the
# name of a variable item in the middle of a sentence. Use a spoken
# noun phrase, including the article or plural. Keep the shorter label
# on the item list and in the centered notification. No dialogue needs
# a "(read)" or "(won)" suffix to distinguish two copies of a book or game.
SPOKEN = (
    'a gardening magazine', 'some gardening tools', 'a bouquet of roses',
    'a bouquet of mums', 'a bouquet of tulips', 'a potted cactus',
    'a potted azalea', 'a potted camellia', 'an aloe plant',
    'some unroasted coffee beans', 'an orchid', 'a mandrake',
    'a fishing magazine', 'some fishing gear', 'a print of a sea bream',
    'a print of a marlin', 'a leaky kettle', 'a print of a leaky kettle',
    'a print of a shark', 'a print of a coelacanth', 'a print of a carp',
    'a print of a bass', 'a rubber boot', 'a print of a boot',
    'a sewing magazine', 'a sewing kit', 'a fashion magazine',
    'a hand-sewn dust cloth', 'a felt wallet', 'a hand-sewn pillowcase',
    'a pair of hand-knit gloves', 'a hand-knit scarf', 'a hand-knit sweater',
    *(book for book in ('a romance novel', 'a mystery novel',
                        'a book of poems', 'a fairy tale') for _ in range(2)),
    'a book of original poems', 'an original fairy tale', 'an original mystery',
    'an original romance novel', 'an art magazine', 'some art supplies',
    'a portrait of Shiratori', 'a portrait of Yabe', 'a painting of the harbor',
    'a mountain landscape', 'a sculpture', 'a Blue Sky scroll',
    "some New Year's calligraphy",
    *(text for name in PORTRAITS for text in (
        f'a bad portrait of {name}', f'a portrait of {name}')),
    'a cookbook', 'a dessert cookbook', 'some homemade cookies', 'some burnt cookies',
    'a homemade cake', 'a burnt cake', 'some homemade ice cream', 'some crushed ice',
    'some homemade potato chips', 'some burnt potato chips', 'a bento made with love',
    'a botched bento', 'a special blend of tea', 'some homemade coffee',
    'the ultimate bento', 'the ultimate ice cream', 'a game catalog',
    'a strategy guide',
    *(game for game in ('a shooter', 'a fighting game', 'a dating sim',
                        'a strategy game', 'an epic RPG') for _ in range(2)),
    'a shovel', 'a rusty headband', 'a fake beauty mark', 'a killer koala figurine',
    'a koala-haired figurine', 'a clay alien', 'a fossilized tree', 'a rusty bell',
    'a dinosaur fossil', 'a pretty pebble', 'a little fuzzball', 'a model catalog',
    *(text for name in MODELS for text in (
        f'a {name} model kit', f'a model of {name}')),
    'a Heartbreak Bot model', 'a birdcage', 'a baby budgie', 'a baby budgie',
    'a grown budgie', 'a pair of budgies', 'two budgies and a chick',
    'a family of budgies', 'a whole flock of budgies', 'a CD catalog',
    *(f'a {tier} {genre} CD set' for tier in ('budget', 'deluxe', 'rare')
      for genre in ('idol', 'anime/game', 'classical', 'jazz', 'rock')
      for _ in range(2)),
    'a T-shirt', 'a track jacket', 'a casual shirt', 'a pair of chinos',
    'a pair of jeans', 'a pair of sweatpants', 'a pair of shorts', 'a pair of sneakers',
    'a pair of loafers', 'a pair of sandals', 'a baseball cap', 'a straw hat',
    'a pair of cleats', 'a pair of geta', 'a dress shirt', 'a pair of dress slacks',
    'a sweater', 'a bandana', 'a pair of diamond studs', 'some pink lipstick',
    'some red lipstick', 'a leather jacket', 'a stuffed dog', 'a cape',
    'some black-rimmed glasses', 'a Hawaiian shirt', 'a physical chemistry book',
    'a lab coat', 'a beret', 'some pheromone perfume', 'a pair of briefs',
    'a pair of elevator boots', 'a squeaky hammer', 'some gag glasses',
    'a reversible cape', 'a world domination cape', 'a pair of shades', 'a bald cap',
    'a ninja kit', 'a height gain kit', 'a sleep learning kit', 'an old test paper',
    'a family hot spring getaway', 'family tickets to Hawaii', 'a photo of a boy idol',
    'a photo of a girl idol', "a male enka star's photo",
    "a female enka star's photo",
    "a legendary hacker's photo", 'a pack of tissues', 'a roll of toilet paper',
    'a set of soaps', 'a hamster', 'a CPU booster', 'a health charm', 'a study charm',
    'a good luck charm', 'a white T-shirt', 'a black T-shirt', 'a white shirt',
    'a black shirt', 'a pair of black chinos', 'a blazer', 'a pair of slacks',
)

# The game uses event command 0x800c for both centered labels and dialogue.
# At 0x242ac4, a0 is the ordinary label and v1 is the event's variables.
# Keep it for the formatting path (0xabe760), item-use notices (operand 2),
# and centered awards. The six spoken lookups in scripts 1148, 1720 and
# 1724 follow a line break or silent pad and use variable 22, 23 or 35 hex.
# Leave command dispatch, the item number and the queue routine untouched.
PHONE, CODE, INDEX = 0x4d5c60, 0x4d8320, 0x4d8400
BANKS = ((0x4d85d0, 0x4d8ec5), (0x4d96c0, 0x4d9d60))
LOOKUP = (
    0x3c0800ac,  # 4d8320  lui t0,0xac
    0x8d08e760,  # 4d8324  lw t0,-6304(t0)
    0x15000018,  # 4d8328  bnez t0,4d838c
    0x94680028,  # 4d832c  lhu t0,40(v1)
    0x2508ffff,  # 4d8330  addiu t0,t0,-1
    0x2d0900e8,  # 4d8334  sltiu t1,t0,232
    0x11200014,  # 4d8338  beqz t1,4d838c
    0x3c0a004d,  # 4d833c  lui t2,0x4d
    0x8e490000,  # 4d8340  lw t1,0(s2)
    0x912bfff5,  # 4d8344  lbu t3,-11(t1)
    0x240c0002,  # 4d8348  li t4,2
    0x116c0003,  # 4d834c  beq t3,t4,4d835c
    0x240c000d,  # 4d8350  li t4,13
    0x156c000d,  # 4d8354  bne t3,t4,4d838c
    0x00000000,  # 4d8358  nop
    0x912bfffb,  # 4d835c  lbu t3,-5(t1)
    0x240c0035,  # 4d8360  li t4,53
    0x116c0004,  # 4d8364  beq t3,t4,4d8378
    0x256bffde,  # 4d8368  addiu t3,t3,-34
    0x2d6b0002,  # 4d836c  sltiu t3,t3,2
    0x11600006,  # 4d8370  beqz t3,4d838c
    0x00000000,  # 4d8374  nop
    0x00084040,  # 4d8378  sll t0,t0,0x1
    0x3c09004e,  # 4d837c  lui t1,0x4e
    0x01094021,  # 4d8380  addu t0,t0,t1
    0x95088400,  # 4d8384  lhu t0,-31744(t0)
    0x010a2021,  # 4d8388  addu a0,t0,t2
    0x080c3ab0,  # 4d838c  j 30eac0
    0x00000000,  # 4d8390  nop
    0x00000000,  # 4d8394  nop
    0x00000000,  # 4d8398  nop
    0x00000000,  # 4d839c  nop
)


def phrases():
    """Two short banks in the unused tails of two compressed phone pages."""
    if len(SPOKEN) != 232 or INDEX+2*len(SPOKEN) != BANKS[0][0]:
        raise ValueError('Wrong spoken item count')
    links, data = {}, [bytearray() for _ in BANKS]
    pointers = bytearray()
    for text in SPOKEN:
        if not 1 <= len(text) <= 27 or not text.isascii() or not text.isprintable():
            raise ValueError(f'Invalid spoken item: {text!r}')
        if text not in links:
            raw = lexicon.encode(text) + bytes(2)
            for bank, (p, end) in zip(data, BANKS):
                if p+len(bank)+len(raw) <= end:
                    links[text] = p+len(bank)
                    bank.extend(raw)
                    break
            else:
                raise ValueError('Spoken items exceed phone pages')
        pointers.extend(struct.pack('<H', links[text]-0x4d0000))
    if CODE+len(LOOKUP)*4 > COMMA or COMMA+len(NAME_COMMA)*4 > INDEX:
        raise ValueError('Spoken item routine too long')
    return {CODE: struct.pack(f'<{len(LOOKUP)}I', *LOOKUP), INDEX: pointers,
            COMMA: struct.pack(f'<{len(NAME_COMMA)}I', *NAME_COMMA),
            **{p: bank for bank, (p, _) in zip(data, BANKS)}}


# Between the item routine and the item table there are 96 unused
# bytes. When a name ends a sentence, the game's own name display
# call also prints the preceding comma. The punctuation that follows
# the name has a private phrase code (DE BB..C5). The game skips
# this entire call when the name is silent.
COMMA = 0x4d83a0
NAME_COMMA = (
    0x8e480000,  # 4d83a0  lw t0,0(s2)
    0x91090000,  # 4d83a4  lbu t1,0(t0)
    0x340a00de,  # 4d83a8  li t2,0xde
    0x152a000c,  # 4d83ac  bne t1,t2,4d83e0
    0x91090001,  # 4d83b0  lbu t1,1(t0)
    0x2529ff45,  # 4d83b4  addiu t1,t1,-187
    0x2d29000b,  # 4d83b8  sltiu t1,t1,11
    0x11200008,  # 4d83bc  beqz t1,4d83e0
    0x00000000,  # 4d83c0  nop
    0x27bdfff0,  # 4d83c4  addiu sp,sp,-16
    0xffbf0000,  # 4d83c8  sd ra,0(sp)
    0x3c04004e,  # 4d83cc  lui a0,0x4e
    0x0c0c3ab0,  # 4d83d0  jal 30eac0
    0x248483e8,  # 4d83d4  addiu a0,a0,-31768
    0xdfbf0000,  # 4d83d8  ld ra,0(sp)
    0x27bd0010,  # 4d83dc  addiu sp,sp,16
    0x080c3ab0,  # 4d83e0  j 30eac0
    0x02002025,  # 4d83e4  move a0,s0
    0x000020a6,  # 4d83e8  packed comma, space, terminator
)


# Use the remaining space on the second phone sheet for dates in
# invitations and reminders. The original script emits a number, a
# separator and a number. It leaves the next instruction in *s2.
# When the first number is an unpadded month (1..12) and the next two
# tokens are our packed slash and the day command, queue "February "
# and step over the slash. The game still computes and prints the day.
# Leave the calendar, choices, numeric fields and saved dates alone.
DATES, MONTH_TABLE = 0x4d9d60, 0x4d9de0
MONTHS = ('January', 'February', 'March', 'April', 'May', 'June',
          'July', 'August', 'September', 'October', 'November', 'December')
PRINT_MONTH = (
    0x16600017,  # 4d9d60  bnez s3,4d9dc0
    0x2688ffff,  # 4d9d64  addiu t0,s4,-1
    0x2d09000c,  # 4d9d68  sltiu t1,t0,12
    0x11200014,  # 4d9d6c  beqz t1,4d9dc0
    0x8e4a0000,  # 4d9d70  lw t2,0(s2)
    0x914b0000,  # 4d9d74  lbu t3,0(t2)
    0x396b00ce,  # 4d9d78  xori t3,t3,0xce
    0x15600010,  # 4d9d7c  bnez t3,4d9dc0
    0x00000000,  # 4d9d80  nop
    0x914b0001,  # 4d9d84  lbu t3,1(t2)
    0x396b002f,  # 4d9d88  xori t3,t3,0x2f
    0x1560000c,  # 4d9d8c  bnez t3,4d9dc0
    0x00000000,  # 4d9d90  nop
    0x914b0002,  # 4d9d94  lbu t3,2(t2)
    0x396b000c,  # 4d9d98  xori t3,t3,0xc
    0x15600008,  # 4d9d9c  bnez t3,4d9dc0
    0x000848c0,  # 4d9da0  sll t1,t0,0x3
    0x00084080,  # 4d9da4  sll t0,t0,0x2
    0x01094021,  # 4d9da8  addu t0,t0,t1
    0x3c04004e,  # 4d9dac  lui a0,0x4e
    0x00882021,  # 4d9db0  addu a0,a0,t0
    0x24849de0,  # 4d9db4  addiu a0,a0,-25120
    0x254a0002,  # 4d9db8  addiu t2,t2,2
    0xae4a0000,  # 4d9dbc  sw t2,0(s2)
    0x080c3ab0,  # 4d9dc0  j 30eac0
    0x00000000,  # 4d9dc4  nop
)


def invitation_dates():
    table = bytearray()
    for name in MONTHS:
        raw = lexicon.line(name + ' ')
        if len(raw) > 10 or b'\0' in raw:
            raise ValueError(f'Invalid month: {name!r}')
        table.extend(raw.ljust(12, b'\0'))
    code = struct.pack(f'<{len(PRINT_MONTH)}I', *PRINT_MONTH)
    if (DATES != BANKS[-1][1] or DATES + len(code) > MONTH_TABLE or
            len(table) != 144 or MONTH_TABLE + len(table) > PHONE + 0x4215):
        raise ValueError('Invalid invitation date layout')
    return {DATES: code, MONTH_TABLE: table}


def localize(iso, elf, patches):
    addr = elf+PHONE-BIAS
    sheet = bytearray(patches[addr])
    ranges = ((0x2020, CODE-PHONE, 0x3265), (0x3270, BANKS[1][0]-PHONE, 0x4215))
    if len(sheet) != 0x4215 or any(any(sheet[mid:end]) for _, mid, end in ranges):
        raise ValueError('Occupied phone texture space')
    for p, raw in {**phrases(), **invitation_dates()}.items():
        sheet[p-PHONE:p-PHONE+len(raw)] = raw
    for start, mid, end in ranges:
        if menu.unpack(sheet[start:end]) != menu.unpack(sheet[start:mid]):
            raise ValueError('Spoken item changes the phone texture')
    site = elf+0x242ac4-0x1d7ec0
    iso.seek(site)
    if site in patches or iso.read(8) != struct.pack('<II', 0x0c0c3ab0, 0):
        raise ValueError('Unexpected item display routine')
    patches[site] = struct.pack('<I', 0x0c000000 | CODE >> 2)
    site = elf+0x251d70-0x1d7ec0
    iso.seek(site)
    if site in patches or iso.read(8) != struct.pack('<II', 0x0c0c3ab0, 0x26041890):
        raise ValueError('Unexpected date number call')
    patches[site] = struct.pack('<I', 0x0c000000 | DATES >> 2)
    site = elf+0x251868-0x1d7ec0
    iso.seek(site)
    if site in patches or iso.read(8) != struct.pack('<II', 0x0c0c3ab0, 0x0200202d):
        raise ValueError('Unexpected player name display call')
    patches[site] = struct.pack('<I', 0x0c000000 | COMMA >> 2)
    patches[addr] = sheet
