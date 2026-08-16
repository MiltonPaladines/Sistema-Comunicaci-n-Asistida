import cv2
import time
import json
import os
import math  
from enum import Enum
import mediapipe as mp
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtGui import QImage

class Estado(Enum):
    ESPERA = 0
    ESCUCHANDO = 1
    DIALOGO = 2

class VideoThread(QThread):
    change_pixmap_signal = pyqtSignal(QImage)
    cambio_estado_signal = pyqtSignal(str)
    gesture_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.paused = False
        self._run_flag = True
        
        self.estado = Estado.ESPERA
        self.enviar_video = True

        # Tiempos para guiños sostenidos
        self.inicio_guiño_izq = None
        self.inicio_guiño_der = None
        self.tiempo_sostenido = 3.0  # 3 segundos
        
        self.ultimo_gesto_tiempo = 0
        self.cooldown_gestos = 0.8
        
        # Valores de calibración iniciales (ojos abiertos)
        self.base_giro = 0.5
        self.base_boca = 10.0
        self.base_ojo_izq = 8.0
        self.base_ojo_der = 8.0
        self.base_inclinacion = 0.0  # Grados de inclinación base
        
        self.actual_proporcion_giro = 0.5
        self.actual_dist_boca = 10.0
        self.actual_dist_ojo_izq = 8.0
        self.actual_dist_ojo_der = 8.0
        self.actual_inclinacion = 0.0

        # Cargar detectores de MediaPipe
        self.mp_face_mesh = mp.solutions.face_mesh
        self.detector = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5
        )

        self.mp_hands = mp.solutions.hands
        self.detector_manos = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.6
        )

        # Cargar configuración de gestos y sensibilidades
        self.config_gestos = self.cargar_config_gestos()

    def detectar_gesto_mano(self, landmarks_mano):
        """Evalúa si la mano forma Piedra, Papel o Tijera"""
        dedos = []
        ids_puntas = [8, 12, 16, 20]
        ids_bases = [6, 10, 14, 18]

        for punta, base in zip(ids_puntas, ids_bases):
            dedos.append(landmarks_mano[punta].y < landmarks_mano[base].y)

        if not any(dedos):
            return "MANO_PIEDRA"
        elif all(dedos):
            return "MANO_PAPEL"
        elif dedos[0] and dedos[1] and not dedos[2] and not dedos[3]:
            return "MANO_TIJERA"
        
        return None

    def cargar_config_gestos(self):
        """Carga los gestos y sus sensibilidades desde config_gestos.json"""
        if os.path.exists("config_gestos.json"):
            try:
                with open("config_gestos.json", "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print("Error al cargar config_gestos.json en VideoThread:", e)
        
        return {
            "BOCA": {"accion": "ACEPTAR", "sensibilidad": 10.0},
            "GIRO_IZQUIERDO": {"accion": "ABRIR_MENU", "sensibilidad": 0.07},
            "GIRO_DERECHO": {"accion": "FLECHA_ABAJO", "sensibilidad": 0.07},
            "INCLINACION_IZQUIERDA": {"accion": "NINGUNA", "sensibilidad": 15.0}, # Grados
            "INCLINACION_DERECHA": {"accion": "NINGUNA", "sensibilidad": 15.0},   # Grados
            "OJO_IZQUIERDO_3S": {"accion": "NINGUNA", "sensibilidad": 4.0},
            "OJO_DERECHO_3S": {"accion": "NINGUNA", "sensibilidad": 4.0},
            "MANO_PIEDRA": {"accion": "NINGUNA", "sensibilidad": 1.0},
            "MANO_PAPEL": {"accion": "NINGUNA", "sensibilidad": 1.0},
            "MANO_TIJERA": {"accion": "NINGUNA", "sensibilidad": 1.0}
        }

    def actualizar_configuracion(self, nueva_config):
        self.config_gestos = nueva_config

    def iniciar_escucha(self, giro_base=0.5, boca_base=10.0, ojo_izq_base=8.0, ojo_der_base=8.0, inclinacion_base=0.0):
        self.base_giro = giro_base
        self.base_boca = boca_base
        self.base_ojo_izq = max(2.0, ojo_izq_base)
        self.base_ojo_der = max(2.0, ojo_der_base)
        self.base_inclinacion = inclinacion_base
        self.estado = Estado.ESCUCHANDO
        self.cambio_estado_signal.emit("ESCUCHANDO GESTOS")

    def run(self):
        cap = cv2.VideoCapture(0)
        
        PERFIL_IZQ = 234
        PERFIL_DER = 454
        NARIZ = 4
        LABIO_SUPERIOR = 13   
        LABIO_INFERIOR = 14   
        
        # Puntos de los ojos para detectar inclinación
        OJO_IZQ_CORNER = 33
        OJO_DER_CORNER = 263

        while self._run_flag and cap.isOpened():
            if self.paused:
                time.sleep(0.03)
                continue

            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            proporcion_giro = None
            dist_boca = None
            dist_ojo_izq = None
            dist_ojo_der = None
            angulo_inclinacion = None
            gesto_mano_detectado = None

            # --- 1. PROCESAR MÁSCARA FACIAL ---
            results_face = self.detector.process(rgb)
            if results_face.multi_face_landmarks:
                lm = results_face.multi_face_landmarks[0].landmark

                # Giro
                x_izq = lm[PERFIL_IZQ].x * w
                x_der = lm[PERFIL_DER].x * w
                x_nariz = lm[NARIZ].x * w
                ancho_cara = max(1, x_der - x_izq)
                proporcion_giro = (x_nariz - x_izq) / ancho_cara
                self.actual_proporcion_giro = proporcion_giro

                # Boca
                ly_sup = lm[LABIO_SUPERIOR].y * h
                ly_inf = lm[LABIO_INFERIOR].y * h
                dist_boca = abs(ly_inf - ly_sup)
                self.actual_dist_boca = dist_boca

                # Párpados Ojo Izquierdo
                y_ojo_izq_sup = lm[386].y * h
                y_ojo_izq_inf = lm[374].y * h
                dist_ojo_izq = abs(y_ojo_izq_inf - y_ojo_izq_sup)
                self.actual_dist_ojo_izq = dist_ojo_izq

                # Párpados Ojo Derecho
                y_ojo_der_sup = lm[159].y * h
                y_ojo_der_inf = lm[145].y * h
                dist_ojo_der = abs(y_ojo_der_inf - y_ojo_der_sup)
                self.actual_dist_ojo_der = dist_ojo_der

                # Inclinación (Roll) - Ángulo de la cabeza hacia los hombros
                pt_izq_x, pt_izq_y = lm[OJO_IZQ_CORNER].x * w, lm[OJO_IZQ_CORNER].y * h
                pt_der_x, pt_der_y = lm[OJO_DER_CORNER].x * w, lm[OJO_DER_CORNER].y * h
                
                delta_x = pt_der_x - pt_izq_x
                delta_y = pt_der_y - pt_izq_y
                angulo_inclinacion = math.degrees(math.atan2(delta_y, delta_x))
                self.actual_inclinacion = angulo_inclinacion

                if self.enviar_video:
                    cv2.circle(frame, (int(x_nariz), int(lm[NARIZ].y * h)), 4, (0, 255, 0), -1)
                    cv2.circle(frame, (int(lm[LABIO_SUPERIOR].x * w), int(ly_sup)), 3, (255, 0, 0), -1)
                    cv2.circle(frame, (int(lm[LABIO_INFERIOR].x * w), int(ly_inf)), 3, (255, 0, 0), -1)
                    # Línea visual que une los ojos para indicar inclinación
                    cv2.line(frame, (int(pt_izq_x), int(pt_izq_y)), (int(pt_der_x), int(pt_der_y)), (0, 255, 255), 2)

            # --- 2. PROCESAR MANOS ---
            results_hands = self.detector_manos.process(rgb)
            if results_hands.multi_hand_landmarks:
                mano_landmarks = results_hands.multi_hand_landmarks[0].landmark
                gesto_mano_detectado = self.detectar_gesto_mano(mano_landmarks)

            # --- 3. EVALUACIÓN Y EMISIÓN DE GESTOS ---
            if self.estado == Estado.ESCUCHANDO:
                tiempo_actual = time.time()

                # A. EVALUACIÓN DE OJOS (Guiño sostenido durante 3s)
                if dist_ojo_izq is not None and dist_ojo_der is not None:
                    ojo_izq_cerrado = dist_ojo_izq < (self.base_ojo_izq * 0.45)
                    ojo_der_cerrado = dist_ojo_der < (self.base_ojo_der * 0.45)

                    if ojo_izq_cerrado and not ojo_der_cerrado:
                        if self.inicio_guiño_izq is None:
                            self.inicio_guiño_izq = tiempo_actual
                        elif (tiempo_actual - self.inicio_guiño_izq) >= self.tiempo_sostenido:
                            self.gesture_signal.emit("OJO_IZQUIERDO_3S")
                            self.inicio_guiño_izq = None
                    else:
                        self.inicio_guiño_izq = None

                    if ojo_der_cerrado and not ojo_izq_cerrado:
                        if self.inicio_guiño_der is None:
                            self.inicio_guiño_der = tiempo_actual
                        elif (tiempo_actual - self.inicio_guiño_der) >= self.tiempo_sostenido:
                            self.gesture_signal.emit("OJO_DERECHO_3S")
                            self.inicio_guiño_der = None
                    else:
                        self.inicio_guiño_der = None

                # B. EVALUACIÓN DE GESTOS RÁPIDOS (Sujetos al cooldown)
                if (tiempo_actual - self.ultimo_gesto_tiempo) > self.cooldown_gestos:
                    sens_boca = float(self.config_gestos.get("BOCA", {}).get("sensibilidad", 10.0))
                    sens_izq = float(self.config_gestos.get("GIRO_IZQUIERDO", {}).get("sensibilidad", 0.07))
                    sens_der = float(self.config_gestos.get("GIRO_DERECHO", {}).get("sensibilidad", 0.07))
                    sens_incl_izq = float(self.config_gestos.get("INCLINACION_IZQUIERDA", {}).get("sensibilidad", 15.0))
                    sens_incl_der = float(self.config_gestos.get("INCLINACION_DERECHA", {}).get("sensibilidad", 15.0))

                    if sens_izq >= 0.5: sens_izq = 0.07
                    if sens_der >= 0.5: sens_der = 0.07

                    # Prioridad 1: Boca
                    if dist_boca is not None and dist_boca > (self.base_boca + sens_boca):
                        self.gesture_signal.emit("BOCA")
                        self.ultimo_gesto_tiempo = tiempo_actual
                    
                    # Prioridad 2: Giro Izquierda
                    elif proporcion_giro is not None and proporcion_giro < (self.base_giro - sens_izq):
                        self.gesture_signal.emit("GIRO_IZQUIERDO")
                        self.ultimo_gesto_tiempo = tiempo_actual
                        
                    # Prioridad 3: Giro Derecha
                    elif proporcion_giro is not None and proporcion_giro > (self.base_giro + sens_der):
                        self.gesture_signal.emit("GIRO_DERECHO")
                        self.ultimo_gesto_tiempo = tiempo_actual

                    # Prioridad 4: Inclinación Cabeza hacia la Izquierda
                    elif angulo_inclinacion is not None and angulo_inclinacion < (self.base_inclinacion - sens_incl_izq):
                        self.gesture_signal.emit("INCLINACION_IZQUIERDA")
                        self.ultimo_gesto_tiempo = tiempo_actual

                    # Prioridad 5: Inclinación Cabeza hacia la Derecha
                    elif angulo_inclinacion is not None and angulo_inclinacion > (self.base_inclinacion + sens_incl_der):
                        self.gesture_signal.emit("INCLINACION_DERECHA")
                        self.ultimo_gesto_tiempo = tiempo_actual

                    # Prioridad 6: Gestos de Manos
                    elif gesto_mano_detectado is not None:
                        self.gesture_signal.emit(gesto_mano_detectado)
                        self.ultimo_gesto_tiempo = tiempo_actual

            # Transmisión del cuadro a la interfaz
            if self.enviar_video:
                qt_image = QImage(rgb.data, w, h, QImage.Format_RGB888)
                self.change_pixmap_signal.emit(qt_image)

        cap.release()

    def stop(self):
        self._run_flag = False
        self.wait()