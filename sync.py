import os
from supabase import create_client, Client

# Inicializar cliente de Supabase
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

BUCKET_NAME = "audios"  # Nombre del bucket en Supabase Storage


def sincronizar_audios_supabase(audios_validos_nuevos: list):

    try:
        # 1. Obtener la lista de todos los archivos que existen actualmente en el Bucket de Supabase
        archivos_en_storage = supabase.storage.from_(BUCKET_NAME).list()

        if not archivos_en_storage:
            print("El bucket de Supabase está vacío.")
            return

        # Extraer solo los nombres de los archivos
        nombres_en_storage = [item["name"] for item in archivos_en_storage]

        # 2. Identificar los audios obsoletos 
        audios_a_eliminar = [
            nombre
            for nombre in nombres_en_storage
            if nombre not in audios_validos_nuevos
        ]

        # 3. Si hay audios viejos, enviamos la orden de eliminación a Supabase
        if audios_a_eliminar:
            print(f"Eliminando de Supabase Storage: {audios_a_eliminar}")
            respuesta = supabase.storage.from_(BUCKET_NAME).remove(
                audios_a_eliminar
            )
            print("Audios viejos eliminados con éxito de Supabase Storage.")
        else:
            print(
                "Supabase Storage ya está sincronizado."
            )

    except Exception as e:
        print(f"Error al sincronizar con Supabase Storage: {e}")