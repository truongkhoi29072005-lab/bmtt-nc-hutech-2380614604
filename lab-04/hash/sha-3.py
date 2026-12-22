"""SHA-3 (256 bit) bang pycryptodome."""
import sys

from Crypto.Hash import SHA3_256


def sha3(message):
    """message: bytes -> chuoi hex 64 ky tu."""
    h = SHA3_256.new()
    h.update(message)
    return h.hexdigest()


def main():
    text = input("Nhập chuỗi cần băm: ")
    print("SHA-3 hash:", sha3(text.encode("utf-8")))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    main()
