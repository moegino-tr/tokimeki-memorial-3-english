"""Lettering for date locations, school notices and the note in the shoe locker."""
import cardtype

SOURCES = {
    3667: (95, '2714738d0b3a45a2c542059bef1a0a6297a5e11639087dc7b15d69beef917ffd'),
    4096: (95, '2714738d0b3a45a2c542059bef1a0a6297a5e11639087dc7b15d69beef917ffd'),
    11413: (92, '0d25749f3ebc4a75f82e060e85fa8341733ec1033352a814af29948d0001019d'),
    11505: (91, '73c824f381637e4d9cec73f259298816fe90f36995cfb33a222a683f583e2b7a'),
    11596: (90, 'a8ddba9830c4e8144d0ebd4f068a6e1bf8a2f11b7203024b7b2a9ac3ff0267a3'),
    11686: (91, 'ffdb4d6701a7e42d904fe701b35a299fb5355a38be788a73c7d072759a291a94'),
    33483: (84, '2fbc751cd263c903aed1f27476771281c6f5140a75ba4560100ffb76321a37a1'),
    33567: (84, '2d0be2bfdb88c45e0399ebbfb8c56e53548d2d8c3ea3b52805b950945dec6e1f'),
    33651: (91, '9fb59639385602eaff9351ecf3347e7a169e5368fcfc378466d60fde6633145c'),
    33742: (84, '09a2603956deacbf951bb9aa6143e30ca72ad2b59971559b77ad9f755e243042'),
    33826: (85, 'd5ca4afc7a3c7a8b252b5a748f8511ea64894f5f32af10625a298b162969b66a'),
    33911: (89, '9cc2a7dcd7437f827554acd331fee9164e44831636f87ee3441c5db1eb8e3006'),
    34000: (90, '0e64653c8079d3b0b10235c63df438d5635de4d79643ff2e433aff9738d0a121'),
    34090: (83, 'e7bd9807a1053940297331c6d375c80b1edb7fd592263bc5fd4599e31ec517e1'),
    34173: (82, '23820d9307ecb2caed9ef2d7994feb58dc1dafd4afd2dbdc896be75914e838c4'),
    34255: (88, 'b69c70514ee8a5177238e9292ebe3af8051fc7a03ad44143ead0a7a34138b4f0'),
    34343: (91, '9fb59639385602eaff9351ecf3347e7a169e5368fcfc378466d60fde6633145c'),
    34434: (88, 'c16f516442ad2d1f158769708d11ec3542d3b56266e5bdfb1f5f42a43dff1fd3'),
    34522: (81, 'd3052e7bdc87675c8d038dcf50663eb09fe0f238bed5fc08be64e7740ceb3c3b'),
    34603: (82, '66ba491cda210e294321948ca9000a0813ab6b63ccfa8fc9e5c48c2758d80e82'),
    46759: (63, '9979da110ff9591ba4065c92ec37a0c4c7362cd5aef08ab8847b7cb4307f09b6'),
    46822: (65, '4d366874752e3d2b3d1b59b22f6b76c503b8350c7ef240f2005c7298f58485c8'),
    46887: (74, '18fe9fc4d4d41bc2a8de93bb57413fd25316bb858f706c02d288f8154175cf7d'),
    61146: (67, '916caa9f1d12e173b33102c58a898de11a51bcae1c672178eb63baef6ee03082'),
    71916: (23, '097c740e9e0d4f5e5931ec8b25b5600c60266c09a7d590d7f400dfbd6d7af48b'),
}
HILLTOP = (3667, 4096)
STATION = (11413, 11505, 11596, 11686)
RAIN = (33651, 33911, 34000, 34255, 34343, 34434)
UMBRELLA = (33911, 34000, 34255, 34434)


def along(points, slope):
    return {(x, y + slope(x)): alpha for (x, y), alpha in points.items()}


def hilltop(page):
    # Blue-grey granite. Borrow stone immediately above and below the cut.
    for y in range(202, 225):
        for x in range(499, 584):
            a = page.original[(198 + (x+y)%4)*640+x]
            b = page.original[(226 + (x*2+y)%6)*640+x]
            page.buf[y*640+x] = page.mix(a, b, (y-202)*16//22)
    name = cardtype.write('Hilltop Park', 501, 205, 81, 13, spacing=4.4, weight=.139)
    label = along(name, lambda x: (x-501)//30)
    page.stamp(label, (106, 128, 149), 1, 1)
    page.stamp(label, (22, 37, 49))


def station(page):
    # The enamel station sign is seen from below.
    def rise(x):
        return -(x-410)*15//60
    for x in range(415, 462):
        for j in range(16):
            y = 91+j+rise(x)
            page.buf[y*640+x] = page.shade((235-(x%3), 236-(x%4), 232))
    # At 46 pixels across, keep a whole pixel of daylight between letters.
    glyphs = {
        'S': (7,4,4,7,1,1,7), 'h': (4,4,6,5,5,5,5), 'i': (1,0,1,1,1,1,1),
        'n': (0,0,6,5,5,5,5), '-': (0,0,0,3), 'M': (17,27,21,21,17,17,17),
        'o': (0,0,2,5,5,5,2), 'e': (0,0,2,5,7,4,3), 'g': (0,0,3,5,5,5,3,1,6),
    }
    ink = {}
    x = 417
    for char in 'Shin-Moegino':
        rows = glyphs[char]
        width = max(rows).bit_length()
        for y, row in enumerate(rows):
            for column in range(width):
                if row & (1 << (width-1-column)):
                    ink[x+column, 95+y+rise(x+width//2)] = 16
        x += width + 1
    page.stamp(ink, (46, 56, 58))


def zoo(page, rain, umbrella):
    # Follow the pitched roof. Sample the steel beam from either side.
    def drop(x):
        return (x-287)*25//204
    for x in range(284, 495):
        for r in range(-3, 30):
            left = 271+(x+r)%11
            right = 500+(x-r)%19
            a = page.original[(46+r+drop(left))*640+left]
            b = page.original[(46+r+drop(right))*640+right]
            page.buf[(46+r+drop(x))*640+x] = page.mix(a, b, max(0, min(16, (x-285)*16//207)))
    name = cardtype.write('Mikinohara Zoo', 286, 48, 204, 22, spacing=4.8, stretch=1.34, weight=.147)
    name = along(name, drop)
    page.stamp(name, (46, 43, 56), 1, 2)
    page.stamp(name, (255, 237, 191) if not rain else (195, 184, 142), -1, 0)
    page.stamp(name, (228, 194, 118) if not rain else (149, 138, 101))
    # Two admission lanes. Leave the frame, supports and umbrellas alone.
    for x, y in ((248, 127), (362, 134)):
        paper = (231, 219, 184) if not rain else (139, 126, 92)
        page.fill((x, y, x+25, y+19), paper)
        page.pen('IN', x, y+3, 25, 12, (49, 44, 35) if not rain else (23, 29, 35),
                 spacing=5.5, stretch=1.22, weight=.18)
    if umbrella:
        # The pointing edge of the purple umbrella hides the bottom of
        # the first board. The dark old lettering shares its shadow colors.
        for y, (left, right) in enumerate(((250, 260), (248, 265), (248, 268),
                                            (248, 271), (248, 271)), 141):
            start, end = y*640+left, y*640+right
            page.buf[start:end] = page.original[start:end]


def lift(page, rect, limit=222):
    # The sheets are lit unevenly. Replace ink with nearby paper fibers.
    page.lift(rect, lambda r, g, b: g < limit, margin=1, textured=True)


def legend(page):
    # Reproduce the two lines quoted by the player in all nine scripts.
    page.fill((120, 222, 491, 296), (255, 255, 255))
    for row, text in enumerate(("I'll be waiting for you", "on Legend Hill this evening.")):
        page.pen(text, 122, 225+row*42, 389, 21, (42, 34, 36), weight=.111,
                 tilt=.109, bounce=1.28, contrast=.12, spacing=4.37, stretch=.864, align=0)


def roster(page):
    # Only the heading. The lists of names, school crest and seal are art.
    lift(page, (206, 54, 415, 83))
    page.pen("This Year's Classes", 208, 59, 204, 17, (31, 29, 29),
             weight=.14, contrast=.14, spacing=4.7)


def dismissal(page):
    lift(page, (270, 72, 363, 89))
    lift(page, (246, 105, 406, 132))
    lift(page, (220, 150, 424, 210))
    ink = (40, 36, 35)
    page.pen('MOEGINO HIGH', 229, 78, 181, 10, ink, spacing=7)
    page.pen('Club Dismissal', 214, 107, 215, 18, ink, spacing=4.5, weight=.16)
    for row, text in enumerate(('The student named below has been',
                                'dismissed for neglecting club duties',
                                'and may not join any school club',
                                'for one year.')):
        page.pen(text, 221, 148+row*18, 199, 9, ink, align=0, spacing=4.3)


def party(page):
    # Clear only the lettering between the sprigs of holly.
    lift(page, (221, 72, 424, 85))
    lift(page, (216, 85, 428, 109))
    lift(page, (221, 109, 425, 203))
    lift(page, (231, 203, 424, 258), 207)
    lift(page, (311, 267, 344, 286), 190)
    lift(page, (229, 309, 419, 324), 209)
    ink, bold = (48, 40, 42), (26, 20, 21)
    page.pen('MOEGINO HIGH', 223, 76, 194, 9, ink, spacing=7.5)
    page.pen('Christmas Party', 218, 94, 204, 17, bold, weight=.15, tilt=.08, contrast=.15)
    for row, text in enumerate(('Join us for our annual', 'gift exchange and more!',
                                'Please dress for the party.', "We'll check outfits at the door.")):
        page.pen(text, 223, 133+row*16, 195, 9, ink, spacing=4.3)
    page.pen('Dec. 24   5-7 PM', 226, 211, 190, 12, bold, weight=.135)
    # Keep the small printed room name after the hotel. Its first
    # character is too soft to identify reliably at this resolution.
    page.pen('Moegino Grand Hotel', 221, 232, 162, 10, bold, weight=.13)
    for y in range(232, 245):
        pos = 640*y+388
        page.buf[pos:pos+34] = page.original[pos:pos+34]
    page.pen('Free admission', 226, 251, 190, 10, ink)
    page.pen('Christmas Party Committee', 231, 311, 183, 9, ink)


def drama(page):
    # Keep the rule framing the letter and the school stage behind it.
    lift(page, (149, 49, 328, 70))
    lift(page, (314, 73, 465, 93))
    lift(page, (165, 111, 461, 372), 231)
    ink, bold = (59, 59, 64), (22, 23, 30)
    page.pen('Moegino High Drama Club', 152, 54, 172, 10, bold, align=0)
    page.pen('Drama Competition Office', 210, 78, 249, 11, ink, align=1)
    page.pen('National High School', 175, 117, 280, 16, bold, weight=.15)
    page.pen('Drama Competition', 175, 141, 280, 17, bold, weight=.15)
    for row, text in enumerate(('Congratulations! Your school has', 'qualified for the national finals.',
                                'We know how busy you are and', 'hope you can join us.')):
        page.pen(text, 187, 194+row*23, 258, 11, ink, align=0, spacing=4.1)
    page.pen('December 29', 178, 311, 275, 14, bold, weight=.14)
    page.pen('National Theater, Hall A', 178, 341, 275, 13, ink)


def translate(page, sector):
    if sector in HILLTOP:
        hilltop(page)
    elif sector in STATION:
        station(page)
    elif sector in SOURCES and 33483 <= sector <= 34603:
        zoo(page, sector in RAIN, sector in UMBRELLA)
    else:
        pages = {46759: dismissal, 46822: roster, 46887: party, 61146: drama, 71916: legend}
        pages[sector](page)
