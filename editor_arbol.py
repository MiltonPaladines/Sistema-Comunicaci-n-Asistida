import json
from PyQt5.QtCore import QLineF, Qt
from PyQt5.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PyQt5.QtWidgets import (
    QAction,
    QGraphicsItem,
    QGraphicsLineItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
)

from tree_manager import TreeManager
from ui_editor_arbol import Ui_MainWindow


# --- LÍNEA DE CONEXIÓN SELECCIONABLE Y ELIMINABLE ---
class ConnectionItem(QGraphicsLineItem):

    def __init__(self, start_node, end_node):
        super().__init__()
        self.start_node = start_node
        self.end_node = end_node

        self.pen_normal = QPen(QColor("#5865F2"), 3)
        self.pen_selected = QPen(QColor("#ED4245"), 4)  # Rojo al seleccionar

        self.setPen(self.pen_normal)
        self.setZValue(-1)

        self.setFlags(
            QGraphicsItem.ItemIsSelectable | QGraphicsItem.ItemIsFocusable
        )
        self.update_position()

    def update_position(self):
        line = QLineF(self.start_node.scenePos(), self.end_node.scenePos())
        self.setLine(line)

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemSelectedChange:
            if value:
                self.setPen(self.pen_selected)
            else:
                self.setPen(self.pen_normal)
        return super().itemChange(change, value)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Delete, Qt.Key_Backspace):
            self.eliminar_conexion()
        else:
            super().keyPressEvent(event)

    def eliminar_conexion(self):
        padre_id = self.start_node.phrase_id
        hijo_id = self.end_node.phrase_id

        frase_padre = self.start_node.editor_window.tree.obtener_frase(
            padre_id
        )
        if frase_padre and "children" in frase_padre:
            if hijo_id in frase_padre["children"]:
                frase_padre["children"].remove(hijo_id)

        if self in self.start_node.connections:
            self.start_node.connections.remove(self)
        if self in self.end_node.connections:
            self.end_node.connections.remove(self)

        self.start_node.actualizar_indicador_conexiones()
        self.end_node.actualizar_indicador_conexiones()

        scene = self.scene()
        if scene:
            scene.removeItem(self)


# --- TARJETA DE FRASE EN EL LIENZO ---
class PhraseNodeItem(QGraphicsRectItem):

    def __init__(self, instance_id, phrase_id, text, audio, editor_window):
        super().__init__(-65, -30, 130, 60)
        self.instance_id = instance_id
        self.phrase_id = phrase_id
        self.texto = text
        self.audio = audio
        self.editor_window = editor_window
        self.connections = []

        self.setBrush(QBrush(QColor("#1E1F22")))
        self.setPen(QPen(QColor("#5865F2"), 2))

        self.setFlags(
            QGraphicsItem.ItemIsMovable
            | QGraphicsItem.ItemIsSelectable
            | QGraphicsItem.ItemIsFocusable
            | QGraphicsItem.ItemSendsGeometryChanges
        )

        self.text_item = QGraphicsSimpleTextItem(text, self)
        self.text_item.setBrush(QBrush(QColor("#FFFFFF")))
        self.text_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
        rect = self.text_item.boundingRect()
        self.text_item.setPos(-rect.width() / 2, -rect.height() / 2 - 10)

        self.info_item = QGraphicsSimpleTextItem("[Sin conexiones]", self)
        self.info_item.setFont(QFont("Segoe UI", 8))

        # Indicador para ver si se muestra en el menú principal
        self.principal_item = QGraphicsSimpleTextItem("", self)
        self.principal_item.setFont(QFont("Segoe UI", 7, QFont.Bold))

        self.actualizar_indicador_conexiones()

    def actualizar_indicador_conexiones(self):
        frase = self.editor_window.tree.obtener_frase(self.phrase_id)
        num_hijos = len(frase.get("children", [])) if frase else 0
        es_principal = (
            frase.get("mostrar_en_principal", True) if frase else True
        )

        # 1. Estado de conexiones
        if num_hijos > 0:
            self.info_item.setText(f"Siguiente: {num_hijos}")
            self.info_item.setBrush(QBrush(QColor("#57F287")))
            if not self.isSelected():
                self.setPen(QPen(QColor("#57F287"), 2))
        else:
            self.info_item.setText("[Sin conexiones]")
            self.info_item.setBrush(QBrush(QColor("#949BA4")))
            if not self.isSelected():
                self.setPen(QPen(QColor("#5865F2"), 2))

        rect_info = self.info_item.boundingRect()
        self.info_item.setPos(-rect_info.width() / 2, 2)

        # 2. Indicador visual de visibilidad en Menú Principal
        if es_principal:
            self.principal_item.setText("★ Menú Principal")
            self.principal_item.setBrush(
                QBrush(QColor("#FEE75C"))
            )  
        else:
            self.principal_item.setText(" Oculto en Principal")
            self.principal_item.setBrush(
                QBrush(QColor("#4E5058"))
            )  

        rect_princ = self.principal_item.boundingRect()
        self.principal_item.setPos(-rect_princ.width() / 2, 16)

    def contextMenuEvent(self, event):
        """Muestra el menú contextual al hacer clic derecho sobre la tarjeta."""
        self.editor_window.mostrar_menu_contextual_nodo(
            self, event.screenPos()
        )

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemPositionChange:
            for conn in self.connections:
                conn.update_position()
        return super().itemChange(change, value)

    def mousePressEvent(self, event):
        if (
            event.button() == Qt.LeftButton
            and event.modifiers() == Qt.ShiftModifier
        ):
            self.editor_window.conectar_nodos_seleccionados(self)
        else:
            super().mousePressEvent(event)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Delete, Qt.Key_Backspace):
            self.eliminar_tarjeta()
        else:
            super().keyPressEvent(event)

    def eliminar_tarjeta(self):
        """Remueve la tarjeta del lienzo visual únicamente (no borra del JSON)."""
        for conn in list(self.connections):
            conn.eliminar_conexion()

        if self.editor_window.nodo_origen_seleccionado == self:
            self.editor_window.nodo_origen_seleccionado = None

        if self.instance_id in self.editor_window.nodos_escena:
            del self.editor_window.nodos_escena[self.instance_id]

        scene = self.scene()
        if scene:
            scene.removeItem(self)


# --- VENTANA PRINCIPAL DEL EDITOR ---
class EditorArbolWindow(QMainWindow):

    def __init__(self, on_save_callback=None, video_thread=None, parent=None):
        super().__init__(parent)

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.on_save_callback = on_save_callback
        self.video_thread = video_thread

        if self.video_thread:
            self.video_thread.paused = True

        self.tree = TreeManager()

        self.scene = QGraphicsScene()
        self.scene.setBackgroundBrush(QBrush(QColor("#2B2D31")))
        self.ui.graphicsView.setScene(self.scene)
        self.ui.graphicsView.setRenderHint(QPainter.Antialiasing)

        self.next_instance_id = 1
        self.nodos_escena = {}
        self.nodo_origen_seleccionado = None

        self.cargar_lista_frases()
        self.cargar_escena_desde_json()
        self.conectar_eventos()

    def guardar(self):
        for inst_id, nodo in self.nodos_escena.items():
            frase = self.tree.obtener_frase(nodo.phrase_id)
            if frase:
                frase["x"] = nodo.pos().x()
                frase["y"] = nodo.pos().y()

        self.tree.guardar()
        print("Árbol de frases guardado exitosamente.")

        if self.on_save_callback:
            self.on_save_callback()

    def closeEvent(self, event):
        if self.video_thread:
            self.video_thread.paused = False
        super().closeEvent(event)

    def cargar_lista_frases(self):
        self.ui.listWidget.clear()
        for frase in self.tree.obtener_frases():
            es_principal = frase.get("mostrar_en_principal", True)
            prefijo = "★ " if es_principal else "  "

            item = QListWidgetItem(f"{prefijo}{frase['texto']}")
            item.setData(Qt.UserRole, frase)
            self.ui.listWidget.addItem(item)

    def cargar_escena_desde_json(self):
        self.scene.clear()
        self.nodos_escena.clear()

        frases = self.tree.obtener_frases()
        ids_relacionados = set()

        for frase in frases:
            frase_id = frase.get("id")
            children = frase.get("children", [])

            if children:
                ids_relacionados.add(frase_id)
                for hijo_id in children:
                    ids_relacionados.add(hijo_id)

        mapa_id_a_nodo = {}

        for index, frase in enumerate(frases):
            frase_id = frase.get("id")

            if frase_id not in ids_relacionados:
                continue

            x = frase.get("x", 120 + (index * 140) % 500)
            y = frase.get("y", 120 + (index // 4) * 90)

            nodo = self.crear_nodo_en_escena(
                phrase_id=frase_id,
                texto=frase["texto"],
                audio=frase.get("audio", ""),
                x=x,
                y=y,
            )

            mapa_id_a_nodo[frase_id] = nodo

        for frase in frases:
            padre_id = frase.get("id")
            nodo_padre = mapa_id_a_nodo.get(padre_id)

            if nodo_padre is None:
                continue

            for hijo_id in frase.get("children", []):
                nodo_hijo = mapa_id_a_nodo.get(hijo_id)

                if nodo_hijo is not None:
                    conn = ConnectionItem(nodo_padre, nodo_hijo)
                    self.scene.addItem(conn)
                    nodo_padre.connections.append(conn)
                    nodo_hijo.connections.append(conn)

            nodo_padre.actualizar_indicador_conexiones()

    def conectar_eventos(self):
        self.ui.listWidget.itemDoubleClicked.connect(self.agregar_nodo)
        self.ui.pushButton.clicked.connect(self.guardar)

        # Permitir clic derecho también en la lista lateral
        self.ui.listWidget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.ui.listWidget.customContextMenuRequested.connect(
            self.mostrar_menu_contextual_lista
        )

    def agregar_nodo(self, item):
        frase_data = item.data(Qt.UserRole)
        if not frase_data:
            return

        pos_x = 120 + (len(self.nodos_escena) * 30) % 250
        pos_y = 120 + (len(self.nodos_escena) * 35) % 250

        self.crear_nodo_en_escena(
            phrase_id=frase_data["id"],
            texto=frase_data["texto"],
            audio=frase_data.get("audio", ""),
            x=pos_x,
            y=pos_y,
        )

    def crear_nodo_en_escena(self, phrase_id, texto, audio, x, y):
        inst_id = self.next_instance_id
        self.next_instance_id += 1

        nodo = PhraseNodeItem(
            instance_id=inst_id,
            phrase_id=phrase_id,
            text=texto,
            audio=audio,
            editor_window=self,
        )
        nodo.setPos(x, y)
        self.scene.addItem(nodo)
        self.nodos_escena[inst_id] = nodo
        return nodo

    def conectar_nodos_seleccionados(self, nodo):
        if self.nodo_origen_seleccionado is None:
            self.nodo_origen_seleccionado = nodo
            nodo.setPen(QPen(QColor("#ED4245"), 3))
            return

        if self.nodo_origen_seleccionado == nodo:
            self.nodo_origen_seleccionado.actualizar_indicador_conexiones()
            self.nodo_origen_seleccionado = None
            return

        padre_id = self.nodo_origen_seleccionado.phrase_id
        hijo_id = nodo.phrase_id

        frase_padre = self.tree.obtener_frase(padre_id)
        frase_hijo = self.tree.obtener_frase(hijo_id)

        hijos_padre = frase_padre.get("children", []) if frase_padre else []
        hijos_hijo = frase_hijo.get("children", []) if frase_hijo else []

        if hijo_id in hijos_padre:
            print(
                f"Ya existe la conexión '{frase_padre['texto']}' ->"
                f" '{frase_hijo['texto']}'"
            )
        elif padre_id in hijos_hijo:
            print(
                "No se puede conectar en reversa:"
                f" '{frase_hijo['texto']}' ya apunta a '{frase_padre['texto']}'"
            )
        else:
            self.tree.agregar_hijo(padre_id, hijo_id)

            conn = ConnectionItem(self.nodo_origen_seleccionado, nodo)
            self.scene.addItem(conn)
            self.nodo_origen_seleccionado.connections.append(conn)
            nodo.connections.append(conn)

            self.nodo_origen_seleccionado.actualizar_indicador_conexiones()
            nodo.actualizar_indicador_conexiones()

        self.nodo_origen_seleccionado.actualizar_indicador_conexiones()
        self.nodo_origen_seleccionado = None


    def mostrar_menu_contextual_nodo(self, nodo_item, posicion_global):
        menu = QMenu(self)

        frase_id = nodo_item.phrase_id
        frase = self.tree.obtener_frase(frase_id)

        if not frase:
            return

        es_visible = frase.get("mostrar_en_principal", True)
        texto_accion = (
            "Ocultar del Menú Principal"
            if es_visible
            else "Mostrar en Menú Principal"
        )

        accion_visibilidad = QAction(texto_accion, self)
        accion_visibilidad.setCheckable(True)
        accion_visibilidad.setChecked(es_visible)
        accion_visibilidad.triggered.connect(
            lambda: self.toggle_visibilidad_menu_principal(
                frase_id, not es_visible
            )
        )


        accion_eliminar = QAction("Eliminar frase permanentemente", self)
        accion_eliminar.triggered.connect(
            lambda: self.confirmar_y_eliminar_frase(frase_id)
        )

        menu.addAction(accion_visibilidad)
        menu.addSeparator()
        menu.addAction(accion_eliminar)

        menu.exec_(posicion_global)

    def mostrar_menu_contextual_lista(self, posicion):
        item = self.ui.listWidget.itemAt(posicion)
        if not item:
            return

        frase_data = item.data(Qt.UserRole)
        if not frase_data:
            return

        frase_id = frase_data.get("id")
        frase = self.tree.obtener_frase(frase_id)
        if not frase:
            return

        es_visible = frase.get("mostrar_en_principal", True)
        texto_accion = (
            "Ocultar del Menú Principal"
            if es_visible
            else "Mostrar en Menú Principal"
        )

        menu = QMenu(self)

        accion_visibilidad = QAction(texto_accion, self)
        accion_visibilidad.triggered.connect(
            lambda: self.toggle_visibilidad_menu_principal(
                frase_id, not es_visible
            )
        )

        accion_eliminar = QAction("Eliminar frase permanentemente", self)
        accion_eliminar.triggered.connect(
            lambda: self.confirmar_y_eliminar_frase(frase_id)
        )

        menu.addAction(accion_visibilidad)
        menu.addSeparator()
        menu.addAction(accion_eliminar)

        menu.exec_(self.ui.listWidget.mapToGlobal(posicion))

    def confirmar_y_eliminar_frase(self, frase_id):
        frase = self.tree.obtener_frase(frase_id)
        if not frase:
            return

        # Confirmación de seguridad
        respuesta = QMessageBox.question(
            self,
            "Confirmar eliminación",
            f"¿Estás seguro de eliminar la frase '{frase['texto']}'?\n\nEsta acción borrará la frase y su archivo de audio local permanentemente.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if respuesta == QMessageBox.Yes:
            # 1. Llamar al método de TreeManager (borra del json y archivo de audio)
            if self.tree.eliminar_frase(frase_id):
                # 2. Recargar toda la escena visual para limpiar nodos y conexiones rotas
                self.cargar_escena_desde_json()

                # 3. Recargar la lista lateral de frases
                self.cargar_lista_frases()

                # 4. Notificar a MainWindow para refrescar la vista principal
                if self.on_save_callback:
                    self.on_save_callback()

    def toggle_visibilidad_menu_principal(self, frase_id, nuevo_estado):
        # 1. Guardar el nuevo estado en el JSON mediante TreeManager
        self.tree.cambiar_visibilidad_principal(frase_id, nuevo_estado)

        # 2. Refrescar los nodos que están en el lienzo
        for nodo in self.nodos_escena.values():
            if nodo.phrase_id == frase_id:
                nodo.actualizar_indicador_conexiones()

        # 3. Refrescar la lista de frases de la izquierda
        self.cargar_lista_frases()

        # 4. Notificar a MainWindow
        if self.on_save_callback:
            self.on_save_callback()