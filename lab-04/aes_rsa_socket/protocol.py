"""Giao thuc dung chung cho server/client/gui_client (AES-CBC + RSA-OAEP).

Moi goi tin tren TCP duoc dong khung bang 4 byte do dai (big-endian) de tranh
loi dinh/tach goi tin cua TCP.
"""
import struct
import sys

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

BUFFER_SIZE = 4096
MAX_FRAME = 1024 * 1024
DEFAULT_HOST = "localhost"
DEFAULT_PORT = 12345


def setup_utf8():
    """Dam bao stdout/stderr in duoc tieng Viet tren terminal Windows."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def encrypt_message(key, message):
    """Ma hoa str -> bytes (IV 16 byte + ban ma AES-CBC, PKCS7)."""
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return iv + cipher.encrypt(pad(message.encode("utf-8"), AES.block_size))


def decrypt_message(key, encrypted_message):
    """Giai ma bytes (IV + ban ma) -> str."""
    iv, ciphertext = encrypted_message[:16], encrypted_message[16:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ciphertext), AES.block_size).decode("utf-8")


def send_frame(sock, data):
    sock.sendall(struct.pack(">I", len(data)) + data)


def _recv_exact(sock, size):
    chunks = []
    remaining = size
    while remaining:
        chunk = sock.recv(min(BUFFER_SIZE, remaining))
        if not chunk:
            return None
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def recv_frame(sock):
    """Nhan 1 goi tin day du; tra ve None neu doi phuong da dong ket noi."""
    header = _recv_exact(sock, 4)
    if header is None:
        return None
    (length,) = struct.unpack(">I", header)
    if length > MAX_FRAME:
        raise ValueError("Goi tin qua lon")
    if length == 0:
        return b""
    return _recv_exact(sock, length)
