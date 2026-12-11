
import sys
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from rsa_ui import Ui_MainWindow


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.setWindowTitle("RSA Cipher")

        self.url = "http://127.0.0.1:5000/api/rsa"

        self.ui.btnGenerateKeys.clicked.connect(self.generate_keys)
        self.ui.btnEncrypt.clicked.connect(self.encrypt)
        self.ui.btnDecrypt.clicked.connect(self.decrypt)
        self.ui.btnSign.clicked.connect(self.sign)
        self.ui.btnVerify.clicked.connect(self.verify)

    def call_api(self, endpoint, data=None):
        try:
            if data is None:
                response = requests.get(
                    self.url + endpoint, timeout=60
                )
            else:
                response = requests.post(
                    self.url + endpoint, json=data, timeout=60
                )

            content_type = response.headers.get("Content-Type", "")
            if not response.ok and content_type.startswith("application/json"):
                payload = response.json()
                if isinstance(payload, dict) and payload.get("error"):
                    QMessageBox.warning(self, "Error", payload["error"])
                    return None

            response.raise_for_status()
            return response.json()

        except requests.RequestException as e:
            QMessageBox.warning(self, "Error", str(e))
            return None

    # Generate Keys
    def generate_keys(self):
        result = self.call_api("/generate_keys")

        if result:
            QMessageBox.information(
                self, "Success", result["message"]
            )

    # Encrypt
    def encrypt(self):
        data = {
            "message": self.ui.txtPlainText.text(),
            "key_type": "public"
        }

        result = self.call_api("/encrypt", data)

        if result:
            self.ui.txtCipherText.setText(
                result["encrypted_message"]
            )

    # Decrypt
    def decrypt(self):
        data = {
            "ciphertext": self.ui.txtCipherText.text(),
            "key_type": "private"
        }

        result = self.call_api("/decrypt", data)

        if result:
            self.ui.txtPlainText.setText(
                result["decrypted_message"]
            )

    # Sign
    def sign(self):
        data = {
            "message": self.ui.txtInformation.text()
        }

        result = self.call_api("/sign", data)

        if result:
            self.ui.txtSignature.setText(
                result["signature"]
            )

    # Verify
    def verify(self):
        data = {
            "message": self.ui.txtInformation.text(),
            "signature": self.ui.txtSignature.text()
        }

        result = self.call_api("/verify", data)

        if result:
            if result["is_verified"]:
                QMessageBox.information(
                    self, "Verify", "Valid Signature!"
                )
            else:
                QMessageBox.warning(
                    self, "Verify", "Invalid Signature!"
                )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
