"""Small mixed-case font for lettering indexed game textures at build time."""
import menu

# Seven rows including the baseline and up to two more for descenders.
FONT = menu.FONT | {
    'a': (0,0,14,1,15,17,15),     'b': (16,16,30,17,17,17,30),
    'c': (0,0,15,16,16,16,15),    'd': (1,1,15,17,17,17,15),
    'e': (0,0,14,17,31,16,15),    'f': (6,9,8,30,8,8,8),
    'g': (0,0,15,17,17,17,15,1,14),
    'h': (16,16,30,17,17,17,17),  'i': (4,0,4,4,4,4,4),
    'j': (2,0,6,2,2,2,2,2,12),    'k': (16,16,17,18,28,18,17),
    'l': (8,8,8,8,8,8,4),         'm': (0,0,26,21,21,21,21),
    'n': (0,0,30,17,17,17,17),    'o': (0,0,14,17,17,17,14),
    'p': (0,0,30,17,17,17,30,16,16),
    'q': (0,0,15,17,17,17,15,1,1),
    'r': (0,0,22,25,16,16,16),    's': (0,0,15,16,14,1,30),
    't': (0,8,30,8,8,9,6),        'u': (0,0,17,17,17,17,15),
    'v': (0,0,17,17,17,10,4),     'w': (0,0,17,17,21,21,10),
    'x': (0,0,17,10,4,10,17),     'y': (0,0,17,17,17,17,15,1,14),
    'z': (0,0,31,2,4,8,31),
    '0': (14,17,19,21,25,17,14),  '1': (4,12,4,4,4,4,14),
    '2': (14,17,1,2,4,8,31),      '3': (30,1,1,14,1,1,30),
    '4': (2,6,10,18,31,2,2),      '5': (31,16,16,30,1,1,30),
    '6': (6,8,16,30,17,17,14),    '7': (31,1,2,4,8,8,8),
    '8': (14,17,17,14,17,17,14),  '9': (14,17,17,15,1,2,12),
    '.': (0,0,0,0,0,0,4),         ',': (0,0,0,0,0,0,4,8),
    "'": (4,4,0,0,0,0,0),         '-': (0,0,0,31,0,0,0),
    ':': (0,0,4,0,0,0,4),         '?': (14,17,1,2,4,0,4),
    '+': (0,4,4,31,4,4,0),        '%': (17,2,4,4,4,8,17),
    '(': (2,4,8,8,8,4,2),         ')': (8,4,2,2,2,4,8),
    '○': (14,17,17,17,17,17,14),  '×': (0,17,10,4,10,17,0),
    '"': (10,10,10,0,0,0,0),      '*': (0,4,21,14,21,4,0),
    '#': (10,10,31,10,31,10,10),  '~': (0,0,8,21,2,0,0),
    '=': (0,0,31,0,31,0,0),       '$': (4,15,20,14,5,30,4),
}


def width(char):
    if char == ' ':
        return 3
    rows = FONT[char]
    return max(r.bit_length() for r in rows) - min((r & -r).bit_length()-1 for r in rows if r)


def measure(text, scale):
    return (sum(width(c)+1 for c in text)-1)*scale


def pixels(text, scale=2, sy=None):
    """Yield coordinates with the first cap at y=0, baseline at 7*sy-1."""
    sy = sy or scale
    cursor = 0
    for char in text:
        rows = FONT[char]
        left = max(r.bit_length() for r in rows)-1
        for j, row in enumerate(rows):
            for i in range(left+1):
                if row & (1 << (left-i)):
                    for x in range(cursor+i*scale, cursor+(i+1)*scale):
                        for y in range(j*sy, (j+1)*sy):
                            yield x, y
        cursor += (width(char)+1)*scale


def draw(buf, stride, x, y, w, text, ink, edge, scale=2, sy=None, stroke=1):
    size = measure(text, scale)
    if size + stroke*2 > w:
        raise ValueError(f"Caption needs {size + stroke*2}/{w} pixels: {text}")
    start = x+(w-size)//2
    pts = [(a+start, b+y) for a, b in pixels(text, scale, sy)]
    if not pts or any(a < stroke or a+stroke >= stride or b < stroke or
                      (b+stroke)*stride+a+stroke >= len(buf) for a, b in pts):
        raise ValueError(f"Caption outside texture: {text}")
    if edge is not None:
        for a, b in pts:
            for dy in range(-stroke, stroke+1):
                offset = (b+dy)*stride+a
                r = stroke if stroke == 1 or abs(dy) < stroke else stroke-1
                buf[offset-r:offset+r+1] = bytes([edge])*(r*2+1)
    for a, b in pts:
        buf[b*stride+a] = ink
