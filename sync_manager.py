import json
from pathlib import Path
from supabase import Client, create_client

SUPABASE_URL = ""
SUPABASE_KEY = ""


class SyncManager:

    def __init__(self, base_path="./"):
        self.supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        self.base_path = Path(base_path)
        self.audios_dir = self.base_path / "audios"

        self.gestos_file = self.base_path / "config_gestos.json"
        self.frases_file = self.base_path / "frases.json"
        self.bucket_name = "audios"

        self.audios_dir.mkdir(parents=True, exist_ok=True)

    def subir_a_la_nube(self, user_id: str):
        
        if not user_id:
            return False, "Usuario no autenticado."

        try:
            # 1. Leer JSON de Gestos
            datos_gestos = {}
            if self.gestos_file.exists():
                with open(self.gestos_file, "r", encoding="utf-8") as f:
                    datos_gestos = json.load(f)

            # 2. Leer JSON de Frases
            datos_frases = []
            if self.frases_file.exists():
                with open(self.frases_file, "r", encoding="utf-8") as f:
                    datos_frases = json.load(f)

            # 3. Guardar en PostgreSQL usando el UUID
            self.supabase.table("usuarios_config").upsert(
                {
                    "usuario_id": user_id,
                    "config_gestos": datos_gestos,
                    "frases_arbol": datos_frases,
                }
            ).execute()

  
            # Obtener archivos locales actuales en la PC
            archivos_audio_locales = list(
                self.audios_dir.glob("*.mp3")
            ) + list(self.audios_dir.glob("*.wav"))
            nombres_locales = {p.name for p in archivos_audio_locales}

            # Consultar archivos almacenados en la carpeta del usuario en Supabase Storage
            archivos_remotos = self.supabase.storage.from_(
                self.bucket_name
            ).list(user_id)

            # Identificar los archivos remotos que ya NO existen localmente
            paths_remotos_a_eliminar = []
            for item in archivos_remotos:
                nombre_remoto = item.get("name")
                if nombre_remoto and nombre_remoto not in nombres_locales:
                    # Supabase Storage necesita la ruta completa dentro del bucket (incluyendo el user_id)
                    paths_remotos_a_eliminar.append(f"{user_id}/{nombre_remoto}")

            # Si hay audios borrados en local, los eliminamos también de Supabase
            if paths_remotos_a_eliminar:
                print(
                    f"Eliminando de Supabase Storage: {paths_remotos_a_eliminar}"
                )
                self.supabase.storage.from_(self.bucket_name).remove(
                    paths_remotos_a_eliminar
                )

   
            for audio_path in archivos_audio_locales:
                nombre_archivo = audio_path.name
                path_remoto = f"{user_id}/{nombre_archivo}"

                content_type = (
                    "audio/mpeg"
                    if audio_path.suffix == ".mp3"
                    else "audio/wav"
                )

                with open(audio_path, "rb") as f:
                    self.supabase.storage.from_(self.bucket_name).upload(
                        path=path_remoto,
                        file=f,
                        file_options={
                            "content-type": content_type,
                            "upsert": "true",
                        },
                    )

            return True, "Datos guardados con éxito"

        except Exception as e:
            return False, f"Error al guardar: {str(e)}"

    def descargar_de_la_nube(self, user_id: str):
        """Descarga JSONs y audios pertenecientes al UUID del usuario."""
        if not user_id:
            return False, "Usuario no autenticado."

        try:
            # 1. Descargar registros de la DB
            res = (
                self.supabase.table("usuarios_config")
                .select("config_gestos, frases_arbol")
                .eq("usuario_id", user_id)
                .execute()
            )

            if res.data:
                registro = res.data[0]

                if registro.get("config_gestos"):
                    with open(
                        self.gestos_file, "w", encoding="utf-8"
                    ) as f:
                        json.dump(
                            registro["config_gestos"],
                            f,
                            indent=4,
                            ensure_ascii=False,
                        )

                if registro.get("frases_arbol"):
                    with open(
                        self.frases_file, "w", encoding="utf-8"
                    ) as f:
                        json.dump(
                            registro["frases_arbol"],
                            f,
                            indent=4,
                            ensure_ascii=False,
                        )

            # 2. Descargar audios de la carpeta '/audios/UUID/'
            archivos_remotos = self.supabase.storage.from_(
                self.bucket_name
            ).list(user_id)

            for item in archivos_remotos:
                nombre_audio = item["name"]
                path_remoto = f"{user_id}/{nombre_audio}"
                path_destino_local = self.audios_dir / nombre_audio

                bytes_audio = self.supabase.storage.from_(
                    self.bucket_name
                ).download(path_remoto)

                with open(path_destino_local, "wb") as f:
                    f.write(bytes_audio)

            return True, "Configuración y audios descargados"

        except Exception as e:
            return False, f"Error al descargar: {str(e)}"