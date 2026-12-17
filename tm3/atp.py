"""Tokimeki Memorial 3 ATP streams. See SLPM_650.80 at PS2 address 0x1e93d0."""
import struct

# For the English patch only. A valid nonempty ATP stream must start
# with a literal. These first three bytes would immediately end an
# empty stream, so the extension cannot collide with a disc script.
EXTENDED = b'\x01\0\0\x7e'


def decode(data, limit):
    """Decode one sector-aligned stream, requiring both the end marker and length."""
    if len(data) < 8 or data[:4] != b'ATP\0':
        raise ValueError("Missing ATP header")
    length, = struct.unpack_from('<I', data, 4)
    if length > limit:
        raise ValueError("ATP output exceeds allocation")
    if length and data[8:12] == EXTENDED:
        return decode_extended(data, length)
    pos = 8
    flags = 0
    out = bytearray()

    def byte():
        nonlocal pos
        if pos >= len(data):
            raise ValueError("Truncated ATP stream")
        pos += 1
        return data[pos - 1]

    def bit():
        nonlocal flags
        if flags < 2:
            flags = 0x100 | byte()
        value = flags & 1
        flags >>= 1
        return value

    while True:
        if not bit():
            out.append(byte())
        else:
            if bit():
                size = 2 + 2 * bit() + bit()
                distance = byte() or 256
            else:
                word = (byte() << 8) | byte()
                if not word:
                    break
                distance, count = divmod(word, 16)
                size = count + 2 if count else byte() + 1
            if not 0 < distance <= len(out):
                raise ValueError("Invalid ATP copy distance")
            # Copies can overlap, including distance 1 for a repeated byte.
            for _ in range(size):
                out.append(out[-distance])
        if len(out) > length:
            raise ValueError("ATP exceeds declared length")
    if len(out) != length:
        raise ValueError("ATP ended before declared length")
    return bytes(out)


def decode_extended(data, length):
    """Mirror the small range decoder in runtime.DECODER, with bounds checks."""
    if len(data) < 20 or int.from_bytes(data[12:16], 'little') != length:
        raise ValueError("Invalid extended ATP size")
    value = int.from_bytes(data[16:20], 'big')
    pos = 20
    low, high = 0, 0xffffffff
    weights = [2048] * 1024

    def tree(base, bits):
        nonlocal low, high, value, pos
        node = 1
        for _ in range(bits):
            index = base + (node & 255)
            weight = weights[index]
            split = low + ((high-low) >> 12) * weight
            node *= 2
            if value > split:
                node += 1
                low = split + 1
                weights[index] -= weight >> 5
            else:
                high = split
                weights[index] += (4096-weight) >> 5
            while low >> 24 == high >> 24:
                if pos >= len(data):
                    raise ValueError("Truncated extended ATP stream")
                value = ((value << 8) | data[pos]) & 0xffffffff
                low = (low << 8) & 0xffffffff
                high = ((high << 8) | 255) & 0xffffffff
                pos += 1
        return node

    out = bytearray()
    flag = 0
    while len(out) < length:
        if tree(flag, 1) == 2:
            out.append(tree(512 if out and out[-1] >= 160 else 256, 8) - 256)
            flag = 0
        else:
            count = 1 + tree(768, tree(8, 4) - 16)
            distance = tree(768, tree(32 if count < 4 else 64, 4) - 16)
            if distance > len(out) or count > length-len(out):
                raise ValueError("Invalid extended ATP copy")
            for _ in range(count):
                out.append(out[-distance])
            flag = 2
    return bytes(out)


def _matches(data):
    """Find overlapping byte runs within the previous 32 KiB."""
    i = 0
    while i < len(data):
        first = max(0, i-32767)
        size, distance = 1, 0
        limit = min(513, len(data)-i)
        while size < limit:
            pos = data.rfind(data[i:i+size+1], first, i+size)
            if pos < 0:
                break
            distance = i-pos
            size += 1
            while size < limit and data[i+size] == data[pos+size]:
                size += 1
        if size == 2 and distance > 384:
            size, distance = 1, 0
        yield i, size, distance
        i += size


def encode_extended(data):
    """Use adaptive bit probabilities where a normal ATP block will not fit.

    The game still reads its ATP header and allocates the original number
    of bytes. The patched routine receives a pointer just past that header,
    so repeat the length here. A literal follows one of two trees depending
    on the previous byte. Copies store length minus one and distance as a
    four-bit exponent followed by that many low bits, high bit implicit.
    """
    if not data:
        return encode(data)
    out = bytearray(struct.pack('<4sI4sI', b'ATP\0', len(data), EXTENDED, len(data)))
    weights = [2048] * 1024
    low, high = 0, 0xffffffff

    def tree(base, bits, value):
        nonlocal low, high
        node = 1
        for bit in range(bits-1, -1, -1):
            index = base + (node & 255)
            weight = weights[index]
            split = low + ((high-low) >> 12) * weight
            node *= 2
            if value >> bit & 1:
                low = split + 1
                weights[index] -= weight >> 5
                node += 1
            else:
                high = split
                weights[index] += (4096-weight) >> 5
            while low >> 24 == high >> 24:
                out.append(low >> 24)
                low = (low << 8) & 0xffffffff
                high = ((high << 8) | 255) & 0xffffffff

    flag = 0
    for i, size, distance in _matches(data):
        tree(flag, 1, bool(distance))
        if not distance:
            tree(512 if i and data[i-1] >= 160 else 256, 8, data[i])
            flag = 0
        else:
            for base, value in ((8, size-1), (32 if size < 4 else 64, distance)):
                exponent = value.bit_length()-1
                tree(base, 4, exponent)
                tree(768, exponent, value)
            flag = 2
    out.extend(struct.pack('>I', low))
    return bytes(out)


def shortest(data):
    """Choose a minimum-bit parse for a fixed space budget."""
    # At any position only the nearest match of each length matters. Copies of
    # 2..5 bytes within 256 bytes cost 12 bits, longer/farther ones 18 or 26.
    data = bytes(data)
    end = len(data)
    cost = [0] * (end + 1)
    choices = [None] * end
    for i in reversed(range(end)):
        best = (9 + cost[i + 1], 1, 0)
        low = max(0, i - 4095)
        size = 2
        while size <= min(256, end - i):
            pos = data.rfind(data[i:i+size], low, i + size - 1)
            if pos == -1:
                break
            distance = i - pos
            while True:
                if size == 18 and i+32 <= end and data[pos+18:pos+32] == data[i+18:i+32]:
                    # All lengths from 18 to 256 cost the same 26 bits. A
                    # transparent patch of pixels can have 239 such choices
                    # at every byte. Find the longest prefix in bulk, then
                    # take the first cheapest suffix, keeping the tie break.
                    last = min(256, end-i)
                    if data[pos+32:pos+last] != data[i+32:i+last]:
                        lo, hi = 32, last
                        while lo+1 < hi:
                            mid = (lo+hi)//2
                            if data[pos+lo:pos+mid] == data[i+lo:i+mid]:
                                lo = mid
                            else:
                                hi = mid
                        last = lo
                    suffix = min(cost[i+size:i+last+1])
                    if suffix+26 < best[0]:
                        best = (suffix+26, cost.index(suffix, i+size, i+last+1)-i, distance)
                    size = last
                    break
                if distance <= 256 and size <= 5:
                    bits = 12
                elif size >= 3:
                    bits = 18 if size <= 17 else 26
                else:
                    break
                best = min(best, (bits + cost[i + size], size, distance))
                if size == 256 or i + size == end or data[i+size] != data[pos+size]:
                    break
                size += 1
            size += 1
        cost[i], size, distance = best
        choices[i] = (size, distance)
    i = 0
    while i < end:
        yield choices[i]
        i += choices[i][0]


def longest(data):
    """Greedy parse for pictures with ample space. Skip pixels already matched."""
    i, end = 0, len(data)
    while i < end:
        size, distance = 1, 0
        low = max(0, i-4095)
        match = 2
        limit = min(end-i, 256)
        while match <= limit:
            pos = data.rfind(data[i:i+match], low, i+match-1)
            if pos < 0:
                break
            while match < limit and data[pos+match] == data[i+match]:
                match += 1
            if match > 2 or i-pos <= 256:
                size, distance = match, i-pos
            match += 1
        yield size, distance
        i += size


def encode(data, *, quick=False):
    """Interleave the ATP flag bytes with the payload."""
    data = bytes(data)
    end = len(data)

    out = bytearray(struct.pack('<4sI', b'ATP\0', end))
    flag = shift = 0

    def bits(*values):
        nonlocal flag, shift
        for value in values:
            if shift == 0:
                flag = len(out)
                out.append(0)
            out[flag] |= value << shift
            shift = (shift + 1) % 8

    i = 0
    for size, distance in (longest if quick else shortest)(data):
        if size == 1:
            bits(0)
            out.append(data[i])
        elif distance <= 256 and size <= 5:
            bits(1, 1, (size - 2) >> 1, size & 1)
            out.append(distance & 255)
        else:
            bits(1, 0)
            word = distance << 4
            if size <= 17:
                word |= size - 2
            out.extend(struct.pack('>H', word))
            if size > 17:
                out.append(size - 1)
        i += size
    bits(1, 0)
    out.extend(b'\0\0')
    return bytes(out)
