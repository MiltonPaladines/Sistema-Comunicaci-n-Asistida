from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QCheckBox, QPushButton


class DisclaimerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Aviso Legal y Uso Responsable")
        self.resize(520, 400)
        self.setModal(True)
        self.init_ui()

    def init_ui(self):
        
        self.setStyleSheet("""
            QDialog {
                background-color: #313338;
                color: #DBDEE1;
                font-family: "Segoe UI";
            }
            QLabel {
                color: #FFFFFF;
                font-weight: bold;
            }
            QTextEdit {
                background-color: #1E1F22;
                color: #DBDEE1;
                border: 1px solid #404249;
                border-radius: 6px;
                padding: 10px;
                font-size: 9pt;
            }
            QCheckBox {
                color: #DBDEE1;
                font-size: 9.5pt;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 1px solid #404249;
                background-color: #1E1F22;
            }
            QCheckBox::indicator:checked {
                background-color: #5865F2;
                border: 1px solid #5865F2;
            }
            QPushButton {
                background-color: #5865F2;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:disabled {
                background-color: #4E5058;
                color: #949BA4;
            }
            QPushButton:hover:enabled {
                background-color: #4752C4;
            }
            QPushButton:pressed:enabled {
                background-color: #3C45A5;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Encabezado
        lbl_titulo = QLabel("Consentimiento de Uso de Voz", self)
        lbl_titulo.setStyleSheet("font-size: 14pt; color: #FFFFFF;")
        layout.addWidget(lbl_titulo)

        # Acuerdo Legal
        self.txt_condiciones = QTextEdit(self)
        self.txt_condiciones.setReadOnly(True)
        self.txt_condiciones.setText(
            "TÉRMINOS Y CONDICIONES DE CLONACIÓN/GENERACIÓN DE VOZ\n\n"
            "Al hacer uso de este módulo, usted acepta de manera explícita los siguientes puntos:\n\n"
            "1. AUTORIZACIÓN: Declara que cuenta con el consentimiento formal e informado de la persona titular de la voz a clonar.\n\n"
            "2. PROHIBICIÓN DE FRAUDE: Queda estrictamente prohibido utilizar el modelo generado para suplantación de identidad, estafas, creación de contenido difamatorio o cualquier actividad ilegal.\n\n"
            "3. EXENCIÓN DE RESPONSABILIDAD: El desarrollador del software no se hace responsable por el uso inadecuado o malintencionado que se le dé a los audios o modelos de voz sintetizados."
        )
        layout.addWidget(self.txt_condiciones)

        # Casilla de verificación
        self.chk_aceptar = QCheckBox("He leído, comprendo y acepto los términos de uso.", self)
        self.chk_aceptar.stateChanged.connect(self.validar_casilla)
        layout.addWidget(self.chk_aceptar)

        # Botones de Acción
        layout_botones = QHBoxLayout()
        layout_botones.addStretch()

        self.btn_cancelar = QPushButton("Cancelar", self)
        self.btn_cancelar.setStyleSheet("background-color: transparent; color: #DBDEE1; border: 1px solid #404249;")
        self.btn_cancelar.clicked.connect(self.reject)
        layout_botones.addWidget(self.btn_cancelar)

        self.btn_continuar = QPushButton("Continuar", self)
        self.btn_continuar.setEnabled(False)  # Inhabilitado hasta marcar la casilla
        self.btn_continuar.clicked.connect(self.accept)
        layout_botones.addWidget(self.btn_continuar)

        layout.addLayout(layout_botones)

    def validar_casilla(self, state):
        self.btn_continuar.setEnabled(state == Qt.Checked)