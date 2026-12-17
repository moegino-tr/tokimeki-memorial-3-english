"""English lettering for the game's half-width font, including the dialogue box.

Two 32 by 26 pixel tiles share a 416-byte block. Each byte holds the two
left-hand pixels in the low nibble, then the two right-hand pixels. A dot
has four possible values: clear, shadow, half ink and full ink.
"""
import hashlib
from collections import Counter

import cardtype

START = 0x5480f0
BLOCK = 416
SIZE = BLOCK * 47
DIGEST = '68cbab953e8c6a1d22e49cd1f27ae46b30d75143d270cc79399de31d64713633'
# Retain the yen sign, accent, braces, vertical bar and overline.
CHARS = ''.join(chr(i) for i in range(33, 123) if i not in (92, 96))

# The signs use the same basic shapes. Give small text its own lowercase,
# distinguish zero from O and leave clearance below the preceding line.
PEN = {
    '"': '0,0 0,3 / 4,0 4,3',
    '#': '3,0 1,14 / 8,0 6,14 / 0,4 10,4 / 0,10 10,10',
    '$': '8,3 q6,1 4,1 q0,1 0,4 q0,6 4,7 q8,8 8,10 q8,13 4,13 q2,13 0,11 / 4,-1 4,15',
    '%': '2,0 q0,0 0,2.5 q0,5 2,5 q4,5 4,2.5 q4,0 2,0 / 10,0 0,14 / 8,9 q6,9 6,11.5 q6,14 8,14 q10,14 10,11.5 q10,9 8,9',
    '&': '11,7 q8,14 4,14 q0,14 0,11 q0,9 5,6 q9,4 8,2 q8,0 5,0 q2,0 2,3 q2,6 12,14',
    "'": '1.5,0 1.5,1.5 0,3.5',
    '(': '5,-1 q0,3 0,8 q0,13 5,17',
    ')': '0,-1 q5,3 5,8 q5,13 0,17',
    '*': '4,0 4,8 / 0,2 8,6 / 0,6 8,2',
    '+': '4,2 4,12 / 0,7 8,7',
    ',': '1.5,13 1.5,14 0,16.5',
    '0': '4,0 q0,0 0,7 q0,14 4,14 q8,14 8,7 q8,0 4,0 / 4,6.5 4,7.5',
    ';': '1.5,5 1.5,6 / 1.5,13 0,16',
    '<': '8,2 0,7 8,12',
    '=': '0,5 8,5 / 0,10 8,10',
    '>': '0,2 8,7 0,12',
    '@': '9,13 q7,15 4,14 q0,14 0,8 q0,0 6,0 q11,0 11,6 q11,11 8.5,11 q7,11 7,9 7,4 5,4 q3,4 3,8 q3,11 5,11 q7,11 7,8',
    'A': '0,14 4,0 6,0 10,14 / 2,9 8,9',
    'M': '0,14 0,0 5,9 10,0 10,14',
    'W': '0,0 1.5,14 5,5 8.5,14 10,0',
    '[': '4,-1 0,-1 0,16 4,16',
    ']': '0,-1 4,-1 4,16 0,16',
    '^': '0,4 4,0 8,4',
    '_': '0,17 9,17',
    'a': '0,5 q2,4 4,4 q8,4 8,8 8,14 / 8,8 5,8 q0,8 0,11 q0,14 3,14 q7,14 8,11',
    'e': '0,8.5 8,8.5 q8,4 4,4 q0,4 0,9 q0,14 4,14 q6,14 8,13',
    'f': '6,0 q2,-1 2,3 2,14 / 0,5 6,5',
    'g': '8,4 8,14 q8,18 4,18 q2,18 0,17 / 8,8 q8,4 4,4 q0,4 0,9 q0,13 4,13 q8,13 8,9',
    'h': '0,0 0,14 / 0,8 q1,4 5,4 q8,4 8,8 8,14',
    'i': '0,4 2.75,4 2.75,14 / 0,14 5.5,14 / 2.75,-0.6 2.75,0',
    'j': '0,4 4,4 4,15 q4,19 0,19 / 4,-0.5 4,0.3',
    'k': '0,0 0,14 / 8,4 0,10 / 3.75,7.5 8,14',
    'l': '0,0 2,0 2,10 q2,14 6,14',
    'n': '0,4 0,14 / 0,8 q1,4 5,4 q8,4 8,8 8,14',
    'r': '0,4 0,14 / 0,10 q0,3 6,4',
    'u': '0,4 0,10 q0,14 4,14 q7,14 8,10 / 8,4 8,14',
    'w': '0,4 1.7,14 5,7 8.3,14 10,4',
}


def glyph(char):
    """Draw in sixths of a pixel. Keep the original 11.5 pixel advance."""
    width, strokes = cardtype.letter(char, PEN.get(char))
    if char == '@':
        tip, span = (4, 4), 9.5
    elif char in 'Ww%':
        tip, span = (5, 4), 8.75
    elif char in 'Mm&A':
        tip, span = (6, 5), 8.75 if char == 'M' else 8.35
    else:
        tip, span = (7, 5), 7.7
    sx = min(span / max(width, .5), 1.15 if char in 'Ij' else 1)
    left = 7 - .5 * sx * width
    nib = cardtype.nib(*tip)
    ink = set()
    for stroke in strokes:
        line = [(round(6 * (left + x * sx)), round(6 * (19 + (min(18, y) - 14) * (13 / 14))))
                for x, y in stroke]
        for (x, y), (a, b) in zip(line, line[1:]):
            steps = max(abs(a - x), abs(b - y), 1)
            for i in range(steps + 1):
                cx = x + ((a - x) * i + steps // 2) // steps
                cy = y + ((b - y) * i + steps // 2) // steps
                ink.update((cx + u, cy + v) for u, v in nib)

    coverage = Counter((x // 6, y // 6) for x, y in ink)
    pixels = {}
    for (x, y), dots in coverage.items():
        if dots >= 9:
            pixels[x, y] = 3 if dots >= 18 else 2
            # One pixel of dark edging keeps the white letters readable
            # over the translucent boxes and the moving background.
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    pixels.setdefault((x + u, y + v), 1)
    if not pixels or any(not (0 <= x < 14 and 0 <= y < 25) for x, y in pixels):
        raise ValueError(f"Letter out of bounds: {char!r}")
    return pixels


def pack(source):
    if len(source) != SIZE:
        raise ValueError("Truncated half-width font")
    data = bytearray(source)
    for char in CHARS:
        pair, page = divmod(ord(char) - 33, 2)
        start = pair * BLOCK
        mask = 0xff ^ (0x33 << (2 * page))
        for pos in range(start, start + BLOCK):
            data[pos] &= mask
        for (x, y), color in glyph(char).items():
            pos = start + y * 16 + x // 2
            data[pos] |= color << ((x % 2) * 4 + page * 2)
    return bytes(data)


def replacements(iso, elf):
    offset = elf + START - 0x1d7f00
    iso.seek(offset)
    source = iso.read(SIZE)
    if hashlib.sha256(source).hexdigest() != DIGEST:
        raise ValueError("Unexpected half-width font")
    return {offset: pack(source)}


# When drawing two consecutive dots, move the pen 5/8 of the usual
# half-width step. The original count check at 2feb10 exits *before*
# this code on the final character. Only look at the byte the loop
# would read next. No changes to buffers, message timing or line breaks.
# This lives between two tables in the calendar artwork (schoolhall).
SPACING = 0x39cb70
ADVANCE = (
    0x92080000, 0x92090001,  # lbu t0,0(s0) / lbu t1,1(s0)
    0x3908002e, 0x3929002e,  # xori t0,t0,'.' / xori t1,t1,'.'
    0x01094025, 0x15000003,  # or t0,t0,t1 / bnez t0,normal
    0x3c083f20, 0x44881000,  # lui t0,0x3f20 / mtc1 t0,f2
    0x46020842,              # mul.s f1,f1,f2
    0x080bfac8, 0x26100001,  # normal: j 0x2feb20 / addiu s0,s0,1
)
