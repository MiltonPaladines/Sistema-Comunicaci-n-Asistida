import sys
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QApplication

from calibration_window import CalibrationWindow
from main_window import MainWindow
from ui_login import Ui_LoginDialog  
from video_thread import VideoThread

STYLESHEET_GLOBAL = """
    QDialog {
        background-color: #313338;
        color: #DBDEE1;
    }
    
    QDialog QLabel {
        color: #FFFFFF;
        font-size: 10pt;
        font-family: "Segoe UI";
    }

    QDialog QLineEdit {
        background-color: #1E1F22;
        color: #FFFFFF;
        border: 1px solid #404249;
        border-radius: 5px;
        padding: 6px;
        selection-background-color: #5865F2;
    }

    QDialog QPushButton {
        background-color: #5865F2;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 6px 14px;
        font-weight: bold;
        min-width: 60px;
    }

    QDialog QPushButton:hover {
        background-color: #4752C4;
    }

    QDialog QPushButton:pressed {
        background-color: #3C45A5;
    }
"""


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET_GLOBAL)
    QApplication.setQuitOnLastWindowClosed(True)

    # 1. PASO PREVIO: Mostrar ventana de Login
    login_dialog = Ui_LoginDialog()

    # Si el usuario NO se loguea o cierra la ventana de login, cerramos el programa
    if login_dialog.exec_() != QtWidgets.QDialog.Accepted:
        sys.exit(0)

    # Obtenemos el ID único del usuario autenticado
    user_id_autenticado = login_dialog.user_id

    # 2. Hilo de video de fondo
    video_thread = VideoThread()
    video_thread.start()

    # 3. Ventana principal pasando el user_id autenticado y el hilo de video
    window = MainWindow(video_thread, user_id=user_id_autenticado)

    # 4. Ventana de calibración
    calibrador = CalibrationWindow(
        video_thread, on_calibrated_callback=window.show
    )

    # Vinculamos ambas ventanas
    window.vincular_calibrador(calibrador)

    # 5. Arrancar en fase de calibración
    calibrador.abrir_calibracion()

    # 6. Bucle de eventos principal 
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()