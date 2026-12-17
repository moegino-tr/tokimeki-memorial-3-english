"""The scrolling staff list. Keep aliases, hiding rules, pauses and music cues."""
import hashlib
import struct

import extras
import lexicon


FIRST, LAST = 0x7bf38, 0x7c8c8
TEXT, STOP = 0x8ae80, 0x8bf40
HIDDEN = 0x7c8d0
# Chitose precedes Rika and Mari here, unlike the phone book or Free Talk.
ORDER = (0, 3, 1, 2, 4, 5, 6, 7, 8, 9)
WIDTHS = (10, 11, 12, 13, 9, 6, 10, 9, 12, 11, 9, 9)

# Keyed by the original string address. Many of these are shared across
# sections, including the songwriters and the programming and art roles.
# The name table below retains original aliases and uncertain spellings.
LABELS = {
    0x8bf30: 'VOICE CAST',
    0x8bde0: 'Other voices',
    0x8bdd0: 'Akane Sakai', 0x8bdc8: 'Isao Yamagishi',
    0x8bdb8: 'Ryosuke Tsuyuki', 0x8bda8: 'Ryoko Kawano',
    0x8bd98: 'MAIN GAME', 0x8bd88: 'Original concept',
    0x8bd58: 'Story and script', 0x8bc90: 'Direction and storyboards',
    0x8bd20: '  - Brother Noppo -', 0x8bb18: '  - DIGITAL SCAPE -',
    0x8b640: '  - Atelier Musa -', 0x8b5d0: '  - JIWOO ANIMATION -',
    0x8b4c0: '  - Studio Giants -', 0x8b440: '  - Studio Elle -',
    0x8af00: '  Monex, Inc.',
    0x8bc50: 'Programming', 0x8bbb0: 'Cel shading engine',
    0x8bb90: 'Costume design', 0x8bb80: '3D art', 0x8ba68: '2D art',
    0x8b9c8: 'SOUND', 0x8b9b0: 'Direction and programming',
    0x8b990: 'Music production', 0x8b968: 'Sound effects',
    0x8b940: 'Voice editing', 0x8b888: 'EVS programming and data',
    0x8b858: 'VOICE RECORDING', 0x8b848: 'Director',
    0x8b828: '(KME)', 0x8b808: 'Recording engineers', 0x8b7e8: '(Tai Studio)',
    0x8b7c0: 'Assistant engineers', 0x8b780: 'Scheduling',
    0x8b758: '(Aoni Production)', 0x8b730: '(Arts Vision)',
    0x8b708: '(Sigma Seven)', 0x8b6e8: '(Haikyo)',
    0x8b6c8: 'STUDIO KIKAN', 0x8b6b8: 'Backgrounds',
    0x8b6a8: 'Art director', 0x8b670: 'Layout consultant',
    0x8b658: 'Artwork', 0x8b560: 'Production coordinator',
    0x8b540: 'Extras', 0x8b520: 'Layouts and key frame review',
    0x8b470: 'Color check', 0x8b458: 'Coloring',
    0x8b2f8: 'HI CORPORATION', 0x8b2e8: 'Producer',
    0x8b2c0: 'Costume modeling', 0x8b2b0: 'Direction',
    0x8b240: 'Minigames', 0x8b238: 'Planning',
    0x8b188: 'VOCAL THEMES', 0x8b160: ' "Seven Rainbow"',
    0x8b0e0: ' "', 0x8b0d0: 'hero', 0x8b0c8: '"',
    0x8b148: '  Lyrics by Izumi Sakai', 0x8b130: '  Music by Akihito Tokunaga',
    0x8b118: '  Arr. by Akihito Tokunaga', 0x8b100: '  Vocals by ZARD',
    0x8b0b0: '  Music by Aika Ohno', 0x8b098: '  Arr. by Yoshinobu Ohga',
    0x8b068: ' "Dakishimete Ite"',
    0x8b050: 'Package design', 0x8b038: 'Publicity',
    0x8aff8: 'Testing and scheduling', 0x8afd0: 'Minigame technical support',
    0x8afb8: 'Special thanks', 0x8aee8: 'Assistant director',
    0x8aeb8: 'Executive producer', 0x8ae90: 'Supervisor',
}
for position, person in enumerate(ORDER):
    LABELS[0x8bf20-32*position] = f'{lexicon.GIVEN[person]} {lexicon.FAMILY[person]}:'
    LABELS[0x8bf10-32*position] = extras.CAST[person]


# Cross-checked against the PS2 credit list. Use the alias as printed
# on this disc, even when a source also supplies a legal name. Unconfirmed
# readings and the backer names retain the game's original spelling.
STAFF = {
    0x8bd78: ' MURA',
    0x8bd68: ' Masashi Kokura',
    0x8bd48: ' Akane Takashima',
    0x8bd38: ' Sayurin',
    0x8bd10: 'Yukihito Nonaka',
    0x8bd00: 'Abeken',
    0x8bcf0: 'Koji Ayano',
    0x8bce0: 'Kazuhisa Okamoto',
    0x8bcd0: 'Shoichi Sato',
    0x8bcc0: 'Tatsuya Suzuki',
    0x8bcb0: 'Masaki Tachi',
    0x8bca0: 'Akiko Horii',
    0x8bc80: ' Hitoshi Ehara',
    0x8bc70: ' Hideki Tanaka',
    0x8bc60: ' Masataka Hanada',
    0x8bc30: ' Jiro Hakodate (Hironao Sato)',
    0x8bc20: ' Akinari Takaki',
    0x8bc08: ' Hideaki Sato -Aki3-',
    0x8bbf8: ' Hiroki Sato',
    0x8bbf0: ' Botan',
    0x8bbe0: ' Kota Wakasa',
    0x8bba0: ' Kei Chigasaki',
    0x8bb70: ' Tatsuma Minami',
    0x8bb60: ' Takeshi Oiwa',
    0x8bb50: 'Shizmon',
    0x8bb30: ' Harumi Murakami',
    0x8bb08: 'Chisa Yamada',
    0x8baf8: 'Kazuhiro Saito',
    0x8bae8: 'Hiroshi Goto',
    0x8bad8: 'Tatsuya Ishida',
    0x8bac8: 'Shigeki Taniguchi',
    0x8bab8: 'Shigeru Sato',
    0x8baa8: 'Makoto Moriyama',
    0x8ba98: 'Minobu Fujii',
    0x8ba88: 'Daisuke Takahashi',
    0x8ba78: 'Atsushi Ogawa',
    0x8ba58: ' Satoshi Kushibuchi',
    0x8ba48: ' Yoko Yanagisawa',
    0x8ba38: ' Yuko Inoue',
    0x8ba28: ' Norihiro Terashi',
    0x8ba18: ' Yukiko Nozaki',
    0x8ba08: ' Yuki Fujisawa',
    0x8b9f8: ' Masayuki Saruta',
    0x8b9e8: 'Gakushi Kobayashi',
    0x8b9d8: ' Gaku Sugimoto',
    0x8b9a0: ' Akiropito',
    0x8b980: ' Shoichiro Hirata',
    0x8b970: ' Sayaka Yamaoka',
    0x8b900: ' Nise Kappakun',
    0x8b8f0: ' Masafumi Sekiguchi',
    0x8b8d8: ' Hana',
    0x8b8c8: ' Tetsushi Takahashi',
    0x8b8b8: ' Eagle Sawao',
    0x8b8a8: ' N O R',
    0x8b878: ' Osamu Kasai',
    0x8b868: ' Toshiyuki Mizoguchi',
    0x8b838: 'Sumiko Shindo',
    0x8b7f8: 'Kunihiko Aoto',
    0x8b7d8: 'Takashi Sudoh',
    0x8b7b0: 'Michiyo Hara',
    0x8b7a0: 'Kazuyo Sakaguchi',
    0x8b770: 'Yuriko Kurihara',
    0x8b748: 'Masahiro Tsuda',
    0x8b720: 'Norihiro Asako',
    0x8b688: ' Shigemi Ikeda (Atelier Musa)',
    0x8b660: ' Kan Fukumoto',
    0x8b630: 'Yukiko Maruyama',
    0x8b620: 'Shuichi Okubo',
    0x8b610: 'Masaki Kato',
    0x8b600: 'Eiko Shinozaki',
    0x8b5f0: ' Yasuomi Kishi',
    0x8b5c0: 'Myeong-Sik Park',
    0x8b5b0: 'Kyung-Hwa Lim',
    0x8b550: ' Hideyuki Shinzato',
    0x8b510: 'Yuki Ito',
    0x8b500: 'Yoko Ariizumi',
    0x8b4f0: 'Mitsunori Matsumoto',
    0x8b4e0: 'Tatsuya Kawashima',
    0x8b4b0: 'Eiji Kaneda',
    0x8b4a0: 'Yuichi Dan',
    0x8b490: 'Mamoru Shimizu',
    0x8b480: 'Akira Otsuka',
    0x8b430: 'Daiki Hayashi',
    0x8b420: 'Kazunori Iso',
    0x8b410: 'Takahiro Miyazaki',
    0x8b400: 'Fujie Obara',
    0x8b3f0: 'Takanori Uehara',
    0x8b3e0: 'Kazumi Fujita',
    0x8b3d0: 'Waka Sakai',
    0x8b3b0: 'Yoko Hattori',
    0x8b3a0: 'Yukie Mochizuki',
    0x8b370: 'Junko Kimino',
    0x8b340: 'Kaoru Ota',
    0x8b330: 'Takuya Kubo',
    0x8b320: 'Tetsuya Nishimura',
    0x8b310: ' Seiko Kuroda',
    0x8b2d8: ' Yuji Konishi',
    0x8b2a0: 'Junichi Nishiyama',
    0x8b270: 'Takaaki Sunaga',
    0x8b260: 'Hideki Yano',
    0x8b250: 'Ayako Sayama',
    0x8b208: 'Suguru Honda',
    0x8b1f8: 'Akiyoshi Watanabe',
    0x8b1c8: 'Hiroki Sato',
    0x8b1b8: 'Satomi Minakuchi',
    0x8b1a8: 'Ryu Yasuda',
    0x8b198: 'Moemi Sumitani',
    0x8b040: ' Nobuyo Takeda',
    0x8b028: ' Kanako Nakahara',
    0x8b018: ' Mizue Ueno',
    0x8afe8: ' Masahiro Sato',
    0x8afa8: ' Shinsuke Nishiura',
    0x8af88: ' Koji Furuta',
    0x8af78: ' Takashi Sagawa',
    0x8af68: ' Eitetsu Yamamoto',
    0x8af58: ' Hiroshi Iwami',
    0x8af48: ' Haguremonaka',
    0x8af38: ' Mado V',
    0x8af28: ' Minako Yoshida',
    0x8aed8: ' Metal Yuhki',
    0x8aea8: ' Michihiro Ishizuka',
    0x8ae80: ' Kazumi Kitaue',
}
LABELS.update(STAFF)


def staff_layout(row, style, x, spacing):
    # Keep the names aligned within their group. The style byte selects
    # separate horizontal and vertical scales. The second voice recording
    # column needs more room for names in the first column.
    if 0x7c340 <= row <= 0x7c3e8:
        if x:
            return style, 160
        return 7, 0
    if x or spacing in (0, 2):
        # Give the two longest names a wider gutter. The PS2 renderer
        # rounds fractional widths as it draws successive letters.
        if x == 160:
            x = 184 if row == 0x7c4e8 else 168
        return (7 if style == 3 else 4), x
    if row in (0x7c0e0, 0x7c7d8):
        return 9, x  # Both the pen name and the name in parentheses.
    return style, x


def place(data, row):
    return struct.unpack_from('<I', data, row+4)[0]-0x100000


def localize(data):
    for start, stop, digest in (
            (FIRST, 0x7c8f0, 'c66dcc511446f5f4363123d94f9f50bebbdc64f2fab20f1140957a6f6c2c45fa'),
            (0x80cd8, 0x80d00, '879e42f4dd947b48a5f83813c192930500bbe3241abbac584e1078394f7e19eb'),
            (TEXT, STOP, '1190ec7f1b683abb40aea607eca31415c491648a58c9c931290480dc8f6444ea')):
        if hashlib.sha256(data[start:stop]).hexdigest() != digest:
            raise ValueError('Unexpected staff list')

    # Put all 246 distinct strings back into the same block. Keep NULs
    # and every reference, including names listed more than once.
    bank = bytearray()
    addresses = {}
    for row in range(FIRST, LAST, 8):
        old = place(data, row)
        if old == -0x100000:
            continue
        if not TEXT <= old < STOP:
            raise ValueError(f'Unexpected staff pointer at {row:x}')
        if old not in addresses:
            addresses[old] = TEXT+len(bank)
            original = data[old:data.index(0, old, STOP)]
            bank += LABELS[old].encode('ascii') if old in LABELS else original
            bank += bytes(2-len(bank)%2)
        struct.pack_into('<I', data, row+4, 0x100000+addresses[old])
        if old not in LABELS:
            continue
        # The two columns have independent horizontal scale and position.
        # Leave the timing bytes (0, 3) and the hidden cast lookup intact.
        if 0x7bf48 <= row < 0x7bfe8:
            actor = (row-0x7bf48) % 16 != 0
            data[row+1:row+3] = bytes((6, 168) if actor else (4, 0))
        elif 0x7bff0 <= row <= 0x7c008:
            data[row+1] = 4
        elif row in (0x7c730, 0x7c738):
            # The sweet ending song title is printed in three pieces.
            data[row+1:row+3] = bytes((2, 25 if row == 0x7c730 else 75))
        elif old in STAFF or (0x7c340 <= row <= 0x7c3e8 and data[row+2]):
            data[row+1:row+3] = bytes(staff_layout(row, *data[row+1:row+4]))
        edge = 156 if 0x7bf48 <= row <= 0x7c008 and not data[row+2] else 340
        if data[row+2]+WIDTHS[data[row+1]]*len(LABELS[old]) > edge:
            raise ValueError(f'Credit exceeds column at {row:x}: {LABELS[old]}')
    for row in range(0x7c018, LAST-8, 8):
        if data[row+3] > 2 or not data[row+10]:
            continue
        p = place(data, row)
        if p == -0x100000:
            continue
        label = bank[p-TEXT:bank.index(0, p-TEXT)]
        space = 0 if row in (0x7c728, 0x7c730) else 4
        if label.isascii() and data[row+2]+len(label)*WIDTHS[data[row+1]]+space > data[row+10]:
            raise ValueError(f'Overlapping staff names at {row:x}')
    if len(addresses) != 246 or LABELS.keys()-addresses.keys():
        raise ValueError('Missing staff entry')
    extras.replace(data, TEXT, STOP, bank)
    extras.replace(data, HIDDEN, HIDDEN+16, b'?????:')
    extras.replace(data, 0x80cd8, 0x80d00, b'------  To all our investors  ------')
