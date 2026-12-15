import sys
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.rsa_ecc_signature import Ui_MainWindow


class MyApp(QMainWindow):
    BASE_URL = "http://127.0.0.1:5000"

    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # RSA actions
        self.ui.btn_rsa_gen_keys.clicked.connect(self.call_api_rsa_gen_keys)
        self.ui.btn_rsa_sign.clicked.connect(self.call_api_rsa_sign)
        self.ui.btn_rsa_verify.clicked.connect(self.call_api_rsa_verify)

        # ECC actions
        self.ui.btn_ecc_gen_keys.clicked.connect(self.call_api_ecc_gen_keys)
        self.ui.btn_ecc_sign.clicked.connect(self.call_api_ecc_sign)
        self.ui.btn_ecc_verify.clicked.connect(self.call_api_ecc_verify)

        # Combined actions
        self.ui.btn_gen_all_keys.clicked.connect(self.call_api_gen_all_keys)
        self.ui.btn_sync_info.clicked.connect(self.sync_info_rsa_to_ecc)
        self.ui.btn_sign_both.clicked.connect(self.call_api_sign_both)
        self.ui.btn_verify_both.clicked.connect(self.call_api_verify_both)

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

    # ==================== RSA ====================
    def call_api_rsa_gen_keys(self):
        try:
            response = requests.get(f"{self.BASE_URL}/api/rsa/generate_keys", timeout=15)
            if response.status_code == 200:
                self._show_message(f"RSA: {response.json()['message']}")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling RSA API:", error_msg)
                self._show_message(f"RSA Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_rsa_sign(self):
        payload = {"message": self.ui.txt_rsa_info.toPlainText()}
        try:
            response = requests.post(f"{self.BASE_URL}/api/rsa/sign", json=payload, timeout=10)
            if response.status_code == 200:
                self.ui.txt_rsa_sign.setText(response.json()["signature"])
                self._show_message("RSA: Signed Successfully")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling RSA API:", error_msg)
                self._show_message(f"RSA Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_rsa_verify(self):
        payload = {
            "message": self.ui.txt_rsa_info.toPlainText(),
            "signature": self.ui.txt_rsa_sign.toPlainText(),
        }
        try:
            response = requests.post(f"{self.BASE_URL}/api/rsa/verify", json=payload, timeout=10)
            if response.status_code == 200:
                if response.json()["is_verified"]:
                    self._show_message("RSA: Verified Successfully")
                else:
                    self._show_message("RSA: Verified Fail")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling RSA API:", error_msg)
                self._show_message(f"RSA Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    # ==================== ECC ====================
    def call_api_ecc_gen_keys(self):
        try:
            response = requests.get(f"{self.BASE_URL}/api/ecc/generate_keys", timeout=10)
            if response.status_code == 200:
                self._show_message(f"ECC: {response.json()['message']}")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling ECC API:", error_msg)
                self._show_message(f"ECC Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_ecc_sign(self):
        payload = {"message": self.ui.txt_ecc_info.toPlainText()}
        try:
            response = requests.post(f"{self.BASE_URL}/api/ecc/sign", json=payload, timeout=10)
            if response.status_code == 200:
                self.ui.txt_ecc_sign.setText(response.json()["signature"])
                self._show_message("ECC: Signed Successfully")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling ECC API:", error_msg)
                self._show_message(f"ECC Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_ecc_verify(self):
        payload = {
            "message": self.ui.txt_ecc_info.toPlainText(),
            "signature": self.ui.txt_ecc_sign.toPlainText(),
        }
        try:
            response = requests.post(f"{self.BASE_URL}/api/ecc/verify", json=payload, timeout=10)
            if response.status_code == 200:
                if response.json()["is_verified"]:
                    self._show_message("ECC: Verified Successfully")
                else:
                    self._show_message("ECC: Verified Fail")
            else:
                error_msg = self._extract_error(response)
                print("Error while calling ECC API:", error_msg)
                self._show_message(f"ECC Error: {error_msg}", QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    # ==================== COMBINED ACTIONS ====================
    def sync_info_rsa_to_ecc(self):
        self.ui.txt_ecc_info.setText(self.ui.txt_rsa_info.toPlainText())

    def call_api_gen_all_keys(self):
        try:
            r_rsa = requests.get(f"{self.BASE_URL}/api/rsa/generate_keys", timeout=15)
            r_ecc = requests.get(f"{self.BASE_URL}/api/ecc/generate_keys", timeout=10)
            if r_rsa.status_code == 200 and r_ecc.status_code == 200:
                self._show_message("RSA & ECC Keys generated successfully")
            else:
                errs = []
                if r_rsa.status_code != 200:
                    errs.append(f"RSA: {self._extract_error(r_rsa)}")
                if r_ecc.status_code != 200:
                    errs.append(f"ECC: {self._extract_error(r_ecc)}")
                self._show_message("\n".join(errs), QMessageBox.Warning)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_sign_both(self):
        rsa_msg = self.ui.txt_rsa_info.toPlainText()
        ecc_msg = self.ui.txt_ecc_info.toPlainText()
        if rsa_msg and not ecc_msg:
            ecc_msg = rsa_msg
            self.ui.txt_ecc_info.setText(ecc_msg)
        elif ecc_msg and not rsa_msg:
            rsa_msg = ecc_msg
            self.ui.txt_rsa_info.setText(rsa_msg)

        try:
            r_rsa = requests.post(
                f"{self.BASE_URL}/api/rsa/sign", json={"message": rsa_msg}, timeout=10
            )
            r_ecc = requests.post(
                f"{self.BASE_URL}/api/ecc/sign", json={"message": ecc_msg}, timeout=10
            )
            messages = []
            has_error = False
            if r_rsa.status_code == 200:
                self.ui.txt_rsa_sign.setText(r_rsa.json()["signature"])
                messages.append("RSA: Signed Successfully")
            else:
                has_error = True
                messages.append(f"RSA Error: {self._extract_error(r_rsa)}")

            if r_ecc.status_code == 200:
                self.ui.txt_ecc_sign.setText(r_ecc.json()["signature"])
                messages.append("ECC: Signed Successfully")
            else:
                has_error = True
                messages.append(f"ECC Error: {self._extract_error(r_ecc)}")

            self._show_message(
                "\n".join(messages),
                QMessageBox.Warning if has_error else QMessageBox.Information,
            )
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)

    def call_api_verify_both(self):
        rsa_payload = {
            "message": self.ui.txt_rsa_info.toPlainText(),
            "signature": self.ui.txt_rsa_sign.toPlainText(),
        }
        ecc_payload = {
            "message": self.ui.txt_ecc_info.toPlainText(),
            "signature": self.ui.txt_ecc_sign.toPlainText(),
        }
        try:
            r_rsa = requests.post(
                f"{self.BASE_URL}/api/rsa/verify", json=rsa_payload, timeout=10
            )
            r_ecc = requests.post(
                f"{self.BASE_URL}/api/ecc/verify", json=ecc_payload, timeout=10
            )
            messages = []
            has_error = False
            if r_rsa.status_code == 200:
                status = (
                    "Verified Successfully"
                    if r_rsa.json()["is_verified"]
                    else "Verified Fail"
                )
                messages.append(f"RSA: {status}")
            else:
                has_error = True
                messages.append(f"RSA Error: {self._extract_error(r_rsa)}")

            if r_ecc.status_code == 200:
                status = (
                    "Verified Successfully"
                    if r_ecc.json()["is_verified"]
                    else "Verified Fail"
                )
                messages.append(f"ECC: {status}")
            else:
                has_error = True
                messages.append(f"ECC Error: {self._extract_error(r_ecc)}")

            self._show_message(
                "\n".join(messages),
                QMessageBox.Warning if has_error else QMessageBox.Information,
            )
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)
            self._show_message(f"Connection error: {e}", QMessageBox.Critical)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
