import os
import ecdsa

KEYS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keys")
if not os.path.exists(KEYS_DIR):
    os.makedirs(KEYS_DIR)


class ECCCipher:
    def __init__(self):
        pass

    def generate_keys(self):
        os.makedirs(KEYS_DIR, exist_ok=True)
        sk = ecdsa.SigningKey.generate()  # Tạo khóa riêng tư
        vk = sk.get_verifying_key()       # Lấy khóa công khai từ khóa riêng tư

        with open(os.path.join(KEYS_DIR, "privateKey.pem"), "wb") as p:
            p.write(sk.to_pem())

        with open(os.path.join(KEYS_DIR, "publicKey.pem"), "wb") as p:
            p.write(vk.to_pem())

    def load_keys(self):
        with open(os.path.join(KEYS_DIR, "privateKey.pem"), "rb") as p:
            sk = ecdsa.SigningKey.from_pem(p.read())

        with open(os.path.join(KEYS_DIR, "publicKey.pem"), "rb") as p:
            vk = ecdsa.VerifyingKey.from_pem(p.read())

        return sk, vk

    def sign(self, message, key):
        # Ký dữ liệu bằng khóa riêng tư
        data = message.encode("utf-8") if isinstance(message, str) else message
        return key.sign(data)

    def verify(self, message, signature, key=None):
        if isinstance(key, ecdsa.VerifyingKey):
            vk = key
        else:
            _, vk = self.load_keys()
        data = message.encode("utf-8") if isinstance(message, str) else message
        try:
            return bool(vk.verify(signature, data))
        except ecdsa.BadSignatureError:
            return False
