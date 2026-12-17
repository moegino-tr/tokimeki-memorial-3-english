"""Fan mail, music, strange sightings and exam prep on the in-game PC."""

import lettering

from homepages import BLUE, GOLD, INK, NAVY, PAPER, RED


ALBUMS = {
    15710: ('I', 'All five of us sing out loud.'),
    15771: ('Ro', 'All five of us sing in tune.'),
    15832: ('Ha', 'All five of us get solos.'),
    15892: ('Ni', 'All five of us get to the studio on time.'),
    15953: ('Ho', 'All five of us get solo parts.'),
    16014: ('He To', 'All five of us stay together.'),
}
FANS = {
    15728: 'I saw Na-kun in Harajuku last month! He said in a magazine he shops for vintage '
           "clothes there. I thought, maybe... and there he was! I didn't want to bother him. "
           "Now I wish I'd said hi. Keep it up, Na-kun! I'll be cheering you on!",
    15790: "Last year's stadium show? One word. AMAZING! I went with Mom, and suddenly atsuo and "
           "Roku-Roku were right in front of us! We danced our hearts out. Best night ever! "
           "By the way, Mom's a Kossy fan.",
    15850: "I saw on TV that the neighbors near Daydream Academy, Kossy's school, are fed up with "
           'fans hanging around. A few thoughtless people give us all a bad name. '
           "Let's try to be more considerate.",
    15910: "I saw Roku-Roku in Don't Forget the Hypnosis! He was there for opening day. "
           'The line went around the theater TWICE! The director loved him. He even said, '
           '"Next stop, Cannes!" I was so happy. Please do another movie!',
    15972: "I've loved Toricchi since his debut! Get this. A friend of my cousin's big sister is "
           "related to him! I keep grinning. Is that weird? Maybe we'll meet someday... "
           'Stay together forever, guys!',
}
PROFILES = {
    15750: "YEAH! How we doing out there?! It's your boy Na-kun! Time to get to know me. "
           "Secret time. I can't sing! What, you knew? My bad, my bad. Everybody knows that. "
           "Next up, atsuo!",
    15811: "Yo. What's up, guys? It's atsuo. My turn to tell you about me. Here's the thing. "
           "I'm a total brat. Huh? You knew? Sorry, sorry. Everybody knows. Kossy's next. Later!",
    15871: "Hello, everyone. How are you? I'm Kossy. It's my turn to introduce myself. "
           "Actually, I'm not much of a talker. Oh... you knew that? Sorry. Everybody knows, "
           "I guess. Next time it's Roku-Roku.",
    15932: "How's everybody? Um, I'm Roku-Roku. They say it's my turn. The thing is... "
           "I... can't dance. Hm? You... knew? Ahaha... Sorry. Everyone knows. Right. Everyone. "
           "Toricchi's up next. Can't wait!",
    15994: "How's everybody doing?! I'm Toricchi! Time to tell you all about me! There's NOTHING "
           "I'm bad at!! Oh, wait. One thing. Thinking.\nSee you later! Bye-bye!",
}


def squad(p, s):
    # The six covers are the beginning of the iroha poem, one kana at
    # a time. Keep the original cover artwork and give the reading in text.
    green = p.sample(216, 26)
    p.fill((16, 12, 211, 82), green)
    p.headline(20, 28, 188, 30, 'Select Squad', BLUE, PAPER, RED, weight=.17)
    p.panel((304, 73, 556, 97), green, ('Official Home Page', 2, '277645'))
    def clear(rect, fade=None):
        p.lift(rect, lambda r, g, b: max(r, g, b) < 134, margin=1)
        p.fade(fade or rect, PAPER, 12)

    if s in ALBUMS:
        name, quote = ALBUMS[s]
        clear((239, 101, 554, 222))
        p.panel((238, 103, 557, 162), None, ('New album: '+name, 2, NAVY),
                ('Out on the 15th!', 2, INK))
        p.body((240, 162, 558, 225), '"'+quote+'"\nGet ready!', INK, left=False, gap=2)
        p.panel((306, 237, 376, 291), green, ('Track 1', 1, NAVY),
                ('Track 2', 1, NAVY), ('Karaoke 1', 1, NAVY),
                ('Karaoke 2', 1, NAVY), gap=3)
    elif s in FANS:
        i = list(FANS).index(s)
        clear((19, 98, 453, 310), (19, 98, 379, 310))
        p.paper((379, 100, 480, 233), (379, 100, 101, 133))
        if i == 0:
            p.fill((376, 222, 380, 234), green)
        elif i == 3:
            p.fill((374, 172, 394, 189), PAPER)
        elif i == 4:
            p.fill((377, 171, 412, 210), PAPER)
        p.type(23, 101, 343, f'Fan club mail 0{i+1}', 2, NAVY, left=True)
        p.body((19, 121, 376, 310), FANS[s], INK, gap=3)
        if i in (2, 3, 4):
            p.panel((379, 204, 480, 233), PAPER, (('Kossy', 'Roku-Roku', 'Toricchi')[i-2], 2, INK))
    elif s in PROFILES:
        x = 162 if s == 15750 else 181
        clear((x, 106, 555, 281), (x, 106, 472, 291))
        p.body((x, 104, 472, 295), PROFILES[s], INK, gap=3)
    elif s == 15691:
        clear((27, 105, 550, 282))
        p.body((33, 106, 472, 289), "Hey! We're the Select Squad!\nNa-kun, atsuo, Kossy, Roku-Roku "
               "and Toricchi. Five guys who want to do it all. Sing, dance, even act! "
               "We're playing the hall soon, so you'd all better come see us!", INK)
    elif s == 16032:
        clear((19, 98, 403, 311))
        p.type(25, 101, 325, 'To all our fans', 2, NAVY, left=True)
        p.body((19, 128, 403, 309), 'Thanks for sticking with us! You keep us going. We want to do more '
               "concerts, TV dramas, all kinds of things! So if you've heard we're splitting up... "
               "We'll still be the Select Squad when we're fifty! Sixty, even!", INK, gap=3)


def mecha(p):
    p.round_box((300, 6, 504, 98), 16, PAPER)
    p.headline(305, 26, 191, 22, 'Mecha', '64513c', GOLD, weight=.18, tilt=.16)
    p.headline(305, 60, 191, 22, 'Notes', '64513c', GOLD, weight=.18, tilt=.16)


def mystery(p):
    bg = p.sample(407, 154)
    p.panel((262, 9, 426, 52), bg, ('LAB', 3, PAPER, INK))
    p.body((406, 30, 553, 189),
           'An exclusive! This strange creature was caught on film in Moegino. '
           'We call it Moegon.', PAPER, bg=bg, gap=2)
    # The original diagonal red ribbon crosses the photograph.
    ink = p.shade((255, 255, 255))
    red = p.shade((255, 0, 0))
    for x in range(270, 492):
        for y in range(344-x*3//10, 366-x*3//10):
            p.buf[y*576+x] = red
    for dx, dy in lettering.pixels('Unknown creature!', 2):
        x = 285+dx
        p.buf[(348+dy-x*3//10)*576+x] = ink


SCOOPS = {
    16192: "A rare cigar-shaped UFO in the skies over Moegino! And I got the shot!\n"
           "No, I wasn't peeking through somebody's window when I caught it on film.",
    16213: "The park at night. A cat crossed my path. It turned. That face... A HUMAN FACE!\n"
           "No, I wasn't secretly taking photos of couples making out in the park.",
    16238: 'Crop circles HERE?! No kid in this park could draw patterns so intricate. Who could '
           "have done it...?\nNo, I wasn't sneaking photos of girls playing in the park.",
}


def yabe(p, sector):
    n = list(SCOOPS).index(sector)+1
    p.panel((45, 16, 257, 108), p.sample(45, 22),
            ("TAKUO YABE'S", 3, INK), (f'SCOOP #{n}', 4, INK))
    p.body((24, 128, 295, 309), SCOOPS[sector], PAPER, bg='000000', gap=6)


PREP = {
    16261: ('More happy students write in!',
            "I got into my first choice! Thank you!\nMy ex and I start at the same school this spring. "
            "After that breakup? Ugh.\nI got into my backup. Never heard of it. Where IS it, anyway?\n"
            "I got in! Did I even apply there?"),
    16270: ('Sign up for summer study camp!',
            "Last year's students say...\nI wasn't expecting a bungee jump on day one.\n"
            'Catching fish by hand was fun.\nPair boys with girls on the dare walk next time!\n'
            'Forgot my books. Nothing to do.\nI froze when that bear showed up.'),
    16279: ('A pep talk from our star teacher',
            "Hello, everybody! You guys tell me you're bad at Japanese. But your mother tongue isn't "
            "about logic! Learn it with your SOUL!\nCome on, let's lesson together!\n"
            'Come on, join us!\n- David M. Smith, Modern Japanese'),
    16286: ('Huge, HUGE giveaway!',
            "Exam season? Win a powerful good luck charm from Moegino Shrine!\n"
            'On a postcard, write your name, age, address and favorite death poem.\n'
            'Send it to Oana Prep, Last Resort Dept.'),
    16298: ('Fight sleep! An all-night study essential',
            'Only those who try it know the wonderful sting. Give it a try for yourself!\n'
            'All applications kept strictly confidential.'),
    16311: ('Memories of summer study camp',
            'Our campers write in...\nA sudden typhoon cut us off from the world.\n'
            "The power went out. We couldn't do a thing.\nThen, one by one, the victims...\n"
            'Of course! HE did it!\nI froze when that shark showed up.'),
    16320: ("Pastel Mint's love and exam horoscope",
            "Top school? Studying matters, but take a break. Your soulmate's just around the corner... Maybe.\n"
            'Second tier? Nothing is moving. Best avoid any advances right now.\n'
            'Third tier? Work on yourself and love will come. Try everything!'),
    16330: ('New from Oana Press',
            "Reader postcards...\nIf you didn't cry, you're not human! - Girl, 17\n"
            "I felt every bit of his pain! - Boy, 18\n"
            "I was so engrossed I forgot to study. - Man, 21"),
    16340: ('At last! Our tutors have cracked the exam!',
            'Just roll it and leave the rest to fate. Multiple choice is a snap! Now with free '
            'water-soluble cheat sheets.\nGet yours at the school store today!'),
    16350: ('Our ever-popular summer study camp',
            "I couldn't forget that summer if I tried. I still wake up screaming.\n"
            'I learned that nothing I learned at school can help me survive in the wild.\n'
            'I froze when those hyenas surrounded me.'),
    16359: ('How I got in - a student speaks',
            "I got the shock of my life. I went to see the exam results and where the college used to be, "
            "there was just wasteland... The locals said there'd never been a college there. "
            "So where did I take that test...?\n- Name and high school withheld"),
    16367: ('Correction and apology',
            'The title of our last feature, "How I got in - a student speaks," was incorrect. '
            'It should have read...\n"Exam horror stories! Real students share their most chilling tales."\n'
            'We apologize for the error.'),
}


def prep(p, sector):
    i = list(PREP).index(sector)
    bg = p.sample(1, 1)
    p.fill((0, 0, 576, 320), bg)
    top = ('Pass on your first try!', 'Your drive today shapes tomorrow.',
           'Exams are war!', 'Clutching at straws?')[0 if i == 11 else i % 4]
    foot = ('Start now or miss out!', 'Win summer, win the exam!',
            "It's not too late!", "Don't give up now!")[0 if i == 11 else i % 4]
    p.type(23, 3, 530, top, 2, INK)
    p.headline(55, 32, 466, 37, 'Oana Prep', 'cd8700', shade='623918',
               weight=.14, tilt=.09, contrast=.55, stretch=1.45)
    title, text = PREP[sector]
    p.type(10, 91, 556, title, 3, BLUE if i in (1, 2, 5, 9) else INK)
    if sector in (16298, 16330, 16340):
        name = {16298: 'Eye-Opener', 16330: 'Calculus for the Soul', 16340: 'Pencil of Fate'}[sector]
        p.headline(20, 132, 536, 24, name, BLUE if i != 4 else 'da7000',
                   weight=.128, tilt=.12, stretch=1.25)
        first = 169
    else:
        first = 119
    p.body((11, first, 565, 284), text, INK, gap=3)
    p.type(8, 293, 560, foot+'   Enroll anytime!', 2, RED)


def paint(sector, p):
    if sector <= 16032:
        squad(p, sector)
    elif sector == 16054:
        mecha(p)
    elif sector == 16079:
        mystery(p)
    elif sector in SCOOPS:
        yabe(p, sector)
    elif sector in PREP:
        prep(p, sector)
    else:
        raise ValueError(f"Unknown site {sector}")
