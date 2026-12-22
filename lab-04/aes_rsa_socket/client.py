"""Client chat CLI: bat tay RSA, nhan khoa AES, gui/nhan tin nhan ma hoa."""
import socket
import threading

from Crypto.Cipher import PKCS1_OAEP
from Crypto.PublicKey import RSA

from protocol import (DEFAULT_HOST, DEFAULT_PORT, decrypt_message,
                      encrypt_message, recv_frame, send_frame, setup_utf8)


def connect(host=DEFAULT_HOST, port=DEFAULT_PORT):
    """Ket noi + bat tay. Tra ve (socket, aes_key)."""
    sock = socket.create_connection((host, port), timeout=10)
    try:
        server_pub = recv_frame(sock)
        if not server_pub:
            raise ConnectionError("Server dong ket noi khi bat tay")
        RSA.import_key(server_pub)  # kiem tra hop le
        client_key = RSA.generate(2048)
        send_frame(sock, client_key.publickey().export_key())
        encrypted_aes = recv_frame(sock)
        if not encrypted_aes:
            raise ConnectionError("Khong nhan duoc khoa AES")
        aes_key = PKCS1_OAEP.new(client_key).decrypt(encrypted_aes)
        sock.settimeout(None)
        return sock, aes_key
    except Exception:
        sock.close()
        raise


def receive_messages(sock, aes_key, on_message):
    """Vong lap nhan; ket thuc gon khi socket dong."""
    while True:
        try:
            data = recv_frame(sock)
        except (OSError, ValueError):
            break
        if not data:
            break
        try:
            on_message(decrypt_message(aes_key, data))
        except ValueError:
            continue


def main():
    setup_utf8()
    try:
        sock, aes_key = connect()
    except (OSError, ConnectionError, ValueError) as exc:
        print(f"Khong the ket noi toi server: {exc}")
        return
    print("Da ket noi va nhan khoa AES.")
    threading.Thread(target=receive_messages, daemon=True,
                     args=(sock, aes_key, lambda m: print("\n" + m))).start()
    try:
        while True:
            message = input("Enter message ('exit' to quit): ")
            try:
                send_frame(sock, encrypt_message(aes_key, message))
            except OSError:
                print("Mat ket noi toi server.")
                break
            if message == "exit":
                break
    except (KeyboardInterrupt, EOFError):
        try:
            send_frame(sock, encrypt_message(aes_key, "exit"))
        except OSError:
            pass
    finally:
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        sock.close()


if __name__ == "__main__":
    main()
