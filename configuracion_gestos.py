import json
from PyQt5.QtWidgets import QDialog, QVBoxLayout
from ui_editor_gestos import Ui_MainWindow


class ConfiguracionGestosWindow(QDialog, Ui_MainWindow):

    # Acciones válidas del sistema 
    MAPEO_ACCIONES = {
        "NINGUNA": "Sin acción",
        "FLECHA_ABAJO": "Navegar abajo / Siguiente",
        "ACEPTAR": "Aceptar / Confirmar",
        "ABRIR_MENU": "Abrir / Cerrar menú"
    }

    def __init__(self, parent=None):
        super().__init__(parent)

      
        self.setCentralWidget = self._adaptar_centralwidget
        self.setMenuBar = self._dummy_set_menu_bar
        self.setStatusBar = self._dummy_set_status_bar
        self.setupUi(self)
   

        # Poblar ComboBoxes con texto visible y clave interna
        self._poblar_comboboxes()

        self.cargar_configuracion()
        self.btn_guardar_gesto.clicked.connect(self.guardar_y_cerrar)

    def _adaptar_centralwidget(self, widget):
        """Convierte el centralwidget de QMainWindow en el layout principal de QDialog."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(widget)

    def _dummy_set_menu_bar(self, menu_bar):
        """Ignora la asignación de la barra de menú no compatible con QDialog."""
        pass

    def _dummy_set_status_bar(self, status_bar):
        """Ignora la asignación de la barra de estado no compatible con QDialog."""
        pass

    def guardar_y_cerrar(self):
        """Guarda la configuración y cierra el QDialog indicando aceptación."""
        self.guardar_configuracion()
        self.accept()  

    def _poblar_comboboxes(self):
        """Llena los ComboBoxes mostrando texto amigable pero guardando la clave técnica interna."""
        combos = [
            getattr(self, 'cmb_boca', None),
            getattr(self, 'cmb_giro_izquierdo', None),
            getattr(self, 'cmb_giro_derecho', None),
            getattr(self, 'cmb_inclinacion_izq', None),
            getattr(self, 'cmb_inclinacion_der', None),
            getattr(self, 'cmb_ojo_izquierdo', None),
            getattr(self, 'cmb_ojo_derecho', None),
            getattr(self, 'cmb_mano_piedra', None),
            getattr(self, 'cmb_mano_papel', None),
            getattr(self, 'cmb_mano_tijera', None)
        ]

        for combo in combos:
            if combo is not None:
                combo.clear()
                for clave, texto_visible in self.MAPEO_ACCIONES.items():
                    combo.addItem(texto_visible, clave)

    def _set_combo_por_clave(self, combo, clave_interna):
        """Selecciona la opción en el ComboBox a partir de su clave interna."""
        index = combo.findData(clave_interna)
        if index != -1:
            combo.setCurrentIndex(index)
        else:
            combo.setCurrentIndex(0)  

    def cargar_configuracion(self):
        try:
            with open("config_gestos.json", "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)

            campos = {
                "BOCA": ('cmb_boca', 'spin_boca', 10.0),
                "GIRO_IZQUIERDO": ('cmb_giro_izquierdo', 'spin_giro_izquierdo', 0.07),
                "GIRO_DERECHO": ('cmb_giro_derecho', 'spin_giro_derecho', 0.07),
                "INCLINACION_IZQUIERDA": ('cmb_inclinacion_izq', 'spin_inclinacion_izq', 15.0),
                "INCLINACION_DERECHA": ('cmb_inclinacion_der', 'spin_inclinacion_der', 15.0),
                "OJO_IZQUIERDO_3S": ('cmb_ojo_izquierdo', 'spin_ojo_izquierdo', 4.0),
                "OJO_DERECHO_3S": ('cmb_ojo_derecho', 'spin_ojo_derecho', 4.0),
                "MANO_PIEDRA": ('cmb_mano_piedra', 'spin_mano_piedra', 1.0),
                "MANO_PAPEL": ('cmb_mano_papel', 'spin_mano_papel', 1.0),
                "MANO_TIJERA": ('cmb_mano_tijera', 'spin_mano_tijera', 1.0)
            }

            for clave_gesto, (nombre_cmb, nombre_spin, def_sens) in campos.items():
                if clave_gesto in datos:
                    config = datos[clave_gesto]
                    accion = config.get("accion", "NINGUNA")
                    sensibilidad = float(config.get("sensibilidad", def_sens))

                    if hasattr(self, nombre_cmb):
                        self._set_combo_por_clave(getattr(self, nombre_cmb), accion)

                    if hasattr(self, nombre_spin):
                        getattr(self, nombre_spin).setValue(sensibilidad)

        except (FileNotFoundError, json.JSONDecodeError):
            print("No se pudo cargar config_gestos.json o el archivo está corrupto.")

    def guardar_configuracion(self):
        try:
            with open("config_gestos.json", "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except (FileNotFoundError, json.JSONDecodeError):
            datos = {}

        campos = {
            "BOCA": ('cmb_boca', 'spin_boca'),
            "GIRO_IZQUIERDO": ('cmb_giro_izquierdo', 'spin_giro_izquierdo'),
            "GIRO_DERECHO": ('cmb_giro_derecho', 'spin_giro_derecho'),
            "INCLINACION_IZQUIERDA": ('cmb_inclinacion_izq', 'spin_inclinacion_izq'),
            "INCLINACION_DERECHA": ('cmb_inclinacion_der', 'spin_inclinacion_der'),
            "OJO_IZQUIERDO_3S": ('cmb_ojo_izquierdo', 'spin_ojo_izquierdo'),
            "OJO_DERECHO_3S": ('cmb_ojo_derecho', 'spin_ojo_derecho'),
            "MANO_PIEDRA": ('cmb_mano_piedra', 'spin_mano_piedra'),
            "MANO_PAPEL": ('cmb_mano_papel', 'spin_mano_papel'),
            "MANO_TIJERA": ('cmb_mano_tijera', 'spin_mano_tijera')
        }

        for clave_gesto, (nombre_cmb, nombre_spin) in campos.items():
            if hasattr(self, nombre_cmb) and hasattr(self, nombre_spin):
                cmb = getattr(self, nombre_cmb)
                spin = getattr(self, nombre_spin)

                datos[clave_gesto] = {
                    "accion": cmb.currentData(),
                    "sensibilidad": round(spin.value(), 2)
                }

        with open("config_gestos.json", "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=4)
        
        if self.parent() and hasattr(self.parent(), 'config_gestos'):
            self.parent().config_gestos = datos