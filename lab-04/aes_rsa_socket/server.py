"""Server chat TCP ma hoa AES-CBC, khoa AES trao doi bang RSA-2048 (OAEP)."""
import socket
import threading

from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes

from protocol import (BUFFER_SIZE, DEFAULT_HOST, DEFAULT_PORT,  # noqa: F401
                      decrypt_message, encrypt_message, recv_frame,
                      send_frame, setup_utf8)


class ChatServer:
    def __init__(self, host=DEFAULT_HOST, port=DEFAULT_PORT):
        self.host = host
        self.port = port
        self.server_key = RSA.generate(2048)
        self.clients = {}  # socket -> khoa AES rieng cua client do
        self.lock = threading.Lock()
        self.sock = None
        self._running = threading.Event()

    def start(self):
        """Mo socket lang nghe (port=0 de chon port trong)."""
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((self.host, self.port))
        self.sock.listen(5)
        self.port = self.sock.getsockname()[1]
        self._running.set()
        return self.port

    def serve_forever(self):
        while self._running.is_set():
            try:
                client, addr = self.sock.accept()
            except OSError:
                break
            threading.Thread(target=self.handle_client, args=(client, addr),
                             daemon=True).start()

    def start_background(self):
        port = self.start()
        threading.Thread(target=self.serve_forever, daemon=True).start()
        return port

    def stop(self):
        self._running.clear()
        if self.sock:
            self.sock.close()
        with self.lock:
            clients = list(self.clients)
            self.clients.clear()
        for c in clients:
            self._close(c)

    @staticmethod
    def _close(sock):
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            sock.close()
        except OSError:
            pass

    def _handshake(self, client):
        send_frame(client, self.server_key.publickey().export_key())
        client_pub = recv_frame(client)
        if not client_pub:
            return None
        client_key = RSA.import_key(client_pub)
        aes_key = get_random_bytes(16)
        send_frame(client, PKCS1_OAEP.new(client_key).encrypt(aes_key))
        return aes_key

    def broadcast(self, message, sender):
        with self.lock:
            targets = [(c, k) for c, k in self.clients.items() if c is not sender]
        for c, key in targets:
            try:
                send_frame(c, encrypt_message(key, message))
            except OSError:
                pass  # client nay se tu duoc don dep o thread cua no

    def handle_client(self, client, addr):
        label = f"{addr[0]}:{addr[1]}"
        try:
            aes_key = self._handshake(client)
            if aes_key is None:
                return
            with self.lock:
                self.clients[client] = aes_key
            print(f"[+] {label} da ket noi")
            while True:
                encrypted_message = recv_frame(client)
                if not encrypted_message:
                    break
                message = decrypt_message(aes_key, encrypted_message)
                if message == "exit":
                    break
                print(f"[{label}] {message}")
                self.broadcast(f"[{label}] {message}", client)
        except (OSError, ValueError) as exc:
            print(f"[!] Loi voi {label}: {exc}")
        finally:
            with self.lock:
                self.clients.pop(client, None)
            self._close(client)
            print(f"[-] {label} da ngat ket noi")


def main():
    setup_utf8()
    server = ChatServer()
    port = server.start()
    print(f"Server dang lang nghe tai {server.host}:{port} ...")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDang tat server...")
    finally:
        server.stop()


if __name__ == "__main__":
    main()
