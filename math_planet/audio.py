"""用纯代码合成的小音效，不依赖任何外部音频素材。"""
from __future__ import annotations

import math
from array import array

import pygame

SAMPLE_RATE = 44100


def _make_tone(notes: list[tuple[float, float]], volume: float = 0.18) -> pygame.mixer.Sound | None:
    """notes: [(频率Hz, 时长秒), ...]，依次播放。"""
    samples = array("h")
    for freq, dur in notes:
        n = int(SAMPLE_RATE * dur)
        fade_in = max(1, int(SAMPLE_RATE * 0.012))
        fade_out = max(1, int(SAMPLE_RATE * 0.035))
        for i in range(n):
            env = 1.0
            if i < fade_in:
                env = i / fade_in
            if i > n - fade_out:
                env = min(env, max(0.0, (n - i) / fade_out))
            val = math.sin(2 * math.pi * freq * i / SAMPLE_RATE)
            # 加一点二次谐波，让声音更饱满
            val = 0.82 * val + 0.18 * math.sin(4 * math.pi * freq * i / SAMPLE_RATE)
            samples.append(int(32767 * volume * env * val))
    try:
        return pygame.mixer.Sound(buffer=samples.tobytes())
    except pygame.error:
        return None


class SoundBank:
    """轻量音效管理器；没有可用音频设备时自动静音，不影响游戏运行。"""

    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self.available = False
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1, buffer=512)
            self.sounds = {
                "click": _make_tone([(880, 0.035)], 0.10),
                "select": _make_tone([(660, 0.045)], 0.12),
                "correct": _make_tone([(523.25, 0.085), (659.25, 0.085), (783.99, 0.16)], 0.18),
                "wrong": _make_tone([(329.63, 0.10), (246.94, 0.16)], 0.13),
                "reveal": _make_tone([(392.0, 0.10), (329.63, 0.18)], 0.11),
                "win": _make_tone([(523.25, 0.10), (659.25, 0.10), (783.99, 0.10), (1046.5, 0.12), (1318.5, 0.26)], 0.18),
                "star": _make_tone([(880, 0.07), (1174.66, 0.12)], 0.13),
            }
            self.sounds = {k: v for k, v in self.sounds.items() if v is not None}
            self.available = bool(self.sounds)
        except pygame.error:
            self.available = False
            self.sounds = {}

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled

    def play(self, name: str) -> None:
        if not self.enabled or not self.available:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            try:
                snd.play()
            except pygame.error:
                pass
