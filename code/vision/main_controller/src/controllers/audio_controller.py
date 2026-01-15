import threading
import time
from utils.constants import AudioMusic, AudioSounds
import pygame
from typing import Type
class AudioController:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(AudioController, cls).__new__(cls)
        return cls._instance

    def __init__(self, enabled: bool = True):
        """
        Initializes the audio controller.
        Args:
            enabled (bool): Whether to enable audio functionality.
        """
        self.audio_available = True
        if enabled: 
            try:
                # This is needed to work with audio of a raspberry pi
                pygame.mixer.init(48000, -16, 1, 1024)
                self.music_channel = pygame.mixer.Channel(0)
            except pygame.error as e:
                print(f"[AudioController] - Audio device not found: {e}")
                self.audio_available = False
        else:
            self.audio_available = False

        self.sfx = {}
        self.music = {}
        self.lock = threading.RLock()

    
    # MUSIC METHODS
    def load_music(self, key: AudioMusic | str, path: str):
        key = self._normalize_enum(key, AudioMusic)

        if not self.audio_available:
            return
        with self.lock:
            self.music[key] = path

    def start_music(self, key: AudioMusic | str, loop: bool = False):
        """
        Play background music.
        Args:
            key (AudioMusic): The music key. (Must be of type AudioMusic)
            loop (bool): Whether to loop the music indefinitely.
        
        """
        key = self._normalize_enum(key, AudioMusic)
        if not self.audio_available:
            return
        with self.lock:
            if key not in self.music:
                raise KeyError(f"Music '{key}' not loaded")
            path = self.music[key]

        pygame.mixer.music.load(path)
        pygame.mixer.music.play(-1 if loop else 0)

    def stop_music(self):
        """Stops all music playback."""
        if not self.audio_available:
            return
        pygame.mixer.music.stop()

    # SFX METHODS
    def load_sound(self, key: AudioSounds, path: str):
        """
        Load a WAV/MP3 sound effect.
        Args:
            key (AudioSounds): The sound effect key. (Must be of type AudioSounds)
            path (str): The path to the sound effect file.
        """
        if not isinstance(key, AudioSounds):
            raise TypeError("Expected AudioSounds enum")
        
        if not self.audio_available:
            return
        with self.lock:
            self.sfx[key] = pygame.mixer.Sound(path)

    def play_sound(self, key: AudioSounds, blocking: bool = False):
        """
        Play a sound either blocking or non-blocking.
        Args:
            key (AudioSounds): The sound effect key. (Must be of type AudioSounds)
            blocking (bool): Whether to block until the sound finishes playing. Default is False.
        """
        if not isinstance(key, AudioSounds):
            raise TypeError("Expected AudioSounds enum")
        
        if not self.audio_available:
            return
        with self.lock:
            if key not in self.sfx:
                raise KeyError(f"SFX '{key}' not loaded")
            sound = self.sfx[key]

        if blocking:
            channel = sound.play()
            while channel.get_busy():
                time.sleep(0.01)
        else:
            sound.play()

    def _normalize_enum(self, value: AudioMusic | str, enum_type: Type[AudioMusic]) -> AudioMusic:
        if isinstance(value, enum_type):
            return value
        if isinstance(value, str):
            try:
                return enum_type(value)
            except ValueError:
                raise ValueError(
                    f"Invalid {enum_type.__name__} value: '{value}'"
                )
        raise TypeError(
            f"Expected {enum_type.__name__} or str, got {type(value).__name__}"
        )