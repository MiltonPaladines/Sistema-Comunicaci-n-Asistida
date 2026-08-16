import pygame

def reproducir_audio_directo(ruta_archivo):
    try:
        # Aseguramos que el mixer de pygame esté inicializado
        if not pygame.mixer.get_init():
            pygame.mixer.init()
            
        # Cargamos y reproducimos de manera segura cualquier formato (.mp3 o .wav)
        pygame.mixer.music.load(ruta_archivo)
        pygame.mixer.music.play()
    except Exception as e:
        print(f"Error al reproducir el archivo {ruta_archivo}: {e}")