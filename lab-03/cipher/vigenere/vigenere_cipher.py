class VigenereCipher:
    def __init__(self):
        pass

    @staticmethod
    def _normalize_key(key: str) -> str:
        clean_key = "".join(ch.upper() for ch in key if ch.isalpha())
        if not clean_key:
            raise ValueError("Key must contain at least one alphabetic character.")
        return clean_key

    def vigenere_encrypt(self, plain_text: str, key: str) -> str:
        clean_key = self._normalize_key(key)
        encrypted_text = []
        key_index = 0
        key_len = len(clean_key)

        for char in plain_text:
            if char.isalpha():
                key_shift = ord(clean_key[key_index % key_len]) - ord("A")
                if char.isupper():
                    encrypted_text.append(
                        chr((ord(char) - ord("A") + key_shift) % 26 + ord("A"))
                    )
                else:
                    encrypted_text.append(
                        chr((ord(char) - ord("a") + key_shift) % 26 + ord("a"))
                    )
                key_index += 1
            else:
                encrypted_text.append(char)

        return "".join(encrypted_text)

    def vigenere_decrypt(self, encrypted_text: str, key: str) -> str:
        clean_key = self._normalize_key(key)
        decrypted_text = []
        key_index = 0
        key_len = len(clean_key)

        for char in encrypted_text:
            if char.isalpha():
                key_shift = ord(clean_key[key_index % key_len]) - ord("A")
                if char.isupper():
                    decrypted_text.append(
                        chr((ord(char) - ord("A") - key_shift) % 26 + ord("A"))
                    )
                else:
                    decrypted_text.append(
                        chr((ord(char) - ord("a") - key_shift) % 26 + ord("a"))
                    )
                key_index += 1
            else:
                decrypted_text.append(char)

        return "".join(decrypted_text)
