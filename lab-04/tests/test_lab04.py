"""Unit + smoke test cho Lab 04."""
import asyncio
import hashlib
import importlib.util
import json
import socket
import sys
import unittest
from pathlib import Path

import tornado.httpserver
import tornado.netutil
import tornado.websocket

ROOT = Path(__file__).resolve().parent.parent


def load(unique_name, folder, filename):
    """Nap module theo duong dan (cac thu muc con co ten server/client trung nhau)."""
    folder = str(ROOT / folder)
    for name in ("server", "client"):
        sys.modules.pop(name, None)
    sys.path.insert(0, folder)
    try:
        spec = importlib.util.spec_from_file_location(
            unique_name, Path(folder) / filename)
        module = importlib.util.module_from_spec(spec)
        sys.modules[unique_name] = module
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(folder)
        for name in ("server", "client"):
            sys.modules.pop(name, None)


aes_protocol = load("aes_protocol", "aes_rsa_socket", "protocol.py")
aes_server = load("aes_server", "aes_rsa_socket", "server.py")
aes_client = load("aes_client", "aes_rsa_socket", "client.py")
dh_server = load("dh_server", "dh_key_pair", "server.py")
dh_client = load("dh_client", "dh_key_pair", "client.py")
md5_hash = load("md5_hash", "hash", "md5_hash.py")
md5_library = load("md5_library", "hash", "md5_library.py")
sha256_mod = load("sha_256", "hash", "sha-256.py")
sha3_mod = load("sha_3", "hash", "sha-3.py")
blake2_mod = load("blake2_mod", "hash", "blake2.py")
ws_server = load("ws_server", "websocket", "server.py")
wsaes_server = load("wsaes_server", "websocket_aes", "server.py")

VIET = "Xin chào HUTECH, mã hoá tiếng Việt: ăâêôơư đ!"


class AesRsaSocketTest(unittest.TestCase):
    def test_roundtrip_utf8(self):
        key = b"0123456789abcdef"
        enc = aes_server.encrypt_message(key, VIET)
        self.assertEqual(aes_server.decrypt_message(key, enc), VIET)
        self.assertNotEqual(enc, aes_server.encrypt_message(key, VIET))  # IV ngau nhien

    def test_two_clients_broadcast(self):
        server = aes_server.ChatServer("127.0.0.1", 0)
        port = server.start_background()
        self.addCleanup(server.stop)
        a, key_a = aes_client.connect("127.0.0.1", port)
        b, key_b = aes_client.connect("127.0.0.1", port)
        self.addCleanup(a.close)
        self.addCleanup(b.close)
        self.assertNotEqual(key_a, key_b)
        import time
        for _ in range(50):  # cho server dang ky ca 2 client
            with server.lock:
                if len(server.clients) == 2:
                    break
            time.sleep(0.05)
        aes_protocol.send_frame(a, aes_protocol.encrypt_message(key_a, VIET))
        b.settimeout(5)
        received = aes_protocol.decrypt_message(key_b, aes_protocol.recv_frame(b))
        self.assertTrue(received.endswith(VIET))
        aes_protocol.send_frame(a, aes_protocol.encrypt_message(key_a, "exit"))
        a.settimeout(5)
        self.assertFalse(aes_protocol.recv_frame(a))  # server dong ket noi

    def test_abrupt_disconnect_does_not_crash(self):
        server = aes_server.ChatServer("127.0.0.1", 0)
        port = server.start_background()
        self.addCleanup(server.stop)
        a, _ = aes_client.connect("127.0.0.1", port)
        a.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b"\x01\x00\x00\x00\x00\x00\x00\x00")
        a.close()
        c, key_c = aes_client.connect("127.0.0.1", port)  # server van song
        self.addCleanup(c.close)
        self.assertEqual(len(key_c), 16)


class DiffieHellmanTest(unittest.TestCase):
    def test_shared_secret_matches(self):
        params = dh_server.generate_parameters(1024)
        _, s_priv, s_pub = dh_server.generate_server_keys(params)
        pem = dh_server.public_key_to_pem(s_pub)
        self.assertIn(b"BEGIN PUBLIC KEY", pem)
        path = ROOT / "dh_key_pair" / "_test_pub.pem"
        path.write_bytes(pem)
        try:
            loaded = dh_client.load_public_key(path)
        finally:
            path.unlink()
        _, c_pub, client_secret = dh_client.client_exchange(loaded)
        server_secret = dh_server.compute_shared_secret(s_priv, c_pub)
        self.assertEqual(server_secret, client_secret)


class HashTest(unittest.TestCase):
    def test_md5_matches_library(self):
        for text in ["", "hutech university", VIET, "a" * 1000]:
            self.assertEqual(md5_hash.calculate_md5(text),
                             md5_library.calculate_md5(text))
        self.assertEqual(md5_hash.calculate_md5("abc"),
                         "900150983cd24fb0d6963f7d28e17f72")

    def test_lengths(self):
        data = "hutech university"
        self.assertEqual(len(md5_hash.calculate_md5(data)), 32)
        self.assertEqual(len(sha256_mod.calculate_sha256_hash(data)), 64)
        self.assertEqual(len(sha3_mod.sha3(data.encode())), 64)
        self.assertEqual(len(blake2_mod.blake2(data.encode())), 128)

    def test_reference_values(self):
        data = VIET.encode("utf-8")
        self.assertEqual(sha256_mod.calculate_sha256_hash(VIET),
                         hashlib.sha256(data).hexdigest())
        self.assertEqual(sha3_mod.sha3(data), hashlib.sha3_256(data).hexdigest())
        self.assertEqual(blake2_mod.blake2(data),
                         hashlib.blake2b(data, digest_size=64).hexdigest())


async def _serve(app):
    sockets = tornado.netutil.bind_sockets(0, "127.0.0.1")
    server = tornado.httpserver.HTTPServer(app)
    server.add_sockets(sockets)
    return server, sockets[0].getsockname()[1]


class WebSocketTest(unittest.IsolatedAsyncioTestCase):
    async def test_random_word_broadcast(self):
        server, port = await _serve(ws_server.make_app())
        try:
            conn = await tornado.websocket.websocket_connect(
                f"ws://127.0.0.1:{port}/websocket/")
            await asyncio.sleep(0.1)
            ws_server.send_random_word()
            word = await asyncio.wait_for(conn.read_message(), 5)
            self.assertIn(word, ws_server.WORDS)
            conn.close()
            await asyncio.sleep(0.1)
            ws_server.send_random_word()  # khong crash khi khong con client
        finally:
            server.stop()
            await server.close_all_connections()

    async def test_aes_websocket(self):
        server, port = await _serve(wsaes_server.make_app())
        try:
            conn = await tornado.websocket.websocket_connect(
                f"ws://127.0.0.1:{port}/websocket/aes/")
            for payload in (json.dumps({"message": VIET}, ensure_ascii=False), VIET):
                await conn.write_message(payload)
                data = json.loads(await asyncio.wait_for(conn.read_message(), 5))
                self.assertEqual(data["original_message"], VIET)
                self.assertEqual(data["algorithm"], "AES-256-CBC")
                self.assertEqual(wsaes_server.decrypt_response(data), VIET)
            conn.close()
        finally:
            server.stop()
            await server.close_all_connections()


if __name__ == "__main__":
    unittest.main()
