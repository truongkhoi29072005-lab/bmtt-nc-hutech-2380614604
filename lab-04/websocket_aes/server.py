"""Tornado WebSocket server tra ve thong diep da ma hoa AES-CBC (JSON)."""
import asyncio
import base64
import json
import os

import tornado.web
import tornado.websocket
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

PORT = 8889
DEFAULT_KEY = "hutech-lab04-websocket-aes-key!!"  # 32 byte -> AES-256


def load_key():
    key = os.environ.get("WS_AES_KEY", DEFAULT_KEY).encode("utf-8")
    if len(key) not in (16, 24, 32):
        raise ValueError("WS_AES_KEY phai dai 16, 24 hoac 32 byte")
    return key


KEY = load_key()


def algorithm_name(key=KEY):
    return f"AES-{len(key) * 8}-CBC"


def encrypt_text(text, key=KEY):
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(text.encode("utf-8"), AES.block_size))
    return iv, ciphertext


def decrypt_text(iv, ciphertext, key=KEY):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ciphertext), AES.block_size).decode("utf-8")


def build_response(message, key=KEY):
    iv, ciphertext = encrypt_text(message, key)
    return {
        "original_message": message,
        "algorithm": algorithm_name(key),
        "iv": base64.b64encode(iv).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
    }


def decrypt_response(data, key=KEY):
    return decrypt_text(base64.b64decode(data["iv"]),
                        base64.b64decode(data["ciphertext"]), key)


def extract_message(raw):
    """Ho tro JSON {"message": "..."} va van ban thuong."""
    try:
        data = json.loads(raw)
    except (TypeError, ValueError):
        return raw
    if isinstance(data, dict) and "message" in data:
        return str(data["message"])
    return raw


class AesWebSocket(tornado.websocket.WebSocketHandler):
    def check_origin(self, origin):
        return True

    def on_message(self, message):
        if isinstance(message, bytes):
            message = message.decode("utf-8", errors="replace")
        response = build_response(extract_message(message))
        try:
            self.write_message(json.dumps(response, ensure_ascii=False))
        except tornado.websocket.WebSocketClosedError:
            pass


def make_app():
    return tornado.web.Application([(r"/websocket/aes/", AesWebSocket)])


async def serve():
    make_app().listen(PORT)
    print(f"AES WebSocket server: ws://localhost:{PORT}/websocket/aes/ "
          f"({algorithm_name()})")
    await asyncio.Event().wait()


def main():
    try:
        asyncio.run(serve())
    except KeyboardInterrupt:
        print("\nDa dung server.")


if __name__ == "__main__":
    main()
