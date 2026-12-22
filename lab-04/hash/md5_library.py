"""MD5 bang thu vien hashlib."""
import hashlib
import sys


def calculate_md5(input_string):
    if isinstance(input_string, str):
        input_string = input_string.encode("utf-8")
    return hashlib.md5(input_string).hexdigest()


def main():
    text = input("Nhập chuỗi cần băm: ")
    print("MD5 hash:", calculate_md5(text))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    main()
