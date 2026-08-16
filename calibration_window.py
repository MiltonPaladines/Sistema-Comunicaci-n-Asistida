import json
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel

class CalibrationWindow(QWidget):
    def __init__(self, video_thread, on_calibrated_callback):
        super().__init__()
        self.ruta_json = "frases.json"
        self.thread = video_thread
        self.on_calibrated_callback = on_calibrated_callback
        self.init_ui()
        
    def abrir_calibracion(self):
        self.thread.enviar_video = True
        self.thread.change_pixmap_signal.connect(self.update_image)
        self.show()

    def init_ui(self):
        self.setWindowTitle("Calibración de Origen")
        self.resize(720, 540)

        self.setStyleSheet("""
            QWidget {
                background-color: #313338;
                color: #DBDEE1;
                font-family: "Segoe UI";
                font-size: 10pt;
            }
            QLabel { color: #DBDEE1; }
            QPushButton {
                background-color: #5865F2;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px;
                font-size: 10pt;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #4752C4; }
            QPushButton:pressed { background-color: #3C45A5; }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(18)

        self.lbl_instrucciones = QLabel(
            "Coloca tu rostro en una posición neutra, mantén ambos ojos abiertos y presiona Continuar.",
            self
        )
        self.lbl_instrucciones.setAlignment(Qt.AlignCenter)
        self.lbl_instrucciones.setWordWrap(True)
        self.lbl_instrucciones.setStyleSheet("""
            QLabel{
                font-size:15px;
                font-weight:600;
                color:#FFFFFF;
            }
        """)
        layout.addWidget(self.lbl_instrucciones)

        self.lbl_camara_local = QLabel("Iniciando cámara...", self)
        self.lbl_camara_local.setMinimumSize(640, 360)
        self.lbl_camara_local.setAlignment(Qt.AlignCenter)
        self.lbl_camara_local.setStyleSheet("""
            QLabel{
                background-color:#1E1F22;
                border:1px solid #404249;
                border-radius:10px;
                color:#949BA4;
            }
        """)
        layout.addWidget(self.lbl_camara_local)

        self.btn_aceptar = QPushButton("Continuar", self)
        self.btn_aceptar.setFixedHeight(42)
        self.btn_aceptar.clicked.connect(self.finalizar_calibracion)
        layout.addWidget(self.btn_aceptar)
        self.setLayout(layout)

    def update_image(self, qt_image):
        pixmap = QPixmap.fromImage(qt_image)
        self.lbl_camara_local.setPixmap(
            pixmap.scaled(self.lbl_camara_local.width(), self.lbl_camara_local.height(), Qt.KeepAspectRatio)
        )

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_I:
            self.finalizar_calibracion()

    def finalizar_calibracion(self):
        # Capturamos los valores base de rostro, boca y OJOS (para guiños)
        giro_base = getattr(self.thread, 'actual_proporcion_giro', 0)
        boca_base = getattr(self.thread, 'actual_dist_boca', 0)
        ojo_izq_base = getattr(self.thread, 'actual_dist_ojo_izq', 0)
        ojo_der_base = getattr(self.thread, 'actual_dist_ojo_der', 0)

        # Iniciar escucha pasando todas las referencias neutras
        self.thread.iniciar_escucha(
            giro_base=giro_base, 
            boca_base=boca_base,
            ojo_izq_base=ojo_izq_base,
            ojo_der_base=ojo_der_base
        )
        
        self.desconectar_camara()
        self.on_calibrated_callback()
        self.close()

    def desconectar_camara(self):
        self.thread.enviar_video = False
        try:
            self.thread.change_pixmap_signal.disconnect(self.update_image)
        except TypeError:
            pass

    def closeEvent(self, event):
        self.desconectar_camara()
        super().closeEvent(event)