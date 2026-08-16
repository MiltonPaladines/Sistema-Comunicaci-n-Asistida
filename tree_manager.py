import json
import os
from pathlib import Path


class TreeManager:

    def __init__(self, json_path="frases.json"):
        self.json_path = json_path
        self.frases = []
        # Definimos la carpeta de audios
        self.audios_dir = Path("./audios")

        self.cargar()

    def cargar(self):
        if not os.path.exists(self.json_path):
            self.frases = []
            return

        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                datos = json.load(f)

            if isinstance(datos, list):
                self.frases = datos
            else:
                self.frases = []

        except Exception as e:
            print("Error al cargar frases:", e)
            self.frases = []

    def guardar(self):
        try:
            with open(self.json_path, "w", encoding="utf-8") as f:
                json.dump(
                    self.frases, f, indent=4, ensure_ascii=False
                )

            return True

        except Exception as e:
            print("Error al guardar frases:", e)
            return False

 

    def obtener_nueva_id(self):
    
        ids = []

        for frase in self.frases:
            frase_id = frase.get("id")

            if isinstance(frase_id, int):
                ids.append(frase_id)

        return max(ids, default=0) + 1



    def obtener_frases(self):
     
        return self.frases

    def obtener_frases_principales(self):
       
        return [
            frase
            for frase in self.frases
            if frase.get(
                "mostrar_en_principal", True
            )  # Por defecto True para compatibilidad
        ]

    def cambiar_visibilidad_principal(self, phrase_id, visible: bool):
       
        frase = self.obtener_frase(phrase_id)
        if frase:
            frase["mostrar_en_principal"] = visible
            self.guardar()
            return True
        return False

    def obtener_frase(self, phrase_id):
        for frase in self.frases:
            if frase.get("id") == phrase_id:
                return frase

        return None

    def agregar_frase(
        self,
        texto,
        audio=None,
        x=120.0,
        y=120.0,
        mostrar_en_principal=True,  # Nuevo parámetro con valor por defecto
    ):
        nueva_frase = {
            "id": self.obtener_nueva_id(),
            "texto": texto,
            "audio": audio,
            "children": [],
            "x": x,
            "y": y,
            "mostrar_en_principal": mostrar_en_principal,  # Campo en la estructura
        }

        self.frases.append(nueva_frase)
        self.guardar()
        return nueva_frase

    def eliminar_frase(self, phrase_id):
        
        frase = self.obtener_frase(phrase_id)

        if frase is None:
            return False

        # 1. BORRAR EL ARCHIVO DE AUDIO FÍSICO SI EXISTE
        nombre_audio = frase.get("audio")

        if nombre_audio:
            # Extraer solo el nombre del archivo si venía con carpetas previas
            nombre_limpio = Path(nombre_audio).name
            ruta_audio = self.audios_dir / nombre_limpio

            print(f"Intentando eliminar audio en: {ruta_audio.resolve()}")

            if ruta_audio.exists():
                try:
                    os.remove(ruta_audio)
                    print(
                        f"Audio físico eliminado correctamente: {ruta_audio}"
                    )
                except Exception as e:
                    print(f"Error al intentar eliminar el archivo: {e}")
            else:
                print(
                    f"El archivo de audio NO existe en la ruta: {ruta_audio.resolve()}"
                )

        # 2. Eliminar la frase de la lista principal
        self.frases.remove(frase)

        # 3. Eliminar referencias hacia ella como hija de otras frases
        for otra_frase in self.frases:
            children = otra_frase.get("children", [])
            if phrase_id in children:
                children.remove(phrase_id)

        # 4. Guardar los cambios en el archivo frases.json
        self.guardar()

        return True

    def editar_frase(self, phrase_id, nuevo_texto):
        frase = self.obtener_frase(phrase_id)

        if frase is None:
            return False

        frase["texto"] = nuevo_texto

        self.guardar()

        return True



    def obtener_hijos(self, phrase_id):
        frase = self.obtener_frase(phrase_id)

        if frase is None:
            return []

        hijos = []

        for hijo_id in frase.get("children", []):
            hijo = self.obtener_frase(hijo_id)

            if hijo:
                hijos.append(hijo)

        return hijos

    def obtener_raices(self):
        hijos = set()

        for frase in self.frases:
            hijos.update(frase.get("children", []))

        raices = []

        for frase in self.frases:
            if frase.get("id") not in hijos:
                raices.append(frase)

        return raices

    def agregar_hijo(self, padre_id, hijo_id):
        padre = self.obtener_frase(padre_id)

        if padre is None:
            return False

        # Evitar que una frase sea hija de sí misma
        if padre_id == hijo_id:
            return False

        # Comprobar que el hijo exista
        if self.obtener_frase(hijo_id) is None:
            return False

        children = padre.setdefault("children", [])

        if hijo_id not in children:
            children.append(hijo_id)

        self.guardar()

        return True

    def eliminar_hijo(self, padre_id, hijo_id):
        padre = self.obtener_frase(padre_id)

        if padre is None:
            return False

        children = padre.get("children", [])

        if hijo_id in children:
            children.remove(hijo_id)

        self.guardar()

        return True

    def sincronizar_desde_subida(self, nuevas_frases, audios_subidos_nombres):
 
       
        # 1. Obtener la lista de nombres de audios en la nueva subida
        #    (tanto en el JSON subido como los archivos que el usuario dejó)
        audios_validos = set(audios_subidos_nombres)

        # 2. Recorrer todos los archivos actuales de la carpeta 'audios' en el servidor/app
        if self.audios_dir.exists():
            for archivo in self.audios_dir.iterdir():
                if archivo.is_file():
                    # Si el archivo en la base NO está entre los audios que el usuario dejó, SE ELIMINA
                    if archivo.name not in audios_validos:
                        try:
                            os.remove(archivo)
                            print(
                                "Audio eliminado de la base por sincronización:"
                                f" {archivo.name}"
                            )
                        except Exception as e:
                            print(f"No se pudo eliminar {archivo.name}: {e}")

        # 3. Reemplazar la lista de frases por la nueva
        self.frases = nuevas_frases

        # 4. Guardar los cambios en el JSON
        self.guardar()
        print("Base de datos sincronizada correctamente con los cambios.")