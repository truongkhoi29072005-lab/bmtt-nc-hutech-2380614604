"""MD5 thuan Python theo RFC 1321 (khong dung hashlib/Crypto).

Ghi chu: doan demo rut gon trong tai lieu PDF bo qua mot so chi tiet cua
RFC 1321 (bang hang so T, so bit dich theo tung vong, padding theo do dai bit,
xuat little-endian) nen khong cho ra ket qua trung voi hashlib.md5. Ban nay
cai dat day du de ket qua khop 100%.
"""
import math
import struct

# T[i] = floor(2^32 * abs(sin(i + 1)))
T = [int(abs(math.sin(i + 1)) * 2 ** 32) & 0xFFFFFFFF for i in range(64)]
SHIFTS = ([7, 12, 17, 22] * 4 + [5, 9, 14, 20] * 4 +
          [4, 11, 16, 23] * 4 + [6, 10, 15, 21] * 4)
MASK = 0xFFFFFFFF


def left_rotate(x, amount):
    x &= MASK
    return ((x << amount) | (x >> (32 - amount))) & MASK


def md5(data):
    """Tinh MD5 cua bytes, tra ve chuoi hex 32 ky tu."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    a0, b0, c0, d0 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476

    message = bytearray(data)
    bit_length = (len(data) * 8) & 0xFFFFFFFFFFFFFFFF
    message.append(0x80)
    while len(message) % 64 != 56:
        message.append(0)
    message += struct.pack("<Q", bit_length)

    for offset in range(0, len(message), 64):
        m = struct.unpack("<16I", message[offset:offset + 64])
        a, b, c, d = a0, b0, c0, d0
        for i in range(64):
            if i < 16:
                f = (b & c) | (~b & d)
                g = i
            elif i < 32:
                f = (d & b) | (~d & c)
                g = (5 * i + 1) % 16
            elif i < 48:
                f = b ^ c ^ d
                g = (3 * i + 5) % 16
            else:
                f = c ^ (b | (~d & MASK))
                g = (7 * i) % 16
            f = (f + a + T[i] + m[g]) & MASK
            a, d, c = d, c, b
            b = (b + left_rotate(f, SHIFTS[i])) & MASK
        a0 = (a0 + a) & MASK
        b0 = (b0 + b) & MASK
        c0 = (c0 + c) & MASK
        d0 = (d0 + d) & MASK

    return struct.pack("<4I", a0, b0, c0, d0).hex()


def calculate_md5(input_string):
    return md5(input_string)


def main():
    text = input("Nhập chuỗi cần băm: ")
    print("MD5 hash:", calculate_md5(text))


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    main()
