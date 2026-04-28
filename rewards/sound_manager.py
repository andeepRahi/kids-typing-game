from __future__ import annotations
import math
import struct
import pygame

SAMPLE_RATE = 44100


def _sine(freq: float, duration_ms: int, volume: float = 0.45) -> pygame.mixer.Sound:
    n = int(SAMPLE_RATE * duration_ms / 1000)
    buf = bytearray(n * 2)
    fade_start = int(n * 0.85)
    for i in range(n):
        t = i / SAMPLE_RATE
        val = int(32767 * volume * math.sin(2 * math.pi * freq * t))
        if i >= fade_start:
            val = int(val * (1.0 - (i - fade_start) / (n - fade_start + 1)))
        struct.pack_into("<h", buf, i * 2, val)
    return pygame.mixer.Sound(buffer=bytes(buf))


def _arpeggio(freqs: list[float], note_ms: int, volume: float = 0.45) -> pygame.mixer.Sound:
    total = int(SAMPLE_RATE * note_ms * len(freqs) / 1000)
    buf = bytearray(total * 2)
    note_samples = int(SAMPLE_RATE * note_ms / 1000)
    for fi, freq in enumerate(freqs):
        start = fi * note_samples
        for i in range(note_samples):
            t = i / SAMPLE_RATE
            val = int(32767 * volume * math.sin(2 * math.pi * freq * t))
            fade_start = int(note_samples * 0.8)
            if i >= fade_start:
                val = int(val * (1.0 - (i - fade_start) / (note_samples - fade_start + 1)))
            idx = (start + i) * 2
            if idx + 1 < len(buf):
                struct.pack_into("<h", buf, idx, val)
    return pygame.mixer.Sound(buffer=bytes(buf))


class SoundManager:
    def __init__(self):
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._enabled = True

    def preload(self) -> None:
        try:
            self._sounds["correct"]    = _sine(880, 40, 0.3)
            self._sounds["wrong"]      = _sine(180, 90, 0.4)
            self._sounds["complete"]   = _arpeggio([523, 659, 784, 1047], 120, 0.5)
            self._sounds["badge"]      = _arpeggio([659, 784, 988, 1319], 140, 0.55)
            self._sounds["click"]      = _sine(600, 30, 0.2)
            self._sounds["tick"]       = _sine(440, 25, 0.25)
        except Exception:
            self._enabled = False

    def play(self, name: str) -> None:
        if not self._enabled:
            return
        sound = self._sounds.get(name)
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def toggle(self) -> bool:
        self._enabled = not self._enabled
        return self._enabled


sound_manager = SoundManager()
