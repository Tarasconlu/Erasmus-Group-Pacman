"""Sound effects manager for Pac-Man.

Generates and plays retro synthesized arcade sound effects using pygame.mixer.
Includes mute toggle functionality (US1.5).
"""
from __future__ import annotations
import array
import math
import pygame


class SoundManager:
    """Manages audio playback and synthesized retro sound effects."""

    def __init__(self, sample_rate: int = 22050):
        self.sample_rate = sample_rate
        self.muted: bool = False
        self.enabled: bool = False

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=sample_rate, size=-16, channels=1, buffer=512)
            self.enabled = True
        except Exception:
            self.enabled = False

        self._sounds: dict[str, pygame.mixer.Sound] = {}
        if self.enabled:
            self._generate_sounds()

    def toggle_mute(self) -> bool:
        """Toggle mute state. Returns new muted state."""
        self.muted = not self.muted
        return self.muted

    def play(self, sound_name: str) -> None:
        """Play a sound effect if enabled and unmuted."""
        if not self.enabled or self.muted:
            return
        sound = self._sounds.get(sound_name)
        if sound:
            sound.play()

    def _generate_tone(self, freq: float, duration: float, volume: float = 0.3) -> pygame.mixer.Sound:
        """Generate a simple sine tone sound."""
        num_samples = int(self.sample_rate * duration)
        samples = array.array("h")
        for i in range(num_samples):
            t = i / self.sample_rate
            val = math.sin(2.0 * math.pi * freq * t)
            # Apply quick envelope fade-out to prevent clicks
            envelope = 1.0 - (i / num_samples)
            sample_val = int(val * envelope * 32767 * volume)
            samples.append(max(-32767, min(32767, sample_val)))
        return pygame.mixer.Sound(buffer=samples)

    def _generate_sounds(self) -> None:
        """Synthesize 8-bit retro arcade tones."""
        try:
            # Dot eating: alternating short blips
            self._sounds["dot1"] = self._generate_tone(350.0, 0.04, volume=0.2)
            self._sounds["dot2"] = self._generate_tone(450.0, 0.04, volume=0.2)

            # Energizer
            self._sounds["energizer"] = self._generate_tone(580.0, 0.15, volume=0.3)

            # Fruit
            self._sounds["fruit"] = self._generate_tone(880.0, 0.25, volume=0.35)

            # Win fanfare
            self._sounds["win"] = self._generate_tone(987.0, 0.5, volume=0.4)

            # Loss tone
            self._sounds["loss"] = self._generate_tone(150.0, 0.6, volume=0.4)
        except Exception:
            pass
