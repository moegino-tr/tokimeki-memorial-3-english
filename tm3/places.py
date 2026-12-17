"""Place names in the date planner, dialogue and small scene captions."""
import hashlib
import struct

import lexicon

# The map takes two-byte characters. Entries with no dedicated invitation
# string can still have a named map button, e.g. the shrine and the Dome.
MAP = (
    'Home', 'Coffee Shop', 'Riverside', 'Hilltop Park', 'Shops',
    'Arcade', 'Shrine Gate', 'Gardens', 'Marine Bridge', 'Station', 'Cafe',
    'Bus Terminal', 'Cinema', 'Concert Hall', 'Theater', 'Planetarium',
    'Dept. Store', 'Electric Town', 'Bowling', 'Ice Rink', 'Art Museum',
    'Aquarium', 'Indoor Pool', 'Dome', 'Cruise', 'Diner', 'Theme Park',
    'Beach', 'Mountains', 'Event Hall', 'Zoo', 'Fireworks', 'Christmas',
)
REGIONS = ('Hills', 'Town', 'Nearby', 'Far Away')
# The map is also used beside the date. Keep its short labels separate
# from the phrases following "How about" and "Let's meet ... at".
MEETING = (
    'home', 'the coffee shop', 'Riverside Park', 'Hilltop Park', 'the shops',
    'the arcade', 'the shrine gate', 'the gardens', 'Marine Bridge', 'the station',
    'the cafe', 'the bus terminal', 'the cinema', 'the concert hall', 'the theater',
    'the planetarium', 'the department store', 'Electric Town', 'the bowling alley',
    'the ice rink',
)
INVITATIONS = {
    **dict(enumerate(MEETING)), 4: 'going shopping', 7: 'the botanical gardens',
    12: 'the movies', 13: 'a concert', 14: 'a play', 18: 'bowling', 19: 'ice skating',
    20: 'the art museum', 21: 'the aquarium', 22: 'the indoor pool', 24: 'a boat ride',
    25: 'the diner', 26: 'the theme park', 27: 'the beach', 28: 'the mountains',
    30: 'the zoo', 31: 'the fireworks', 32: 'Christmas together',
}
# The game picks these events according to the date and destination.
SPECIAL = {
    34: 'the shrine flea market', 35: 'the shrine fair', 36: 'the Mikoshi Festival',
    38: 'a baseball game', 39: 'a soccer game', 40: 'a martial arts match',
    42: 'the video game expo', 43: 'the comics fair', 44: 'the Future City Expo',
}
# The game also uses ASCII in the small labels that appear on scene changes.
CAPTIONS = (
    "Cafe' Welt", 'Promenade', 'Lookout', 'Cherry Lane', 'Tree-lined Walk',
    'KARAOKE AYA', 'Maple Land', "Meg's Pet Shop", 'Moegino Shops', 'Prize Games',
    'Motion Games', 'FLAME UP', 'Charm Stall', 'Main Hall', 'Hall Entrance',
    'Shrine Road', 'Shrine Fair', 'Flea Market', 'Moegino Shrine', 'Tropical Garden',
    'Nozomigahama Green Park', 'Shin-Moegino Station', 'Lacall', 'Shin-Moegino Bus Terminal',
    'Cinema', 'World Cinemas', 'Concert Hall', 'Moegino Hall', 'Theater', 'Teatro Mio',
    'Planetarium', 'Moegino Planetarium', 'Sale', 'Gems of the World', 'Ancient Mysteries',
    'Food Hall', 'Boutique MIRA', 'Moegino Square', 'Shinsekai St.', 'Fujisaki Software',
    'Game Bomber', 'Electric Town', 'Bowling Alley', 'Moegino Bowl', 'Ice Rink',
    'Shin-Moegino Ice Rink', 'Traditional Crafts', 'Trick Art', 'Dawn of the Renaissance',
    'Art Museum', 'City Art Museum', 'Sea Lion Show', 'Marine Panorama',
    'Aqua Paradise', 'Wave Pool', 'Bodyboarding', 'Waterslide', 'Entrance', 'Ocean Blue',
    'Martial Arts', 'Soccer', 'Baseball', 'Rainbow Dome', 'Cabin', 'Deck',
    'Marine J', 'BAY FRONT', "Fairy's Kitchen", 'Kiddie Rides', 'Lumine Fantasy',
    'Fancy Chime Show', 'Heartbreak Rangers', 'Fairy Tale World', 'Ghost House',
    'Sky Loop Coaster', 'Ferris Wheel', 'Wai Wai World', 'SEA LANE', 'Rocky Shore',
    'Fishing Port', 'Beach', 'Clam Flats', 'Hikarigahama', 'Eine Laune', 'Shirayuki Ski Area',
    'Lake Kasumi', 'Nozaki Ranch', 'Mt. Bakuretsu', "BELL's BURGER", 'Future City Expo',
    'Comic Society', 'Game Expo', 'Event Hall', 'SPICY-CHICKEN', 'Dog & Cat Land',
    'Zoo', 'Mikinohara Zoo', 'Fireworks', 'Christmas Party', 'Kitchen',
    'Living Room', 'Entryway', 'Infirmary', "Principal's Office", 'Hallway',
    'Shoe Lockers', 'Behind Main Gate', 'Main Gate', 'School Gate', 'Winding Hill',
    'Library', 'Courtyard', 'Rooftop', 'Classroom', 'Astronomy Club',
    'Poolside', 'Walkway', 'Gym', 'Science Club', 'Radio Room',
    'Drama Club', 'Student Council', 'Earth Science Lab', 'Art Room', 'Science Lab',
    'Track Club', 'Soccer Club', 'Baseball Club', 'Aikido Club', 'Tennis Club',
    'Training Room', 'Sidelines', 'Soccer Field', 'Baseball Field', 'Dojo',
    'Tennis Courts', 'Hakodate', 'Hakodate Church', 'Guest Ranch', 'Lake Akan',
    'Tokyo Tower', 'Takeshita St.', 'Diet Building', 'Nikko Toshogu', 'Kobe',
    'Weathercock House', 'Nara Park', 'Kiyomizu Temple', 'Nagasaki', 'Peace Park',
    'Kusasenri, Aso', 'Ryukyu Village', 'Camp Lobby', 'Training Camp', 'Waiting Room',
    'Awards Hall', 'Locker Room', 'Budokan', 'Stadium', 'National Stadium',
    'Koshien Stadium', 'Outside Cemetery', 'Outside Hospital', 'Candy Shop', 'Outside Candy Shop',
    'Office Entrance', 'University Entrance',
)

BIAS = 0x1d7f00
BEGIN, MID, END = 0x603af0, 0x603f40, 0x6049a0
MEET_TABLE = 0x604910


def replacements(iso, elf, lettering):
    def read(va, size):
        iso.seek(elf + va - BIAS)
        return iso.read(size)

    original = read(BEGIN, END-BEGIN)
    if hashlib.sha256(original).hexdigest() != 'e4b180a971dee064baab89d9158ec0c79ed0f0ab8522ac2f279f02fd10026e0e':
        raise ValueError("Unexpected location names")
    result = {}
    bank = bytearray()
    links = {}

    def add(p, raw):
        if not p or not BEGIN <= p < END or b'\0' in raw:
            raise ValueError(f"Invalid location string at {p:x}")
        if p in links:
            raise ValueError(f"Repeated location key {p:x}")
        links[p] = BEGIN + len(bank)
        bank.extend(raw + b'\0')
        if len(bank) % 2:
            bank.append(0)

    def table(va, count):
        return struct.unpack(f'<{count}I', read(va, 4*count))

    def point(va, p):
        result[elf + va - BIAS] = struct.pack('<I', links[p])

    # All three tables are keyed by the game's original destination IDs.
    # The first one feeds dialogue. Its conditional routes use extra slots.
    for i, p in enumerate(table(0x47ca40, 46)):
        if p:
            text = SPECIAL[i] if i >= len(MAP) else INVITATIONS[i]
            add(p, lexicon.encode(text) if i else b'')
            point(0x47ca40+4*i, p)
    map_keys = table(0x47caf8, len(MAP))
    for i, p in enumerate(map_keys):
        add(p, lettering(MAP[i]))
        point(0x47caf8+4*i, p)
    refs = [(0x47cb80+4*i, p) for i, p in enumerate(table(0x47cb80, 872))
            if BEGIN <= p < 0x604960]
    keys = sorted({p for _, p in refs if p >= MID})
    if len(keys) != len(CAPTIONS):
        raise ValueError("Scene caption list changed")
    # Three existing references to map labels still use the map's font.
    for p, text in zip(keys, CAPTIONS):
        add(p, text.encode('ascii'))
    for va, p in refs:
        point(va, p)
    for i, p in enumerate(table(0x4a5038, len(REGIONS))):
        add(p, lettering(REGIONS[i]))
        point(0x4a5038+4*i, p)
    # Command 80 65 uses a separate lookup after the game has selected
    # the actual meeting spot. A zoo date can start at the station.
    # Preserve the original location IDs and all other map callers.
    site = elf+0x273f64-0x1d7ec0
    iso.seek(site)
    if (iso.read(12) != bytes.fromhex('4800013c 21082200 f8ca228c')
            or read(0x47ca18, 33) != bytes.fromhex(
                '000102030405060708000a000c0d0e0f101112130b0b0b0b0b0009090909090300')):
        raise ValueError("Unexpected meeting spot lookup")
    result[site] = struct.pack('<3I', 0x3c010060, 0x00220821, 0x8c220000 | (MEET_TABLE & 0xffff))
    pointers = [links[p] for p in map_keys]
    for i, label in enumerate(MEETING):
        pointers[i] = BEGIN + len(bank)
        bank.extend(lexicon.encode(label) + b'\0\0')
    if len(bank) > MEET_TABLE-BEGIN or MEET_TABLE+4*len(pointers) > END:
        raise ValueError("Location names exceed allocation")
    bank = bank.ljust(MEET_TABLE-BEGIN, b'\0')
    bank.extend(struct.pack(f'<{len(pointers)}I', *pointers))
    result[elf+BEGIN-BIAS] = bank.ljust(END-BEGIN, b'\0')
    return result


# Both the tournament and its event picker have a copy of this list.
# The school names in the matches use the same spellings as tourneys.csv.
SCHOOLS = (
    'Moegino High', "Den'en Academy", 'Raicho High', 'Sanryu High',
    'Fourth High', 'Fate Academy', 'Daydream Academy', 'Seventh High',
    'Super Yamato Academy', 'Ninth High', 'Kokuryu High', 'Dai-Nippon High',
    'Dai-Saitama High', 'Hyogo Tanbi Academy', 'Hyuga Haniwa High',
    'Neo Miyagi Academy', 'Super Daimon High', 'Shiratori',
)
SPORTS = ('Baseball', 'Soccer', 'Track', 'Aikido', 'Tennis')


def team_table(labels, start, end):
    bank = bytearray()
    pointers = []
    for label in labels:
        if not 0 < len(label) <= 20 or not label.isascii() or not label.isprintable():
            raise ValueError(f'Unexpected tournament name {label!r}')
        pointers.append(start+len(bank))
        bank.extend(label.encode('ascii')+b'\0')
    if len(bank) > end-start:
        raise ValueError('Tournament names exceed their bank')
    return struct.pack(f'<{len(pointers)}I', *pointers), bank.ljust(end-start, b'\0')


def teams(iso, elf, data5, checksum):
    pointers, bank = team_table(SCHOOLS, 0x607b20, 0x607c40)
    result = {}
    for va, payload, digest in (
            (0x4dc0a0, pointers, '1b8cce3f7d0adc3fc378ae0e32b147f50651a209d18024c4e985badfb35d2654'),
            (0x607b20, bank, '4729e0bdc76f8911dac4e34a2b72c7dd4aa93b9bfd2812dd04304bc9ba7097e2')):
        offset = elf + va - BIAS
        iso.seek(offset)
        if hashlib.sha256(iso.read(len(payload))).hexdigest() != digest:
            raise ValueError(f'Unexpected tournament data at {va:x}')
        result[offset] = payload
    offset = data5+5164*2048
    iso.seek(offset)
    block = bytearray(iso.read(17*2048))
    if (hashlib.sha256(block).hexdigest() !=
            '0fd83e8e2d5afc6c8777833a17cec72f3c6d66ff22525315aba1aa8a4b372928'
            or checksum(block[:-4]) != block[-4:]):
        raise ValueError('Unexpected match selection data')
    pointers, bank = team_table(SPORTS+SCHOOLS[1:], 0x107e68, 0x107fa0)
    block[0x7900:0x7914] = pointers[:20]
    block[0x7918:0x795c] = pointers[20:]
    block[0x7e68:0x7fa0] = bank
    block[-4:] = checksum(block[:-4])
    result[offset] = block
    return result
