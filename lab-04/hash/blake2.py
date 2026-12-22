"""BLAKE2b (64 byte) bang hashlib."""
import hashlib
import sys


def blake2(message):
    """message: bytes -> chuoi hex 128 ky tu."""
    return hashlib.blake2b(message, digest_size=64).hexdigest()


def main():
    text = input("Nhập chuỗi cần băm: ")
    print("BLAKE2b hash:", blake2(text.encode("utf-8")))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    main()
