class TranspositionCipher:
    def __init__(self):
        pass

    def encrypt(self, text: str, key: int) -> str:
        if key <= 0:
            raise ValueError("Key must be a positive integer.")
        encrypted_text = []
        for col in range(key):
            pointer = col
            while pointer < len(text):
                encrypted_text.append(text[pointer])
                pointer += key
        return "".join(encrypted_text)

    def decrypt(self, text: str, key: int) -> str:
        if key <= 0:
            raise ValueError("Key must be a positive integer.")
        n = len(text)
        if n == 0:
            return ""

        full_rows, remainder = divmod(n, key)
        columns = []
        idx = 0
        for col in range(key):
            col_len = full_rows + (1 if col < remainder else 0)
            columns.append(text[idx : idx + col_len])
            idx += col_len

        num_rows = full_rows + (1 if remainder else 0)
        decrypted_text = []
        for row in range(num_rows):
            for col in range(key):
                if row < len(columns[col]):
                    decrypted_text.append(columns[col][row])
        return "".join(decrypted_text)
