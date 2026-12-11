import sys

import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

from ecc_ui import Ui_MainWindow


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.url = "http://127.0.0.1:5000/api/ecc"

        self.ui.btn_gen_keys.clicked.connect(self.call_api_gen_keys)
        self.ui.btn_sign.clicked.connect(self.call_api_sign)
        self.ui.btn_verify.clicked.connect(self.call_api_verify)

    def call_api(self, endpoint, data=None):
        try:
            if data is None:
                response = requests.get(self.url + endpoint, timeout=10)
            else:
                response = requests.post(self.url + endpoint, json=data, timeout=10)

            content_type = response.headers.get("Content-Type", "")
            if not response.ok and content_type.startswith("application/json"):
                payload = response.json()
                if isinstance(payload, dict) and payload.get("error"):
                    QMessageBox.warning(self, "Error", payload["error"])
                    return None

            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            QMessageBox.warning(self, "Error", str(error))
            return None

    def call_api_gen_keys(self):
        result = self.call_api("/generate_keys")
        if result is not None:
            QMessageBox.information(self, "Generate Keys", result["message"])

    def call_api_sign(self):
        result = self.call_api("/sign", {"message": self.ui.txt_info.toPlainText()})
        if result is not None:
            self.ui.txt_sign.setPlainText(result["signature"])
            QMessageBox.information(self, "Sign", "Signed Successfully")

    def call_api_verify(self):
        result = self.call_api("/verify", {
            "message": self.ui.txt_info.toPlainText(),
            "signature": self.ui.txt_sign.toPlainText(),
        })
        if result is None:
            return

        if result["is_verified"]:
            QMessageBox.information(self, "Verify", "Verified Successfully")
        else:
            QMessageBox.warning(self, "Verify", "Verified Fail")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
