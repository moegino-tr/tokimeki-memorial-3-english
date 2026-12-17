"""English cover lines in all twelve issues of Moegino Watcher.

Keep the existing mastheads, art, clickable areas and dates. Each
rectangle uses the colors available on the original page. Coordinates
are in the 576 x 320 visible area, including the masthead. The game adds
its own season/issue badge over the top left 118 x 68 pixels.
"""

ISSUES = (14571, 14603, 14636, 14671, 14709, 14737, 14769, 14802,
          14837, 14869, 14906, 14939)

WHITE, BLACK = 'ffffff', '110d20'
BLUE, NAVY, CYAN = '1355ae', '102254', '00cfea'
LEMON, GOLD, CREAM = 'fff16b', 'ffbf28', 'fff6c2'
RED, PINK, MAGENTA = 'd52130', 'ff628f', 'a10661'
GREEN, LIME, TEAL = '087035', 'adf044', '009098'
VIOLET, LILAC = '592197', 'd1cafa'


def penguins(p, top, line):
    p.panel((224, top+2, 558, top+60), NAVY,
            ('ANTARCTIC ANTICS', 4, WHITE, BLUE), (line, 2, CYAN), gap=5)


def market(p, x, day):
    p.panel((x+3, 41, x+222, 92), CREAM, ('FLEA MARKET', 3, MAGENTA),
            (f'Moegino Shrine  {day}', 2, '753800'))
    paper = p.sample(x+3, 96)
    p.panel((x+18, 92, x+201, 144), paper, ('Bag a bargain!', 2, VIOLET),
            ('Canceled if it rains', 2, RED))
    p.fill((x+79, 144, x+129, 157), paper)


def spring02(p):
    p.fill((0, 41, 207, 69), CREAM)
    p.panel((0, 69, 207, 149), CREAM, ('OUR SPRING PICK', 2, RED),
            ('Hilltop Park', 3, MAGENTA), ('Cherry blossoms', 2, MAGENTA))
    p.panel((0, 149, 71, 222), CREAM, ('IN', 2, RED), ('BLOOM', 2, MAGENTA))
    p.fill((71, 214, 190, 222), CREAM)
    p.fill((190, 149, 208, 222), CREAM)
    p.panel((0, 222, 207, 320), CREAM, ('MID-MARCH', 2, RED), ('TO LATE APRIL', 2, RED),
            ('Hello, spring!', 3, VIOLET))
    market(p, 208, '4/28')
    p.panel((275, 195, 364, 241), 'daffd0', ('Nozaki', 2, GREEN), ('Ranch', 2, GREEN))
    p.panel((433, 42, 533, 100), 'c1f2ff', ('CLAM', 2, BLUE), ('DIGGING', 2, BLUE))
    p.panel((533, 42, 575, 254), WHITE, *((c, 2, BLUE) for c in 'BEACH'), gap=18)
    p.panel((434, 170, 532, 254), WHITE, ('Bring a', 2, RED), ('bucket!', 2, RED),
            ('Hikarigahama', 1, BLUE))
    penguins(p, 257, 'NOW PLAYING!')


def summer02(p):
    p.panel((149, 43, 206, 233), '750a90', *((c, 2, WHITE) for c in 'MOEGINO'), gap=10)
    p.panel((4, 201, 56, 317), '650095', ('AUG', 2, WHITE), ('25', 3, WHITE))
    p.panel((143, 231, 208, 320), '420576', ('FIRE-', 2, LEMON), ('WORKS', 2, WHITE))
    penguins(p, 42, 'NUMBER ONE AT THE BOX OFFICE!')
    p.panel((219, 108, 422, 193), VIOLET, ('MOEGINO', 2, LEMON),
            ('SHRINE FAIR', 3, WHITE, NAVY), ('JULY 28', 2, WHITE))
    p.panel((211, 202, 429, 246), WHITE, ('Moegino Hall', 2, TEAL),
            ('HEARTFELT POP', 2, TEAL))
    p.panel((273, 246, 365, 287), WHITE, ('Shikisai', 2, RED))
    p.panel((434, 106, 575, 179), 'c2f4ff', ('THE BEACH', 2, BLUE),
            ('July 1 - Aug 31', 2, NAVY))
    p.panel((434, 178, 515, 258), 'c2f4ff', ('Soft', 2, VIOLET), ('sand', 2, VIOLET))
    p.panel((497, 258, 575, 319), 'c2f4ff', ('Rocky', 2, VIOLET), ('shore', 2, VIOLET))


def autumn02(p):
    p.fill((0, 41, 114, 69), '99530b')
    p.panel((0, 69, 114, 126), '99530b', ('DAWN OF THE', 2, CREAM),
            ('RENAISSANCE', 2, CREAM), ('9/1 - 11/30', 2, WHITE))
    p.panel((45, 126, 208, 179), '754417', ('CITY ART', 2, WHITE), ('MUSEUM', 2, WHITE))
    p.panel((68, 202, 208, 255), WHITE, ('TEATRO MIO', 2, 'f47015'),
            ('Opening show', 2, 'f47015'))
    p.panel((0, 257, 208, 320), 'efeff8', ('The Demoted Seven', 2, BLUE),
            ('One actor. Seven men.', 2, NAVY))
    p.panel((267, 43, 351, 177), WHITE, ('Fall', 2, RED), ('colors', 2, RED),
            ('are', 2, RED), ('here!', 2, RED))
    market(p, 352, '10/27')
    p.panel((353, 193, 509, 254), LEMON, ('AIR HOCKEY', 2, RED),
            ('Free for couples!', 2, BLACK))
    p.panel((508, 193, 575, 212), WHITE, ('ARCADE', 2, RED))
    penguins(p, 257, 'LAST CHANCE! THROUGH NOV. 30')


def winter02(p):
    p.fill((0, 41, 207, 69), 'e8f5ff')
    p.panel((0, 69, 207, 155), 'e8f5ff', ('DECEMBER OPENING', 2, BLUE),
            ('Aqua Paradise', 3, NAVY), ('Moegino Aquarium', 2, BLUE))
    p.panel((3, 220, 204, 249), RED, ('DON\'T MISS THIS!', 2, WHITE))
    p.panel((125, 249, 206, 319), '8adcff', ('Marine', 2, NAVY), ('Panorama', 2, NAVY))
    p.panel((210, 62, 362, 103), 'cbeaff', ('Shirayuki', 2, VIOLET), ('Ski Area', 2, VIOLET))
    p.panel((209, 103, 430, 127), 'cbeaff', ('Through Feb. 2003', 2, BLUE))
    p.panel((275, 127, 431, 166), 'cbeaff', ('Shin-Moegino', 2, VIOLET), ('Ice Rink', 2, VIOLET))
    p.panel((220, 171, 417, 245), NAVY, ('WAI WAI WORLD', 2, PINK),
            ('Lumine Fantasy', 3, WHITE, BLUE), ('12/1 - 1/31', 2, LEMON), gap=2)
    p.panel((438, 49, 568, 91), '681204', ('CLASSICS', 2, WHITE), ('KNM Symphony', 2, WHITE))
    p.panel((438, 145, 530, 246), '681204', ('Beethoven', 2, WHITE),
            ('No. 6', 2, WHITE), ('Moegino', 2, CREAM), ('Hall', 2, CREAM))
    p.fill((504, 220, 565, 245), '681204')
    p.panel((222, 258, 405, 319), BLACK, ('VALLEY OF', 2, CREAM),
            ('THE KINGS', 3, WHITE))
    p.panel((497, 258, 560, 285), BLACK, ('NOW ON', 2, WHITE))


def dogs(p, x, y, h):
    p.panel((x+2, y+2, x+142, y+25), 'b9fdc4', ('Mikinohara Zoo', 2, GREEN))
    p.panel((x+8, y+h-23, x+136, y+h-2), WHITE, ('Dog & Cat Land', 2, RED))


def mini_market(p, x, y, h, day):
    p.panel((x+6, y+3, x+216, y+h-3), 'c6dc82',
            ('FLEA MARKET', 2, MAGENTA), (f'Moegino Shrine  {day}', 2, BLACK))


def comics(p, x, date):
    p.panel((x+1, 257, x+223, 319), WHITE, ('FAN COMIC FAIR', 2, BLACK),
            (date, 2, RED), ('World Exhibition Center', 2, BLACK), gap=3)


def rink(p, x, y):
    p.panel((x+65, y, x+223, y+36), 'cbeaff', ('Shin-Moegino', 2, VIOLET),
            ('Ice Rink', 2, VIOLET), gap=2)


def ski(p, x, y):
    p.panel((x+2, y, x+158, y+37), 'cbeaff', ('Shirayuki', 2, VIOLET),
            ('Ski Area', 2, VIOLET))


def arts(p, x, y, date):
    p.panel((x, y, x+144, y+72), '5b2352',
            ('METAL ARTS', 2, WHITE, BLACK), ('TOURNAMENT', 2, LEMON),
            (date, 2, WHITE))


def sports(p, x, y, date):
    p.panel((x, y, x+144, y+44), NAVY, ('Rainbow Dome', 2, CYAN),
            ('BASEBALL', 2, WHITE))
    p.panel((x+75, y+44, x+144, y+72), NAVY, (date, 2, WHITE))


def soccer(p, x, y, cup, date):
    p.panel((x, y, x+144, y+44), NAVY,
            (('KONAMI CUP' if cup else 'KONAMI LEAGUE'), 2, WHITE),
            ('SOCCER', 2, CYAN))
    p.panel((x+39, y+44, x+144, y+72), NAVY, (date, 2, WHITE))


def spring03(p):
    p.fill((0, 41, 119, 72), 'ffe5f4')
    p.panel((119, 42, 207, 72), 'ffe5f4', ('OPEN!', 2, MAGENTA))
    p.panel((3, 110, 203, 135), MAGENTA, ('Opening Sale!', 2, WHITE))
    p.panel((97, 151, 206, 166), 'ffdeef', ('New arrivals', 1, MAGENTA))
    p.panel((96, 166, 207, 196), 'ffdeef', ('Restaurants', 2, NAVY), ('Bring the family!', 1, BLACK))
    p.panel((97, 207, 205, 221), 'ffdeef', ('For someone special', 1, BLACK))
    p.panel((0, 225, 207, 319), 'ffc8b0', ('CHERRY BLOSSOMS', 2, RED),
            ('Hilltop Park', 3, MAGENTA), ('Mid-March to late April', 2, MAGENTA))
    p.panel((209, 42, 351, 161), 'ffe9ae', ('Wai Wai World', 2, VIOLET),
            ('Fancy', 3, MAGENTA, WHITE), ('Chime', 3, MAGENTA, WHITE),
            ('First Sundays', 2, NAVY))
    p.fill((208, 161, 352, 240), NAVY)
    p.paper((208, 208, 283, 236), (208, 208, 75, 28))
    sports(p, 208, 164, '3/1+')
    dogs(p, 208, 240, 80)
    p.panel((353, 42, 576, 128), 'b3deee', ('MOEGINO HALL', 2, NAVY),
            ('Soap Bubbles', 3, GREEN), ('Mar 1 - May 31', 2, NAVY))
    p.panel((357, 134, 425, 185), 'e17310', ('LIVE', 2, WHITE), ('COMEDY', 2, WHITE))
    p.panel((427, 130, 575, 190), WHITE, ('TEATRO MIO', 2, 'e17310'),
            ('Yuko and Yukari', 2, 'e17310'))
    mini_market(p, 352, 191, 65, '4/27')
    p.panel((369, 258, 558, 299), '4b270b', ('GIRLHOOD', 3, WHITE))


def summer03(p):
    p.fill((112, 41, 120, 92), 'cfffff')
    p.panel((120, 41, 207, 92), 'cfffff', ('BEACH', 2, NAVY),
            ('7/5 - 8/31', 2, BLUE))
    p.panel((86, 92, 207, 123), 'cfffff', ('Hikarigahama', 2, BLUE))
    p.panel((1, 130, 95, 165), 'd4f8ff', ('AQUARIUM', 2, BLUE))
    p.panel((2, 161, 159, 189), WHITE, ('Sea Lion Show', 2, RED))
    p.panel((0, 218, 133, 254), BLUE, ('MARINE J', 3, WHITE))
    p.panel((134, 193, 207, 254), 'd4f8ff', ('Sails', 2, RED), ('July 1', 2, RED))
    p.panel((1, 257, 119, 318), TEAL, ('Ocean Blue', 2, WHITE),
            ('Indoor Pool', 2, WHITE))
    p.panel((209, 42, 351, 102), PINK, ('BIG SALE', 2, NAVY),
            ('Moegino Square', 2, WHITE), ('Aug 1 - 31', 2, NAVY), gap=2)
    p.panel((475, 43, 556, 68), '720515', ('NOW ON', 2, WHITE))
    p.panel((242, 107, 395, 134), TEAL, ('Fireworks  8/31', 2, LEMON))
    p.panel((210, 137, 431, 165), BLUE, ('Shrine fair  7/27', 2, LEMON))
    p.panel((226, 172, 417, 264), 'efbbdf', ('Wai Wai World', 2, BLUE),
            ('Fairy-Tale World', 2, MAGENTA), ('Through May 31', 2, NAVY),
            ('Ghost House', 2, MAGENTA), ('Opens June 1', 2, NAVY), gap=2)
    p.panel((235, 274, 407, 314), NAVY, ('Lumine Fantasy', 2, WHITE),
            ('July 5 - Aug 31', 2, LEMON))
    p.panel((433, 107, 575, 174), 'f9a45c', ('IN CONCERT', 2, RED),
            ('Select Squad', 2, BLACK), ('6/1 - 8/31', 2, BLACK))
    soccer(p, 432, 176, False, '6/1 - 7/27')
    sports(p, 432, 248, '8/2+')


def autumn03(p):
    p.panel((1, 69, 122, 130), 'a5d3b8', ('TRICK ART', 2, NAVY), ('9/6 - 11/30', 2, VIOLET))
    p.panel((46, 129, 207, 181), 'a5d3b8', ('CITY ART', 2, NAVY), ('MUSEUM', 2, NAVY))
    p.panel((1, 202, 207, 263), '161351', ('Moegino Square', 2, LEMON),
            ('Gems of the World', 2, WHITE), ('9/1 - 11/30', 2, PINK), gap=3)
    p.panel((7, 271, 200, 312), MAGENTA, ('Fall foliage', 2, WHITE),
            ('Sept - Nov', 2, LEMON))
    p.panel((213, 45, 321, 98), RED, ('GAME', 3, WHITE), ('EXPO', 3, WHITE))
    p.panel((213, 99, 429, 126), 'ffe2cc', ('Sept 6 and 7', 2, RED))
    p.panel((219, 134, 367, 184), LEMON, ('AIR HOCKEY', 2, RED),
            ('Free for couples!', 2, BLACK))
    p.panel((366, 134, 426, 153), WHITE, ('ARCADE', 1, RED))
    mini_market(p, 208, 191, 65, '10/26')
    p.panel((209, 257, 351, 319), WHITE, ('TEATRO MIO', 1, 'e17310'),
            ('Little Women', 2, GREEN), ('9/1 - 11/30', 2, GREEN))
    p.panel((368, 258, 558, 282), '770000', ('HELD OVER!', 2, WHITE))
    sports(p, 432, 40, '10/26')
    arts(p, 432, 112, '11/1 - 12/28')
    dogs(p, 432, 183, 72)


def winter03(p):
    p.fill((1, 41, 207, 69), 'd5f5ca')
    p.panel((1, 69, 207, 110), 'd5f5ca', ('DECEMBER OPENING', 2, GREEN),
            ('Botanical Gardens', 2, GREEN))
    p.panel((97, 110, 205, 180), WHITE, ('Tropical', 2, GREEN),
            ('greenhouse', 2, GREEN))
    p.panel((1, 179, 107, 255), 'd5f5ca', ('Step into', 2, GREEN),
            ('the jungle!', 2, GREEN))
    p.panel((0, 257, 126, 318), TEAL, ('Ocean Blue', 2, WHITE),
            ('Waterslide', 2, WHITE))
    p.panel((209, 42, 351, 102), PINK, ('WINTER SALE', 2, NAVY),
            ('Moegino Square', 2, WHITE), ('Feb 1 - 28', 2, NAVY), gap=2)
    p.panel((375, 46, 551, 80), LILAC, ('Heartache...', 3, NAVY))
    p.panel((218, 111, 421, 170), NAVY, ('Lumine Fantasy', 3, WHITE, BLUE),
            ('12/1/03 - 1/31/04', 2, LEMON))
    rink(p, 208, 177)
    ski(p, 208, 218)
    comics(p, 208, 'Dec 27 - 28')
    p.panel((438, 107, 568, 174), '621609', ('KNM Symphony', 2, WHITE),
            ('Winter', 2, CREAM), ('Concert', 2, CREAM))
    arts(p, 432, 176, 'Until 12/28')
    soccer(p, 432, 248, True, '1/3 - 2/29')


def spring04(p):
    p.fill((111, 42, 120, 87), 'd7f292')
    p.panel((120, 42, 208, 87), 'd7f292', ('The sea?', 2, BLUE))
    p.panel((40, 85, 208, 108), 'd7f292', ('Dig for clams!', 2, NAVY))
    p.panel((93, 114, 208, 154), 'd7f292', ('The hills?', 2, GREEN))
    p.panel((0, 153, 208, 175), 'd7f292', ('Ride at Nozaki Ranch!', 2, GREEN))
    p.panel((6, 189, 78, 244), LEMON, ('GAME', 2, RED), ('EXPO', 2, RED))
    p.panel((80, 223, 200, 242), LEMON, ('March 6 - 7', 2, RED))
    p.panel((0, 247, 208, 265), WHITE, ('World Exhibition Center', 2, RED))
    p.panel((5, 269, 204, 315), 'f54965', ('FUTURE CITY EXPO', 2, WHITE),
            ('May 1 - 31', 2, CREAM))
    p.panel((210, 41, 431, 104), WHITE, ('Shake hands with the', 2, NAVY),
            ('Heartbreak Rangers', 3, RED))
    p.panel((210, 103, 431, 127), NAVY, ('Wai Wai World - 1st Sun.', 2, WHITE))
    mini_market(p, 208, 127, 65, '4/25')
    p.panel((209, 222, 431, 256), BLACK, ('Tickets on sale! 3/6 - 5/30', 2, WHITE))
    p.panel((224, 260, 416, 317), NAVY, ('LOVE ON FOUR FRONTS', 2, WHITE),
            ('Four sisters. One jerk.', 2, PINK))
    p.fill((432, 40, 576, 120), NAVY)
    p.paper((433, 84, 507, 116), (433, 84, 74, 32))
    sports(p, 432, 42, '3/1+')
    p.panel((432, 120, 576, 192), WHITE, ('TEATRO MIO', 2, 'e17310'),
            ('The Tightsmen', 2, BLACK))
    p.panel((432, 193, 576, 246), 'ffdeeb', ('Park blossoms', 2, MAGENTA),
            ('Mar - Apr', 2, RED))
    dogs(p, 432, 248, 72)


def summer04(p):
    p.panel((10, 135, 197, 186), NAVY, ('Lumine Fantasy', 2, WHITE, BLUE),
            ('July 1 - Aug 31', 2, LEMON))
    p.panel((0, 192, 208, 224), 'b8e4ec', ('Sea Lion Show', 2, BLUE))
    p.panel((0, 224, 208, 256), WHITE, ('Beach opens July 1', 2, RED))
    p.panel((0, 256, 126, 320), TEAL, ('Ocean Blue', 2, WHITE),
            ('Bodyboarding', 2, WHITE))
    p.panel((224, 77, 416, 102), BLACK, ("I'm the Boss!", 3, WHITE))
    p.panel((333, 42, 416, 77), BLACK, ('Now on!', 2, PINK))
    p.panel((208, 104, 352, 176), 'c4eafa', ('Konami Koiwa', 2, NAVY),
            ('Summer Tour', 2, BLUE), ('6/1 - 8/29', 2, NAVY))
    soccer(p, 208, 176, False, '6/1 - 7/31')
    sports(p, 208, 248, '8/1+')
    p.panel((433, 41, 576, 104), PINK, ('Moegino Square', 2, NAVY),
            ('SUMMER SALE', 2, WHITE), ('8/1 - 8/31', 2, NAVY), gap=2)
    p.panel((354, 109, 497, 196), NAVY, ('Moegino Shrine', 2, LEMON),
            ('PARADE', 3, WHITE), ('July 25', 2, WHITE))
    p.fill((497, 109, 535, 136), NAVY)
    p.panel((353, 201, 496, 256), BLUE, ('Fireworks 8/29', 2, WHITE),
            ('Hilltop Park', 2, LEMON))
    comics(p, 352, 'Aug 7 - 8')


def dance(p, x):
    p.panel((x+16, 82, x+161, 102), BLACK, ('Dancing Paranoia', 2, WHITE))
    p.panel((x+165, 68, x+208, 101), NAVY, ('NOW', 2, WHITE), ('ON', 2, WHITE), gap=2)


def autumn04(p):
    p.fill((0, 41, 121, 69), '8c5910')
    p.panel((0, 69, 121, 127), '8c5910', ('TRADITIONAL', 2, CREAM),
            ('CRAFTS', 2, WHITE), ('9/1 - 11/30', 2, WHITE))
    p.panel((47, 128, 208, 181), '704605', ('CITY ART', 2, WHITE), ('MUSEUM', 2, WHITE))
    p.panel((0, 200, 165, 256), '48340a', ('Moegino Square', 2, CREAM),
            ('Ancient Mysteries', 2, WHITE))
    p.panel((8, 296, 201, 320), WHITE, ('Moegino Hall  9/1 - 11/28', 2, RED))
    dance(p, 208)
    p.panel((211, 108, 319, 164), NAVY, ('GAME EXPO', 2, WHITE),
            ('FALL 2004', 2, LEMON))
    p.panel((208, 164, 432, 192), 'ffbda7', ('World Expo Center  9/4 - 5', 2, NAVY))
    mini_market(p, 208, 190, 52, '10/24')
    p.panel((254, 244, 385, 277), 'ffcca1', ('Fall foliage', 2, RED))
    p.panel((208, 281, 432, 319), LEMON, ('Air hockey for two!', 2, RED))
    p.panel((432, 40, 576, 104), WHITE, ('TEATRO MIO', 2, 'e17310'),
            ('Alice in Nakedland', 2, BLACK), ('9/1 - 11/30', 2, RED), gap=3)
    dogs(p, 432, 104, 72)
    sports(p, 432, 176, '10/31')
    arts(p, 432, 248, 'From 11/1')


def winter04(p):
    p.fill((9, 49, 198, 69), GREEN)
    p.panel((9, 69, 198, 136), GREEN, ('CHRISTMAS', 3, WHITE, RED),
            ('for two', 2, LEMON), ('Our date planner', 2, WHITE))
    p.panel((118, 132, 198, 189), GREEN, ('See the', 2, WHITE), ('lights', 2, WHITE))
    p.panel((8, 190, 92, 246), GREEN, ('Hit the', 2, WHITE), ('slopes', 2, WHITE))
    p.panel((7, 259, 201, 315), NAVY, ('Lumine Fantasy', 2, WHITE, BLUE),
            ('12/1/04 - 1/31/05', 2, LEMON))
    arts(p, 208, 40, 'Until 12/28')
    soccer(p, 208, 112, True, '1/1 - 2/27')
    p.panel((210, 188, 347, 252), '602313', ('KNM Symphony', 2, WHITE),
            ('Winter Concert', 2, CREAM), ('Moegino Hall', 2, WHITE))
    p.panel((208, 256, 352, 320), PINK, ('Moegino Square', 2, NAVY),
            ('WINTER SALE', 2, WHITE), ('Feb 1 - 28', 2, NAVY), gap=2)
    dance(p, 352)
    ski(p, 352, 140)
    p.panel((353, 178, 575, 203), 'cbeaff', ('Through Feb. 2005', 2, BLUE))
    rink(p, 352, 203)
    comics(p, 352, 'Dec 25 - 26')


def paint(sector, page):
    index = ISSUES.index(sector)
    (spring02, summer02, autumn02, winter02,
     spring03, summer03, autumn03, winter03,
     spring04, summer04, autumn04, winter04)[index](page)
