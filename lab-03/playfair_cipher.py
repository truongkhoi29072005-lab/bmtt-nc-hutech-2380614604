import sys
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.playfair import Ui_MainWindow


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_create_matrix.clicked.connect(self.call_api_create_matrix)
        self.ui.btn_encrypt.clicked.connect(self.call_api_encrypt)
        self.ui.btn_decrypt.clicked.connect(self.call_api_decrypt)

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

    def _refresh_matrix(self, key):
        url = "http://127.0.0.1:5000/api/playfair/creatematrix"
        response = requests.post(url, json={"key": key}, timeout=10)
        if response.status_code == 200:
            matrix = response.json()["playfair_matrix"]
            formatted = "\n".join("   ".join(row) for row in matrix)
            self.ui.txt_matrix.setText(formatted)
            return True, None
        return False, self._extract_error(response)

    def call_api_create_matrix(self):
        try:
            ok, err = self._refresh_matrix(self.ui.txt_key.text())
            if ok:
                self._show_message("Matrix Created Successfully")
            else:
                print("Error while calling API:", err)
                self._show_message(f"Error: {err}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_encrypt(self):
        url = "http://127.0.0.1:5000/api/playfair/encrypt"
        key = self.ui.txt_key.text()
        payload = {
            "plain_text": self.ui.txt_plain_text.toPlainText(),
            "key": key,
        }
        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.ui.txt_cipher_text.setText(data["encrypted_text"])
                self._refresh_matrix(key)
                self._show_message("Encrypted Successfully")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling API:", error_msg)
                self._show_message(f"Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_decrypt(self):
        url = "http://127.0.0.1:5000/api/playfair/decrypt"
        key = self.ui.txt_key.text()
        payload = {
            "cipher_text": self.ui.txt_cipher_text.toPlainText(),
            "key": key,
        }
        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.ui.txt_plain_text.setText(data["decrypted_text"])
                self._refresh_matrix(key)
                self._show_message("Decrypted Successfully")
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
