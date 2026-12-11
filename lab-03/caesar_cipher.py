
import sys
import requests
from PyQt5 import QtWidgets
from caesar import Ui_MainWindow


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # Khong cho nhap vao o CipherText
        self.ui.txtCipherText.setReadOnly(True)

        # Gan su kien cho hai nut bam
        self.ui.btnEncrypt.clicked.connect(self.encrypt)
        self.ui.btnDecrypt.clicked.connect(self.decrypt)

    # Ham ma hoa
    def encrypt(self):
        url = "http://127.0.0.1:5000/api/caesar/encrypt"

        try:
            payload = {
                "plain_text": self.ui.txtPlainText.text(),
                "key": int(self.ui.txtKey.text())
            }

            response = requests.post(url, json=payload, timeout=5)
            response.raise_for_status()

            data = response.json()

            self.ui.txtCipherText.setText(
                data["encrypted_message"]
            )

        except Exception as e:
            QtWidgets.QMessageBox.warning(
                self, "Error", str(e)
            )

    # Ham giai ma
    def decrypt(self):
        url = "http://127.0.0.1:5000/api/caesar/decrypt"

        try:
            payload = {
                "cipher_text": self.ui.txtPlainText.text(),
                "key": int(self.ui.txtKey.text())
            }

            response = requests.post(url, json=payload, timeout=5)
            response.raise_for_status()

            data = response.json()

            self.ui.txtCipherText.setText(
                data["decrypted_message"]
            )

        except Exception as e:
            QtWidgets.QMessageBox.warning(
                self, "Error", str(e)
            )


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
