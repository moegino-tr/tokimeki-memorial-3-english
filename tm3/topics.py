"""Café topic labels. The game assembles each page at runtime."""
import hashlib
import struct

import lexicon

BIAS = 0x1d7f00
FIRST, LAST = 0x608178, 0x6091a8
TABLE, ITEMS, END = 0x4f6c38, 0x4f6c60, 0x4f8060
# Keep original category order, availability criteria, topic numbers,
# opening/closing brackets and selection effects.
CATEGORY = ('Lit', 'Science', 'Arts', 'Sports', 'More', 'Done')
LABELS = {
    0x6081b8: "Dad's illness",
    0x6081d0: "Part-time jobs",
    0x6081e8: "Emi's junior",
    0x608200: "Emi's injury",
    0x608218: "About Serika",
    0x608230: "Serika's injury",
    0x608248: "Serika's past",
    0x608260: "Serika's injury",
    0x608278: "The Inter-High",
    0x608290: "How's the injury?",
    0x6082a8: "Your junior",
    0x6082b8: "Yukiko + Yabe",
    0x6082e0: "Yukiko + Shiratori",
    0x608308: "Your dad",
    0x608320: "Study abroad",
    0x608330: "Rika's experiments",
    0x608348: "Being in a slump",
    0x608360: "Drama nationals",
    0x608380: "Mari's slump",
    0x608398: "The puppy",
    0x6083a8: "Frictor",
    0x6083c0: "The prototype",
    0x6083d0: "Kazumi's dad",
    0x6083e8: "Chitose abroad",
    0x608400: "You and Yabe?",
    0x608418: "You and Shiratori?",
    0x608430: "The hamster",
    0x608448: "Granny",
    0x608460: "Rock trivia",
    0x608480: "Jazz trivia",
    0x6084a0: "Anime/game trivia",
    0x6084c0: "Idol trivia",
    0x6084e0: "Rock music",
    0x608500: "Jazz music",
    0x608520: "Anime & games",
    0x608540: "Pop idols",
    0x608560: "Rock basics",
    0x608580: "Jazz basics",
    0x6085a0: "Anime/game basics",
    0x6085c0: "Idol basics",
    0x6085e0: "Koala hairstyles",
    0x6085f8: "Killer koala doll",
    0x608618: "Fake beauty marks",
    0x608638: "Rusty headband",
    0x608658: "Dig sites",
    0x608668: "RPG secrets",
    0x608688: "RPG tips",
    0x6086a8: "Epic RPGs",
    0x6086c8: "Strategy secrets",
    0x6086e8: "Strategy tips",
    0x608708: "Strategy games",
    0x608728: "Dating sim secrets",
    0x608748: "Dating sim tips",
    0x608768: "Dating sims",
    0x608788: "Fighting secrets",
    0x6087a8: "Fighting game tips",
    0x6087c8: "Fighting games",
    0x6087e8: "Shooter secrets",
    0x608808: "Shooter tips",
    0x608830: "Shooting games",
    0x608850: "Game tips",
    0x608868: "Video games",
    0x608880: "Ice cream trivia",
    0x6088a8: "Coffee trivia",
    0x6088c8: "Black tea trivia",
    0x6088e0: "Making sweets",
    0x6088f8: "Cooking",
    0x608908: "Fishing",
    0x608918: "Growing orchids",
    0x608930: "Growing camellias",
    0x608948: "Growing azaleas",
    0x608960: "Growing aloe",
    0x608978: "Growing cacti",
    0x608990: "Growing tulips",
    0x6089b0: "Growing mums",
    0x6089c8: "Growing roses",
    0x6089e0: "Gardening",
    0x6089f8: "About Yabe",
    0x608a10: "About Shiratori",
    0x608a28: "About Izumi",
    0x608a40: "About Watarai",
    0x608a58: "About Shinjo",
    0x608a70: "About Tachibana",
    0x608a88: "About Aizawa",
    0x608aa0: "About Oda",
    0x608ab8: "About Kawai",
    0x608ad0: "About Makihara",
    0x608ae8: "Closest friends?",
    0x608b00: "School council",
    0x608b10: "Club life",
    0x608b20: "New nickname?",
    0x608b38: "Your number?",
    0x608b50: "Blood type?",
    0x608b60: "Birthday?",
    0x608b70: "Hobbies?",
    0x608b80: "Breakfast today?",
    0x608b98: "Small talk",
    0x608bb0: "Aikido club",
    0x608bc8: "Tennis club",
    0x608be0: "Track team",
    0x608bf8: "Soccer team",
    0x608c18: "Baseball team",
    0x608c30: "The art of napping",
    0x608c50: "Rehab tips",
    0x608c78: "Sports nutrition",
    0x608c98: "Mental rehearsal",
    0x608cc0: "Sports taping",
    0x608ce0: "Icing an injury",
    0x608d00: "Strength training",
    0x608d28: "Stretching tips",
    0x608d50: "Like to exercise?",
    0x608d68: "Drama club",
    0x608d80: "Classical trivia",
    0x608da8: "Classical music",
    0x608dd0: "Classical basics",
    0x608df8: "Fine art",
    0x608e08: "Handicrafts",
    0x608e18: "Method acting",
    0x608e30: "Counterpoint",
    0x608e48: "Ukiyo-e in Europe",
    0x608e68: "Solfege",
    0x608e80: "Color & texture",
    0x608ea0: "Art composition",
    0x608ec0: "Reading music",
    0x608ed8: "Vocal warm-ups",
    0x608ef0: "Into the arts?",
    0x608f08: "Broadcasting club",
    0x608f20: "Poetry books",
    0x608f30: "Mystery novels",
    0x608f48: "Romance novels",
    0x608f60: "Fairy tales",
    0x608f70: "Literature",
    0x608f80: "Prisoner's dilemma",
    0x608f98: "Hundred Schools",
    0x608fb0: "English speeches",
    0x608fc8: "Impermanence",
    0x608fe8: "The subjunctive",
    0x609000: "Chinese idioms",
    0x609018: "Sentence patterns",
    0x609030: "Kanji stroke order",
    0x609048: "Like the humanities?",
    0x609060: "Stargazing",
    0x609078: "Astronomy club",
    0x609090: "Science club",
    0x6090a8: "Making ion beams",
    0x6090c8: "RSA encryption",
    0x6090e8: "Predicate logic",
    0x609100: "Laplace transforms",
    0x609118: "Fourier transforms",
    0x609130: "Factoring",
    0x609148: "Tables & graphs",
    0x609160: "Trig functions",
    0x609178: "Fractions",
    0x609190: "Like science?",
}


def replacements(iso, elf):
    def read(start, end, digest):
        iso.seek(elf + start - BIAS)
        data = iso.read(end - start)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected café data at {start:#x}")
        return data

    strings = read(FIRST, LAST, '811b1981415923d87f31a1fbaa23eba4cc7519b3ce2671b860d787a4bf285eda')
    table = read(TABLE, END, 'dc32ede13ad78856d4364b50492813d728cd62f9ced99303a2ce244593e701f0')
    pointers = {struct.unpack_from('<I', table, p - TABLE)[0] for p in range(ITEMS, END, 16)}
    if len(LABELS) != 154 or pointers != LABELS.keys():
        raise ValueError("Missing or unreferenced café topic")
    result = {}

    def put(addr, raw, size):
        if not 0 < len(raw) < size or 0 in raw:
            raise ValueError(f"Invalid café text at {addr:#x}")
        result[elf + addr - BIAS] = raw.ljust(size, b'\0')

    for p, label in zip(struct.unpack_from('<6I', table), CATEGORY):
        put(p, label.encode('ascii'), 8)
    for addr, label in LABELS.items():
        # The game adds two more full-width cells around the packed string.
        if len(label) > 20 or '\n' in label:
            raise ValueError(f"Long café label {label!r}")
        last = strings.index(0, addr - FIRST) + FIRST
        put(addr, lexicon.encode(label), (last // 8 + 1) * 8 - addr)
    return result
