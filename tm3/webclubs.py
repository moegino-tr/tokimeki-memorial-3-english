"""Sports, animal and local interest pages from the in-game PC."""

from homepages import BLUE, GOLD, ICE, INK, NAVY, PAPER, RED, ROSE


def naka(p, sector):
    white = p.sample(16, 12)
    if sector != 15044:
        x, y = {14971: (12, 10), 14994: (327, 16), 15022: (12, 15), 15064: (42, 23)}[sector]
        if sector == 15064:
            p.wash((x, y, x+272, y+45))
        else:
            p.fill((x, y, x+231 if sector == 14994 else x+245, y+40), white)
        p.headline(x, y+7, 225, 22, 'Naka Web', NAVY, shade='adb0cc',
                   weight=.2, tilt=.14, stretch=1.4)
    if sector == 14971:
        p.lift((125, 48, 316, 66), lambda r, g, b: g < 96)
        p.type(65, 50, 248, 'Official home page', 2, INK)
        p.lift((12, 76, 370, 244), lambda r, g, b: r < 60 and g < 60 and b < 60, margin=0)
        p.panel((11, 74, 351, 106), None, ('Vol. 1  Nice to meet you!', 2, NAVY), left=True)
        p.body((11, 108, 348, 245), "Soccer fans and everyone else, hi! I'm Naka. At last I have my "
               "own official site! I hope we can get to know each other here. Keep rooting for me!", INK)
    elif sector == 14994:
        p.panel((323, 58, 567, 91), white, ('Vol. 2  The new dome!', 2, NAVY))
        p.body((324, 90, 568, 254), "First game at the new Rainbow Dome! Imagine, a soccer field with a "
               "roof! No more slipping and sliding in the rain. Come see us play!", INK, bg=white, gap=3)
        p.panel((13, 265, 342, 295), p.sample(366, 270), ('A roof! A happy Naka. Photo by me.', 2, INK))
    elif sector == 15022:
        p.lift((12, 84, 377, 234), lambda r, g, b: r < 100 and g < 100)
        p.panel((11, 82, 379, 236), None,
                ('Q: Your latest obsession?', 2, NAVY), ('A: Monjayaki at the new bar by', 2, INK),
                ('    Shin-Moegino Station. Yum!', 2, INK), ('Q: What do you do on days off?', 2, NAVY),
                ('A: Drive to the sea. Feels great!', 2, INK), ('Q: Got a girlfriend?', 2, NAVY),
                ("A: That's a secret.", 2, INK), left=True, gap=4)
        p.panel((493, 78, 555, 239), white, ('ASK', 2, NAVY), ('NAKA', 2, NAVY),
                ('Q & A', 2, NAVY), gap=11)
    elif sector == 15044:
        p.panel((32, 105, 324, 177), white,
                ('WIN A TRIP WITH NAKA!', 3, GOLD, NAVY), ('Take the World Tour quiz', 2, NAVY))
        p.lift((10, 215, 472, 301), lambda r, g, b: g < 65, margin=0)
        p.panel((12, 211, 434, 302), None,
                ('A gift for all of you who send Naka', 2, INK),
                ('such warm messages! Five lucky pairs', 2, INK),
                ('who ace the quiz will see soccer in', 2, INK),
                ("Europe. Don't miss out!", 2, INK), left=True)
    elif sector == 15064:
        p.lift((41, 80, 547, 251), lambda r, g, b: r < 92 and g < 92, margin=0)
        p.type(48, 83, 450, 'Vol. 4  To everyone who loves soccer', 2, NAVY, left=True)
        p.body((44, 106, 539, 252), "The best thing about playing soccer is all the people I've met along "
               "the way. I know it lifts your spirits to see me play, but you give me so much in return. "
               "Thanks, everyone. From the bottom of my heart. I'll keep giving it my all!", INK)


KITTENS = {
    15104: ("Here are the cutest cats I've spotted around town.\nI think.\n...Yeah. Definitely.",
            '"What are you looking at?\nNever seen a cat? We are NOT\non a first-name basis."'),
    15132: ("Change of plans! Meet my friend S's American Shorthair, Mae.\nAwww... The cuteness! "
            'I can\'t take it!', '"Nighty-night... Zzz..."'),
    15174: ("Surprise finale! I did NOT run out of pictures.\nHere's little Mae again. S's American "
            "Shorthair loves to play.\nPurrrr...", '"Rock, paper, scissors... Mew!"'),
}


def kitten(p, sector):
    i = list(KITTENS).index(sector)
    pitch, caption = KITTENS[sector]
    p.lift((355, 52, 537, 105), lambda r, g, b: g < 170)
    p.lift((352, 107, 565, 302), lambda r, g, b: g < 95)
    p.type(358, 55, 178, 'Kitten Love', 2, ROSE)
    p.type(365, 81, 177, f'Part {i+1}', 2, ROSE)
    p.body((352, 107, 564, 297), pitch, INK, gap=6, left=False)
    if i == 0:
        p.lift((27, 250, 339, 294), lambda r, g, b: g < 154)
        p.panel((17, 234, 343, 302), None, *((line, 2, INK) for line in caption.split('\n')))
    else:
        p.lift((27, 275, 296, 296), lambda r, g, b: g < 148)
        p.type(17, 277, 326, caption, 2, INK)


def hobby_club(p):
    p.wash((136, 8, 422, 79), across=True)
    p.headline(72, 17, 430, 44, 'Third Company', GOLD, shade=INK, weight=.16, tilt=.18)
    p.body((335, 153, 558, 252),
           'A fan club for armor on the European front. Models or history, come talk shop!', INK,
           bg=p.sample(327, 171), gap=3)
    p.wash((36, 272, 369, 311), across=True)
    p.type(23, 275, 381, 'My favorite? This trusty old workhorse.', 2, PAPER)
    p.type(28, 296, 373, 'Love that clunky look! - Webmaster', 2, PAPER)


def beach(p, closed):
    p.blend((156, 1, 390, 82))
    p.headline(136, 12, 283, 26, "Nogiemon's", NAVY, PAPER, weight=.196, tilt=.1)
    p.type(146, 51, 265, 'BEACH HUT', 3, RED)
    if closed:
        p.wash((216, 126, 534, 146), across=True)
        p.type(210, 127, 351, 'Closed for the season.', 2, RED)
    else:
        p.blend((206, 86, 574, 148))
        p.panel((206, 83, 574, 147), None,
                ("SUMMER'S HERE!", 3, RED, GOLD), ('Win her heart at the beach!', 2, RED))
    p.blend((207, 149, 573, 305))
    p.panel((207, 149, 573, 302), None, ('Showers, lockers, changing rooms', 2, INK),
            ('Rent tubes, boards and umbrellas', 2, INK), ('Swimsuits, goggles and suntan oil', 2, INK),
            ('Hikarigahama Beach', 2, NAVY), ('2 min. from Hikarigahama Station', 2, NAVY),
            ('July through August', 2, INK), ('Adults 1,000 yen   Children 500 yen', 2, INK),
            gap=4, left=True)


def missing(p):
    bg = p.sample(43, 12)
    p.panel((108, 58, 524, 106), bg, ('Page not found', 3, RED))
    p.panel((82, 125, 496, 195), bg, ('Please check the address', 2, INK),
            ('and try again.', 2, INK), left=True)


def stars(p, sector):
    i = (15298, 15317, 15335, 15354).index(sector)
    shows = ('Stars of the North', 'The Summer Triangle', 'The Leonid Meteors', 'The Winter Triangle')
    p.wash((41, 7, 529, 57), across=True)
    p.headline(30, 14, 516, 27, 'Moegino City Planetarium', PAPER, shade=BLUE, weight=.15)
    p.wash((86, 225, 221, 313), across=True)
    for j, t in enumerate(('Location', 'Showtimes', 'Admission', 'Closed')):
        p.type(87, 228+21*j, 146, t, 2, GOLD, left=True)
    p.wash((257, 75, 541, 214), across=True)
    p.type(260, 82, 273, 'NOW SHOWING', 2, PAPER if i == 3 else INK)
    if i == 1:
        p.type(258, 113, 275, 'Tanabata and', 3, BLUE)
        p.type(256, 145, 281, shows[i], 3, BLUE)
    else:
        p.type(257, 128, 280, shows[i], 3, PAPER if i == 2 else INK,
               INK if i == 2 else None)
    p.type(260, 186, 273, ('March - May', 'June - August', 'Sept - Nov', 'Dec - Feb')[i], 2, INK)
    p.panel((255, 245, 543, 292), p.sample(286, 247),
            ('NEXT SHOW', 2, NAVY), (shows[(i+1) % 4], 2, INK))


def team_logo(p, rect):
    x, y, r, b = rect
    p.fill(rect, '050205')
    h = (b-y)//4
    p.headline(x+5, y+h//2, r-x-10, h, 'HEARTBREAK', GOLD, RED,
               weight=.19, tilt=.25, stretch=1.15)
    p.headline(x+5, y+2*h, r-x-10, h+3, 'RANGERS', RED, GOLD,
               weight=.2, tilt=.25, stretch=1.25)


# These are the same names used in the hobby and model inventory tables.
MACHINES = {
    15403: ('Jilted Jet', 'HEAD',
            "Ep. 16, 'Cry With Me! Friendship, Unite!' really got me. I cried right into the TV. "
            "Don't tell anyone!"),
    15425: ('Bomb Bull', 'CHEST',
            'All five Rangers were posting about being dumped on a dating advice board... '
            'when the moderator recruited them!'),
    15453: ('Buddy Bird', 'SHOULDERS',
            'Every single one of our five heroes has had their heart broken at least twice. '
            "They're veterans!"),
    15476: ('Pining Tank', 'WAIST',
            'The Temptation Empire? Aliens who plan to charm us Earthlings into giving them '
            'permanent residency!'),
    15500: ('Crush Drill', 'LEGS',
            'Dating on the team is taboo! But Pink likes Red. Red likes the moderator. '
            "And Yellow? Mirai at the cafe... Hmm."),
}


def machines(p, sector):
    title, part, copy = MACHINES[sector]
    bg = p.sample(353, 124)
    p.panel((361, 0, 560, 17), bg, ('FRIDAYS AT 5 PM', 2, RED))
    team_logo(p, (350, 19, 564, 116))
    p.fill((341, 132, 576, 319), bg)
    p.panel((342, 130, 574, 194), None, ('HEARTBREAK RANGERS', 2, INK),
            ('A closer look at the', 2, INK), ('five Youth Machines!', 2, INK), gap=4)
    p.body((342, 196, 574, 318), copy, INK, gap=2)
    if sector == 15403:
        p.wash((4, 261, 179, 319))
        p.panel((3, 249, 170, 319), None, (part, 2, NAVY), (title, 2, RED))
        p.wash((19, 12, 62, 32))
        p.wash((174, 248, 221, 263))
        p.type(4, 12, 70, 'Front', 2, INK)
        p.type(170, 248, 54, 'Rear', 2, INK)
    else:
        right = 144 if sector == 15425 else 257 if sector != 15500 else 239
        p.wash((4, 1, right, 45 if sector == 15425 else 34))
        if sector == 15425:
            p.panel((1, 1, right, 46), None, (part, 2, NAVY), (title, 2, RED))
        else:
            p.panel((1, 1, right, 35), None, (part+' - '+title, 2, NAVY))
        for x, y, text in {15425: ((6, 86, 'Front'), (16, 201, 'Back')),
                           15453: ((5, 40, 'Top'), (10, 200, 'Front')),
                           15476: ((3, 79, 'Front'), (2, 201, 'Back')),
                           15500: ((12, 61, 'Front'), (8, 183, 'Rear'))}[sector]:
            p.wash((x, y, x+41, y+18))
            p.type(x, y+2, 41, text, 2, INK)


def rangers(p, sector):
    if sector == 15374:
        p.wash((1, 1, 137, 204))
        p.panel((3, 1, 138, 203), None,
                ('Kids across', 2, INK), ('the country!', 2, INK),
                ('Cheering for', 2, INK), ('our Rangers?', 2, INK),
                ("We're giving", 2, RED), ('you all their', 2, RED),
                ('TOP SECRET', 2, INK), ('mecha info!', 2, INK), gap=6)
        for x, y, w, t in ((144, 6, 79, 'RED'), (222, 18, 83, 'PINK'),
                            (300, 4, 85, 'BLUE'), (386, 18, 94, 'YELLOW'),
                            (475, 2, 99, 'BLACK')):
            p.panel((x, y, x+w, y+16), p.sample(101, 91), (t, 2, INK))
        team_logo(p, (6, 206, 220, 303))
        p.panel((4, 304, 189, 320), p.sample(15, 305), ('FRIDAYS AT 5 PM', 2, RED))
    elif sector == 15523:
        bg = p.sample(9, 9)
        team_logo(p, (8, 17, 222, 114))
        p.panel((8, 0, 220, 16), bg, ('FRIDAYS AT 5 PM', 2, RED))
        p.panel((5, 131, 281, 194), bg, ('Five Youth Machines.', 2, INK),
                ('One call to unite!', 2, INK), ('Great Heartbreak Bot!', 2, INK))
        p.body((4, 199, 244, 319), "After Yellow's secret comes a juicy tidbit about Pink! "
               "Here's a hint. White!", INK, bg=bg)
    elif sector == 15547:
        p.wash((26, 1, 260, 22))
        p.type(30, 4, 226, 'Great Heartbreak Bot!', 2, RED)
        p.wash((383, 1, 568, 19))
        p.type(384, 2, 185, 'FRIDAYS AT 5 PM', 2, RED)
        team_logo(p, (421, 20, 564, 85))
        p.wash((431, 114, 565, 194))
        p.panel((430, 114, 566, 194), None, ('THE RANGERS', 2, INK),
                ('Great', 2, RED), ('Heartbreak', 2, RED), ('Bot', 2, RED))
        p.wash((425, 209, 574, 315))
        p.panel((425, 209, 574, 316), None, ('Height: 363 ft', 2, INK),
                ('2,823,891 kg', 2, INK), ('11 km/sec', 2, INK),
                ('Final move', 2, RED), ('Broken Heart', 2, INK))
        for x, t in ((5, 'Front'), (259, 'Rear')):
            p.panel((x, 299, x+72, 319), GOLD, (t, 2, INK))
    elif sector == 15575:
        p.wash((82, 4, 329, 28))
        p.type(85, 6, 241, 'Commander Sexy Voice', 2, RED)
        p.lift((0, 64, 33, 311), lambda r, g, b: r < 117 and g < 117, margin=0)
        p.panel((0, 69, 34, 312), 'fff6c2',
                *((char, 2, INK) for char in 'BEGONE!'), gap=11)
        p.wash((376, 1, 572, 244), across=True)
        p.body((375, 2, 573, 224), "TV Man here! In Heartbreak Rangers episode 44, 'A Shadow Falls! "
               "Dynamite Body!' we lost Sexy Voice in a blaze of glory. She was a romantic after all...",
               INK, gap=4)
        p.type(385, 226, 185, 'FRIDAYS AT 5 PM', 2, RED)
        team_logo(p, (423, 245, 566, 310))
    elif sector == 15601:
        p.lift((1, 1, 405, 30), lambda r, g, b: g < 110)
        p.type(5, 8, 393, 'We serve the mighty Temptation Empire!', 2, INK)
        p.lift((1, 37, 156, 143), lambda r, g, b: g < 97)
        p.panel((1, 35, 158, 106), None, ("We'll crush", 2, INK),
                ('the Rangers!', 2, INK))
        p.type(3, 122, 135, 'An eye behind!', 2, INK)
        team_logo(p, (426, 24, 569, 89))
        p.panel((392, 90, 571, 107), GOLD, ('FRIDAYS AT 5 PM', 2, RED))
        p.panel((467, 147, 570, 186), GOLD, ('Future', 2, INK), ('officer!', 2, INK))
        p.panel((182, 296, 401, 319), GOLD, ('One of only two!', 2, INK))
    elif sector == 15630:
        p.panel((107, 21, 324, 108), PAPER, ('Broken Heart Set', 2, RED),
                ('List price', 2, RED), ('3,890 yen', 2, RED))
        p.panel((1, 156, 147, 218), 'fff4ad',
                ('Great', 2, INK), ('Heartbreak Bot', 2, INK), ('Youth Sword', 2, INK))
        p.panel((1, 219, 181, 235), GOLD, ('FRIDAYS AT 5 PM', 2, RED))
        team_logo(p, (8, 236, 151, 301))
        p.round_box((393, 136, 541, 238), 19, RED)
        p.panel((395, 143, 538, 230), None, ('Combine them!', 2, PAPER),
                ('Make his', 2, PAPER), ('sword shine!', 2, GOLD))
    elif sector == 15660:
        p.panel((0, 1, 132, 111), PAPER, ('For grown-up', 2, INK), ('kids!', 2, INK),
                ('Great', 2, RED), ('Heartbreak Bot', 2, RED), ('On sale!', 2, RED))
        p.panel((307, 2, 575, 136), PAPER, ('Farewell, mighty bot...', 2, RED),
                ('A heart of steel!', 2, RED), ('And thank you,', 2, RED),
                ('Heartbreak Rangers!', 3, RED), gap=9)
        p.panel((384, 136, 573, 176), PAPER, ('Love never dies...', 2, RED))
        p.panel((306, 297, 574, 318), INK, ('Thanks for all the love!', 2, PAPER))
        team_logo(p, (7, 216, 258, 314))


def paint(sector, p):
    if sector < 15104:
        naka(p, sector)
    elif sector in KITTENS:
        kitten(p, sector)
    elif sector == 15203:
        hobby_club(p)
    elif sector in (15226, 15258):
        beach(p, sector == 15258)
    elif sector == 15292:
        missing(p)
    elif sector <= 15354:
        stars(p, sector)
    elif sector in MACHINES:
        machines(p, sector)
    else:
        rangers(p, sector)
