"""Server Diffie-Hellman: sinh tham so DH, cap khoa va luu server_public_key.pem."""
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import dh

BASE_DIR = Path(__file__).resolve().parent
PUBLIC_KEY_FILE = BASE_DIR / "server_public_key.pem"


def generate_parameters(key_size=2048):
    return dh.generate_parameters(generator=2, key_size=key_size)


def generate_server_keys(parameters=None):
    """Tra ve (parameters, private_key, public_key)."""
    if parameters is None:
        parameters = generate_parameters()
    private_key = parameters.generate_private_key()
    return parameters, private_key, private_key.public_key()


def public_key_to_pem(public_key):
    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo)


def save_public_key(public_key, path=PUBLIC_KEY_FILE):
    Path(path).write_bytes(public_key_to_pem(public_key))


def compute_shared_secret(private_key, peer_public_key):
    return private_key.exchange(peer_public_key)


def main():
    print("Dang tao tham so DH 2048-bit (co the mat vai giay)...")
    _, _, public_key = generate_server_keys()
    save_public_key(public_key)
    print(f"Da luu khoa cong khai server vao {PUBLIC_KEY_FILE.name}")


if __name__ == "__main__":
    main()
