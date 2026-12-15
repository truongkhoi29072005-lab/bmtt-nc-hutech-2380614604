import sys
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.ecc import Ui_MainWindow


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_gen_keys.clicked.connect(self.call_api_gen_keys)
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
        url = "http://127.0.0.1:5000/api/ecc/generate_keys"
        try:
            response = requests.get(url, timeout=10)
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

    def call_api_sign(self):
        url = "http://127.0.0.1:5000/api/ecc/sign"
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
        url = "http://127.0.0.1:5000/api/ecc/verify"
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
