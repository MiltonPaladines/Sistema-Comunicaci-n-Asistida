import os
import re
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtWidgets import (
    QInputDialog, QFileDialog, QMessageBox, QMenu, QAction,
    QDialog, QVBoxLayout, QLabel, QListWidget, QListWidgetItem, QApplication
)
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent

from audio_player import reproducir_audio_directo
from voice_clone import crear_clon_voz
import voice_generator
from disclaimer_dialog import DisclaimerDialog

# --- CLASE AUXILIAR PARA REPRODUCIR AUDIOS EN CADENA ---
class ReproductorColaAudio:
    def __init__(self, on_finished_callback=None):
        self.player = QMediaPlayer()
        self.playlist = []
        self.current_index = 0
        self.on_finished_callback = on_finished_callback
        self.player.stateChanged.connect(self._on_state_changed)

    def reproducir_lista(self, lista_rutas):
        # Filtrar solo archivos que existan físicamente
        self.playlist = [path for path in lista_rutas if path and os.path.exists(path)]
        self.current_index = 0
        if self.playlist:
            self._reproducir_actual()
        else:
            if self.on_finished_callback:
                self.on_finished_callback()

    def _reproducir_actual(self):
        if self.current_index < len(self.playlist):
            ruta = self.playlist[self.current_index]
            url = QUrl.fromLocalFile(os.path.abspath(ruta))
            self.player.setMedia(QMediaContent(url))
            self.player.play()

    def _on_state_changed(self, state):
        if state == QMediaPlayer.StoppedState and self.playlist:
            self.current_index += 1
            if self.current_index < len(self.playlist):
                self._reproducir_actual()
            else:
                self.playlist = []
                if self.on_finished_callback:
                    self.on_finished_callback()


# --- MINI VENTANA EMERGENTE  ---
class SubMenuFrasesDialog(QDialog):
    def __init__(self, frase_inicial, lista_todas_frases, parent=None):
        super().__init__(parent)
        self.todas_las_frases = {f["id"]: f for f in lista_todas_frases if "id" in f}
        self.cadena_frases = [frase_inicial]
        
        self.reproductor = ReproductorColaAudio(on_finished_callback=self.accept)

        self.setWindowTitle("Navegación de Frases")
        
        self.setStyleSheet("""
            QDialog { background-color: #2B2D31; color: #FFFFFF; }
            QLabel { color: #FFFFFF; font-family: "Segoe UI"; font-size: 11pt; padding: 2px; }
            QListWidget {
                background-color: #1E1F22;
                color: white;
                border: 1px solid #383A40;
                border-radius: 6px;
                font-size: 11pt;
                outline: none;
            }
            QListWidget::item { padding: 6px 10px; border-radius: 4px; }
            QListWidget::item:hover { background-color: #35373C; }
            QListWidget::item:selected { background-color: #5865F2; color: white; }
        """)

        self._init_ui()
        self.actualizar_opciones()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.lbl_acumulado = QLabel("<b>Texto:</b> ")
        self.lbl_acumulado.setWordWrap(True)
        layout.addWidget(self.lbl_acumulado)

        self.list_hijos = QListWidget()
        self.list_hijos.itemDoubleClicked.connect(self._al_seleccionar_item)
        layout.addWidget(self.list_hijos)

    def actualizar_opciones(self):
        texto_acumulado = " ".join([f["texto"] for f in self.cadena_frases])
        self.lbl_acumulado.setText(f"<b>Frase armada:</b> <span style='color: #57F287;'>{texto_acumulado}</span>")

        self.list_hijos.clear()
        ultima = self.cadena_frases[-1]
        children_ids = ultima.get("children", [])

        if not children_ids:
            self.list_hijos.setEnabled(False)
            self.reproducir_cadena()
            return

        for child_id in children_ids:
            if child_id in self.todas_las_frases:
                hijo = self.todas_las_frases[child_id]
                item = QListWidgetItem(hijo["texto"])
                item.setData(Qt.UserRole, hijo)
                self.list_hijos.addItem(item)

        es_primer_nivel = len(self.cadena_frases) == 1
        texto_atras = "Salir" if es_primer_nivel else "Atrás"
        
        item_atras = QListWidgetItem(texto_atras)
        item_atras.setData(Qt.UserRole, "ATRAS")
        item_atras.setForeground(Qt.yellow)
        self.list_hijos.addItem(item_atras)

        cant_items = self.list_hijos.count()
        altura_lista = min(cant_items * 36 + 10, 250) 
        self.list_hijos.setFixedHeight(altura_lista)
        self.setFixedWidth(360)
        self.adjustSize()

        if cant_items > 0:
            self.list_hijos.setCurrentRow(0)

    def _al_seleccionar_item(self, item):
        data = item.data(Qt.UserRole)
        
        if data == "ATRAS":
            if len(self.cadena_frases) > 1:
                self.cadena_frases.pop()
                self.actualizar_opciones()
            else:
                self.reject()
            return

        if isinstance(data, dict):
            self.cadena_frases.append(data)
            self.actualizar_opciones()

    def seleccionar_actual(self):
        item = self.list_hijos.currentItem()
        if item:
            self._al_seleccionar_item(item)

    def reproducir_cadena(self):
        rutas_audio = [f.get("audio") for f in self.cadena_frases if f.get("audio")]
        self.reproductor.reproducir_lista(rutas_audio)


# --- CONTROLADOR PRINCIPAL ---
class GestureController:
    
    def __init__(self, main_window):
        self.window = main_window
        self.dialogo_activo = None
        
        self.window.list_frases.itemDoubleClicked.connect(self.detectar_clic_mouse)
        
        self.window.list_frases.setContextMenuPolicy(Qt.CustomContextMenu)
        self.window.list_frases.customContextMenuRequested.connect(self.mostrar_menu_contextual)

    def detectar_clic_mouse(self, item):
        self.ejecutar_reproduccion_frase()

    def editar_frase(self, fila):
        frase_actual = self.window.frases[fila]
        nuevo_texto, ok = QInputDialog.getText(
            self.window, 
            "Editar Frase", 
            "Modifica el texto de la frase:", 
            text=frase_actual["texto"]
        )
        if ok and nuevo_texto.strip():
            self.window.tree.editar_frase(frase_actual["id"], texto=nuevo_texto.strip())
            self.window.recargar_interfaz_principal()

    def eliminar_frase(self, fila):
        frase = self.window.frases[fila]
        confirmacion = QMessageBox.question(
            self.window,
            "Confirmar eliminación",
            f"¿Estás seguro de que deseas eliminar la frase '{frase['texto']}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirmacion == QMessageBox.Yes:
            self.window.tree.eliminar_frase(frase["id"])
            self.window.recargar_interfaz_principal()

    def ocultar_de_principal(self, frase_id):
        self.window.tree.cambiar_visibilidad_principal(frase_id, False)
        self.window.recargar_interfaz_principal()

    def mostrar_menu_contextual(self, posicion):
        item = self.window.list_frases.itemAt(posicion)
        if not item:
            return

        fila = self.window.list_frases.row(item)
        frase = self.window.frases[fila]

        menu = QMenu(self.window)
        accion_ocultar = QAction("Ocultar de la lista principal", self.window)

        # Conectar la acción de ocultar
        accion_ocultar.triggered.connect(
            lambda: self.ocultar_de_principal(frase["id"])
        )

        # Agregar solo la acción de ocultar al menú
        menu.addAction(accion_ocultar)

        # Desplegar menú
        menu.exec_(self.window.list_frases.mapToGlobal(posicion))

    def actualizar_interfaz_lista(self):
        self.window.list_frases.clear()
        for f in self.window.frases:
            self.window.list_frases.addItem(f["texto"])
        if self.window.list_frases.count() > 0:
            self.window.list_frases.setCurrentRow(0)

    def procesar_gesto_global(self, gesto):
        # 1. Normalizar gesto
        gesto_str = str(gesto).strip().upper()
        
        # 2. Cargar configuración de gestos
        config_gestos = getattr(self.window, 'config_gestos', {})
        config_gesto = config_gestos.get(gesto_str, {})
        
        if isinstance(config_gesto, dict):
            accion = config_gesto.get("accion", "NINGUNA").upper()
        else:
            accion = str(config_gesto).strip().upper()

        if accion == "NINGUNA":
            return

        disparadores = {gesto_str, accion}


        if self.dialogo_activo and self.dialogo_activo.isVisible():
            list_widget = self.dialogo_activo.list_hijos
            cant_items = list_widget.count()

            if "FLECHA_ABAJO" in disparadores and cant_items > 0:
                fila_actual = max(0, list_widget.currentRow())
                siguiente = (fila_actual + 1) % cant_items
                list_widget.setCurrentRow(siguiente)

            elif "FLECHA_ARRIBA" in disparadores and cant_items > 0:
                fila_actual = max(0, list_widget.currentRow())
                anterior = (fila_actual - 1) % cant_items
                list_widget.setCurrentRow(anterior)

            elif "ACEPTAR" in disparadores:
                self.dialogo_activo.seleccionar_actual()

            elif "CERRAR" in disparadores:
                self.dialogo_activo.reject()

            return

        if getattr(self.window, 'dialogo_abierto', False):
            return


        if "ABRIR_MENU" in disparadores:
            if self.window.isHidden():
                self.window.show()
                self.window.activateWindow()
            else:
                self.window.hide()
            return


        if self.window.isVisible():
            cant_items = self.window.list_frases.count()

            if "FLECHA_ABAJO" in disparadores and cant_items > 0:
                fila_actual = max(0, self.window.list_frases.currentRow())
                siguiente_fila = (fila_actual + 1) % cant_items
                self.window.list_frases.setCurrentRow(siguiente_fila)

            elif "FLECHA_ARRIBA" in disparadores and cant_items > 0:
                fila_actual = max(0, self.window.list_frases.currentRow())
                anterior_fila = (fila_actual - 1) % cant_items
                self.window.list_frases.setCurrentRow(anterior_fila)

            elif "ACEPTAR" in disparadores:
                self.ejecutar_reproduccion_frase()

    def ejecutar_reproduccion_frase(self):
        fila = self.window.list_frases.currentRow()
        if fila < 0 or fila >= len(self.window.frases):
            return
            
        frase = self.window.frases[fila]
        children_ids = frase.get("children", [])

        if children_ids:
            todas_las_frases = self.window.tree.obtener_frases()
            self.dialogo_activo = SubMenuFrasesDialog(frase, todas_las_frases, self.window)
            self.dialogo_activo.exec_()
            self.dialogo_activo = None
        else:
            ruta = frase.get("audio")
            if ruta and os.path.exists(ruta):
                reproducir_audio_directo(ruta)
            else:
                print("No existe el archivo de audio en la ruta:", ruta)

    def _registrar_y_actualizar_frase(self, texto, ruta_audio):
        nueva_frase = self.window.tree.agregar_frase(
            texto=texto,
            audio=ruta_audio,
            mostrar_en_principal=True
        )
        self.window.recargar_interfaz_principal()
        return nueva_frase

    def abrir_configuracion(self):
        self.window.thread.paused = True
        self.window.dialogo_abierto = True

        try:
            texto, ok = QInputDialog.getText(
                self.window,
                "Agregar audio",
                "Escribe la palabra o frase a agregar:"
            )

            if not ok or not texto.strip():
                return

            archivo_audio, _ = QFileDialog.getOpenFileName(
                self.window,
                "Seleccionar Audio",
                "",
                "Archivos de Audio (*.wav *.mp3)"
            )

            if not archivo_audio:
                return

            self._registrar_y_actualizar_frase(texto.strip(), archivo_audio)

            QMessageBox.information(
                self.window,
                "",
                f"La frase '{texto.strip()}' ha sido añadida."
            )

        finally:
            self.window.dialogo_abierto = False
            self.window.thread.paused = False

    def clonar_voz(self):
        if getattr(self.window, "dialogo_abierto", False):
            return

        self.window.dialogo_abierto = True
        
        if hasattr(self.window, "thread") and self.window.thread:
            self.window.thread.paused = True

        try:
            dialogo = DisclaimerDialog(self.window)
            respuesta = dialogo.exec_()

            if respuesta != QDialog.Accepted:
                print("Clonación cancelada por el usuario.")
                return

            archivo, _ = QFileDialog.getOpenFileName(
                self.window,
                "Seleccionar muestra de voz",
                "",
                "Archivos WAV (*.wav)"
            )

            if not archivo:
                return

            voice_id = crear_clon_voz(archivo)

            if voice_id:
                QMessageBox.information(
                    self.window,
                    "Éxito",
                    "Voz clonada correctamente."
                )
            else:
                QMessageBox.warning(
                    self.window,
                    "Error",
                    "No fue posible clonar la voz. Verifica la API Key en config.json y el formato de tu audio."
                )

        finally:
            QApplication.processEvents()
            self.window.dialogo_abierto = False
            
            if hasattr(self.window, "thread") and self.window.thread:
                self.window.thread.paused = False

    def generar_voz(self):
        self.window.thread.paused = True
        self.window.dialogo_abierto = True

        try:
            texto, ok = QInputDialog.getText(
                self.window,
                "Generar audio con voz clonada",
                "Escribe el texto que deseas convertir en audio con tu voz clonada:"
            )

            if not ok or not texto.strip():
                return

            texto_limpio = texto.strip()
            audio_bytes = voice_generator.generar_audio(texto_limpio)

            if not audio_bytes:
                QMessageBox.warning(
                    self.window,
                    "Error",
                    "No se pudo generar el audio. Asegúrate de haber clonado una voz previamente."
                )
                return

            os.makedirs("audios", exist_ok=True)
            nombre_archivo = re.sub(r'[^a-zA-Z0-9]', '_', texto_limpio.lower())[:15]
            ruta_salida = f"audios/{nombre_archivo}.mp3"

            if voice_generator.guardar_audio(audio_bytes, ruta_salida):
                self._registrar_y_actualizar_frase(texto_limpio, ruta_salida)
                voice_generator.reproducir_audio(audio_bytes)

                QMessageBox.information(
                    self.window,
                    "Audio Generado",
                    f"Frase guardada localmente en:\n{ruta_salida}\n\n¡Ya puedes seleccionarla con gestos!"
                )
            else:
                QMessageBox.warning(
                    self.window,
                    "Error",
                    "Se generó el audio pero ocurrió un fallo al intentar guardarlo localmente."
                )

        finally:
            self.window.dialogo_abierto = False
            self.window.thread.paused = False