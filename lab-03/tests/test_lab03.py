import os
import sys
import threading
import unittest

# Ensure D:\Lap03 is importable regardless of working directory
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# Use Qt offscreen platform plugin from D:\Lap03\platforms for headless GUI tests
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = os.path.join(ROOT_DIR, "platforms")

from PyQt5.QtWidgets import QApplication
from werkzeug.serving import make_server

import api
import caesar_cipher
import ecc_cipher
import playfair_cipher
import railfence_cipher
import rsa_cipher
import rsa_ecc_signature
import transposition_cipher
import vigenere_cipher
from cipher.ecc import ECCCipher
from cipher.rsa import RSACipher


class TestCipherUnits(unittest.TestCase):
    def test_rsa_cipher_full_flow(self):
        cipher = RSACipher()
        cipher.generate_keys()

        keys_dir = os.path.join(ROOT_DIR, "cipher", "rsa", "keys")
        self.assertTrue(os.path.isfile(os.path.join(keys_dir, "publicKey.pem")))
        self.assertTrue(os.path.isfile(os.path.join(keys_dir, "privateKey.pem")))

        priv, pub = cipher.load_keys()
        msg = "Nguyen Trong Minh Phuoc"
        encrypted = cipher.encrypt(msg, pub)
        self.assertEqual(len(encrypted), 128)  # 1024-bit RSA block
        decrypted = cipher.decrypt(encrypted, priv)
        self.assertEqual(decrypted, msg)

        sig = cipher.sign("HUTECH University", priv)
        self.assertTrue(cipher.verify("HUTECH University", sig, pub))
        self.assertFalse(cipher.verify("Tampered Message", sig, pub))
        bad_sig = bytes([sig[0] ^ 0xFF]) + sig[1:]
        self.assertFalse(cipher.verify("HUTECH University", bad_sig, pub))

    def test_ecc_cipher_full_flow(self):
        cipher = ECCCipher()
        cipher.generate_keys()

        keys_dir = os.path.join(ROOT_DIR, "cipher", "ecc", "keys")
        self.assertTrue(os.path.isfile(os.path.join(keys_dir, "publicKey.pem")))
        self.assertTrue(os.path.isfile(os.path.join(keys_dir, "privateKey.pem")))

        sk, vk = cipher.load_keys()
        sig = cipher.sign("hutech cntt", sk)
        self.assertTrue(cipher.verify("hutech cntt", sig, vk))
        self.assertFalse(cipher.verify("hutech cntt modified", sig, vk))
        bad_sig = bytes([sig[0] ^ 0xFF]) + sig[1:]
        self.assertFalse(cipher.verify("hutech cntt", bad_sig, vk))


class TestFlaskAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        api.app.testing = True
        cls.client = api.app.test_client()

    def test_caesar_api(self):
        r = self.client.post("/api/caesar/encrypt", json={"plain_text": "HUTECH", "key": "4"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["encrypted_message"], "LYXIGL")

        r = self.client.post("/api/caesar/decrypt", json={"cipher_text": "LYXIGL", "key": "4"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["decrypted_message"], "HUTECH")

    def test_vigenere_api(self):
        r = self.client.post("/api/vigenere/encrypt", json={"plain_text": "HELLO WORLD", "key": "KEY"})
        self.assertEqual(r.status_code, 200)
        enc = r.get_json()["encrypted_text"]

        r = self.client.post("/api/vigenere/decrypt", json={"cipher_text": enc, "key": "KEY"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["decrypted_text"], "HELLO WORLD")

    def test_railfence_api(self):
        r = self.client.post("/api/railfence/encrypt", json={"plain_text": "HUTECH UNIVERSITY", "key": 3})
        self.assertEqual(r.status_code, 200)
        enc = r.get_json()["encrypted_text"]

        r = self.client.post("/api/railfence/decrypt", json={"cipher_text": enc, "key": 3})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["decrypted_text"], "HUTECH UNIVERSITY")

    def test_playfair_api(self):
        r = self.client.post("/api/playfair/creatematrix", json={"key": "MONARCHY"})
        self.assertEqual(r.status_code, 200)
        matrix = r.get_json()["playfair_matrix"]
        self.assertEqual(len(matrix), 5)
        self.assertTrue(all(len(row) == 5 for row in matrix))

        r = self.client.post("/api/playfair/encrypt", json={"plain_text": "INSTRUMENTS", "key": "MONARCHY"})
        self.assertEqual(r.status_code, 200)
        enc = r.get_json()["encrypted_text"]

        r = self.client.post("/api/playfair/decrypt", json={"cipher_text": enc, "key": "MONARCHY"})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.get_json()["decrypted_text"].startswith("INSTRUMENT"))

    def test_transposition_api(self):
        r = self.client.post("/api/transposition/encrypt", json={"plain_text": "HUTECH UNIVERSITY", "key": 4})
        self.assertEqual(r.status_code, 200)
        enc = r.get_json()["encrypted_text"]

        r = self.client.post("/api/transposition/decrypt", json={"cipher_text": enc, "key": 4})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["decrypted_text"], "HUTECH UNIVERSITY")

    def test_rsa_api(self):
        r = self.client.get("/api/rsa/generate_keys")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["message"], "Keys generated successfully")

        r = self.client.post("/api/rsa/encrypt", json={"message": "HUTECH", "key_type": "public"})
        self.assertEqual(r.status_code, 200)
        ct_hex = r.get_json()["encrypted_message"]

        r = self.client.post("/api/rsa/decrypt", json={"ciphertext": ct_hex, "key_type": "private"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["decrypted_message"], "HUTECH")

        r = self.client.post("/api/rsa/sign", json={"message": "HUTECH University"})
        self.assertEqual(r.status_code, 200)
        sig_hex = r.get_json()["signature"]

        r = self.client.post(
            "/api/rsa/verify",
            json={"message": "HUTECH University", "signature": sig_hex},
        )
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.get_json()["is_verified"])

        # Tampered hex
        bad_hex = ("0" if sig_hex[0] != "0" else "1") + sig_hex[1:]
        r = self.client.post(
            "/api/rsa/verify",
            json={"message": "HUTECH University", "signature": bad_hex},
        )
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.get_json()["is_verified"])

        # Non-hex string must gracefully return is_verified=False
        r = self.client.post(
            "/api/rsa/verify",
            json={"message": "HUTECH University", "signature": "not-valid-hex!"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.get_json()["is_verified"])

    def test_ecc_api(self):
        r = self.client.get("/api/ecc/generate_keys")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["message"], "Keys generated successfully")

        r = self.client.post("/api/ecc/sign", json={"message": "HUTECH ECC Demo"})
        self.assertEqual(r.status_code, 200)
        sig_hex = r.get_json()["signature"]

        r = self.client.post(
            "/api/ecc/verify",
            json={"message": "HUTECH ECC Demo", "signature": sig_hex},
        )
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.get_json()["is_verified"])

        bad_hex = ("0" if sig_hex[0] != "0" else "1") + sig_hex[1:]
        r = self.client.post(
            "/api/ecc/verify",
            json={"message": "HUTECH ECC Demo", "signature": bad_hex},
        )
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.get_json()["is_verified"])

        r = self.client.post(
            "/api/ecc/verify",
            json={"message": "HUTECH ECC Demo", "signature": "xyz!"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.get_json()["is_verified"])


class TestPyQt5DesktopAppsEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qapp = QApplication.instance() or QApplication([])
        cls.server = make_server("127.0.0.1", 5000, api.app)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join(timeout=5)

    def _capture_messages(self, window):
        messages = []
        window._show_message = lambda text, icon=None: messages.append(text)
        return messages

    def test_caesar_gui(self):
        win = caesar_cipher.MyApp()
        msgs = self._capture_messages(win)
        win.ui.txt_plain_text.setText("HUTECH")
        win.ui.txt_key.setText("4")
        win.ui.btn_encrypt.click()
        self.assertEqual(win.ui.txt_cipher_text.toPlainText(), "LYXIGL")
        self.assertEqual(msgs[-1], "Encrypted Successfully")

        win.ui.txt_plain_text.clear()
        win.ui.btn_decrypt.click()
        self.assertEqual(win.ui.txt_plain_text.toPlainText(), "HUTECH")
        self.assertEqual(msgs[-1], "Decrypted Successfully")
        win.close()

    def test_rsa_gui(self):
        win = rsa_cipher.MyApp()
        msgs = self._capture_messages(win)
        win.ui.btn_gen_keys.click()
        self.assertEqual(msgs[-1], "Keys generated successfully")

        win.ui.txt_plain_text.setText("HUTECH RSA")
        win.ui.btn_encrypt.click()
        ct = win.ui.txt_cipher_text.toPlainText()
        self.assertEqual(len(ct), 256)
        self.assertEqual(msgs[-1], "Encrypted Successfully")

        win.ui.txt_plain_text.clear()
        win.ui.btn_decrypt.click()
        self.assertEqual(win.ui.txt_plain_text.toPlainText(), "HUTECH RSA")
        self.assertEqual(msgs[-1], "Decrypted Successfully")

        win.ui.txt_info.setText("Digital Signature Test")
        win.ui.btn_sign.click()
        sig = win.ui.txt_sign.toPlainText()
        self.assertEqual(len(sig), 256)
        self.assertEqual(msgs[-1], "Signed Successfully")

        win.ui.btn_verify.click()
        self.assertEqual(msgs[-1], "Verified Successfully")

        win.ui.txt_sign.setText("ff" + sig[2:])
        win.ui.btn_verify.click()
        self.assertEqual(msgs[-1], "Verified Fail")
        win.close()

    def test_ecc_gui(self):
        win = ecc_cipher.MyApp()
        msgs = self._capture_messages(win)
        win.ui.btn_gen_keys.click()
        self.assertEqual(msgs[-1], "Keys generated successfully")

        win.ui.txt_info.setText("hutech cntt")
        win.ui.btn_sign.click()
        sig = win.ui.txt_sign.toPlainText()
        self.assertGreater(len(sig), 0)
        self.assertEqual(msgs[-1], "Signed Successfully")

        win.ui.btn_verify.click()
        self.assertEqual(msgs[-1], "Verified Successfully")

        win.ui.txt_sign.setText("00" + sig[2:])
        win.ui.btn_verify.click()
        self.assertEqual(msgs[-1], "Verified Fail")
        win.close()

    def test_vigenere_gui(self):
        win = vigenere_cipher.MyApp()
        msgs = self._capture_messages(win)
        win.ui.txt_plain_text.setText("ATTACK AT DAWN")
        win.ui.txt_key.setText("LEMON")
        win.ui.btn_encrypt.click()
        self.assertEqual(msgs[-1], "Encrypted Successfully")
        self.assertNotEqual(win.ui.txt_cipher_text.toPlainText(), "ATTACK AT DAWN")

        win.ui.txt_plain_text.clear()
        win.ui.btn_decrypt.click()
        self.assertEqual(win.ui.txt_plain_text.toPlainText(), "ATTACK AT DAWN")
        self.assertEqual(msgs[-1], "Decrypted Successfully")
        win.close()

    def test_railfence_gui(self):
        win = railfence_cipher.MyApp()
        msgs = self._capture_messages(win)
        win.ui.txt_plain_text.setText("DEFEND THE EAST WALL")
        win.ui.txt_key.setText("3")
        win.ui.btn_encrypt.click()
        self.assertEqual(msgs[-1], "Encrypted Successfully")

        win.ui.txt_plain_text.clear()
        win.ui.btn_decrypt.click()
        self.assertEqual(win.ui.txt_plain_text.toPlainText(), "DEFEND THE EAST WALL")
        self.assertEqual(msgs[-1], "Decrypted Successfully")
        win.close()

    def test_playfair_gui(self):
        win = playfair_cipher.MyApp()
        msgs = self._capture_messages(win)
        win.ui.txt_key.setText("MONARCHY")
        win.ui.btn_create_matrix.click()
        self.assertEqual(msgs[-1], "Matrix Created Successfully")
        self.assertEqual(len(win.ui.txt_matrix.toPlainText().splitlines()), 5)

        win.ui.txt_plain_text.setText("HELLO")
        win.ui.btn_encrypt.click()
        self.assertEqual(msgs[-1], "Encrypted Successfully")
        self.assertTrue(len(win.ui.txt_cipher_text.toPlainText()) >= 4)

        win.ui.txt_plain_text.clear()
        win.ui.btn_decrypt.click()
        self.assertEqual(msgs[-1], "Decrypted Successfully")
        self.assertEqual(win.ui.txt_plain_text.toPlainText(), "HELLO")
        win.close()

    def test_transposition_gui(self):
        win = transposition_cipher.MyApp()
        msgs = self._capture_messages(win)
        win.ui.txt_plain_text.setText("HUTECH LAB 03")
        win.ui.txt_key.setText("4")
        win.ui.btn_encrypt.click()
        self.assertEqual(msgs[-1], "Encrypted Successfully")

        win.ui.txt_plain_text.clear()
        win.ui.btn_decrypt.click()
        self.assertEqual(win.ui.txt_plain_text.toPlainText(), "HUTECH LAB 03")
        self.assertEqual(msgs[-1], "Decrypted Successfully")
        win.close()

    def test_rsa_ecc_combined_signature_gui(self):
        win = rsa_ecc_signature.MyApp()
        msgs = self._capture_messages(win)
        win.ui.btn_gen_all_keys.click()
        self.assertEqual(msgs[-1], "RSA & ECC Keys generated successfully")

        # Test Sign Both + Verify Both
        win.ui.txt_rsa_info.setText("Shared HUTECH Document")
        win.ui.btn_sign_both.click()
        self.assertEqual(win.ui.txt_ecc_info.toPlainText(), "Shared HUTECH Document")
        self.assertIn("RSA: Signed Successfully", msgs[-1])
        self.assertIn("ECC: Signed Successfully", msgs[-1])
        rsa_sig = win.ui.txt_rsa_sign.toPlainText()
        ecc_sig = win.ui.txt_ecc_sign.toPlainText()
        self.assertGreater(len(rsa_sig), len(ecc_sig))

        win.ui.btn_verify_both.click()
        self.assertIn("RSA: Verified Successfully", msgs[-1])
        self.assertIn("ECC: Verified Successfully", msgs[-1])

        # Tamper ECC only and verify both
        win.ui.txt_ecc_sign.setText("00" + ecc_sig[2:])
        win.ui.btn_verify_both.click()
        self.assertIn("RSA: Verified Successfully", msgs[-1])
        self.assertIn("ECC: Verified Fail", msgs[-1])

        # Independent RSA & ECC verify buttons
        win.ui.btn_rsa_verify.click()
        self.assertEqual(msgs[-1], "RSA: Verified Successfully")
        win.ui.btn_ecc_verify.click()
        self.assertEqual(msgs[-1], "ECC: Verified Fail")
        win.close()


if __name__ == "__main__":
    unittest.main()
