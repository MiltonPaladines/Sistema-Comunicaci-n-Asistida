import io
import os
import json
import pygame

CONFIG_FILE = "config.json"

# Inicializar el mixer de pygame para evitar fallos de reproducción
try:
    pygame.mixer.init()
except Exception as e:
    print("Advertencia: No se pudo inicializar pygame.mixer:", e)

def cargar_config():
    if not os.path.exists(CONFIG_FILE):
        # Creamos una plantilla si no existe
        plantilla = {
            "api_key": "",
            "voice_id": ""
        }
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(plantilla, f, indent=4)
        return plantilla

    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            # Si el archivo está corrupto o vacío, lo reiniciamos
            return {"api_key": "", "voice_id": ""}

def guardar_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=4)

def generar_audio(texto):

    from elevenlabs.client import ElevenLabs
    
    config = cargar_config()
    api_key = config.get("api_key", "")
    voice_id = config.get("voice_id", "")

    if not api_key or api_key == "":
        print("Configura una API Key válida en config.json.")
        return None

    if not voice_id:
        print("No hay una voz (VOICE_ID) configurada para generar audio.")
        return None

    try:
        client = ElevenLabs(api_key=api_key)
        
        audio_iterator = client.text_to_speech.convert(
            voice_id=voice_id,
            text=texto,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128"
        )

        audio_bytes = b"".join(audio_iterator)
        return audio_bytes

    except Exception as e:
        print("Error generando audio en ElevenLabs:", e)
        return None


def reproducir_audio(audio_bytes):
    if audio_bytes is None:
        return
    try:
        pygame.mixer.music.load(io.BytesIO(audio_bytes))
        pygame.mixer.music.play()
    except Exception as e:
        print("Error reproduciendo audio:", e)

def guardar_audio(audio_bytes, ruta):
    if audio_bytes is None:
        return False
    try:
        carpeta = os.path.dirname(ruta)
        if carpeta:
            os.makedirs(carpeta, exist_ok=True)

        with open(ruta, "wb") as f:
            f.write(audio_bytes)
        return True
    except Exception as e:
        print("Error guardando audio:", e)
        return False

def generar_vista_previa(texto):
    audio = generar_audio(texto)
    if audio:
        reproducir_audio(audio)
    return audio