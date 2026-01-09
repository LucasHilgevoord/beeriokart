# Audio Mangement

## Overview
For the Beerio Kart project an audio manager is required to play various sound effects such as itembox sfx and item sfx. An audio library was required that offered options to play sound effects and music concurrently, offer pausing/resuming and support for linux. Pygame was a great solution for this. Arguably a bit large of library to be used for just audio purposes, but it serves this project perfectly. The audio controller is made singleton to ensure no additional instances can be used at once.

Future work could be done to find a small library if this ever becomes a greater concern. The class is designed in a way that implementations should still work incase the library is switched out.

---

## Initialization
| Parameter             | Type         | Description                                                                            |
| --------------------- | ------------ | -------------------------------------------------------------------------------------- |
| `enabled`             | `bool`       |  When `false` no audio is played used for quickly turning of all sound.                |

---

## Types

2 Enums of strings are defined in constants.py to enforce the usage of predefined keys. This enforces the developer to write logical code when interfacing with the audio manager.

```python
class AudioSounds(Enum):
class AudioMusic(Enum):
```

If a normal string is passed the functions will return a value error. (Even if that string is contained in the enum)

---

## Methods

### **Public**

**`load_music(self, key: AudioMusic, path: str)`**:

Registers a music file so it can be played later as background music.

- **Parameters**:
    - key: Enum key identifying the music track. Must be of type AudioMusic.
    - path: File path to the music file (e.g. .mp3, .wav).

- **Raises**:
    - TypeError if key is not an AudioMusic enum value.

**`start_music(self, key: AudioMusic, loop: bool = False)`**:

Starts playback of a registered music track. Only one music track can play at a time starting new music replaces the current track.

- **Parameters**:
    - key: Enum key identifying the music track. Must be of type AudioMusic.
    - loop: Whether the music should loop indefinitely.

- **Raises**:
    - TypeError if key is not an AudioMusic enum value.
    - KeyError if the music key has not been loaded.

**`stop_music(self)`**:
Stops any currently playing music immediately.

**`load_sound(self, key: AudioSounds, path: str):`**:
Registers a sound effect so it can be played later.

- **Parameters**:
    - key: Enum key identifying the sound effect. Must be of type AudioSounds.
    - path: File path to the sound effect file.

- **Raises**:
    - TypeError if key is not an AudioSounds enum value.


**`play_sound(self, key: AudioSounds, blocking: bool = False)`**:

- **Parameters**:
    - key: Enum key identifying the sound effect. Must be of type AudioSounds.
    - blocking: Whether to block execution until the sound finishes playing.

- **Raises**:
    - TypeError if key is not an AudioSounds enum value.
    - KeyError if the sound key has not been loaded.

## Usage example

```python
from controllers.audio_controller import AudioController
from utils.constants import AudioMusic, AudioSounds

audio = AudioController()

audio.load_music(AudioMusic.goldmine, "assets/audio/music/main_menu.mp3")
audio.load_sound(AudioSounds.boost, "assets/audio/sfx/boost.wav")

audio.start_music(AudioMusic.goldmine, loop=True)
audio.play_sound(AudioSounds.boost, blocking=True)
```