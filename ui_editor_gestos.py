from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(520, 600)
        MainWindow.setStyleSheet("""
            QMainWindow {
                background-color: #1e1f22;
            }
            QWidget {
                background-color: #1e1f22;
                color: #ffffff;
                font-family: 'Segoe UI', sans-serif;
                font-size: 13px;
            }
            QScrollArea {
                border: none;
                background-color: #1e1f22;
            }
            QLabel {
                color: #e0e0e0;
                font-weight: 500;
            }
            /* Estilo para ComboBox */
            QComboBox {
                background-color: #2b2d31;
                border: 1px solid #3f4147;
                border-radius: 8px;
                padding: 6px 10px;
                color: #ffffff;
            }
            QComboBox:hover {
                border: 1px solid #5865f2;
            }
            QComboBox::drop-down {
                border: 0px;
            }
            QComboBox QAbstractItemView {
                background-color: #2b2d31;
                color: #ffffff;
                selection-background-color: #5865f2;
                border-radius: 5px;
            }
            /* Estilo para DoubleSpinBox */
            QDoubleSpinBox {
                background-color: #2b2d31;
                border: 1px solid #3f4147;
                border-radius: 8px;
                padding: 6px;
                color: #ffffff;
            }
            QDoubleSpinBox:hover {
                border: 1px solid #5865f2;
            }
            /* Estilo para los Botones */
            QPushButton {
                background-color: #5865f2;
                color: #ffffff;
                font-weight: bold;
                border-radius: 8px;
                padding: 8px 16px;
                border: none;
            }
            QPushButton:hover {
                background-color: #4752c4;
            }
            QPushButton:pressed {
                background-color: #3c45a5;
            }
            /* Barra de desplazamiento */
            QScrollBar:vertical {
                border: none;
                background: #1e1f22;
                width: 8px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #2b2d31;
                min-height: 20px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #5865f2;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
    
        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")

        self.main_layout = QtWidgets.QVBoxLayout(self.centralwidget)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)
        self.main_layout.setObjectName("main_layout")

        # Scroll Area con fondo integrado
        self.scrollArea = QtWidgets.QScrollArea(self.centralwidget)
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setObjectName("scrollArea")

        self.scrollContent = QtWidgets.QWidget()
        self.scrollContent.setGeometry(QtCore.QRect(0, 0, 480, 500))
        self.scrollContent.setObjectName("scrollContent")

        self.gridLayout = QtWidgets.QGridLayout(self.scrollContent)
        self.gridLayout.setContentsMargins(10, 10, 10, 10)
        self.gridLayout.setHorizontalSpacing(15)
        self.gridLayout.setVerticalSpacing(12)
        self.gridLayout.setObjectName("gridLayout")

        # --- Encabezados ---
        header_font = QtGui.QFont()
        header_font.setPointSize(11)
        header_font.setBold(True)

        self.label_4 = QtWidgets.QLabel(self.scrollContent)
        self.label_4.setFont(header_font)
        self.label_4.setStyleSheet("color: #5865f2;")
        self.label_4.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        self.label_4.setObjectName("label_4")
        self.gridLayout.addWidget(self.label_4, 0, 0, 1, 1)

        self.label_6 = QtWidgets.QLabel(self.scrollContent)
        self.label_6.setFont(header_font)
        self.label_6.setStyleSheet("color: #5865f2;")
        self.label_6.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        self.label_6.setObjectName("label_6")
        self.gridLayout.addWidget(self.label_6, 0, 1, 1, 1)

        self.label_5 = QtWidgets.QLabel(self.scrollContent)
        self.label_5.setFont(header_font)
        self.label_5.setStyleSheet("color: #5865f2;")
        self.label_5.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        self.label_5.setObjectName("label_5")
        self.gridLayout.addWidget(self.label_5, 0, 2, 1, 1)

        # Helper para agregar filas
        def crear_fila(row, nombre_label, cmb_name, spin_name, min_val=1.0, max_val=10.0, step=0.1):
            lbl = QtWidgets.QLabel(self.scrollContent)
            lbl.setText(nombre_label)
            lbl.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
            self.gridLayout.addWidget(lbl, row, 0, 1, 1)

            cmb = QtWidgets.QComboBox(self.scrollContent)
            cmb.setObjectName(cmb_name)
            setattr(self, cmb_name, cmb)
            self.gridLayout.addWidget(cmb, row, 1, 1, 1)

            spin = QtWidgets.QDoubleSpinBox(self.scrollContent)
            spin.setMinimum(min_val)
            spin.setMaximum(max_val)
            spin.setSingleStep(step)
            spin.setObjectName(spin_name)
            setattr(self, spin_name, spin)
            self.gridLayout.addWidget(spin, row, 2, 1, 1)

        # --- Filas de Gestos Facial y Cabeza ---
        crear_fila(1, "Boca", "cmb_boca", "spin_boca", 1.0, 30.0, 0.5)
        crear_fila(2, "Giro Izquierdo", "cmb_giro_izquierdo", "spin_giro_izquierdo", 0.01, 0.30, 0.01)
        crear_fila(3, "Giro Derecho", "cmb_giro_derecho", "spin_giro_derecho", 0.01, 0.30, 0.01)
        
        # Inclinación de la cabeza (en grados de 1° a 45°)
        crear_fila(4, "Inclinación Izquierda", "cmb_inclinacion_izq", "spin_inclinacion_izq", 1.0, 45.0, 0.5)
        crear_fila(5, "Inclinación Derecha", "cmb_inclinacion_der", "spin_inclinacion_der", 1.0, 45.0, 0.5)
        
        crear_fila(6, "Guiño Izquierdo (3s)", "cmb_ojo_izquierdo", "spin_ojo_izquierdo", 1.0, 15.0, 0.5)
        crear_fila(7, "Guiño Derecho (3s)", "cmb_ojo_derecho", "spin_ojo_derecho", 1.0, 15.0, 0.5)
        
        # Gestos de Manos
        crear_fila(8, "Mano: Piedra", "cmb_mano_piedra", "spin_mano_piedra", 0.1, 5.0, 0.1)
        crear_fila(9, "Mano: Papel", "cmb_mano_papel", "spin_mano_papel", 0.1, 5.0, 0.1)
        crear_fila(10, "Mano: Tijera", "cmb_mano_tijera", "spin_mano_tijera", 0.1, 5.0, 0.1)

        self.scrollArea.setWidget(self.scrollContent)
        self.main_layout.addWidget(self.scrollArea)

        # Botón Guardar Principal
        self.btn_guardar_gesto = QtWidgets.QPushButton(self.centralwidget)
        self.btn_guardar_gesto.setMinimumHeight(40)
        font_btn = QtGui.QFont()
        font_btn.setPointSize(10)
        font_btn.setBold(True)
        self.btn_guardar_gesto.setFont(font_btn)
        self.btn_guardar_gesto.setObjectName("btn_guardar_gesto")
        self.main_layout.addWidget(self.btn_guardar_gesto)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QtWidgets.QMenuBar(MainWindow)
        self.menubar.setGeometry(QtCore.QRect(0, 0, 520, 21))
        self.menubar.setObjectName("menubar")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "Configurar Gestos"))
        self.label_4.setText(_translate("MainWindow", "Gesto"))
        self.label_6.setText(_translate("MainWindow", "Acción"))
        self.label_5.setText(_translate("MainWindow", "Sensibilidad"))
        self.btn_guardar_gesto.setText(_translate("MainWindow", "Guardar Cambios"))


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = Ui_MainWindow()
    ui.setupUi(MainWindow)
    MainWindow.show()
    sys.exit(app.exec_())