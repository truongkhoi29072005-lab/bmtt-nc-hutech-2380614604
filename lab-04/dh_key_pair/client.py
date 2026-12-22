"""Client Diffie-Hellman: doc khoa cong khai server, tinh shared secret."""
from pathlib import Path

from cryptography.hazmat.primitives import serialization

BASE_DIR = Path(__file__).resolve().parent
PUBLIC_KEY_FILE = BASE_DIR / "server_public_key.pem"


def load_public_key(path=PUBLIC_KEY_FILE):
    return serialization.load_pem_public_key(Path(path).read_bytes())


def client_exchange(server_public_key):
    """Tra ve (client_private_key, client_public_key, shared_secret)."""
    parameters = server_public_key.parameters()
    private_key = parameters.generate_private_key()
    shared_secret = private_key.exchange(server_public_key)
    return private_key, private_key.public_key(), shared_secret


def main():
    if not PUBLIC_KEY_FILE.exists():
        print(f"Khong thay {PUBLIC_KEY_FILE.name}. Hay chay server.py truoc.")
        return
    _, _, shared_secret = client_exchange(load_public_key())
    print("Shared Secret:", shared_secret.hex())


if __name__ == "__main__":
    main()
