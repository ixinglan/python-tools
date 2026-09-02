"""音效：运行时用 Python 标准库生成简单 WAV，不需要额外素材。"""

import math
import struct
import wave
from pathlib import Path

import pygame

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
SAMPLE_RATE = 22050


def _sine_wave(frequency: int, duration: float, volume: float = 0.25) -> bytes:
    """生成指定频率和时长的正弦波原始 PCM 数据。"""
    frame_count = int(SAMPLE_RATE * duration)
    frames = bytearray()
    for index in range(frame_count):
        value = math.sin(2 * math.pi * frequency * index / SAMPLE_RATE)
        frames += struct.pack("<h", int(value * volume * 32767))
    return bytes(frames)


def _write_wav(path: Path, data: bytes) -> None:
    """把 PCM 数据写成标准 WAV 文件。"""
    with wave.open(str(path), "wb") as file:
        file.setnchannels(1)  # 单声道
        file.setsampwidth(2)  # 16 位
        file.setframerate(SAMPLE_RATE)
        file.writeframes(data)


def ensure_sounds(directory: Path = ASSETS_DIR) -> None:
    """确保三个音效文件存在；不存在就现场生成。"""
    directory.mkdir(parents=True, exist_ok=True)
    sounds = {
        "move.wav": _sine_wave(220, 0.05, 0.18),
        "merge.wav": _sine_wave(520, 0.08, 0.25),
        "gameover.wav": _sine_wave(180, 0.45, 0.20),
    }
    for name, data in sounds.items():
        path = directory / name
        if not path.exists():
            _write_wav(path, data)


class SoundEffects:
    """封装 pygame.mixer，自动处理音频设备不可用的情况。"""

    def __init__(self) -> None:
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
            ensure_sounds()
            for name in ("move", "merge", "gameover"):
                self._sounds[name] = pygame.mixer.Sound(str(ASSETS_DIR / f"{name}.wav"))
        except pygame.error:
            # 无声卡 / 无音频环境（例如 CI）时静默降级
            self._sounds = {}

    def play(self, name: str) -> None:
        if name in self._sounds:
            self._sounds[name].play()
