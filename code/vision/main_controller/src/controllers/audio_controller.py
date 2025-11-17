import asyncio
import threading
import pygame

class AudioManager:
    def __init__(self):
        pygame.mixer.init()
        self.sfx = {}
        self.music = {}
        self.lock = threading.RLock()
        self.music_channel = pygame.mixer.Channel(0)

    # -----------------------------
    # MUSIC METHODS
    # -----------------------------
    def load_music(self, key: str, path: str):
        """Register a music file path (MP3/WAV)."""
        with self.lock:
            self.music[key] = path

    def start_music(self, key: str, loop: bool = True):
        """Play background music. Can be stopped or looped."""
        with self.lock:
            if key not in self.music:
                raise KeyError(f"Music '{key}' not loaded")
            path = self.music[key]

        pygame.mixer.music.load(path)
        pygame.mixer.music.play(-1 if loop else 0)

    def stop_music(self):
        """Stop background music immediately."""
        pygame.mixer.music.stop()

    # -----------------------------
    # SFX METHODS
    # -----------------------------
    def load_sound(self, key: str, path: str):
        """Load a WAV/OGG sound effect."""
        with self.lock:
            self.sfx[key] = pygame.mixer.Sound(path)

    def play_sound(self, key: str):
        """Play SFX synchronously in a separate thread."""
        with self.lock:
            if key not in self.sfx:
                raise KeyError(f"SFX '{key}' not loaded")
            sound = self.sfx[key]

        t = threading.Thread(target=sound.play, daemon=True)
        t.start()
        return t

    async def play_sound_async(self, key: str):
        """Play SFX asynchronously"""
        with self.lock:
            if key not in self.sfx:
                raise KeyError(f"SFX '{key}' not loaded")
            sound = self.sfx[key]

        # Use asyncio to run in thread
        return asyncio.create_task(asyncio.to_thread(sound.play))