import unittest

import api as api_module
import app as web_module
from cipher import (
    CaesarCipher,
    PlayFairCipher,
    RailFenceCipher,
    TranspositionCipher,
    VigenereCipher,
)


class TestCipherAlgorithms(unittest.TestCase):
    def test_caesar_roundtrip(self):
        cipher = CaesarCipher()
        self.assertEqual(cipher.encrypt_text("HELLO", 3), "KHOOR")
        self.assertEqual(cipher.decrypt_text("KHOOR", 3), "HELLO")
        self.assertEqual(cipher.encrypt_text("Hello World!", 5), "MJQQT BTWQI!")
        self.assertEqual(cipher.decrypt_text("MJQQT BTWQI!", 5), "HELLO WORLD!")

    def test_vigenere_roundtrip(self):
        cipher = VigenereCipher()
        encrypted = cipher.vigenere_encrypt("Hello, HUTECH 2026!", "KEY")
        self.assertEqual(cipher.vigenere_decrypt(encrypted, "KEY"), "Hello, HUTECH 2026!")
        self.assertEqual(cipher.vigenere_encrypt("ATTACKATDAWN", "LEMON"), "LXFOPVEFRNHR")
        self.assertEqual(cipher.vigenere_decrypt("LXFOPVEFRNHR", "LEMON"), "ATTACKATDAWN")
        with self.assertRaises(ValueError):
            cipher.vigenere_encrypt("HELLO", "12345")

    def test_railfence_roundtrip(self):
        cipher = RailFenceCipher()
        for rails in (1, 2, 3, 4, 7, 20):
            for sample in ("", "A", "HELLO", "WE ARE DISCOVERED FLEE AT ONCE", "HUTECH_LAB_02"):
                enc = cipher.rail_fence_encrypt(sample, rails)
                dec = cipher.rail_fence_decrypt(enc, rails)
                self.assertEqual(dec, sample, f"Failed for rails={rails}, sample={sample!r}")
        with self.assertRaises(ValueError):
            cipher.rail_fence_encrypt("HELLO", 0)

    def test_playfair_matrix_and_roundtrip(self):
        cipher = PlayFairCipher()
        matrix = cipher.create_playfair_matrix("MONARCHY")
        self.assertEqual(len(matrix), 5)
        self.assertTrue(all(len(row) == 5 for row in matrix))
        flat = [ch for row in matrix for ch in row]
        self.assertEqual(len(set(flat)), 25)
        self.assertNotIn("J", flat)

        # Known standard Playfair vector: MONARCHY + INSTRUMENTS -> GATLMZCLRQXA
        self.assertEqual(cipher.playfair_encrypt("INSTRUMENTS", matrix), "GATLMZCLRQXA")
        self.assertEqual(cipher.playfair_decrypt("GATLMZCLRQXA", matrix), "INSTRUMENTS")

        # Duplicate letters, odd lengths, J->I, and non-X repeating pairs
        for sample in ("HELLO", "BALLOON", "TREE", "POPO", "HUTECH", "A", "XX"):
            enc = cipher.playfair_encrypt(sample, matrix)
            self.assertEqual(len(enc) % 2, 0)
            self.assertEqual(cipher.playfair_decrypt(enc, matrix), sample)

        # J maps to I
        enc_j = cipher.playfair_encrypt("JAVA", matrix)
        self.assertEqual(cipher.playfair_decrypt(enc_j, matrix), "IAVA")

    def test_transposition_roundtrip(self):
        cipher = TranspositionCipher()
        self.assertEqual(cipher.encrypt("hello_world", 4), "hore_llwdlo")
        self.assertEqual(cipher.decrypt("hore_llwdlo", 4), "hello_world")

        for key in (1, 2, 3, 4, 5, 8, 15):
            for sample in ("", "A", "abcdefgh", "Common sense is not so common.", "HUTECH_2026"):
                enc = cipher.encrypt(sample, key)
                dec = cipher.decrypt(enc, key)
                self.assertEqual(dec, sample, f"Failed for key={key}, sample={sample!r}")

        with self.assertRaises(ValueError):
            cipher.encrypt("HELLO", 0)


class TestRestApi(unittest.TestCase):
    def setUp(self):
        api_module.app.config["TESTING"] = True
        self.client = api_module.app.test_client()

    def test_caesar_api(self):
        res_enc = self.client.post(
            "/api/caesar/encrypt", json={"plain_text": "HUTECH", "key": 3}
        )
        self.assertEqual(res_enc.status_code, 200)
        enc_data = res_enc.get_json()
        self.assertIn("encrypted_message", enc_data)
        self.assertEqual(enc_data["encrypted_message"], "KXWHFK")

        res_dec = self.client.post(
            "/api/caesar/decrypt",
            json={"cipher_text": enc_data["encrypted_message"], "key": 3},
        )
        self.assertEqual(res_dec.status_code, 200)
        dec_data = res_dec.get_json()
        self.assertIn("decrypted_message", dec_data)
        self.assertEqual(dec_data["decrypted_message"], "HUTECH")

    def test_vigenere_api(self):
        res_enc = self.client.post(
            "/api/vigenere/encrypt", json={"plain_text": "HUTECH LAB", "key": "SECRET"}
        )
        self.assertEqual(res_enc.status_code, 200)
        encrypted = res_enc.get_json()["encrypted_text"]

        res_dec = self.client.post(
            "/api/vigenere/decrypt", json={"cipher_text": encrypted, "key": "SECRET"}
        )
        self.assertEqual(res_dec.status_code, 200)
        self.assertEqual(res_dec.get_json()["decrypted_text"], "HUTECH LAB")

    def test_railfence_api(self):
        res_enc = self.client.post(
            "/api/railfence/encrypt",
            json={"plain_text": "INFORMATION SECURITY", "key": 3},
        )
        self.assertEqual(res_enc.status_code, 200)
        encrypted = res_enc.get_json()["encrypted_text"]

        res_dec = self.client.post(
            "/api/railfence/decrypt", json={"cipher_text": encrypted, "key": 3}
        )
        self.assertEqual(res_dec.status_code, 200)
        self.assertEqual(res_dec.get_json()["decrypted_text"], "INFORMATION SECURITY")

    def test_playfair_api(self):
        res_mat = self.client.post("/api/playfair/creatematrix", json={"key": "MONARCHY"})
        self.assertEqual(res_mat.status_code, 200)
        matrix = res_mat.get_json()["playfair_matrix"]
        self.assertEqual(len(matrix), 5)
        self.assertTrue(all(len(row) == 5 for row in matrix))

        res_enc = self.client.post(
            "/api/playfair/encrypt", json={"plain_text": "BALLOON", "key": "MONARCHY"}
        )
        self.assertEqual(res_enc.status_code, 200)
        encrypted = res_enc.get_json()["encrypted_text"]

        res_dec = self.client.post(
            "/api/playfair/decrypt", json={"cipher_text": encrypted, "key": "MONARCHY"}
        )
        self.assertEqual(res_dec.status_code, 200)
        self.assertEqual(res_dec.get_json()["decrypted_text"], "BALLOON")

    def test_transposition_api(self):
        res_enc = self.client.post(
            "/api/transposition/encrypt",
            json={"plain_text": "Common sense is not so common.", "key": 8},
        )
        self.assertEqual(res_enc.status_code, 200)
        encrypted = res_enc.get_json()["encrypted_text"]

        res_dec = self.client.post(
            "/api/transposition/decrypt", json={"cipher_text": encrypted, "key": 8}
        )
        self.assertEqual(res_dec.status_code, 200)
        self.assertEqual(
            res_dec.get_json()["decrypted_text"], "Common sense is not so common."
        )

    def test_api_validation_errors(self):
        self.assertEqual(
            self.client.post("/api/caesar/encrypt", json={"plain_text": "HI"}).status_code,
            400,
        )
        self.assertEqual(
            self.client.post(
                "/api/railfence/encrypt", json={"plain_text": "HI", "key": 0}
            ).status_code,
            400,
        )
        self.assertEqual(
            self.client.post(
                "/api/transposition/decrypt", json={"cipher_text": "HI", "key": "abc"}
            ).status_code,
            400,
        )


class TestWebApp(unittest.TestCase):
    def setUp(self):
        web_module.app.config["TESTING"] = True
        self.client = web_module.app.test_client()

    def test_get_pages(self):
        res_home = self.client.get("/")
        self.assertEqual(res_home.status_code, 200)
        html = res_home.get_data(as_text=True)
        self.assertIn("BÀI THỰC HÀNH BẢO MẬT THÔNG TIN NÂNG CAO", html)
        for path in ("/caesar", "/vigenere", "/railfence", "/playfair", "/transposition"):
            self.assertIn(path, html)
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200, f"GET {path} failed")

    def test_caesar_web_forms(self):
        res_enc = self.client.post(
            "/encrypt", data={"inputPlainText": "HELLO", "inputKeyPlain": "3"}
        )
        self.assertEqual(res_enc.status_code, 200)
        self.assertIn("KHOOR", res_enc.get_data(as_text=True))

        res_dec = self.client.post(
            "/decrypt", data={"inputCipherText": "KHOOR", "inputKeyCipher": "3"}
        )
        self.assertEqual(res_dec.status_code, 200)
        self.assertIn("HELLO", res_dec.get_data(as_text=True))

    def test_extended_web_forms(self):
        # Vigenere
        res_v_enc = self.client.post(
            "/vigenere/encrypt",
            data={"inputPlainText": "ATTACKATDAWN", "inputKeyPlain": "LEMON"},
        )
        self.assertEqual(res_v_enc.status_code, 200)
        self.assertIn("LXFOPVEFRNHR", res_v_enc.get_data(as_text=True))

        res_v_dec = self.client.post(
            "/vigenere/decrypt",
            data={"inputCipherText": "LXFOPVEFRNHR", "inputKeyCipher": "LEMON"},
        )
        self.assertEqual(res_v_dec.status_code, 200)
        self.assertIn("ATTACKATDAWN", res_v_dec.get_data(as_text=True))

        # Rail Fence
        res_r_enc = self.client.post(
            "/railfence/encrypt",
            data={"inputPlainText": "WEAREDISCOVERED", "inputKeyPlain": "3"},
        )
        self.assertEqual(res_r_enc.status_code, 200)
        self.assertIn("WECRERDSOEEAIVD", res_r_enc.get_data(as_text=True))

        res_r_dec = self.client.post(
            "/railfence/decrypt",
            data={"inputCipherText": "WECRERDSOEEAIVD", "inputKeyCipher": "3"},
        )
        self.assertEqual(res_r_dec.status_code, 200)
        self.assertIn("WEAREDISCOVERED", res_r_dec.get_data(as_text=True))

        # Playfair
        res_p_enc = self.client.post(
            "/playfair/encrypt",
            data={"inputPlainText": "INSTRUMENTS", "inputKeyPlain": "MONARCHY"},
        )
        self.assertEqual(res_p_enc.status_code, 200)
        self.assertIn("GATLMZCLRQXA", res_p_enc.get_data(as_text=True))

        res_p_dec = self.client.post(
            "/playfair/decrypt",
            data={"inputCipherText": "GATLMZCLRQXA", "inputKeyCipher": "MONARCHY"},
        )
        self.assertEqual(res_p_dec.status_code, 200)
        self.assertIn("INSTRUMENTS", res_p_dec.get_data(as_text=True))

        # Transposition
        res_t_enc = self.client.post(
            "/transposition/encrypt",
            data={"inputPlainText": "hello_world", "inputKeyPlain": "4"},
        )
        self.assertEqual(res_t_enc.status_code, 200)
        self.assertIn("hore_llwdlo", res_t_enc.get_data(as_text=True))

        res_t_dec = self.client.post(
            "/transposition/decrypt",
            data={"inputCipherText": "hore_llwdlo", "inputKeyCipher": "4"},
        )
        self.assertEqual(res_t_dec.status_code, 200)
        self.assertIn("hello_world", res_t_dec.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
