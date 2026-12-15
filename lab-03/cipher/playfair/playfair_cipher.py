class PlayFairCipher:
    ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # J merged into I

    def __init__(self):
        pass

    def create_playfair_matrix(self, key: str) -> list[list[str]]:
        normalized_key = key.upper().replace("J", "I")
        matrix_chars = []
        seen = set()

        for char in normalized_key:
            if char in self.ALPHABET and char not in seen:
                matrix_chars.append(char)
                seen.add(char)

        for char in self.ALPHABET:
            if char not in seen:
                matrix_chars.append(char)
                seen.add(char)

        return [matrix_chars[i : i + 5] for i in range(0, 25, 5)]

    def find_letter_coords(
        self, matrix: list[list[str]], letter: str
    ) -> tuple[int, int]:
        for row in range(len(matrix)):
            for col in range(len(matrix[row])):
                if matrix[row][col] == letter:
                    return row, col
        raise ValueError(f"Letter '{letter}' not found in Playfair matrix.")

    def _prepare_plaintext_pairs(self, plain_text: str) -> list[tuple[str, str]]:
        cleaned = "".join(
            ch for ch in plain_text.upper().replace("J", "I") if ch in self.ALPHABET
        )
        pairs = []
        i = 0
        while i < len(cleaned):
            first = cleaned[i]
            if i + 1 < len(cleaned):
                second = cleaned[i + 1]
                if first == second:
                    filler = "Q" if first == "X" else "X"
                    pairs.append((first, filler))
                    i += 1
                else:
                    pairs.append((first, second))
                    i += 2
            else:
                filler = "Q" if first == "X" else "X"
                pairs.append((first, filler))
                i += 1
        return pairs

    def playfair_encrypt(self, plain_text: str, matrix: list[list[str]]) -> str:
        pairs = self._prepare_plaintext_pairs(plain_text)
        encrypted_chars = []

        for first, second in pairs:
            row1, col1 = self.find_letter_coords(matrix, first)
            row2, col2 = self.find_letter_coords(matrix, second)

            if row1 == row2:
                encrypted_chars.append(matrix[row1][(col1 + 1) % 5])
                encrypted_chars.append(matrix[row2][(col2 + 1) % 5])
            elif col1 == col2:
                encrypted_chars.append(matrix[(row1 + 1) % 5][col1])
                encrypted_chars.append(matrix[(row2 + 1) % 5][col2])
            else:
                encrypted_chars.append(matrix[row1][col2])
                encrypted_chars.append(matrix[row2][col1])

        return "".join(encrypted_chars)

    def playfair_decrypt(self, cipher_text: str, matrix: list[list[str]]) -> str:
        cleaned = "".join(
            ch for ch in cipher_text.upper().replace("J", "I") if ch in self.ALPHABET
        )
        if not cleaned:
            return ""
        if len(cleaned) % 2 != 0:
            raise ValueError(
                "Cipher text must contain an even number of alphabetic characters."
            )

        decrypted_pairs = []
        for i in range(0, len(cleaned), 2):
            row1, col1 = self.find_letter_coords(matrix, cleaned[i])
            row2, col2 = self.find_letter_coords(matrix, cleaned[i + 1])

            if row1 == row2:
                first = matrix[row1][(col1 - 1) % 5]
                second = matrix[row2][(col2 - 1) % 5]
            elif col1 == col2:
                first = matrix[(row1 - 1) % 5][col1]
                second = matrix[(row2 - 1) % 5][col2]
            else:
                first = matrix[row1][col2]
                second = matrix[row2][col1]
            decrypted_pairs.append((first, second))

        result = []
        total_pairs = len(decrypted_pairs)
        for idx, (first, second) in enumerate(decrypted_pairs):
            result.append(first)
            is_duplicate_filler = (
                idx + 1 < total_pairs
                and first == decrypted_pairs[idx + 1][0]
                and (second == "X" or (first == "X" and second == "Q"))
            )
            is_trailing_filler = idx == total_pairs - 1 and (
                second == "X" or (first == "X" and second == "Q")
            )
            if not is_duplicate_filler and not is_trailing_filler:
                result.append(second)

        return "".join(result)
