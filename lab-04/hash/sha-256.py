"""SHA-256 bang thu vien hashlib."""
import hashlib
import sys


def calculate_sha256_hash(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def main():
    text = input("Nhập chuỗi cần băm: ")
    print("SHA-256 hash:", calculate_sha256_hash(text))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    main()
