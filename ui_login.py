import sys
from auth_manager import AuthManager
from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_LoginDialog(QtWidgets.QDialog):

    def __init__(self):
        super().__init__()
        self.auth = AuthManager()
        self.user_id = None
        self.setupUi()

    def setupUi(self):
        self.setObjectName("LoginDialog")
        self.resize(360, 320)
        self.setWindowTitle("Iniciar Sesión")
        self.setStyleSheet("""
            QDialog { background-color: #1e1f22; }
            QLabel { color: #ffffff; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit {
                background-color: #2b2d31;
                border: 1px solid #3f4147;
                border-radius: 6px;
                color: #ffffff;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus { border: 1px solid #5865f2; }
            QPushButton {
                background-color: #5865f2;
                color: #ffffff;
                font-weight: bold;
                border-radius: 6px;
                padding: 10px;
                border: none;
            }
            QPushButton:hover { background-color: #4752c4; }
            QPushButton#btn_registro {
                background-color: transparent;
                color: #949ba4;
                text-decoration: underline;
            }
            QPushButton#btn_registro:hover { color: #ffffff; }
        """)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(12)

        lbl_titulo = QtWidgets.QLabel("Bienvenido")
        lbl_titulo.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: #5865f2;"
        )
        lbl_titulo.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(lbl_titulo)

        self.txt_email = QtWidgets.QLineEdit()
        self.txt_email.setPlaceholderText("Correo electrónico")
        layout.addWidget(self.txt_email)

        self.txt_password = QtWidgets.QLineEdit()
        self.txt_password.setPlaceholderText("Contraseña")
        self.txt_password.setEchoMode(QtWidgets.QLineEdit.Password)
        layout.addWidget(self.txt_password)

        self.btn_login = QtWidgets.QPushButton("Iniciar Sesión")
        self.btn_login.clicked.connect(self.hacer_login)
        layout.addWidget(self.btn_login)

        self.btn_registro = QtWidgets.QPushButton("¿No tienes cuenta? Regístrate")
        self.btn_registro.setObjectName("btn_registro")
        self.btn_registro.clicked.connect(self.hacer_registro)
        layout.addWidget(self.btn_registro)

    def hacer_login(self):
        email = self.txt_email.text().strip()
        pwd = self.txt_password.text().strip()

        exito, uid, msg = self.auth.iniciar_sesion(email, pwd)
        if exito:
            self.user_id = uid
            QtWidgets.QMessageBox.information(self, "Éxito", msg)
            self.accept()  # Cierra la ventana indicando que el login fue correcto
        else:
            QtWidgets.QMessageBox.warning(self, "Error", msg)

    def hacer_registro(self):
        email = self.txt_email.text().strip()
        pwd = self.txt_password.text().strip()

        if not email or not pwd:
            QtWidgets.QMessageBox.warning(
                self, "Atención", "Ingresa correo y contraseña."
            )
            return

        exito, uid, msg = self.auth.registrar_usuario(email, pwd)
        if exito:
            self.user_id = uid
            QtWidgets.QMessageBox.information(
                self, "Éxito", "Usuario creado con éxito."
            )
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Error", msg)