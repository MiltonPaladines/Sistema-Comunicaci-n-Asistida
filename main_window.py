import json
import os
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QMainWindow
from ui_interfaz import Ui_MainWindow
from gesture_controller import GestureController
from editor_arbol import EditorArbolWindow
from configuracion_gestos import ConfiguracionGestosWindow
from tree_manager import TreeManager
from PyQt5.QtWidgets import QMainWindow, QMessageBox
from sync_manager import SyncManager

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self, video_thread, user_id):
        super().__init__()
        self.setupUi(self)

        self.thread = video_thread
        self.user_id = user_id
        self.dragPosition = None
        self.dialogo_abierto = False

        # Instancia del gestor del árbol
        self.tree = TreeManager()

        # Cargar las frases principales al iniciar
        self.recargar_interfaz_principal()

        # Gestos Configuración
        self.config_gestos = self.cargar_configuracion_gestos()
        if hasattr(self.thread, 'actualizar_configuracion'):
            self.thread.actualizar_configuracion(self.config_gestos)

        # Controlador
        self.controlador = GestureController(self)

        # Conectar Botones
        self.btn_clonar.clicked.connect(self.controlador.clonar_voz)
        self.btn_generar.clicked.connect(self.controlador.generar_voz)
        self.btn_recalibrar.clicked.connect(self.abrir_recalibracion)
        self.btn_agregar_audio.clicked.connect(self.controlador.abrir_configuracion)
        self.btn_editor_arbol.clicked.connect(self.abrir_editor_arbol)
        self.btn_config_gestos.clicked.connect(self.abrir_configuracion_gestos)
        self.btn_sincronizar.clicked.connect(self.menu_sincronizacion)

        # Señales
        if hasattr(self.thread, 'gesture_signal'):
            self.thread.gesture_signal.connect(self.controlador.procesar_gesto_global)

    def recargar_interfaz_principal(self):
 
        self.tree.cargar()

        if hasattr(self.tree, 'obtener_frases_principales'):
            self.frases = self.tree.obtener_frases_principales()
        elif hasattr(self.tree, 'frases'):
            self.frases = [f for f in self.tree.frases if f.get("mostrar_en_principal", True)]
        else:
            self.frases = []

        self.list_frases.clear()
        for frase in self.frases:
            self.list_frases.addItem(frase["texto"])

        if self.list_frases.count() > 0:
            self.list_frases.setCurrentRow(0)
            self.list_frases.setFocusPolicy(Qt.NoFocus)

    def abrir_editor_arbol(self):
        self.editor_ventana = EditorArbolWindow(
            on_save_callback=self.recargar_interfaz_principal,
            video_thread=self.thread
        )
        self.editor_ventana.show()

    def abrir_configuracion_gestos(self):
        # 1. Pausar el hilo de video y marcar diálogo abierto
        if hasattr(self, 'thread') and self.thread:
            self.thread.paused = True
        self.dialogo_abierto = True

        # 2. Instanciar como QDialog pasando 'self' como padre
        config_dialog = ConfiguracionGestosWindow(self)

        # 3. Pausar el flujo de código
        resultado = config_dialog.exec_()

        # 4. REANUDACIÓN 
        if hasattr(self, 'recargar_configuracion_gestos'):
            self.recargar_configuracion_gestos()

        self.dialogo_abierto = False
        if hasattr(self, 'thread') and self.thread:
            self.thread.paused = False

    def recargar_configuracion_gestos(self):
        self.config_gestos = self.cargar_configuracion_gestos()
        if hasattr(self.thread, 'actualizar_configuracion'):
            self.thread.actualizar_configuracion(self.config_gestos)

    def cargar_configuracion_gestos(self):
        ruta = "config_gestos.json"
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            # Claves unificadas con VideoThread
            return {
                "BOCA": {"accion": "ACEPTAR", "sensibilidad": 10.0},
                "GIRO_IZQUIERDO": {"accion": "ABRIR_MENU", "sensibilidad": 0.07},
                "GIRO_DERECHO": {"accion": "FLECHA_ABAJO", "sensibilidad": 0.07},
                "INCLINACION_IZQUIERDA": {"accion": "NINGUNA", "sensibilidad": 15.0}, 
                "INCLINACION_DERECHA": {"accion": "NINGUNA", "sensibilidad": 15.0},    
                "OJO_IZQUIERDO_3S": {"accion": "FLECHA_ARRIBA", "sensibilidad": 4.0},
                "OJO_DERECHO_3S": {"accion": "FLECHA_ABAJO", "sensibilidad": 4.0},
                "MANO_PIEDRA": {"accion": "CERRAR", "sensibilidad": 1.0},
                "MANO_PAPEL": {"accion": "ACEPTAR", "sensibilidad": 1.0},
                "MANO_TIJERA": {"accion": "ABRIR_MENU", "sensibilidad": 1.0}
            }
    def vincular_calibrador(self, calibrador_instancia):
        self.calibrador = calibrador_instancia

    def abrir_recalibracion(self):
        self.hide()
        if hasattr(self, 'calibrador'):
            self.calibrador.abrir_calibracion()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragPosition = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and self.dragPosition:
            self.move(event.globalPos() - self.dragPosition)
            event.accept()



    def menu_sincronizacion(self):
        """Ofrece la opción de subir o descargar datos a la nube."""
        msg = QMessageBox(self)
        msg.setWindowTitle("Sincronización Nube")
        msg.setText("¿Qué deseas hacer?")
        
        btn_subir = msg.addButton("Subir", QMessageBox.AcceptRole)
        btn_descargar = msg.addButton("Descargar", QMessageBox.ActionRole)
        btn_cancelar = msg.addButton("Cancelar", QMessageBox.RejectRole)
        
        msg.exec_()

        if msg.clickedButton() == btn_subir:
            self.subir_a_nube()
        elif msg.clickedButton() == btn_descargar:
            self.descargar_de_nube()

    def subir_a_nube(self):
        sync = SyncManager()
        exito, mensaje = sync.subir_a_la_nube(user_id=self.user_id)
        if exito:
            QMessageBox.information(self, "Nube", mensaje)
        else:
            QMessageBox.warning(self, "Error", mensaje)

    def descargar_de_nube(self):
        sync = SyncManager()
        exito, mensaje = sync.descargar_de_la_nube(user_id=self.user_id)
        if exito:
            QMessageBox.information(self, "Nube", mensaje)
            # Recarga la lista de frases con los nuevos datos descargados
            self.recargar_interfaz_principal()
        else:
            QMessageBox.warning(self, "Error", mensaje)