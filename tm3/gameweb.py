"""Moegino Watcher articles, bookmarks and the in-game browser's title bar."""
import hashlib
import struct

import dialogue
import lexicon
import menu

# The 104 clickable stories on twelve seasonal covers point to 101 texts.
# The second and third years share a few listings. Keep those references.
STORIES = (
    # 2002, spring
    "See the cherry blossoms at\nHilltop Park through late April!",
    "Time to dig for clams! We hear\nthey're extra plump this spring.",
    "Try horseback riding!\nFeel the spring breeze in your hair.",
    "Flea market at Moegino Shrine,\nApril 28. Canceled if it rains.",
    "Penguins trek to the South Pole!\nA family favorite. Now playing.",
    # Summer
    "Fireworks the last Sunday in August!\nGet to Hilltop Lookout early.",
    "Moegino Shrine, last Sunday in July.\nImagine seeing her in a yukata...",
    "The beach is open! All that sun\nmight make her a little bolder...",
    "Shikisai is coming to Moegino!\nSweet pop songs for sweethearts.",
    "The penguins march on! Have you\nseen this family hit yet?",
    # Fall
    "See rare masterpieces from the\ndawn of the Renaissance.",
    "A whole cast of characters,\none actor. Now at Teatro Mio!",
    "Moegino Shrine market, Oct. 27.\nHunt for bargains! Off if it rains.",
    "Fall colors through late November!\nHow about a quiet stroll for two?",
    "The penguins are almost there!\nDon't miss the grand finale.",
    "Get closer over air hockey!\nCouples get one free game.",
    # Winter
    "The new aquarium is open! Come\nmeet a few of the locals.",
    "Lumine Fantasy! A parade of lights\nevery evening through January.",
    "Fresh powder for two. Carve a pair\nof tracks down the slopes!",
    "The rink is open through February.\nTurn up the heat on the ice!",
    "KNM Symphony winter concert.\nLose yourself in the classics.",
    "A pyramid full of ancient traps,\nbrought to life on the big screen!",
    # 2003, spring
    "Moegino Square opens in April.\nA whole new way to shop!",
    "Dog & Cat Land is open through May!\nCome meet the pups and kittens.",
    "Fancy Chime comes to Wai Wai World\nthe first Sunday of every month!",
    "Moegino Shrine market, April 27.\nFind a treasure! Off if it rains.",
    "Rainbow Dome opens its doors for\npreseason baseball!",
    "Hilltop Park is in full bloom!\nEnjoy the blossoms until late April.",
    "The warm sound of acoustic guitar.\nCatch this hit duo live in Moegino!",
    "A beloved drama is back in cinemas.\nSee it while you can!",
    # Summer
    "One plays it straight. One plays\nthe fool. See this comedy duo live!",
    "New indoor pool! Ride the waves\nin any weather.",
    "Summer means the beach! Get out\nthere and soak up the sunshine.",
    "Marine J sets sail! Board at the\nwaterfront for a fast harbor tour.",
    "The sea lions steal the show!\nCatch them through August.",
    "Big summer sale, August 1 to 31!\nHead for the exhibition hall.",
    "Fireworks the last Sunday in August!\nSpots at Hilltop Lookout go fast.",
    "Shrine fair, last Sunday in July.\nWin her a prize. Win her heart!",
    "Ghost House opens in June!\nLumine Fantasy runs through August.",
    "At last! The boys of Select Squad\nare coming to Moegino!",
    "Cutting-edge animation brings a\ngritty world to life.",
    "KONAMI League soccer in June/July.\nPro baseball starts in August.",
    # Fall
    "Real or fake? Come have some fun\nwith a little trick art.",
    "World Exhibition Center opens!\nGame Expo on September 6 and 7.",
    "Love dogs? Love cats? Come on in!\nDog & Cat Land runs through Nov.",
    "Moegino Shrine market, Oct. 26.\nDig up a bargain! Off if it rains.",
    "Fall colors are at their peak.\nTake it easy, just the two of you.",
    "See Gems of the World sparkle in\nour exhibition hall!",
    "A little air hockey for two?\nOne game free for every couple!",
    "Held over by popular demand!\nLast chance to see it in November.",
    "Four sisters, one stirring story.\nA literary classic takes the stage.",
    "Pro baseball through October.\nMetal Arts MMA opens in November.",
    # Winter
    "A rainforest inside a greenhouse!\nA jungle in the heart of the city.",
    "A new waterslide this winter!\nCome in from the cold for a swim.",
    "An evening parade of light and\nsound in December and January!",
    "The rink's open through February.\nFall seven times, get up eight!",
    "Dec. 27 and 28! One of Japan's\nbiggest indie comics fairs.",
    "KNM Symphony winter concert.\nDiscover the heart of the classics.",
    "Special sale! February 1 to 28.\nVisit the exhibition hall.",
    "A love story to break your heart.\nPlease bring a handkerchief...",
    "Metal Arts MMA through December.\nKONAMI Cup soccer in Jan. and Feb.",
    "Ski or board at Shirayuki.\nOpen through the end of February!",
    # 2004, spring
    "Time to dig for clams again!\nBig, juicy ones this year.",
    "Spring comes late to the highlands.\nTry a gentle ride at the ranch.",
    "Dog & Cat Land runs through May.\nMeet pets from around the world!",
    "Meet the Heartbreak Rangers at\nWai Wai World every first Sunday!",
    "Moegino Shrine market, April 25.\nFun to browse! Canceled if it rains.",
    "Game Expo on March 6 and 7.\nFuture City Expo, May 1 to 31.",
    "A nightmare at Moegino Hall...\nThe rock band from hell is here!",
    "She fell for a jerk? Four sisters\nget even in this riotous comedy!",
    "This troupe risks life and limb\nfor a laugh. Don't try it, kids!",
    "Baseball season opens! Pro games\nfrom March through May.",
    # Summer
    "Lumine Fantasy lights up the night\nall through July and August!",
    "From July on, bring your bodyboard\nto the wave pool. Ride the tide!",
    "Fireworks the last Sunday in August!\nBest view? Hilltop Lookout.",
    "Mikoshi parade, last Sunday in July!\nJust once every three years!",
    "Aug. 7 and 8! One of Japan's\nbiggest indie comics fairs.",
    "Voice actress Konami Koiwa sings\nlive at Moegino Hall!",
    "Big summer sale! Back in the\nexhibition hall this August.",
    "The TV hit comes to the big screen!\nHe lets his fists do the talking.",
    "KONAMI League soccer in June/July.\nPro baseball from August.",
    "After a swim, watch the sun set\non the beach together. Dreamy...",
    "The sea lions are up to no good.\nTry keeping a straight face!",
    # Fall
    "A fall exhibit of traditional arts\nand crafts, all under one roof.",
    "The leaves are turning. Take time\nout to relax together.",
    "Dog & Cat Land through November!\nCome pet your favorites.",
    "Fall is air hockey season!\nCouples get one free game.",
    "Flea market at Moegino Shrine,\nOctober 24. Canceled if it rains.",
    "Game Expo on September 4 and 5!\nMeet at the World Exhibition Center.",
    "The hottest visual kei band around\njust booked a show in Moegino!",
    "The dance comedy that had America\nin stitches is here in Moegino!",
    "A daring new work of absurdist\ntheater. It'll leave you speechless.",
    "Explore a lost civilization at\nMoegino Square's exhibition hall!",
    # Winter
    "Christmas Eve for two?\nOur holiday guide has you covered.",
    "Ski season is in full swing!\nSpot the latest looks on the slopes.",
    "The rink is open through February.\nSlip, slide and laugh it off!",
    "Dec. 25 and 26! One of Japan's\nbiggest indie comics fairs.",
    "KNM Symphony winter concert.\nUnwind with a night of classics.",
    "Keep dancing! America's number one\nhit is still going strong.",
    "Night parade, December and January!\nWatch together and feel the sparks!",
    "Designer deals at Moegino Square!\nExhibition hall, February 1 to 28.",
)


def article(text):
    # The Web reader splits at LF before feeding the separate lines to
    # the dialogue engine. A dictionary token may also contain an LF byte.
    result = []
    for line in text.split('\n'):
        raw = lexicon.encode(line)
        if b'\n' in raw or b'\r' in raw:
            raw = dialogue.encode(line)
        result.append(raw)
    if len(result) != 2:
        raise ValueError("Watcher articles must be two lines")
    return b'\n'.join(result)


def news(data):
    if (hashlib.sha256(data[0x14a30:0x153f0]).hexdigest() !=
            '4e54e7e7cee3c3011dd47a4fa98b14357bdf3623a672ed8910d7350f29cef961' or
            hashlib.sha256(data[0x15518:0x170c0]).hexdigest() !=
            'cab56167e02f2d8798d27f1ae9584400964a9785251f811905b743a476784b01'):
        raise ValueError("Unknown Moegino Watcher edition")
    refs = [(p, struct.unpack_from('<I', data, p)[0]) for p in range(0x14a44, 0x153f0, 24)]
    keys = sorted({v for _, v in refs}, reverse=True)
    if len(keys) != 101 or len(STORIES) != len(keys):
        raise ValueError("Wrong number of Watcher articles")
    links = {}
    pool = bytearray()
    for k, text in zip(keys, STORIES):
        links[k] = 0x115518 + len(pool)
        pool.extend(article(text) + b'\0')
    if len(pool) > 0x1ba8:
        raise ValueError("Not enough space for Watcher articles")
    data[0x15518:0x170c0] = pool.ljust(0x1ba8, b'\0')
    for p, k in refs:
        struct.pack_into('<I', data, p, links[k])


# The little title box is a texture. The list below it and the "new
# site" announcement use strings in the executable. Keep ID 0 and the
# original empty sentinel at 32 intact.
SITES = (
    'Not found', 'Bookmarks', 'Watcher', 'Weather', 'Ads',
    'K. Koiwa', 'Yabe News', 'Moon Drops', '3rd Co.', "I'm Chiro",
    'dojinboys', 'UMA Lab', 'Mysteries', 'Kittens', 'The Squad',
    'Lacall', 'Rangers', 'Cosplay', 'Stars', 'Mecha',
    'Oana Prep', 'Nogiemon', 'Chime Web', 'Naka Web', 'Biorhythm',
    'Inventor', 'Poetry', 'Manju', 'Bearwave', 'Shoes', 'Records',
)
HEADERS = (
    'Bookmarks', 'Moegino Watcher', 'Moon Drops', 'Kitten Love', 'Page not found',
    'Ads', 'Hanapoo', 'Moon Drops', "Takuo Yabe's Scoops", 'Konami Koiwa',
    'Heartbreak Rangers', "Chime's Home Page", 'Kitten Love', 'Third Company',
    "I'm Chiro", 'dojinboys', 'UMA Lab', 'Moegino Mystery Club', 'Select Squad!',
    'Cafe Lacall', 'Cosplay Girls', 'Planetarium', 'Mecha Notes', 'Oana Prep',
    "Nogiemon's Beach Hut", 'Biorhythm', 'Naka Web', 'Inventor King', 'Poetry Room',
    'Moegino Manju', 'Bearwave', 'Moegino Shoes', 'Moegino Records', 'Weekly Weather',
    'Hero Club',
)
PAGES = {2: (0x30e0, 0x3b18), 3: (0x3b20, 0x47ce), 4: (0x47d0, 0x5496),
         5: (0x54a0, 0x5fb6), 6: (0x5fc0, 0x66a6)}


def bookmarks(iso, elf, lettering):
    bias = elf - menu.BIAS

    def read(address, size, expected):
        iso.seek(bias + address)
        b = iso.read(size)
        if hashlib.sha256(b).hexdigest() != expected:
            raise ValueError(f"Unexpected Web list at {address:#x}")
        return bytearray(b)

    table = read(0x4dc7e0, 0x190, '4081997a78291ac047d6c73e0cff949f3a034f6318a2843d907f5fa20d857cc0')
    pool = read(0x607c58, 600, '58c4beda98ee6e0a2d652ede6bec919c4391ff2d6dc162df08ab0ebca5ac91fd')
    bank = bytearray()
    for i, name in enumerate(SITES, 1):
        if len(name) > 10:
            raise ValueError(f"Long Web bookmark: {name}")
        struct.pack_into('<I', table, i*12+8, 0x607c58+len(bank))
        bank.extend(lettering(name) + b'\0\0')
    if len(bank) > len(pool) or len(SITES) != 31:
        raise ValueError(f"Web names need {len(bank)}/{len(pool)} bytes")
    return {bias+0x4dc7e0: bytes(table), bias+0x607c58: bank.ljust(len(pool), b'\0')}


def headers(sheet):
    import lettering
    if len(HEADERS) != 35:
        raise ValueError("Wrong number of website titles")
    rows = [(page, y) for page in PAGES for y in
            (range(24, 104, 16) if page == 2 else range(0, 128, 16))]
    for i, (idx, text) in enumerate(zip((*range(38, 43), *range(44, 74)), HEADERS)):
        page, y = rows[i]
        # Color 1 is the dark blue ink of the address bar. Leave the
        # button border above row 24 and the arrows on page six intact.
        pixels = bytearray(128*16)
        width = lettering.measure(text, 1)
        if width > 126:
            raise ValueError(f"Long site header: {text}")
        span = min(2*width, 126)
        for x, dy in lettering.pixels(text, 1):
            y0 = dy + min(dy, 7)
            for col in range(x*span//width+1, (x+1)*span//width+1):
                pixels[y0*128 + col] = 1
                if dy < 7:
                    pixels[(y0+1)*128 + col] = 1
        count = 3 if idx == 56 else 2 if idx in (39,42,47,49,50,59,63,64,68,70,71) else 1
        menu.paste(sheet.tiles[page], 0, y, [pixels[j:j+128] for j in range(0, 2048, 128)])
        sheet.strip(idx, page, 0, y, 128, 16, count, 0, 0)
