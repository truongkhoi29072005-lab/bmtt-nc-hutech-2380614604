import sys
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.rsa import Ui_MainWindow


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_gen_keys.clicked.connect(self.call_api_gen_keys)
        self.ui.btn_encrypt.clicked.connect(self.call_api_encrypt)
        self.ui.btn_decrypt.clicked.connect(self.call_api_decrypt)
        self.ui.btn_sign.clicked.connect(self.call_api_sign)
        self.ui.btn_verify.clicked.connect(self.call_api_verify)

    def _show_message(self, text, icon=QMessageBox.Information):
        msg = QMessageBox(self)
        msg.setIcon(icon)
        msg.setText(text)
        msg.exec_()

    @staticmethod
    def _extract_error(response):
        try:
            return response.json().get("error", f"HTTP {response.status_code}")
        except ValueError:
            return f"HTTP {response.status_code}"

    def call_api_gen_keys(self):
        url = "http://127.0.0.1:5000/api/rsa/generate_keys"
        try:
            response = requests.get(url, timeout=15)
            if response.status_code == 200:
                data = response.json()
                self._show_message(data["message"])
            else:
                error_msg = self._extract_error(response)
                print("Error while calling API:", error_msg)
                self._show_message(f"Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_encrypt(self):
        url = "http://127.0.0.1:5000/api/rsa/encrypt"
        payload = {
            "message": self.ui.txt_plain_text.toPlainText(),
            "key_type": "public",
        }
        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.ui.txt_cipher_text.setText(data["encrypted_message"])
                self._show_message("Encrypted Successfully")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling API:", error_msg)
                self._show_message(f"Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_decrypt(self):
        url = "http://127.0.0.1:5000/api/rsa/decrypt"
        payload = {
            "ciphertext": self.ui.txt_cipher_text.toPlainText(),
            "key_type": "private",
        }
        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.ui.txt_plain_text.setText(data["decrypted_message"])
                self._show_message("Decrypted Successfully")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling API:", error_msg)
                self._show_message(f"Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_sign(self):
        url = "http://127.0.0.1:5000/api/rsa/sign"
        payload = {
            "message": self.ui.txt_info.toPlainText(),
        }
        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.ui.txt_sign.setText(data["signature"])
                self._show_message("Signed Successfully")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling API:", error_msg)
                self._show_message(f"Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_verify(self):
        url = "http://127.0.0.1:5000/api/rsa/verify"
        payload = {
            "message": self.ui.txt_info.toPlainText(),
            "signature": self.ui.txt_sign.toPlainText(),
        }
        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data["is_verified"]:
                    self._show_message("Verified Successfully")
                else:
                    self._show_message("Verified Fail")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling API:", error_msg)
                self._show_message(f"Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
