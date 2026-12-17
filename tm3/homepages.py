"""English text on the in-game PC. Draw on the original indexed pages."""

INK, PAPER = '201828', 'fffdf9'
NAVY, BLUE, ICE = '102562', '105eaa', 'e5f6ff'
RED, GOLD, ROSE = 'bd182e', 'ffcb32', 'd83168'


def fanbooks(p):
    p.paper((82, 61, 272, 76), (65, 34, 192, 20))
    p.fill((82, 76, 272, 84), p.sample(70, 77))
    p.type(62, 63, 217, 'ONLINE COMICS CIRCLE', 2, INK)
    p.paper((66, 153, 274, 277), (63, 124, 200, 27))
    p.panel((57, 144, 283, 276), None, ('160 pages in color', 2, INK),
            ('Widescreen', 2, INK), ('Japanese subtitles', 2, INK),
            ('...?', 2, INK), ('Coming soon online!', 2, INK),
            ("(Don't hold us to it.)", 2, INK), gap=6)


def poetry(p):
    p.wash((159, 70, 418, 117))
    p.wash((149, 137, 436, 192))
    p.wash((199, 245, 391, 273))
    p.type(102, 78, 372, 'The Poetry Room', 4, BLUE, ICE, shadow=NAVY)
    p.panel((68, 129, 508, 205), None,
            ('A place for poetry and pictures.', 2, INK, ICE),
            ('We welcome your work!', 2, INK, ICE))
    p.type(97, 248, 382, "This month's prompts...", 2, NAVY, PAPER)


def records(p):
    p.panel((5, 165, 471, 195), p.sample(395, 175),
            ('Songs of Moegino - limited red sleeve!', 2, PAPER), left=True)


def hijack(p, second):
    # These mock defacements really do contain nonsense symbols and static.
    bg = p.sample(25, 40)
    color = 'e8371b' if second else 'fdef12'
    for x, y, w, text in (
            (28, 37, 118, 'GIVE UP'), (348, 262, 216, 'THIS PAGE IS OURS'),
            (143, 16, 42, 'HEH' if second else 'HA'),
            (396, 16, 75, 'HEH HEH' if second else 'HA HA'),
            (506, 17, 70, 'HEH HEH' if second else 'HA HA'),
            (396, 74, 42, 'HEH' if second else 'HA'),
            (0, 281, 61, 'HEH HEH' if second else 'HA HA'),
            (241, 262, 19, 'H'), (317, 281, 33, 'HEH' if second else 'HA')):
        p.panel((x, y, x+w, y+19), bg, (text, 2, color), pad=1)
    if second:
        p.panel((34, 187, 232, 207), bg, ('RESISTANCE IS FUTILE', 2, color))
        p.panel((489, 169, 520, 188), bg, ('HEH', 2, color))


def rhythm(p):
    bg = p.sample(14, 14)
    p.panel((228, 21, 537, 48), bg, ('- Your three cycles -', 2, GOLD))
    p.body((17, 52, 558, 176),
           'Biorhythms follow three cycles. Physical takes 23 days, emotional 28 and intellectual 33. '
           'Above zero you expend energy. Below it, you recharge. When a curve crosses zero in '
           'either direction, take extra care in that area. That is a critical day.',
           PAPER, gap=2, bg=bg)
    p.panel((47, 270, 274, 296), '000000',
            ('Body   Heart   Mind   Caution', 2, PAPER))
    p.panel((298, 256, 465, 294), bg, ('Human Sciences', 2, PAPER))


def chime_logo(p, x, y, w, h):
    style = dict(weight=.175, tilt=.13, contrast=.15, bounce=1.4)
    p.headline(x, y, w, h, 'Fancy', BLUE, PAPER, NAVY, **style)
    p.headline(x+8, y+h+15, w, h, 'Chime', ROSE, PAPER, RED, **style)


def chime(p, sector):
    scarlet, plum = 'a91e24', '9b315a'
    if sector == 12846:
        p.blend((299, 17, 505, 125), corners=((298, 16), (532, 16), (301, 122), (414, 125)))
        p.blend((309, 128, 539, 293))
        p.round_box((300, 13, 507, 124), 21, BLUE)
        p.round_box((302, 15, 505, 122), 19, GOLD)
        p.round_box((305, 18, 502, 119), 16, 'ffe5ef')
        chime_logo(p, 303, 27, 189, 32)
        p.panel((297, 129, 566, 197), None,
                ('From the land of magic!', 2, BLUE),
                ('Will Chime and Bell find', 2, BLUE),
                ('the legendary bell?', 2, BLUE))
        p.panel((291, 198, 574, 246), None,
                ('"I always crack the case!"', 2, scarlet),
                ('"First, hit the streets!"', 2, INK))
        p.panel((296, 249, 568, 298), None, ('TUESDAYS AT 6 PM', 2, RED, PAPER),
                ('ON AIR NOW!', 2, RED, PAPER))
    elif sector == 12890:
        p.blend((27, 15, 384, 123))
        p.blend((36, 128, 348, 151))
        p.blend((193, 154, 384, 275), corners=((190, 153), (379, 152), (186, 263), (413, 269)))
        p.blend((213, 282, 376, 309))
        p.round_box((201, 155, 384, 252), 19, BLUE)
        p.round_box((203, 157, 382, 250), 17, GOLD)
        p.round_box((206, 160, 379, 247), 14, 'ffe5ef')
        p.panel((19, 12, 385, 121), None,
                ('"Hey, Bell, a question came in!"', 2, scarlet),
                ('"Ask away!"', 2, INK), ('"What exactly ARE you?"', 2, scarlet),
                ('"Like humans, mostly protein."', 2, INK),
                ('"..."', 2, scarlet), left=True, gap=4)
        p.type(18, 131, 362, 'Their quest for the bell goes on...', 2, BLUE)
        chime_logo(p, 202, 169, 172, 25)
        p.type(189, 258, 231, 'Tuesdays at 6 pm', 2, RED, PAPER)
        p.type(186, 285, 221, 'ON AIR NOW!', 2, RED, PAPER)
    elif sector == 12925:
        # The wand is woven through the original Japanese title on this
        # illustration. Place the English title on its own side of the wand.
        p.blend((29, 66, 275, 113))
        p.blend((31, 119, 334, 170))
        p.blend((34, 171, 268, 298))
        p.headline(20, 20, 245, 23, 'Fancy Chime', ROSE, PAPER, plum,
                   weight=.17, tilt=.16, bounce=.9)
        p.panel((16, 65, 280, 113), None,
                ("Chime's found the bell.", 2, BLUE), ('Evil closes in!', 2, BLUE))
        p.panel((22, 116, 350, 199), None,
                ('"Leave the rest to me!"', 2, scarlet),
                ('"She even fights temple bells!"', 2, INK),
                ('"I always win!"', 2, scarlet), left=True, gap=7)
        p.panel((20, 202, 275, 296), None,
                ('DARK BELL', 3, plum, PAPER), ('Tuesdays at 6 pm', 2, RED, PAPER),
                ('ON AIR NOW!', 2, RED, PAPER), gap=10)
    elif sector == 12963:
        p.blend((19, 23, 182, 111))
        p.blend((350, 16, 533, 98))
        p.wash((6, 131, 195, 183))
        p.wash((392, 135, 561, 189))
        p.panel((9, 13, 199, 114), None, ('"Chime here!"', 2, scarlet),
                ('"And Bell!"', 2, INK), ('"Our story is', 2, scarlet),
                ('almost over!"', 2, scarlet))
        p.panel((357, 9, 558, 114), None,
                ('"Keep watching to', 2, INK), ('the very end!"', 2, INK),
                ('"Promise us both,', 2, scarlet), ('okay?"', 2, scarlet))
        p.panel((4, 126, 195, 196), None, ('Chime and Bell', 2, BLUE),
                ('The grand finale!', 2, BLUE))
        p.panel((388, 126, 574, 196), None, ('Tuesdays at 6 pm', 2, RED),
                ('ON AIR NOW!', 2, RED))
        p.round_box((194, 213, 363, 304), 18, BLUE)
        p.round_box((196, 215, 361, 302), 16, GOLD)
        p.round_box((199, 218, 358, 299), 13, 'ffe5ef')
        chime_logo(p, 195, 226, 157, 22)
    elif sector == 12996:
        p.wash((42, 147, 329, 209))
        p.headline(16, 151, 344, 24, 'Fancy Chime', BLUE, PAPER, NAVY, weight=.18, tilt=.15)
        p.panel((15, 192, 331, 303), None, ('Thanks for cheering us on', 2, NAVY),
                ('all this time!', 2, NAVY), ('With love from the crew', 2, BLUE), gap=9)


# Twelve installments of the pet Java sparrow's web serial.
CHIRO = {
    13035: ('Hello', "Hi there! I'm Chiro, a white Java sparrow. I love taking baths and singing. "
            'My special talent? English!\n"Me Chiro!"\nPretty good, huh?'),
    13055: ('Bath time', 'Know how we bathe? A dip in the tub, just like you. Well, a COLD tub. '
            "We don't use shampoo or soap like people do, though. What, you want details? "
            "You'll have to wait till next time!"),
    13076: ('Bath tips', 'One tub of nice, clean water. Dip a toe in. Slowly sink down. Spread both '
            'wings just a little...\nShake! Splash, splash!\nThat feeling of water all over me is the best!'),
    13097: ('Pigging out', 'Waaaaaaaah!\nListen to this! All this time, Mama thought I was a BOY! '
            "The nerve of her!\nThat's it. Today I'm eating my feelings."),
    13118: ('Her sleeve', "The spring sun feels so warm and cozy lately. On a day like this, nothing "
            "beats the inside of Mama's sleeve! Mama, can I nap in here a little longer?\nMmm... zzz..."),
    13138: ('A taste', "Hey, Mama, what's that? Let me see that white stuff! Mmm, it smells good. "
            'Just one little bite?\nCheep! So cold! So sweet!\nPeople eat the strangest things.'),
    13159: ('My song', "Fall is here! Time for art! Time to sing! My specialty is a song by Konami, "
            "the voice actress. When it comes on, I'll jump up and sing along, even if I'm fast asleep!\n"
            'Cheep cheep! Cheep cheep!'),
    13180: ('Yum!', "I mostly eat millet, barnyard grass and mustard greens. Sometimes I beg till Mama "
            'shares her rice. Hee hee. Know that big orange fruit you only get in winter? A mandarin? '
            "It's my new favorite!"),
    13202: ('Explorer', 'I love adventures! I zoom all over the room. I like high places best. '
            "On top of the curtains or the dresser, way above Mama's head! Oh, she's worried again. "
            "Don't look so sad, Mama..."),
    13224: ('A first', "Eeeeek! Something weird's floating in my bath! Is it a see-through rock? Oh well. "
            "In I go. Ready, set... SPLASH!\nC-c-cold! What IS that?!\nIce? Does ice taste good?"),
    13245: ('Tears', "Mama cried today... She held me tight and cried. What should I do? I've never felt "
            'so awful about being too little to help.\nBut Mama, you can cry all you want when it\'s just me...'),
    13265: ('Sick?', "Mama's all dressed up! Oh, a visitor? We hardly ever get those.\n"
            '"Welcome! Cheep!"\nMama? Your face is red. Are you sick? A fever? Does it hurt?\n'
            '...My... papa?'),
}


def chiro(p, sector):
    part = list(CHIRO).index(sector)+1
    title, text = CHIRO[sector]
    green, teal = '007b42', '007384'
    bg = p.sample(280, 4)
    p.fill((203, 14, 476, 87), bg)
    p.fill((203, 87, 437, 100), bg)
    p.type(215, 16, 248, 'A WEB SERIAL', 2, teal)
    p.headline(197, 45, 280, 34, "I'm Chiro", green, PAPER, '85b2ae',
               weight=.2, bounce=1.6, tilt=.11)
    paper = p.sample(12, 27)
    p.panel((7, 25, 149, 57), paper, ('Sparrow Tales', 2, teal))
    p.panel((2, 66, 105, 110), paper,
            (f'Part {part}', 2, green), (title, 2, green))
    p.fill((123, 109, 436, 301), paper)
    p.body((128, 110, 432, 277 if part == 1 else 298), text, teal,
           gap=4, left=False)
    if part == 1:
        p.type(125, 282, 308, 'Note: Try "My name is Chiro."', 2, green)
    p.panel((464, 273, 556, 307), bg, (('The end' if part == 12 else 'More...'), 2, teal))


def yeti(p):
    bg = p.sample(10, 10)
    p.panel((9, 7, 315, 125), bg, ('PHOTO EXCLUSIVE!', 3, GOLD, RED),
            ('At last! The elusive', 2, PAPER), ('Moegino Yeti', 4, PAPER, BLUE), gap=9)
    p.body((8, 126, 181, 311),
           'A climber snapped it by chance. Height, 1.4 m. Two steps a second, say witnesses. '
           'The first photo ever taken here!', PAPER, gap=3, bg=bg)
    p.panel((316, 252, 567, 313), bg,
            ('Red box enlarged at left', 2, GOLD),
            ('Computer analysis says', 2, PAPER),
            ('the photo is genuine!', 2, PAPER), gap=3)


def ufo(p):
    p.paper((81, 6, 494, 53), (18, 9, 59, 42))
    p.headline(22, 14, 531, 29, 'Mysterious Crop Circle', 'ffffbb', '9c9235', INK,
               weight=.159, tilt=.115)
    paper = p.sample(155, 98)
    for y in range(99, 265):
        r = int((113**2-(y-181)**2)**.5)
        p.fill((149-r, y, 149+r, y+1), paper)
    p.panel((42, 105, 257, 255), None, ('It appeared', 2, INK),
            ('overnight in a wheat', 2, INK), ('field in Moegino.', 2, INK),
            ('Someone saw a UFO', 2, INK), ('the day before.', 2, INK),
            ('Coincidence?', 2, INK), gap=7)


GADGETS = {
    13379: ('Shaver Brush', 'Shave and brush together!|Sleep in and still look sharp!|Stubble? Saved by the bell!'),
    13396: ('Pressure Point Bed', 'Spikes massage as you sleep!|Insomniacs, rest in peace!|Even yogis swear by it!'),
    13418: ('Ear Pick Headphones', 'Hear tunes. Clean ears.|Wax never stands a chance!|Go deep with the beat!'),
    13436: ('Roach Chaser', 'This trap does the chasing!|Who has time to wait?|Kids love it, too!'),
    13459: ('Cordless Collar', 'A tiny zap if Rover strays!|Who needs a leash?|Give your dog room to roam!'),
    13478: ('Pedal Power Car', 'Pedal-powered electric car!|The ultimate invention?!|Cruise past the energy crisis!'),
}


def inventor(p, sector):
    n = list(GADGETS).index(sector)
    title, slogans = GADGETS[sector]
    paper = p.sample(260, 66)
    p.fill((10, 9, 270, 130), paper)
    p.type(14, 13, 250, 'GET RICH QUICK!', 2, RED)
    p.headline(15, 42, 250, 36, 'Inventor King', INK, 'f80097', PAPER,
               weight=.16, stretch=.95)
    p.type(12, 103, 255, "Tokotake's brainwaves", 2, INK)
    for i, (name, _) in enumerate(list(GADGETS.values())[:n+1][::-1]):
        x, y = (62 if n >= 4 else 40), 133+22*i
        p.fill((x, y, 273, y+24), p.sample(12, y+5))
        length = (213 if n < 4 else 185) - (46 if i == 0 else 0)
        p.type(x+1, y+2, length, name, 2, NAVY, left=True)
        p.fill((x+1, y+20, x+length+1, y+21), NAVY)
        if i == 0:
            p.type(x+length+3, y+2, 270-x-length, 'NEW!', 2, RED)
    p.panel((34, 266, 246, 310), p.sample(25, 295), ('SPONSORS WANTED!', 2, RED, INK))
    left = (319, 323, 310, 331, 340, 341)[n]
    p.panel((left, 208, 821-left, 246), p.sample(244, 219), (title, 2, INK))
    p.fill((267, 248, 568, 310), p.sample(264, 277))
    p.panel((269, 248, 568, 310), None, *((s, 2, INK) for s in slogans.split('|')), gap=2)
    if n == 0:
        for x, y, w, t in ((436, 33, 51, 'Shave'), (347, 139, 53, 'Brush'), (300, 177, 89, 'Detaches')):
            p.panel((x, y, x+w, y+24), 'fff430', (t, 2, INK))
    elif n == 1:
        blue = p.sample(493, 37)
        p.panel((276, 18, 405, 39), blue, ('Special spikes', 2, RED))
        p.panel((409, 146, 547, 186), blue, ('Lie face up on', 2, RED), ('the black area', 2, RED))
        p.panel((290, 185, 547, 203), blue, ('Soft rubber for safety', 2, INK))
    elif n == 2:
        purple = p.sample(525, 30)
        p.panel((413, 155, 547, 202), purple, ('Bamboo pick', 2, PAPER), ('Stereo sound', 2, PAPER))
    elif n == 3:
        for x, y, r, b, t in ((281, 26, 404, 48, '3 hr battery'),
                              (278, 53, 341, 73, 'Sensor'), (465, 118, 527, 137, 'Sticky'),
                              (463, 139, 544, 161, 'All terrain'), (277, 179, 376, 199, 'All sizes')):
            p.panel((x, y, r, b), PAPER, (t, 2, INK))
    elif n == 4:
        navy = p.sample(540, 22)
        for x, y, w, t in ((375, 69, 64, 'Aerial'), (277, 85, 58, 'Radar'),
                            (276, 162, 49, 'On'), (381, 161, 59, 'Off'),
                            (308, 184, 80, 'Power')):
            p.panel((x, y, x+w, y+19), navy, (t, 2, PAPER))
    else:
        for x, y, w, t in ((320, 20, 91, 'Steering'), (278, 41, 81, 'Body 40kg'),
                            (493, 106, 49, 'Mirror'), (455, 148, 84, 'Light tires')):
            p.panel((x, y, x+w, y+(33 if y == 41 else 18)), '90518e', (t, 2, GOLD))
        p.panel((454, 26, 538, 58), 'fff022', ('No engine!', 2, RED))
        p.panel((277, 174, 548, 201), 'fff022', ('Looks just like a real car!', 2, RED))


def cosplay(p, sector):
    x, ink = {13501: (322, '3182ed'), 13533: (315, RED), 13563: (309, '3182ed')}[sector]
    # Re-use a row of the horizontal spotlight gradient behind each title.
    p.paper((x, 7, 571, 140), (x, 5, 571-x, 1))
    p.headline(x+1, 21, 566-x, 38, 'COSPLAY', ink, weight=.24, tilt=.32, stretch=1.5)
    p.headline(x+1, 85, 566-x, 44, 'GIRLS', ink, weight=.24, tilt=.32, stretch=1.5)
    a = {13501: 398, 13533: 385, 13563: 373}[sector]
    p.paper((a, 163, 570, 290), (a, 161, 570-a, 1))
    p.panel((a, 159, 570, 292), None, ('A girl in my lens.', 2, NAVY),
            ('My heart pounds,', 2, NAVY), ('my focus slips.', 2, NAVY),
            ('One more shot...', 2, NAVY), ('Look my way.', 2, INK), gap=6)


def cafe(p):
    bg = p.sample(37, 27)
    p.fill((83, 20, 502, 117), bg)
    p.headline(52, 29, 472, 35, 'Cafe Lacall', '3e175d', shade='9d658e', weight=.154)
    p.type(81, 91, 424, 'When you need a place to unwind', 2, '46701e')
    p.panel((277, 123, 548, 221), bg, ('Fresh coffee. Fine cake.', 2, INK),
            ('Settle in and make', 2, INK), ('yourself at home.', 2, INK), gap=7)
    p.panel((278, 223, 547, 296), bg, ('HOURS', 2, '58212b'),
            ('7 AM - 9 PM', 3, '58212b'))


def koiwa(p, sector):
    left = p.sample(103, 34)
    p.fill((43, 67, 225, 105), left)
    p.blend((44, 104, 262, 141), corners=((40, 70), (261, 70), (40, 141), (261, 141)))
    p.headline(44, 73, 207, 20, 'Konami Koiwa', PAPER, shade=BLUE, weight=.17)
    p.headline(46, 109, 198, 18, 'Fan Club', PAPER, shade=BLUE, weight=.17)
    if sector in (13633, 13667):
        p.panel((9, 221, 91, 253), 'e99919', ('SINGLE', 2, PAPER))
    if sector == 13633:
        bg = p.sample(511, 39)
        p.fill((282, 15, 558, 299), bg)
        p.type(288, 23, 262, 'GET TO KNOW KONAMI', 2, RED)
        for i, (cue, response) in enumerate((
                ('Hobbies', 'Poetry, listening to music'),
                ('Favorite food', 'Strawberry tarts'),
                ('I love...', "A good night's sleep"),
                ("I'm no good at...", 'Staying up late'),
                ('I look up to...', 'Julie Andrews'))):
            p.type(291, 51+49*i, 261, cue, 2, RED, left=True)
            p.type(301, 74+49*i, 253, response, 2, '96310c', left=True)
    elif sector in (13652, 13686):
        p.panel((300, 7, 529, 35), p.sample(536, 15), ('A note from Konami', 2, ROSE))
        p.paper((300, 46, 542, 289), (299, 46, 21, 28))
        lines = (('Have you been watching', 'Magical Girl Fancy Chime?',
                  'The funniest thing happens', "when I do Chime's voice.",
                  'I start to think maybe', 'I can do magic too!',
                  'Please keep cheering', 'us on, everyone!') if sector == 13652 else
                 ('My show at Moegino Hall', 'was a huge success!',
                  'I owe it all to you,', 'my wonderful fans.',
                  'Thank you so, so much!', 'I hope I can bring you',
                  'lots more beautiful', 'songs in the future.'))
        for i, line in enumerate(lines):
            p.headline(307, 62+28*i, 231, 12, line, '433833',
                       weight=.132, tilt=.123, bounce=.8, align=.04)
        if sector == 13686:
            p.blend((25, 218, 227, 300))
            p.panel((19, 216, 244, 304), None, ('At last!', 2, BLUE),
                    ("Konami's first", 2, NAVY), ('photo book!', 2, NAVY))
    else:
        p.lift((37, 255, 191, 282), lambda r, g, b: g < 151, vertical=True)
        p.type(28, 265, 168, 'My Usual Road', 2, '205625')
        bg = p.sample(319, 33)
        p.panel((330, 10, 531, 39), bg, ('KONAMI LIVE', 2, RED))
        p.panel((315, 42, 548, 96), bg, ('Come hear her sweet', 2, RED, PAPER),
                ('voice in person!', 2, RED, PAPER))
        p.fill((312, 226, 544, 298), bg)
        p.panel((315, 226, 549, 299), None, ('June 5 - Aug 29, 2004', 2, RED),
                ('Moegino Hall', 2, RED), ('A gift from me to you.', 2, RED), gap=6)


def manju(p):
    for rect in ((147, 27, 413, 93), (21, 24, 104, 286), (426, 4, 560, 316), (198, 232, 370, 308)):
        p.lift(rect, lambda r, g, b: g < 179)
    p.panel((147, 27, 413, 93), None, ('Moegino Manju', 3, '521b0f'))
    p.panel((21, 24, 104, 286), None, ('Now at', 2, INK), ('the', 2, INK),
            ('kiosk', 2, INK), ('inside', 2, INK), ('Shin-', 2, INK),
            ('Moegino', 2, INK), ('Station', 2, INK), gap=11)
    p.panel((426, 4, 560, 316), None, ('A souvenir', 2, INK), ('or a snack?', 2, INK),
            ('Just a hint', 2, INK), ('of sweetness', 2, INK),
            ('in every', 2, INK), ('bean bun!', 2, INK), gap=15)
    p.panel((198, 232, 370, 308), None,
            ('1 for 50 yen', 2, INK), ('12 for 500 yen', 2, INK),
            ('24 for 1,100 yen', 2, INK), gap=6)


BEAR = {
    13787: "Hi, Bear here.\nGetting chilly, isn't it?\nSo, short notice and all, but I'm going "
           'into hibernation.\nSee you in the spring!',
    13805: 'Hi, Bear here.\nEver leave your den thinking it\'s spring and find out it\'s fall? '
           'Ah, the rich colors.\nTime to eat and go back to bed. See you next spring!',
    13825: "Hi, Bear here. Slept in again.\nQuick update. I've been feeling kind of sluggish lately. "
           "Turns out I gained 20 kilos! So I'm going to try hibernating on an empty stomach this year. "
           "I'll be fine. I'm a bear.\nSee you next spring!",
}


def bear(p, sector):
    p.paper((39, 14, 339, 116), (337, 16, 63, 94))
    bg = '794a30'
    p.round_box((38, 14, 357, 115), 30, bg)
    p.headline(41, 39, 313, 45, 'Bearwave', PAPER, INK, INK, weight=.199, tilt=.235)
    top, end = (139, 289) if sector == 13825 else (157, 275)
    # Preserve the paws under the type and the original rows of gold stars.
    p.lift((49, top, 421, end), lambda r, g, b: g > 140 and r > 200)
    p.body((47, top, 422, end), BEAR[sector], GOLD, gap=3)


# The name in Hotaru's first e-mail is also her pen name on all three
# volumes of Moon Drops. The envelope at the bottom remains clickable.
MOON = {
    14222: ("I've never shared a piece of mine before.", "I'd love to know what you think. Write to me!"),
    14256: ("It's getting hot, isn't it?", 'I hope the heat is treating you kindly.'),
    14286: ('Fall is for art, for sports, for the harvest...', "For me, I think it's for reading."),
    14322: ("There's a scent to winter air, isn't there?", 'So clear, so taut... All its own.'),
    14350: ('I changed the music on the front page.', "Did you notice? I'd love to hear what you think."),
    14391: ("I've been visiting all sorts of sites lately.", 'I lose track of time looking through them all.'),
    14429: ('The wind has brought autumn with it.', 'How have you all been?'),
    14464: ('Another cold day, and another...', 'Please keep warm and well.'),
    14499: ("I've finally changed the music on this page.", "I hope you'll tell me what you think."),
    14535: ('So many of you have written to me lately.', "I'm sorry it's taking me so long to write back."),
}


def moon(p, sector):
    vol = list(MOON).index(sector)//4
    ink, accent = (('701957', '395086') if vol == 0 else ('282960', '79175b'))
    p.wash((190, 15, 395, 100), across=True)
    p.wash((350, 96, 377, 105), across=True)
    p.headline(128, 27, 320, 39, 'Moon Drops', PAPER, '9289a6', accent,
               weight=.102, contrast=.47, tilt=.087, bounce=.75)
    x, y, w = ((245, 123, 100), (228, 128, 134), (222, 121, 135))[vol]
    p.wash((x, y-1, x+w, y+25), across=True)
    p.type(x+1, y+3, w-1, ('Twilight', 'The Unforgotten', 'Soft Light')[vol], 2, ink)
    p.fill((x+2, y+22, x+w-5, y+23), ink)
    p.lift((66, 174, 529, 260), lambda r, g, b: r < 143 and g < 130)
    p.type(47, 178, 482, "I'm Tsukuyomi. This is the music I write.", 2, ink)
    for i, line in enumerate(MOON[sector]):
        p.type(29, 209+26*i, 518, line, 2, accent)


def paint(sector, p):
    if sector in (12751, 12774):
        hijack(p, sector == 12774)
    elif 12846 <= sector <= 12996:
        chime(p, sector)
    elif sector in CHIRO:
        chiro(p, sector)
    elif sector in GADGETS:
        inventor(p, sector)
    elif sector in (13501, 13533, 13563):
        cosplay(p, sector)
    elif 13633 <= sector <= 13686:
        koiwa(p, sector)
    elif sector in BEAR:
        bear(p, sector)
    elif sector in MOON:
        moon(p, sector)
    else:
        {12634: fanbooks, 12696: poetry, 12740: records, 12796: rhythm,
         13285: yeti, 13328: ufo, 13614: cafe, 13767: manju}[sector](p)
