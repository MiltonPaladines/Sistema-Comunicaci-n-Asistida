import os
from io import BytesIO
from elevenlabs.client import ElevenLabs
from voice_generator import cargar_config, guardar_config

def crear_clon_voz(ruta_muestra):
    if not os.path.exists(ruta_muestra):
        print("No existe el archivo de muestra.")
        return None

    config = cargar_config()
    api_key = config.get("api_key", "")
    
    if not api_key or api_key == "":
        print("Error: No hay una API Key válida configurada en config.json")
        return None

    try:
        # Inicializar el cliente tal como lo pide la documentación oficial
        client = ElevenLabs(api_key=api_key)
        
        # Leemos el archivo físico de audio y lo convertimos a BytesIO
        with open(ruta_muestra, "rb") as f:
            archivo_bytes = BytesIO(f.read())
        
        print("Subiendo muestra de voz a ElevenLabs...")
        
        # Llamada exacta a la API estructurada según tu ejemplo de la documentación
        voice = client.voices.ivc.create(
            name="Mi Voz Clonada",
            description="Voz clonada para el proyecto de comunicación",
            files=[archivo_bytes]
        )

        print("Voz clonada de manera exitosa")
        
        # Guardar automáticamente el nuevo ID en config.json
        config["voice_id"] = voice.voice_id
        guardar_config(config)
        
        return voice.voice_id

    except Exception as e:
        print("Error al clonar voz:", e)
        return None