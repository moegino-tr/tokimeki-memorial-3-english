"""Stroke alphabet for cards, scenery and printed notices."""
from collections import Counter
from functools import lru_cache

# Cap height 14, x-height 10, baseline 14. Each slash lifts the pen.
# A q before a control point bends the stroke toward the next point.
STROKES = {
    'A': '0,14 5,0 10,14 / 2,9 8,9',
    'B': '0,14 0,0 5,0 q9,0 9,3 q9,7 4,7 0,7 / 4,7 q10,7 10,11 q10,14 5,14 0,14',
    'C': '10,2 q8,0 5,0 q0,0 0,7 q0,14 5,14 q8,14 10,12',
    'D': '0,0 0,14 4,14 q10,14 10,7 q10,0 4,0 0,0',
    'E': '9,0 0,0 0,14 9,14 / 0,7 7,7',
    'F': '9,0 0,0 0,14 / 0,7 7,7',
    'G': '10,2 q8,0 5,0 q0,0 0,7 q0,14 6,14 q9,14 10,12 10,8 6,8',
    'H': '0,0 0,14 / 10,0 10,14 / 0,7 10,7',
    'I': '0,0 5,0 / 2.5,0 2.5,14 / 0,14 5,14',
    'J': '3,0 8,0 8,10 q8,14 4,14 q0,14 0,10',
    'K': '0,0 0,14 / 10,0 0,9 / 4,6 10,14',
    'L': '0,0 0,14 9,14',
    'M': '0,14 0,0 6,10 12,0 12,14',
    'N': '0,14 0,0 10,14 10,0',
    'O': '5.5,0 q0,0 0,7 q0,14 5.5,14 q11,14 11,7 q11,0 5.5,0',
    'P': '0,14 0,0 5,0 q9,0 9,4 q9,8 5,8 0,8',
    'Q': '5.5,0 q0,0 0,7 q0,14 5.5,14 q11,14 11,7 q11,0 5.5,0 / 7,10 12,15',
    'R': '0,14 0,0 5,0 q9,0 9,4 q9,8 5,8 0,8 / 5,8 10,14',
    'S': '9,2 q7,0 4,0 q0,0 0,3 q0,6 5,7 q10,8 10,11 q10,14 5,14 q1,14 0,12',
    'T': '0,0 10,0 / 5,0 5,14',
    'U': '0,0 0,9 q0,14 5,14 q10,14 10,9 10,0',
    'V': '0,0 5,14 10,0',
    'W': '0,0 3,14 7,4 11,14 14,0',
    'X': '0,0 10,14 / 0,14 10,0',
    'Y': '0,0 5,7 10,0 / 5,7 5,14',
    'Z': '0,0 10,0 0,14 10,14',
    'a': '8,4 8,14 / 8,8 q8,4 4,4 q0,4 0,9 q0,14 4,14 q8,14 8,10',
    'b': '0,0 0,14 / 0,8 q0,4 4,4 q8,4 8,9 q8,14 4,14 q0,14 0,10',
    'c': '7,5 q6,4 4,4 q0,4 0,9 q0,14 4,14 q6,14 7,13',
    'd': '8,0 8,14 / 8,8 q8,4 4,4 q0,4 0,9 q0,14 4,14 q8,14 8,10',
    'e': '0,9 8,9 q8,4 4,4 q0,4 0,9 q0,14 4,14 q7,14 8,13',
    'f': '6,0 q2,-1 2,4 2,14 / 0,5 6,5',
    'g': '8,4 8,14 q8,19 4,19 q1,19 0,18 / 8,8 q8,4 4,4 q0,4 0,9 q0,14 4,14 q8,14 8,10',
    'h': '0,0 0,14 / 0,9 q0,4 4,4 q8,4 8,8 8,14',
    'i': '0,4 0,14 / 0,0 0,0.4',
    'j': '3,4 3,15 q3,19 0,19 / 3,0 3,0.4',
    'k': '0,0 0,14 / 7,4 0,10 / 3,8 8,14',
    'l': '0,0 0,12 q0,14 1.5,14',
    'm': '0,4 0,14 / 0,8 q0,4 3.5,4 q7,4 7,8 7,14 / 7,8 q7,4 10.5,4 q14,4 14,8 14,14',
    'n': '0,4 0,14 / 0,9 q0,4 4,4 q8,4 8,8 8,14',
    'o': '4,4 q0,4 0,9 q0,14 4,14 q8,14 8,9 q8,4 4,4',
    'p': '0,4 0,19 / 0,8 q0,4 4,4 q8,4 8,9 q8,14 4,14 q0,14 0,10',
    'q': '8,4 8,19 / 8,8 q8,4 4,4 q0,4 0,9 q0,14 4,14 q8,14 8,10',
    'r': '0,4 0,14 / 0,9 q0,4 5,4',
    's': '7,5 q6,4 3.5,4 q0,4 0,6.5 q0,8 3.5,9 q7,10 7,11.5 q7,14 3.5,14 q1,14 0,13',
    't': '2,1 2,11 q2,15 6,14 / 0,4 6,4',
    'u': '0,4 0,10 q0,14 4,14 q8,14 8,9 / 8,4 8,14',
    'v': '0,4 4,14 8,4',
    'w': '0,4 3,14 6,7 9,14 12,4',
    'x': '0,4 8,14 / 0,14 8,4',
    'y': '0,4 4,14 / 8,4 3,17 q2,19 0,19',
    'z': '0,4 8,4 0,14 8,14',
    '0': '4.5,0 q0,0 0,7 q0,14 4.5,14 q9,14 9,7 q9,0 4.5,0',
    '1': '0,3 4,0 4,14 / 0,14 8,14',
    '2': '0,3 q1,0 5,0 q9,0 9,4 q9,7 0,14 10,14',
    '3': '0,2 q2,0 5,0 q9,0 9,3 q9,7 4,7 q10,7 10,11 q10,14 5,14 q1,14 0,12',
    '4': '8,14 8,0 0,10 11,10',
    '5': '9,0 1,0 0,7 q2,5 5,5 q10,5 10,10 q10,14 5,14 q2,14 0,12',
    '6': '9,1 q7,0 5,0 q0,0 0,8 0,10 q0,14 5,14 q9,14 9,10 q9,6 5,6 q0,6 0,10',
    '8': '5,0 q1,0 1,3 q1,7 5,7 q10,7 10,11 q10,14 5,14 q0,14 0,11 q0,7 5,7 q9,7 9,3 q9,0 5,0',
    '&': '11,7 q8,14 4,14 q0,14 0,11 q0,8 5,6 q9,4 8,2 q8,0 5,0 q2,0 2,3 q2,6 12,14',
    ':': '2,5 2,6 / 2,13 2,14',
    '/': '0,15 8,0',
    '7': '0,0 10,0 3,14',
    '9': '0,13 q1,14 4,14 q9,14 9,7 9,4 q9,0 4.5,0 q0,0 0,4 q0,8 4.5,8 q9,8 9,4',
    '!': '0,0 0,9 / 0,13.5 0,14',
    '?': '0,3 q1,0 4,0 q8,0 8,3 q8,5 6,6 q4,7 4,9 / 4,13.5 4,14',
    '.': '0,13.5 0,14',
    ',': '1.5,13 0,16',
    "'": '1,0 0,3',
    '-': '0,9 6,9',
}


@lru_cache(maxsize=None)
def letter(char, path=None):
    if char == ' ':
        return 4, ()
    strokes = []
    width = 0
    control = None
    for token in (path or STROKES[char]).split(' / '):
        points = []
        for part in token.split():
            x, y = map(float, part.lstrip('q').split(','))
            width = max(width, x)
            if part.startswith('q'):
                control = (x, y)
                continue
            if control:
                a, b = points[-1]
                c, d = control
                for t in range(1, 8):
                    u = 8-t
                    points.append(((a*u*u + 2*c*u*t + x*t*t)/64, (b*u*u + 2*d*u*t + y*t*t)/64))
                control = None
            points.append((x, y))
        strokes.append(points)
    return width, strokes


@lru_cache(maxsize=256)
def nib(rx, ry):
    """An elliptical pen tip, in quarter pixels."""
    return tuple((x, y) for y in range(-ry, ry+1) for x in range(-rx, rx+1)
                 if (x*ry)**2 + (y*rx)**2 <= (rx*ry)**2)


def write(text, left, top, width, height, *, weight=0.12, tilt=0, bounce=0,
          contrast=0, spacing=4.6, stretch=1, align=0.5):
    """Map each covered pixel to a 1..16 ink density. Top is the cap line."""
    if not text.strip() or width <= 0 or height <= 0:
        raise ValueError(f"Bad lettering: {text!r}")
    chars = [letter(char) for char in text]
    lengths = [max(w, 0.6) + spacing for w, _ in chars]
    advance = sum(lengths) - spacing
    radius = max(0.62, height * weight / 2)
    edge = radius + abs(tilt) * height * 0.65 + bounce*0.3
    sx = min(height / 14 * stretch, (width - 2*edge)/advance)
    if sx <= 0:
        raise ValueError(f"No room for {text}")
    cursor = left + edge + align*(width - 2*edge - advance*sx)
    # Keep the slight slant and changes of baseline repeatable.
    samples = set()
    for i, ((_, strokes), amount) in enumerate(zip(chars, lengths)):
        dy = bounce * (0, -0.4, 0.5, -0.7, 0, 0.4, 0.2, -0.8, 0.4)[i % 9]
        shear = tilt + dy*0.055
        for stroke in strokes:
            path = [(round(4*(cursor+x*sx + (7-y)*shear*height/14)),
                     round(4*(top+dy+y*height/14))) for x, y in stroke]
            for (x, y), (a, b) in zip(path, path[1:]):
                n = max(abs(a-x), abs(b-y), 1)
                # Vary the width on verticals for a broad pen.
                rx = max(1, round(4*radius*(1 + contrast*abs(y-b)/n)))
                ry = max(1, round(4*radius*(1 - contrast*0.5)))
                tip = nib(rx, ry)
                for k in range(n+1):
                    u, v = x + ((a-x)*k+n//2)//n, y + ((b-y)*k+n//2)//n
                    samples.update((u+dx, v+dy) for dx, dy in tip)
        cursor += amount*sx
    return Counter((x//4, y//4) for x, y in samples)
